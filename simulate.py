import json

def parse_freshness_lifetime(headers):
    cc = headers.get("cache-control", "")
    parts = [p.strip().lower() for p in cc.split(",")]
    s_maxage = None
    max_age = None
    for p in parts:
        if p.startswith("s-maxage="):
            try:
                s_maxage = int(p.split("=", 1)[1])
            except ValueError:
                pass
        elif p.startswith("max-age="):
            try:
                max_age = int(p.split("=", 1)[1])
            except ValueError:
                pass
    if s_maxage is not None:
        return s_maxage
    if max_age is not None:
        return max_age
    return None

def is_storeable(headers):
    cc = headers.get("cache-control", "")
    parts = [p.strip().lower() for p in cc.split(",")]
    if "no-store" in parts or "private" in parts:
        return False
    lifetime = parse_freshness_lifetime(headers)
    return lifetime is not None

def get_origin_row(schedule, uri, t):
    rows = schedule.get(uri, [])
    valid_rows = [r for r in rows if r["effective_at"] <= t]
    if not valid_rows:
        raise ValueError(f"No origin row for {uri} at time {t}")
    valid_rows.sort(key=lambda r: r["effective_at"], reverse=True)
    return valid_rows[0]

def parse_vary_headers(headers):
    vary = headers.get("vary", "")
    if not vary:
        return []
    return [v.strip().lower() for v in vary.split(",") if v.strip()]

def get_req_header_val(req_headers, header_name):
    header_name_lower = header_name.lower()
    for k, v in req_headers.items():
        if k.lower() == header_name_lower:
            return v
    return ""

def matches_variant(entry, req_uri, req_headers):
    if entry["uri"] != req_uri:
        return False
    for h_name, recorded_val in entry["vary_values"]:
        if get_req_header_val(req_headers, h_name) != recorded_val:
            return False
    return True

def fnv1a32(b: bytes) -> str:
    h = 2166136261
    for byte in b:
        h = ((h ^ byte) * 16777619) & 0xffffffff
    return f"fnv1a32:{h:08x}"

def main():
    data = json.load(open(r"C:\MIRTTUL\Projects\ROE\http-cache-timeline.json"))
    schedule = data["origin_version_schedule"]
    timeline = data["timeline"]
    
    cache = []
    probe_deliveries = []
    origin_request_count = 0
    
    print("--- DETAILED SIMULATION TRACE ---")
    
    for req in timeline:
        req_id = req["request_id"]
        t = req["at"]
        method = req["method"]
        uri = req["uri"]
        headers = req.get("headers", {})
        is_probe = req.get("probe", False)
        
        print(f"\nReq: {req_id} | t={t} | {method} {uri} | probe={is_probe}")
        print(f"  Req headers: {headers}")
        
        if method in ["POST", "PUT", "DELETE"]:
            origin_request_count += 1
            before_len = len(cache)
            cache = [e for e in cache if e["uri"] != uri]
            print(f"  [UNSAFE {method}] Origin count -> {origin_request_count} | Invalidated {before_len - len(cache)} entries for URI {uri}")
            continue
        
        if method == "GET":
            matching_entry_idx = None
            for idx, entry in enumerate(cache):
                if matches_variant(entry, uri, headers):
                    matching_entry_idx = idx
                    break
            
            req_has_no_cache = get_req_header_val(headers, "cache-control").lower() == "no-cache"
            
            if matching_entry_idx is not None:
                entry = cache[matching_entry_idx]
                age = t - entry["stored_at"]
                is_fresh = age < entry["freshness_lifetime"]
                print(f"  [MATCH] Found entry index {matching_entry_idx}: stored_at={entry['stored_at']}, age={age}, lifetime={entry['freshness_lifetime']}, is_fresh={is_fresh}")
            else:
                entry = None
                is_fresh = False
                print("  [MATCH] No matching entry found")
            
            if entry is not None and is_fresh and not req_has_no_cache:
                print(f"  [RESULT] FRESH CACHE HIT -> deliver {entry['body_version']}")
                if is_probe:
                    probe_deliveries.append({
                        "request_id": req_id,
                        "body_version": entry["body_version"],
                        "source": "cache"
                    })
            else:
                origin_request_count += 1
                origin_row = get_origin_row(schedule, uri, t)
                origin_etag = origin_row["response_headers"].get("etag")
                print(f"  [FORWARD] Origin count -> {origin_request_count} | Origin row body={origin_row['body_version']}, etag={origin_etag}")
                
                if entry is not None and entry.get("etag") is not None and entry.get("etag") == origin_etag:
                    print(f"  [RESULT] 304 NOT MODIFIED -> deliver cached body {entry['body_version']}")
                    entry["stored_at"] = t
                    entry["etag"] = origin_etag
                    entry["freshness_lifetime"] = parse_freshness_lifetime(origin_row["response_headers"])
                    
                    if is_probe:
                        probe_deliveries.append({
                            "request_id": req_id,
                            "body_version": entry["body_version"],
                            "source": "origin-304"
                        })
                else:
                    print(f"  [RESULT] 200 OK -> deliver origin body {origin_row['body_version']}")
                    if is_probe:
                        probe_deliveries.append({
                            "request_id": req_id,
                            "body_version": origin_row["body_version"],
                            "source": "origin-200"
                        })
                    
                    if matching_entry_idx is not None:
                        print(f"  Removing old matching entry index {matching_entry_idx}")
                        cache.pop(matching_entry_idx)
                    
                    resp_headers = origin_row["response_headers"]
                    if is_storeable(resp_headers):
                        vary_list = parse_vary_headers(resp_headers)
                        vary_vals = [[h_name, get_req_header_val(headers, h_name)] for h_name in vary_list]
                        freshness = parse_freshness_lifetime(resp_headers)
                        new_entry = {
                            "uri": uri,
                            "vary_values": vary_vals,
                            "body_version": origin_row["body_version"],
                            "etag": resp_headers.get("etag", ""),
                            "stored_at": t,
                            "freshness_lifetime": freshness
                        }
                        cache.append(new_entry)
                        print(f"  [STORE] Stored new entry: {new_entry}")
                    else:
                        print(f"  [NO-STORE] Not storeable")

if __name__ == "__main__":
    main()

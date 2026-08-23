import json
import unicodedata
import sys

# Set stdout encoding to UTF-8
sys.stdout.reconfigure(encoding='utf-8')

# Load the challenge file
with open(r'C:\MIRTTUL\Projects\ROE\udl-b2b48d7068.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

c14n_config = data['canonicalization']

# 1. Prepare Canonicalization Data
# Step 3: Remove code points
remove_cps = set()
for item in c14n_config['ordered_steps'][2]['code_points']:
    cp_val = int(item['code_point'].replace('U+', ''), 16)
    remove_cps.add(chr(cp_val))

# Step 4: Confusable map
conf_map = {}
for item in c14n_config['ordered_steps'][3]['mappings']:
    from_cp = chr(int(item['from'].replace('U+', ''), 16))
    to_val = item['to']
    conf_map[from_cp] = to_val

def canonicalize(text: str) -> str:
    # Step 1: NFKC
    s = unicodedata.normalize('NFKC', text)
    # Step 2: lowercase A-Z (replace U+0041..U+005A with U+0061..U+007A)
    s = ''.join(chr(ord(c) + 32) if 'A' <= c <= 'Z' else c for c in s)
    # Step 3: remove exact code points
    s = ''.join(c for c in s if c not in remove_cps)
    # Step 4: confusable map single pass
    s = ''.join(conf_map.get(c, c) for c in s)
    return s

print("--- Step 1: Account Canonicalization ---")
account_map = {} # account_id -> raw account obj
c14n_account_handles = {} # account_id -> canonical handle
groups = {} # canonical handle -> list of account objs

for acc in data['accounts']:
    acc_id = acc['account_id']
    raw_h = acc['raw_handle']
    c_h = canonicalize(raw_h)
    account_map[acc_id] = acc
    c14n_account_handles[acc_id] = c_h
    groups.setdefault(c_h, []).append(acc)

suspicious_account_ids = set()
for c_h, acc_list in groups.items():
    raw_handles_in_group = set(a['raw_handle'] for a in acc_list)
    is_suspicious = (len(acc_list) >= 2) and (len(raw_handles_in_group) >= 2)
    print(f"Group handle={repr(c_h)}: count={len(acc_list)}, unique_raws={len(raw_handles_in_group)}, suspicious={is_suspicious}")
    for a in acc_list:
        print(f"  - {a['account_id']}: raw={repr(a['raw_handle'])}")
    if is_suspicious:
        for a in acc_list:
            suspicious_account_ids.add(a['account_id'])

suspicious_account_ids_sorted = sorted(list(suspicious_account_ids))
print("\nSuspicious Account IDs:", suspicious_account_ids_sorted)

print("\n--- Step 2: Transport Replays Removal ---")
raw_events = data['events']
print(f"Total raw events: {len(raw_events)}")

# Deduplicate by record_id
unique_records = {}
for ev in raw_events:
    rec_id = ev['record_id']
    if rec_id in unique_records:
        # Check if identical
        assert ev == unique_records[rec_id], f"Mismatch in record replay for {rec_id}"
    else:
        unique_records[rec_id] = ev

retained_events = list(unique_records.values())
print(f"Retained events after transport replay removal: {len(retained_events)}")

print("\n--- Step 3: Revision Selection ---")
# Group retained events by event_id
event_id_groups = {}
for ev in retained_events:
    event_id_groups.setdefault(ev['event_id'], []).append(ev)

revision_selected_events = {}
for evt_id, ev_list in event_id_groups.items():
    # Keep max (revision, record_id)
    best_ev = max(ev_list, key=lambda r: (r['revision'], r['record_id']))
    revision_selected_events[evt_id] = best_ev

print(f"Unique event_ids after revision selection: {len(revision_selected_events)}")

print("\n--- Step 4: Eligibility Filtering ---")
eligible_events = []
for evt_id, ev in revision_selected_events.items():
    is_posted = (ev['state'] == 'posted')
    is_suspicious_acct = (ev['account_id'] in suspicious_account_ids)
    if is_posted and is_suspicious_acct:
        eligible_events.append(ev)
    else:
        print(f"Filtered out {evt_id}: posted={is_posted}, suspicious_acct={is_suspicious_acct}")

print(f"Eligible events: {len(eligible_events)}")

print("\n--- Step 5: Business-Level Deduplication ---")
# For each eligible row, form (canonical account handle, canonical transfer_key).
# For rows sharing that pair, keep earliest occurred_at ISO-8601 string; tie-break smallest event_id.
biz_groups = {}
for ev in eligible_events:
    acc_id = ev['account_id']
    c_handle = c14n_account_handles[acc_id]
    c_transfer_key = canonicalize(ev['transfer_key'])
    biz_key = (c_handle, c_transfer_key)
    biz_groups.setdefault(biz_key, []).append(ev)

accepted_events = []
accepted_event_ids = set()

for biz_key, ev_list in biz_groups.items():
    # Keep min (occurred_at, event_id)
    winning_ev = min(ev_list, key=lambda r: (r['occurred_at'], r['event_id']))
    accepted_events.append(winning_ev)
    accepted_event_ids.add(winning_ev['event_id'])
    print(f"Biz key {biz_key}: group size={len(ev_list)}, winner={winning_ev['event_id']}")
    if len(ev_list) > 1:
        for ev in ev_list:
            print(f"  - event_id={ev['event_id']}, occurred_at={ev['occurred_at']}")

accepted_event_ids_sorted = sorted(list(accepted_event_ids))
print("\nAccepted Event IDs:", accepted_event_ids_sorted)

print("\n--- Step 6: Net Minor Units Calculation ---")
net_minor = 0
for ev in accepted_events:
    amt = int(ev['amount_minor'])
    if ev['direction'] == 'credit':
        net_minor += amt
    elif ev['direction'] == 'debit':
        net_minor -= amt
    else:
        raise ValueError(f"Unknown direction {ev['direction']}")

net_minor_units_str = str(net_minor)
print(f"Net Minor Units: {net_minor_units_str}")

print("\n--- Step 7: FNV-1a-32 Evidence Digest ---")
# Canonical evidence text:
# accounts=<comma-joined account IDs>\nevents=<comma-joined event IDs>\nnet=<net_minor_units>\n
acc_str = ",".join(suspicious_account_ids_sorted)
evt_str = ",".join(accepted_event_ids_sorted)
canonical_text = f"accounts={acc_str}\nevents={evt_str}\nnet={net_minor_units_str}\n"

print("Canonical Evidence String:")
print(repr(canonical_text))

evidence_bytes = canonical_text.encode('utf-8')

# FNV-1a-32 calculation
h = 2166136261
for b in evidence_bytes:
    h = (h ^ b) & 0xFFFFFFFF
    h = (h * 16777619) & 0xFFFFFFFF

digest_hex = f"{h:08x}"
evidence_digest = f"fnv1a32:{digest_hex}"
print(f"Evidence Digest: {evidence_digest}")

print("\n--- Certificate JSON ---")
certificate = {
    "suspicious_account_ids": suspicious_account_ids_sorted,
    "accepted_event_ids": accepted_event_ids_sorted,
    "net_minor_units": net_minor_units_str,
    "evidence_digest": evidence_digest
}

cert_json = json.dumps(certificate, indent=2)
print(cert_json)

with open(r'C:\MIRTTUL\Projects\ROE\certificate.json', 'w', encoding='utf-8') as f:
    f.write(cert_json)

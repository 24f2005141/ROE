import json
import unicodedata
import sys

sys.stdout.reconfigure(encoding='utf-8')

with open(r'C:\MIRTTUL\Projects\ROE\udl-b2b48d7068.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

c14n_config = data['canonicalization']
remove_cps = {chr(int(item['code_point'].replace('U+', ''), 16)) for item in c14n_config['ordered_steps'][2]['code_points']}
conf_map = {chr(int(item['from'].replace('U+', ''), 16)): item['to'] for item in c14n_config['ordered_steps'][3]['mappings']}

def canonicalize(text: str) -> str:
    s = unicodedata.normalize('NFKC', text)
    s = ''.join(chr(ord(c) + 32) if 'A' <= c <= 'Z' else c for c in s)
    s = ''.join(c for c in s if c not in remove_cps)
    s = ''.join(conf_map.get(c, c) for c in s)
    return s

print("=== TRANSFER KEYS C14N DIFFERENCES ===")
diff_count = 0
for ev in data['events']:
    tk = ev['transfer_key']
    c_tk = canonicalize(tk)
    if tk != c_tk:
        diff_count += 1
        print(f"Event {ev['event_id']}: raw={repr(tk)} -> c14n={repr(c_tk)}")
print(f"Total transfer_keys changed by c14n: {diff_count}")

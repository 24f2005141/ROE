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

print("=== ACCOUNT DETAILS ===")
for acc in data['accounts']:
    raw = acc['raw_handle']
    c_h = canonicalize(raw)
    cps = [f"U+{ord(c):04X}" for c in raw]
    c_cps = [f"U+{ord(c):04X}" for c in c_h]
    print(f"ID: {acc['account_id']}")
    print(f"  Raw: {raw} ({' '.join(cps)})")
    print(f"  C14n: {c_h} ({' '.join(c_cps)})")

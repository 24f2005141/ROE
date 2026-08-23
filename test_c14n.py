import json
import unicodedata

with open(r'C:\MIRTTUL\Projects\ROE\udl-b2b48d7068.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

c14n = data['canonicalization']

# Step 3 remove set
remove_cps = set()
for item in c14n['ordered_steps'][2]['code_points']:
    cp_val = int(item['code_point'].replace('U+', ''), 16)
    remove_cps.add(chr(cp_val))

# Step 4 confusable map
conf_map = {}
for item in c14n['ordered_steps'][3]['mappings']:
    from_cp = chr(int(item['from'].replace('U+', ''), 16))
    to_val = item['to']
    conf_map[from_cp] = to_val

def canonicalize(text):
    # Step 1: NFKC
    s = unicodedata.normalize('NFKC', text)
    # Step 2: lowercase A-Z
    s = ''.join(chr(ord(c) + 32) if 'A' <= c <= 'Z' else c for c in s)
    # Step 3: remove exact code points
    s = ''.join(c for c in s if c not in remove_cps)
    # Step 4: confusable map single pass
    s = ''.join(conf_map.get(c, c) for c in s)
    return s

for acc in data['accounts']:
    c_handle = canonicalize(acc['raw_handle'])
    print(f"{acc['account_id']}: raw={repr(acc['raw_handle'])} -> c14n={repr(c_handle)}")

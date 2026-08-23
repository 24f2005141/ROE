import json
import pandas as pd
import numpy as np

with open('nss80_telecom_data.json', 'r', encoding='utf-8') as f:
    raw_data = json.load(f)

data_frames = {int(k): pd.DataFrame(v) for k, v in raw_data.items()}
for df in data_frames.values():
    if 'value' in df.columns:
        df['value_num'] = pd.to_numeric(df['value'], errors='coerce')

def get_ai_val(inc, **kwargs):
    df = data_frames[inc]
    cond = (df['state'] == 'All-India') if 'state' in df.columns else pd.Series(True, index=df.index)
    for k, v in kwargs.items():
        if k in df.columns:
            if v is None:
                cond = cond & (df[k].isna())
            else:
                cond = cond & (df[k] == v)
    res = df[cond]
    return res

print("=== DEEP DIVE INTO NUMBERS ===")

# 1. Indicator 16: Banking transaction modes (UPI vs Net Banking)
df16 = data_frames[16]
print("\n--- Indicator 16: Banking Modes ---")
print(df16[df16['state'] == 'All-India'][['sector', 'gender', 'agegroup', 'mode_of_transaction', 'value_num']].to_string())

# 2. Indicator 15 & 16: Online banking overall ability vs UPI adoption
df15 = data_frames[15]
print("\n--- Indicator 15: Online Banking Ability ---")
print(df15[df15['state'] == 'All-India'][['sector', 'gender', 'agegroup', 'value_num']].to_string())

# 3. Digital Literacy Skills: Presentation creation (11), Word processing (12), Cybercrime reporting (13), Email (14), Copy-Paste (10)
print("\n--- Digital Skills Comparison (All-India, 15+ years, Person, All sector) ---")
for inc in [10, 14, 13, 11, 12]:
    df = data_frames[inc]
    sub = df[(df['state'] == 'All-India') & (df['agegroup'] == '15 Years and above') & (df['gender'] == 'Person') & (df['sector'] == 'All')]
    if len(sub):
        print(f"Ind {inc} ({sub['indicator'].iloc[0][:40]}...): {sub['value_num'].values[0]}%")
    else:
        print(f"Ind {inc}: no match with filter")
        # try without sector='All' if not available
        sub2 = df[(df['state'] == 'All-India') & (df['agegroup'] == '15 Years and above') & (df['gender'] == 'Person')]
        print(sub2[['sector', 'value_num']].to_string())

# 4. Household Assets & Internet (17, 18, 19)
print("\n--- Indicator 17: Household Telecom Assets ---")
df17 = data_frames[17]
print(df17[df17['state'] == 'All-India'][['sector', 'mobile_household_assets', 'value_num']].to_string())

print("\n--- Indicator 18: Household Internet Service Type ---")
df18 = data_frames[18]
print(df18[df18['state'] == 'All-India'][['sector', 'type_of_network', 'value_num']].to_string())

print("\n--- Indicator 19: Reasons for No Internet in Household ---")
df19 = data_frames[19]
print(df19[df19['state'] == 'All-India'][['sector', 'major_reason', 'value_num']].to_string())

# 5. Online Purchases (20)
print("\n--- Indicator 20: Online Purchases ---")
df20 = data_frames[20]
print(df20[df20['state'] == 'All-India'][['sector', 'type_of_goods', 'value_num']].to_string())


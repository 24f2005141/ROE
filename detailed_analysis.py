import json
import pandas as pd
import numpy as np

with open('nss80_telecom_data.json', 'r', encoding='utf-8') as f:
    raw_data = json.load(f)

data_frames = {}
for inc, rows in raw_data.items():
    df = pd.DataFrame(rows)
    if 'value' in df.columns:
        df['value_num'] = pd.to_numeric(df['value'], errors='coerce')
    data_frames[int(inc)] = df

print("=== DETAILED FINDINGS ACROSS ALL INDICATORS ===")

# 1. Indicator 1 & 2 & 3 & 4 & 5: Mobile ownership, usage, internet usage
print("\n--- 1. MOBILE OWNERSHIP & INTERNET USAGE (All-India) ---")
for inc in [1, 2, 3, 4, 5, 7, 8]:
    df = data_frames[inc]
    ai = df[df['state'] == 'All-India'] if 'state' in df.columns else df
    print(f"\nIndicator {inc}:")
    cols = [c for c in ['agegroup', 'gender', 'sector', 'mobile_type', 'internet_access', 'type_of_device_and_network', 'value_num'] if c in ai.columns]
    print(ai[cols].head(15).to_string())

# 2. Digital literacy skills (9, 10, 11, 12, 13, 14, 15, 16)
print("\n--- 2. DIGITAL SKILLS & CYBER LITERACY (All-India) ---")
for inc in [9, 10, 11, 12, 13, 14, 15, 16]:
    df = data_frames[inc]
    ai = df[df['state'] == 'All-India'] if 'state' in df.columns else df
    print(f"\nIndicator {inc}:")
    cols = [c for c in ['agegroup', 'gender', 'sector', 'mode_of_transaction', 'value_num'] if c in ai.columns]
    print(ai[cols].head(15).to_string())

# 3. Household Infrastructure & Assets (17, 18, 19, 20)
print("\n--- 3. HOUSEHOLD INFRASTRUCTURE & E-COMMERCE ---")
for inc in [17, 18, 19, 20]:
    df = data_frames[inc]
    ai = df[df['state'] == 'All-India'] if 'state' in df.columns else df
    print(f"\nIndicator {inc}:")
    cols = [c for c in ['sector', 'mobile_household_assets', 'type_of_network', 'major_reason', 'type_of_goods', 'value_num'] if c in ai.columns]
    print(ai[cols].head(15).to_string())

# State-level highlights across indicators
print("\n--- 4. STATE LEVEL DISPARITIES & EXTREMES ---")
for inc in [3, 5, 13, 15, 16, 17, 18, 20]:
    df = data_frames[inc]
    if 'state' in df.columns:
        # Filter for overall state numbers (e.g. 15 Years and above or Person or All sector)
        sub = df.copy()
        if 'agegroup' in sub.columns:
            sub = sub[sub['agegroup'] == '15 Years and above']
        if 'gender' in sub.columns:
            sub = sub[sub['gender'] == 'Person']
        if 'sector' in sub.columns:
            sub = sub[sub['sector'] == 'All']
        if 'mobile_household_assets' in sub.columns:
            sub = sub[sub['mobile_household_assets'].isna() | (sub['mobile_household_assets'] == 'None')]
        
        sub_states = sub[sub['state'] != 'All-India'].sort_values('value_num', ascending=False)
        if len(sub_states):
            top1 = sub_states.iloc[0]
            bot1 = sub_states.iloc[-1]
            print(f"Indicator {inc} state range: Top = {top1['state']} ({top1['value_num']}%), Bottom = {bot1['state']} ({bot1['value_num']}%)")


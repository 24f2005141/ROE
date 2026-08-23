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

print("=== EXPLORING INSIGHT CANDIDATES ===")

# Candidate 1: Cybercrime Reporting Ability (Indicator 13)
df13 = data_frames[13]
ai13 = df13[df13['state'] == 'All-India']
print("\n--- INDICATOR 13: Cybercrime reporting capability ---")
print(ai13[['agegroup', 'gender', 'sector', 'value_num']].to_string())

# State wise cybercrime reporting for 15+ years
st13 = df13[(df13['agegroup'] == '15 Years and above') & (df13['gender'] == 'Person') & (df13['sector'] == 'All')]
st13_sorted = st13.sort_values('value_num', ascending=False)
print("\nTop 5 states in Cybercrime reporting ability:")
print(st13_sorted[['state', 'value_num']].head(5).to_string())
print("\nBottom 5 states in Cybercrime reporting ability:")
print(st13_sorted[['state', 'value_num']].tail(5).to_string())

# Candidate 2: Online Banking and UPI vs Net banking (Indicator 15 and 16)
df15 = data_frames[15]
ai15 = df15[df15['state'] == 'All-India']
print("\n--- INDICATOR 15: Ability to perform online banking ---")
print(ai15[['agegroup', 'gender', 'sector', 'value_num']].to_string())

df16 = data_frames[16]
ai16 = df16[df16['state'] == 'All-India']
print("\n--- INDICATOR 16: Banking transaction mode breakdown ---")
print(ai16[['agegroup', 'gender', 'sector', 'mode_of_transaction', 'value_num']].to_string())

# Candidate 3: Advanced digital skills gap (Indicators 9, 10, 11, 12, 14)
print("\n--- DIGITAL SKILLS GAP (All-India, 15 Years and above, Person, All Sector) ---")
for inc_code, name in [(5, 'Internet Use'), (9, 'Send Attachment'), (10, 'Copy-Paste'), (14, 'Email'), (12, 'Word Processing'), (11, 'Presentations')]:
    df_i = data_frames[inc_code]
    sub = df_i[(df_i['state'] == 'All-India') & (df_i['agegroup'] == '15 Years and above') & (df_i['gender'] == 'Person') & (df_i['sector'] == 'All')]
    val = sub['value_num'].values[0] if len(sub) else 'N/A'
    print(f"Indicator {inc_code} ({name}): {val}%")

# Candidate 4: E-commerce purchase of goods (Indicator 20)
df20 = data_frames[20]
ai20 = df20[df20['state'] == 'All-India']
print("\n--- INDICATOR 20: Online purchases of goods ---")
print(ai20[['sector', 'type_of_goods', 'value_num']].to_string())

st20 = df20[(df20['sector'] == 'All') & (df20['type_of_goods'].isna() | (df20['type_of_goods'] == 'None') | (df20['type_of_goods'] == 'All'))]
print("\nState wise online purchase overall:")
print(df20.head(20).to_string())

# Candidate 5: Household connectivity assets (Indicator 17 and 18)
df17 = data_frames[17]
ai17 = df17[df17['state'] == 'All-India']
print("\n--- INDICATOR 17: Household telecom assets ---")
print(ai17[['sector', 'mobile_household_assets', 'value_num']].to_string())

df18 = data_frames[18]
ai18 = df18[df18['state'] == 'All-India']
print("\n--- INDICATOR 18: Household internet facility ---")
print(ai18[['sector', 'type_of_network', 'value_num']].to_string())

# Candidate 6: Reasons for no internet (Indicator 19 & 6)
df19 = data_frames[19]
ai19 = df19[df19['state'] == 'All-India']
print("\n--- INDICATOR 19: Reasons for no internet in household ---")
print(ai19[['sector', 'major_reason', 'value_num']].to_string())

df6 = data_frames[6]
print("\n--- INDICATOR 6: Reasons for not using internet despite ability ---")
print(df6.to_string())

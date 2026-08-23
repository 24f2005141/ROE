import json
import pandas as pd
import numpy as np

with open('nss80_telecom_data.json', 'r', encoding='utf-8') as f:
    raw_data = json.load(f)

data_frames = {int(k): pd.DataFrame(v) for k, v in raw_data.items()}
for df in data_frames.values():
    if 'value' in df.columns:
        df['value_num'] = pd.to_numeric(df['value'], errors='coerce')

print("=================== CANDIDATE INSIGHT 1: BANKING / UPI ===================")
df16 = data_frames[16]
ai16 = df16[df16['state'] == 'All-India']
print("All-India Indicator 16 (Mode of Online Banking):")
print(ai16[['sector', 'gender', 'agegroup', 'mode_of_transaction', 'value_num']].to_string())

df15 = data_frames[15]
ai15 = df15[df15['state'] == 'All-India']
print("\nAll-India Indicator 15 (Ability to do Online Banking):")
print(ai15[['sector', 'gender', 'agegroup', 'value_num']].to_string())

print("\n=================== CANDIDATE INSIGHT 2: CYBERCRIME REPORTING ===================")
df13 = data_frames[13]
ai13 = df13[df13['state'] == 'All-India']
print("All-India Indicator 13 (Cybercrime Reporting Portal Ability):")
print(ai13[['sector', 'gender', 'agegroup', 'value_num']].to_string())

st13 = df13[(df13['agegroup'] == '15 Years and above') & (df13['gender'] == 'Person') & (df13['sector'] == 'All') & (df13['state'] != 'All-India')]
st13_sorted = st13.sort_values('value_num', ascending=False)
print("\nState-wise Cybercrime Reporting Ability (15+ Person All Sector):")
print(st13_sorted[['state', 'value_num']].to_string())

print("\n=================== CANDIDATE INSIGHT 3: PRESENTATION VS WORD PROCESSING ===================")
df11 = data_frames[11]
df12 = data_frames[12]
ai11 = df11[df11['state'] == 'All-India']
ai12 = df12[df12['state'] == 'All-India']

print("Indicator 11 (Created Electronic Presentation in last 3 months):")
print(ai11[['sector', 'gender', 'agegroup', 'value_num']].to_string())

print("\nIndicator 12 (Able to Create Electronic Documents with Word Processing):")
print(ai12[['sector', 'gender', 'agegroup', 'value_num']].to_string())

print("\n=================== CANDIDATE INSIGHT 4: RURAL VS URBAN E-COMMERCE ===================")
df20 = data_frames[20]
ai20 = df20[df20['state'] == 'All-India']
print("Indicator 20 (Online Goods Purchases):")
print(ai20[['sector', 'type_of_goods', 'value_num']].to_string())

print("\n=================== CANDIDATE INSIGHT 5: NO INTERNET REASONS ===================")
df19 = data_frames[19]
ai19 = df19[df19['state'] == 'All-India']
print("Indicator 19 (Reasons for No Internet in Household):")
print(ai19[['sector', 'major_reason', 'value_num']].to_string())


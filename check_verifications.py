import json
import pandas as pd

with open('nss80_telecom_data.json', 'r', encoding='utf-8') as f:
    raw_data = json.load(f)

data_frames = {int(k): pd.DataFrame(v) for k, v in raw_data.items()}
for df in data_frames.values():
    if 'value' in df.columns:
        df['value_num'] = pd.to_numeric(df['value'], errors='coerce')

# --- INSIGHT 1 DATA ---
df16 = data_frames[16]
ai16 = df16[(df16['state'] == 'All-India') & (df16['agegroup'] == '15 Years and above') & (df16['gender'] == 'Person') & (df16['sector'] == 'All')]
print("Insight 1 - Indicator 16 All-India 15+ Person All:")
print(ai16[['mode_of_transaction', 'value_num']].to_string())

df16_rural_women = df16[(df16['state'] == 'All-India') & (df16['agegroup'] == '15 Years and above') & (df16['gender'] == 'Female') & (df16['sector'] == 'Rural')]
print("\nInsight 1 - Rural Women 15+:")
print(df16_rural_women[['mode_of_transaction', 'value_num']].to_string())

# --- INSIGHT 2 DATA ---
df13 = data_frames[13]
ai13 = df13[(df13['state'] == 'All-India') & (df13['agegroup'] == '15 Years and above') & (df13['gender'] == 'Person') & (df13['sector'] == 'All')]
print("\nInsight 2 - Indicator 13 All-India 15+ Person All:")
print(ai13[['value_num']].to_string())

ai13_fem = df13[(df13['state'] == 'All-India') & (df13['agegroup'] == '15 Years and above') & (df13['gender'] == 'Female') & (df13['sector'] == 'All')]
print("Insight 2 - Indicator 13 All-India Female 15+ All:", ai13_fem['value_num'].values)

ai13_r_fem = df13[(df13['state'] == 'All-India') & (df13['agegroup'] == '15 Years and above') & (df13['gender'] == 'Female') & (df13['sector'] == 'Rural')]
print("Insight 2 - Indicator 13 Rural Female 15+:", ai13_r_fem['value_num'].values)

# --- INSIGHT 3 DATA ---
df11 = data_frames[11]
df12 = data_frames[12]

ai11 = df11[(df11['state'] == 'All-India') & (df11['agegroup'] == '15 Years and above') & (df11['gender'] == 'Person') & (df11['sector'] == 'All')]
ai12 = df12[(df12['state'] == 'All-India') & (df12['agegroup'] == '15 Years and above') & (df12['gender'] == 'Person') & (df12['sector'] == 'All')]
print("\nInsight 3 - Indicator 11 (Presentation):", ai11['value_num'].values)
print("Insight 3 - Indicator 12 (Word Proc):", ai12['value_num'].values)

r11 = df11[(df11['state'] == 'All-India') & (df11['agegroup'] == '15 Years and above') & (df11['gender'] == 'Person') & (df11['sector'] == 'Rural')]
r12 = df12[(df12['state'] == 'All-India') & (df12['agegroup'] == '15 Years and above') & (df12['gender'] == 'Person') & (df12['sector'] == 'Rural')]
print("Insight 3 - Rural Indicator 11 (Presentation):", r11['value_num'].values)
print("Insight 3 - Rural Indicator 12 (Word Proc):", r12['value_num'].values)

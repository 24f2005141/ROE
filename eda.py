import json
import pandas as pd
import numpy as np

with open('nss80_telecom_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

for inc in range(1, 21):
    rows = data[str(inc)]
    df = pd.DataFrame(rows)
    print(f"=== INDICATOR {inc}: {df['indicator'].iloc[0] if len(df) else 'Empty'} ===")
    print("Columns:", df.columns.tolist())
    
    # Convert value to numeric
    if 'value' in df.columns:
        df['value_num'] = pd.to_numeric(df['value'], errors='coerce')
    
    if 'state' in df.columns:
        ai = df[df['state'] == 'All-India']
        print("All-India rows:")
        print(ai.to_string())
    else:
        print("First 20 rows:")
        print(df.head(20).to_string())
    print("\n" + "="*60 + "\n")

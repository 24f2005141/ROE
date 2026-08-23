import json

insights = [
    {
        "title": "UPI Crushes Traditional Net Banking Across India",
        "body": "Traditional web-based net banking has become virtually obsolete in India. Official survey data reveals that among adults performing online banking, a staggering 81.4% rely exclusively on UPI for digital transactions. Another 18.0% use a combination of UPI and traditional net banking. Remarkably, only 0.6% of online banking users rely solely on non-UPI net banking interfaces. In rural India, UPI reliance is even higher, with 89.0% of rural female online banking users relying strictly on UPI. Mobile payments have completely replaced web logins, rendering traditional banking portals nearly non-existent as standalone transaction channels.",
        "verification": "1. Send a POST request to https://mcp.mospi.gov.in/ with JSON-RPC body calling method 'tools/call'.\n2. Set name to 'get_data' and arguments to {'dataset': 'NSS80', 'filters': {'indicator_code': 16, 'survey_code': 1, 'limit': 1000}}.\n3. In the returned dataset for Indicator 16 ('Percentage of persons who are able to perform online banking transactions by mode of transactions'), filter records where state is 'All-India', agegroup is '15 Years and above', gender is 'Person', and sector is 'All'.\n4. Observe the mode_of_transaction values: 'UPI only' shows 81.4%, 'Both UPI and net banking etc.' shows 18.0%, and 'Net banking or other means (except UPI) only' shows exactly 0.6%.\n5. To check rural females, filter sector as 'Rural' and gender as 'Female' to observe 89.0% for 'UPI only' and 0.4% for 'Net banking or other means (except UPI) only'."
    },
    {
        "title": "Over Eighty Percent Cannot Report Online Cybercrime",
        "body": "Despite rapid adoption of digital financial services, India faces a dangerous cyber awareness gap. While 48.9% of adults report being able to conduct online banking, 82.3% of adult Indians (15 years and above) do not know how to report cybercrime or fraud on the official National Cybercrime Reporting Portal. Only 17.7% report having this capability nationwide. The vulnerability is starkest among women, where just 12.7% know how to report cyber fraud—dropping to 8.3% among rural women. This mismatch leaves millions of active digital banking users highly exposed to financial scams without knowing how to seek redress.",
        "verification": "1. Send a POST request to https://mcp.mospi.gov.in/ with JSON-RPC body calling method 'tools/call'.\n2. Set name to 'get_data' and arguments to {'dataset': 'NSS80', 'filters': {'indicator_code': 13, 'survey_code': 1, 'limit': 1000}}.\n3. Inspect Indicator 13 ('Percentage of persons able to complain about cybercrime/ report cyber fraud in the cybercrime reporting portal'). Filter for state='All-India', agegroup='15 Years and above', gender='Person', sector='All' to confirm the value is 17.7% (indicating 82.3% inability).\n4. Filter gender='Female' and sector='All' to verify 12.7% capability for women nationwide.\n5. Filter gender='Female' and sector='Rural' to verify 8.3% for rural women.\n6. Compare with Indicator 15 ('Percentage of persons who reported the ability to perform online banking transactions') by querying indicator_code=15 to verify the 48.9% online banking rate for All-India adults."
    },
    {
        "title": "More Indians Create Digital Presentations Than Documents",
        "body": "In a surprising inversion of traditional computer literacy, more adult Indians can create electronic presentations than can write basic formatted word documents. Data shows 24.2% of adults (15 years and above) created an electronic presentation in the last three months, whereas only 13.1% reported the ability to create electronic documents using word processing software. In rural India, this gap widens dramatically: 22.1% created digital presentations, but only 8.3% could create word documents (nearly 2.7 times higher). Mobile-first visual content creation tools and template apps have overtaken traditional desktop word processing skills across the country.",
        "verification": "1. Send a POST request to https://mcp.mospi.gov.in/ with JSON-RPC body calling method 'tools/call'.\n2. Call 'get_data' for Indicator 11 ('Percentage of persons who created an electronic presentation during last three months') with dataset='NSS80' and survey_code=1.\n3. Filter Indicator 11 for state='All-India', agegroup='15 Years and above', gender='Person', sector='All' to confirm 24.2%. Filter sector='Rural' to confirm 22.1%.\n4. Call 'get_data' for Indicator 12 ('Percentage of persons able to create electronic documents with word processing software').\n5. Filter Indicator 12 for state='All-India', agegroup='15 Years and above', gender='Person', sector='All' to confirm 13.1%. Filter sector='Rural' to confirm 8.3%.\n6. Calculate the ratio: 22.1% / 8.3% = 2.66 (approx 2.7 times)."
    }
]

print("=== CHECKING WORD COUNTS AND SCHEMA ===")
for i, item in enumerate(insights, 1):
    title_words = len(item['title'].split())
    body_words = len(item['body'].split())
    veri_words = len(item['verification'].split())
    
    print(f"\nInsight {i}:")
    print(f"  Title ({title_words} words, max 8): '{item['title']}'")
    print(f"  Body ({body_words} words, max 100):")
    print(f"    {item['body'][:100]}...")
    print(f"  Verification ({veri_words} words, max 200):")
    print(f"    {item['verification'][:100]}...")
    
    assert title_words <= 8, f"Title {i} exceeds 8 words!"
    assert body_words <= 100, f"Body {i} exceeds 100 words!"
    assert veri_words <= 200, f"Verification {i} exceeds 200 words!"
    assert set(item.keys()) == {'title', 'body', 'verification'}, f"Keys mismatch in Insight {i}"

json_output = json.dumps(insights, indent=2)
print("\n=== VALID JSON OUTPUT ===")
print(json_output)

with open('final_submission.json', 'w') as f:
    f.write(json_output)

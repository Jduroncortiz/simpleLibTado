import requests
import json
from auth_manager import get_valid_token
from tado_config import HOME_ID, ZONE_ID

DATE = date.today().isoformat()  # You can change this to today's date or any past date

access_token = get_valid_token()

url = f"https://my.tado.com/api/v2/homes/{HOME_ID}/zones/{ZONE_ID}/dayReport?date={DATE}"
headers = {
    "Authorization": f"Bearer {access_token}"
}

response = requests.get(url, headers=headers)

if response.status_code == 200:
    data = response.json()
    print(f"📅 Raw data for {DATE}:\n")
    print(json.dumps(data, indent=2))  # Pretty-print JSON
else:
    print(f"❌ Failed to fetch day report: {response.status_code} — {response.text}")

import requests
from auth_manager import get_valid_token  # You already have this set up
from tado_config import HOME_ID, ZONE_ID

DATE = date.today().isoformat()  # Format: YYYY-MM-DD

access_token = get_valid_token()

url = f"https://my.tado.com/api/v2/homes/{HOME_ID}/zones/{ZONE_ID}/dayReport?date={DATE}"
headers = {
    "Authorization": f"Bearer {access_token}"
}

response = requests.get(url, headers=headers)

# Handle response
if response.status_code == 200:
    data = response.json()
    measured = data.get("measuredData", {})
    print(f"📅 Data for {DATE} — Top-level keys: {data.keys()}\n")
    
    # Temperature
    temp_data = measured.get("insideTemperature", {}).get("dataPoints", [])
    if temp_data:
        print("🌡️ Temperature data:")
        for entry in temp_data:
            ts = entry["timestamp"]
            val = entry["value"]["celsius"]
            print(f"{ts}: {val}°C")
    else:
        print("⚠️ No temperature data available.")

    # Humidity
    humid_data = measured.get("humidity", {}).get("dataPoints", [])
    if humid_data:
        print("\n💧 Humidity data:")
        for entry in humid_data:
            ts = entry["timestamp"]
            val = entry["value"] * 100  # Convert to percentage
            print(f"{ts}: {val:.1f}% humidity")
    else:
        print("⚠️ No humidity data available.")
else:
    print(f"❌ Failed to fetch day report: {response.status_code} — {response.text}")

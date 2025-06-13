import requests
from auth_manager import get_valid_token
from tado_config import HOME_ID, ZONE_ID

DATE = date.today().isoformat()

token = get_valid_token()

# Live weather
res_w = requests.get(
    f"https://my.tado.com/api/v2/homes/{HOME_ID}/weather",
    headers={"Authorization": f"Bearer {token}"}
)
if res_w.ok:
    w = res_w.json()
    print("🌤️ Live weather:",
          f"{w['outsideTemperature']['celsius']}°C,",
          f"Solar: {w['solarIntensity']['percentage']}%,",
          f"{w['weatherState']['value']}")

# Historical day report
res_d = requests.get(
    f"https://my.tado.com/api/v2/homes/{HOME_ID}/zones/{ZONE_ID}/dayReport?date={DATE}",
    headers={"Authorization": f"Bearer {token}"}
)
if res_d.ok:
    data = res_d.json()
    print(f"\n📅 Day report for {DATE}:")
    # print temperature/humidity as before...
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

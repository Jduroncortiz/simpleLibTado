from auth_manager import get_valid_token
from tado_config import HOME_ID, ZONE_ID
import requests

def get_zone_data(ZONE_ID, HOME_ID):
    access_token = get_valid_token()
    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    url = f"https://my.tado.com/api/v2/homes/{HOME_ID}/zones/{ZONE_ID}/state"
    response = requests.get(url, headers=headers)

    if response.status_code != 200:
        raise RuntimeError(f"❌ Failed to get zone data: {response.text}")

    data = response.json()

    temp = data["sensorDataPoints"]["insideTemperature"]["celsius"]
    humidity = data["sensorDataPoints"]["humidity"]["percentage"]

    return temp, humidity

try:
    temperature, humidity = get_zone_data()
    print(f"️ Temperature in Room 1: {temperature:.1f}°C")
    print(f" Humidity in Room 1: {humidity:.1f}%")
except Exception as e:
    print("❌ Error:", e)

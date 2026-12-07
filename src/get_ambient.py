try:
    from .auth_manager import get_valid_token
    from .tado_config import HOME_ID, ZONE_ID
except ImportError:
    from auth_manager import get_valid_token
    from tado_config import HOME_ID, ZONE_ID

import requests

REQUEST_TIMEOUT = 15


def get_zone_data(zone_id=None, home_id=None):
    """Return indoor (temperature_celsius, humidity_percentage) for a Tado zone."""
    resolved_home = home_id if home_id is not None else HOME_ID
    resolved_zone = zone_id if zone_id is not None else ZONE_ID
    if not resolved_home or not resolved_zone:
        raise ValueError("HOME_ID and ZONE_ID must be configured in tado_config.py or environment variables.")

    access_token = get_valid_token()
    headers = {"Authorization": f"Bearer {access_token}"}

    url = f"https://my.tado.com/api/v2/homes/{resolved_home}/zones/{resolved_zone}/state"
    response = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT)

    if response.status_code != 200:
        raise RuntimeError(f"❌ Failed to get zone data ({response.status_code}): {response.text}")

    data = response.json()
    temp = data["sensorDataPoints"]["insideTemperature"]["celsius"]
    humidity = data["sensorDataPoints"]["humidity"]["percentage"]
    return temp, humidity


if __name__ == "__main__":
    try:
        temperature, humidity = get_zone_data()
        print(f"🌡️ Temperature: {temperature:.1f}°C")
        print(f"💧 Humidity: {humidity:.1f}%")
    except Exception as e:
        print("❌ Error:", e)

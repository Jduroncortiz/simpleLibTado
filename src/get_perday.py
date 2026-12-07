from datetime import date
import requests

try:
    from .auth_manager import get_valid_token
    from .tado_config import HOME_ID, ZONE_ID
except ImportError:
    from auth_manager import get_valid_token
    from tado_config import HOME_ID, ZONE_ID

REQUEST_TIMEOUT = 15


def get_day_report(target_date=None, home_id=None, zone_id=None):
    """Fetch a zone's historical day report dictionary for YYYY-MM-DD."""
    resolved_date = target_date or date.today().isoformat()
    resolved_home = home_id if home_id is not None else HOME_ID
    resolved_zone = zone_id if zone_id is not None else ZONE_ID
    if not resolved_home or not resolved_zone:
        raise ValueError("HOME_ID and ZONE_ID must be configured in tado_config.py or environment variables.")

    access_token = get_valid_token()
    url = f"https://my.tado.com/api/v2/homes/{resolved_home}/zones/{resolved_zone}/dayReport"
    response = requests.get(
        url,
        params={"date": resolved_date},
        headers={"Authorization": f"Bearer {access_token}"},
        timeout=REQUEST_TIMEOUT,
    )
    if response.status_code != 200:
        raise RuntimeError(f"❌ Failed to fetch day report ({response.status_code}): {response.text}")
    return response.json()


def print_day_report(target_date=None, home_id=None, zone_id=None):
    """Fetch and print formatted temperature & humidity series for a day."""
    resolved_date = target_date or date.today().isoformat()
    try:
        data = get_day_report(target_date=resolved_date, home_id=home_id, zone_id=zone_id)
    except RuntimeError as err:
        print(err)
        return

    measured = data.get("measuredData", {})
    print(f"📅 Data for {resolved_date} — Top-level keys: {list(data.keys())}\n")

    temp_data = measured.get("insideTemperature", {}).get("dataPoints", [])
    if temp_data:
        print("🌡️ Temperature data:")
        for entry in temp_data:
            ts = entry["timestamp"]
            val = entry["value"]["celsius"]
            print(f"{ts}: {val}°C")
    else:
        print("⚠️ No temperature data available.")

    humid_data = measured.get("humidity", {}).get("dataPoints", [])
    if humid_data:
        print("\n💧 Humidity data:")
        for entry in humid_data:
            ts = entry["timestamp"]
            val = entry["value"] * 100
            print(f"{ts}: {val:.1f}% humidity")
    else:
        print("⚠️ No humidity data available.")


if __name__ == "__main__":
    print_day_report()

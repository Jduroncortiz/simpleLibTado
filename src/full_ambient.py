from datetime import date
import requests

try:
    from .auth_manager import get_valid_token
    from .tado_config import HOME_ID, ZONE_ID
except ImportError:
    from auth_manager import get_valid_token
    from tado_config import HOME_ID, ZONE_ID

REQUEST_TIMEOUT = 15


def print_full_ambient(target_date=None, home_id=None, zone_id=None):
    """Fetch and print live outdoor weather plus historical indoor day report."""
    resolved_date = target_date or date.today().isoformat()
    resolved_home = home_id if home_id is not None else HOME_ID
    resolved_zone = zone_id if zone_id is not None else ZONE_ID
    if not resolved_home or not resolved_zone:
        raise ValueError("HOME_ID and ZONE_ID must be configured in tado_config.py or environment variables.")

    token = get_valid_token()
    headers = {"Authorization": f"Bearer {token}"}

    # Live weather
    res_w = requests.get(
        f"https://my.tado.com/api/v2/homes/{resolved_home}/weather",
        headers=headers,
        timeout=REQUEST_TIMEOUT,
    )
    if res_w.ok:
        w = res_w.json()
        print(
            "🌤️ Live weather:",
            f"{w['outsideTemperature']['celsius']}°C,",
            f"Solar: {w['solarIntensity']['percentage']}%,",
            f"{w['weatherState']['value']}",
        )
    else:
        print(f"❌ Failed to fetch weather: {res_w.status_code} — {res_w.text}")

    # Historical day report
    res_d = requests.get(
        f"https://my.tado.com/api/v2/homes/{resolved_home}/zones/{resolved_zone}/dayReport",
        params={"date": resolved_date},
        headers=headers,
        timeout=REQUEST_TIMEOUT,
    )
    if res_d.ok:
        data = res_d.json()
        print(f"\n📅 Day report for {resolved_date}:")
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
    else:
        print(f"❌ Failed to fetch day report: {res_d.status_code} — {res_d.text}")


if __name__ == "__main__":
    print_full_ambient()

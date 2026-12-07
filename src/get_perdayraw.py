from datetime import date
import json
import requests

try:
    from .auth_manager import get_valid_token
    from .tado_config import HOME_ID, ZONE_ID
except ImportError:
    from auth_manager import get_valid_token
    from tado_config import HOME_ID, ZONE_ID

REQUEST_TIMEOUT = 15


def get_raw_day_report(target_date=None, home_id=None, zone_id=None):
    """Fetch raw JSON dayReport payload for YYYY-MM-DD."""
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


if __name__ == "__main__":
    target = date.today().isoformat()
    try:
        payload = get_raw_day_report(target_date=target)
        print(f"📅 Raw data for {target}:\n")
        print(json.dumps(payload, indent=2))
    except Exception as err:
        print(err)

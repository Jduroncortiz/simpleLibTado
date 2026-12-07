import requests

try:
    from .auth_manager import get_valid_token
    from .tado_config import HOME_ID
except ImportError:
    from auth_manager import get_valid_token
    from tado_config import HOME_ID

REQUEST_TIMEOUT = 15


def fetch_weather(home_id=None):
    """Retrieve live outdoor weather data for a Tado home."""
    resolved_home = home_id if home_id is not None else HOME_ID
    if not resolved_home:
        raise ValueError("HOME_ID must be configured in tado_config.py or TADO_HOME_ID.")

    token = get_valid_token()
    res = requests.get(
        f"https://my.tado.com/api/v2/homes/{resolved_home}/weather",
        headers={"Authorization": f"Bearer {token}"},
        timeout=REQUEST_TIMEOUT,
    )
    if res.status_code != 200:
        raise RuntimeError(f"❌ Weather fetch failed ({res.status_code}): {res.text}")
    return res.json()


if __name__ == "__main__":
    try:
        w = fetch_weather()
        print(f"Outside Temp: {w['outsideTemperature']['celsius']}°C")
        print(f"Solar Intensity: {w['solarIntensity']['percentage']}%")
        print(f"Condition: {w['weatherState']['value']}")
    except Exception as err:
        print(err)

import requests

try:
    from .auth_manager import get_valid_token
    from .tado_config import HOME_ID
except ImportError:
    from auth_manager import get_valid_token
    from tado_config import HOME_ID

REQUEST_TIMEOUT = 15


def fetch_zones(home_id=None):
    """Retrieve list of zones configured for a Tado home."""
    resolved_home = home_id if home_id is not None else HOME_ID
    if not resolved_home:
        raise ValueError("HOME_ID must be configured in tado_config.py or TADO_HOME_ID.")

    access_token = get_valid_token()
    response = requests.get(
        f"https://my.tado.com/api/v2/homes/{resolved_home}/zones",
        headers={"Authorization": f"Bearer {access_token}"},
        timeout=REQUEST_TIMEOUT,
    )
    if response.status_code != 200:
        raise RuntimeError(f"❌ Failed to retrieve zones ({response.status_code}): {response.text}")
    return response.json()


if __name__ == "__main__":
    for zone in fetch_zones():
        print(f"Zone ID: {zone['id']} — Name: {zone['name']}")

import requests

try:
    from .auth_manager import get_valid_token
except ImportError:
    from auth_manager import get_valid_token

REQUEST_TIMEOUT = 15


def fetch_home_info():
    """Retrieve authenticated account and home metadata from Tado (/api/v2/me)."""
    access_token = get_valid_token()
    headers = {"Authorization": f"Bearer {access_token}"}
    r = requests.get("https://my.tado.com/api/v2/me", headers=headers, timeout=REQUEST_TIMEOUT)
    if r.status_code != 200:
        raise RuntimeError(f"❌ Failed to retrieve home info ({r.status_code}): {r.text}")
    return r.json()


if __name__ == "__main__":
    info = fetch_home_info()
    print(info)

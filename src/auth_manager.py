try:
    from .tado_config import CLIENT_ID
except ImportError:
    from tado_config import CLIENT_ID

import json
import os
import time
import requests

DEBUG = os.environ.get("DEBUG_AUTH", "0") == "1"
TOKEN_FILE = os.path.join(os.path.dirname(__file__), "tokens.json")
REQUEST_TIMEOUT = 15


def save_tokens(data):
    """Save token data to file, computing an absolute expiration timestamp if needed."""
    payload = dict(data)
    if "expires_in" in payload:
        payload["expires_at"] = time.time() + int(payload["expires_in"])
    with open(TOKEN_FILE, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    return payload


def load_tokens():
    """Load saved OAuth2 tokens from disk, or return None if absent."""
    if not os.path.exists(TOKEN_FILE):
        return None
    with open(TOKEN_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def device_flow_login():
    """Start Tado OAuth2 Device Authorization Flow and persist resulting tokens."""
    if not CLIENT_ID:
        raise ValueError("CLIENT_ID is empty. Set TADO_CLIENT_ID or configure src/tado_config.py.")

    auth_res = requests.post(
        "https://login.tado.com/oauth2/device_authorize",
        params={"client_id": CLIENT_ID, "scope": "offline_access"},
        timeout=REQUEST_TIMEOUT,
    )
    if auth_res.status_code != 200:
        raise RuntimeError(f"❌ Device authorization request failed ({auth_res.status_code}): {auth_res.text}")

    res = auth_res.json()
    verification_url = res.get("verification_uri_complete") or res.get("verification_uri")
    user_code = res.get("user_code")

    # Always display the verification link so interactive CLI users can complete login
    if res.get("verification_uri_complete"):
        print(f"\n🔐 Go to this URL in your browser and log in:\n{verification_url}\n")
    else:
        print(f"\n🔐 Go to {verification_url} and enter code: {user_code}\n")

    device_code = res["device_code"]
    interval = max(1, int(res.get("interval", 5)))
    deadline = time.time() + int(res.get("expires_in", 300))

    while time.time() < deadline:
        time.sleep(interval)
        poll = requests.post(
            "https://login.tado.com/oauth2/token",
            params={
                "client_id": CLIENT_ID,
                "device_code": device_code,
                "grant_type": "urn:ietf:params:oauth:grant-type:device_code",
            },
            timeout=REQUEST_TIMEOUT,
        )
        if poll.status_code == 200:
            tokens = save_tokens(poll.json())
            print("✅ Login successful and tokens saved.")
            return tokens

        if poll.status_code == 400:
            try:
                err = poll.json().get("error", "")
            except ValueError:
                err = ""
            if err == "authorization_pending":
                continue
            if err == "slow_down":
                interval += 5
                continue
            raise RuntimeError(f"❌ Device authorization failed: {poll.text}")

        raise RuntimeError(f"❌ Unexpected token response ({poll.status_code}): {poll.text}")

    raise TimeoutError("❌ Login timed out waiting for browser authorization.")


def refresh_access_token():
    """Refresh access token using stored refresh_token and persist rotated credentials."""
    tokens = load_tokens()
    if not tokens or not tokens.get("refresh_token"):
        raise RuntimeError("Missing refresh token. Run device_flow_login() first.")
    if DEBUG:
        print("🔄 Refreshing access token...")

    r = requests.post(
        "https://login.tado.com/oauth2/token",
        params={
            "client_id": CLIENT_ID,
            "grant_type": "refresh_token",
            "refresh_token": tokens["refresh_token"],
        },
        timeout=REQUEST_TIMEOUT,
    )

    if r.status_code != 200:
        raise RuntimeError(f"❌ Token refresh failed ({r.status_code}): {r.text}")

    new_tokens = r.json()
    if not new_tokens.get("refresh_token"):
        new_tokens["refresh_token"] = tokens["refresh_token"]
    saved = save_tokens(new_tokens)

    expires_in = int(saved.get("expires_in", 0))
    if DEBUG:
        print(f"✅ New access token obtained. Valid for {expires_in // 60} minutes.")

    return saved["access_token"]


def get_valid_token():
    """Return a valid access token, automatically refreshing if expired or near expiry."""
    tokens = load_tokens()
    if not tokens:
        raise RuntimeError("❌ No tokens.json found. Please run device_flow_login() first.")

    access_token = tokens.get("access_token")
    expires_at = tokens.get("expires_at")
    if access_token and expires_at is not None:
        remaining = expires_at - time.time()
        if remaining > 10:  # Leave 10s safety margin
            if DEBUG:
                print(f"✅ Access token is valid. {int(remaining)} seconds remaining.")
            return access_token
        if DEBUG:
            print(f"⏳ Access token is expiring in {int(remaining)}s. Refreshing...")
    else:
        if DEBUG:
            print("⚠️ Token missing 'access_token' or 'expires_at'. Refreshing...")

    return refresh_access_token()


if __name__ == "__main__":
    device_flow_login()

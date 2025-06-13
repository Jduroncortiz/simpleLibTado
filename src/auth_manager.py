from tado_config import CLIENT_ID
import requests
import time
import json
import os

DEBUG = os.environ.get("DEBUG_AUTH", "0") == "1"  # Default on for CLI
TOKEN_FILE = os.path.join(os.path.dirname(__file__), "tokens.json")

def save_tokens(data):
    """Save token data to file, adding expiration timestamp if needed."""
    if "expires_in" in data:
        data["expires_at"] = time.time() + int(data["expires_in"])  # expires_at is absolute timestamp
    with open(TOKEN_FILE, "w") as f:
        json.dump(data, f)

def load_tokens():
    if not os.path.exists(TOKEN_FILE):
        return None
    with open(TOKEN_FILE, "r") as f:
        return json.load(f)

def device_flow_login():
    """Start Tado device authorization flow, save resulting tokens."""
    res = requests.post(
        "https://login.tado.com/oauth2/device_authorize",
        params={"client_id": CLIENT_ID, "scope": "offline_access"}
    ).json()

    if DEBUG:
        print(f"\n🔐 Go to this URL in your browser and log in:\n{res['verification_uri_complete']}\n")

    device_code = res["device_code"]
    interval = res["interval"]

    for _ in range(res["expires_in"] // interval):
        time.sleep(interval)
        poll = requests.post(
            "https://login.tado.com/oauth2/token",
            params={
                "client_id": CLIENT_ID,
                "device_code": device_code,
                "grant_type": "urn:ietf:params:oauth:grant-type:device_code"
            }
        )
        if poll.status_code == 200:
            tokens = poll.json()
            save_tokens(tokens)
            if DEBUG:
                print("✅ Login successful and tokens saved.")
            return
        elif poll.status_code != 400:
            if DEBUG:
                print("❌ Error:", poll.text)
            return
    print("❌ Login timed out.")

def refresh_access_token():
    """Refresh token using refresh_token and save new one."""
    tokens = load_tokens()
    if not tokens or "refresh_token" not in tokens:
        raise RuntimeError("Missing refresh token. Run device_flow_login() first.")
    if DEBUG:
        print("🔄 Refreshing access token...")
    
    r = requests.post(
        "https://login.tado.com/oauth2/token",
        params={
            "client_id": CLIENT_ID,
            "grant_type": "refresh_token",
            "refresh_token": tokens["refresh_token"]
        }
    )

    if r.status_code != 200:
        raise RuntimeError(f"❌ Token refresh failed: {r.text}")

    new_tokens = r.json()
    save_tokens(new_tokens)
    
    expires_in = int(new_tokens.get("expires_in", 0))
    if DEBUG:
        print(f"✅ New access token obtained. Valid for {expires_in // 60} minutes.")
    
    return new_tokens["access_token"]

def get_valid_token():
    """Return a valid access token, refreshing if expired."""
    tokens = load_tokens()
    if not tokens:
        raise RuntimeError("❌ No tokens.json found. Please run device_flow_login() first.")

    expires_at = tokens.get("expires_at")
    if expires_at:
        remaining = expires_at - time.time()
        if remaining > 10:  # Leave small margin (10s)
            if DEBUG:
                print(f"✅ Access token is valid. {int(remaining)} seconds remaining.")
            return tokens["access_token"]
        else:
            if DEBUG:
                print(f"⏳ Access token is expiring in {int(remaining)}s. Refreshing...")
    else:
        if DEBUG:
            print("⚠️ No 'expires_at' field found in token data. Refreshing...")

    return refresh_access_token()


if __name__ == "__main__":
    device_flow_login()

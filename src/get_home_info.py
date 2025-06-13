from auth_manager import get_valid_token
import requests

access_token = get_valid_token()

headers = {
    "Authorization": f"Bearer {access_token}"
}

r = requests.get("https://my.tado.com/api/v2/me", headers=headers)

print(r.json())

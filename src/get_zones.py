from auth_manager import get_valid_token
from tado_config import HOME_ID
import requests

access_token = get_valid_token()

headers = {
    "Authorization": f"Bearer {access_token}"
}


response = requests.get(
    f"https://my.tado.com/api/v2/homes/{HOME_ID}/zones",
    headers=headers
)

zones = response.json()
for zone in zones:
    print(f"Zone ID: {zone['id']} — Name: {zone['name']}")

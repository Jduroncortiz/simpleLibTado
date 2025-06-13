from auth_manager import get_valid_token
from tado_config import HOME_ID
import requests


token = get_valid_token()
res = requests.get(
    f"https://my.tado.com/api/v2/homes/{HOME_ID}/weather",
    headers={"Authorization": f"Bearer {token}"}
)

if res.status_code == 200:
    w = res.json()
    print(f"Outside Temp: {w['outsideTemperature']['celsius']}°C")
    print(f"Solar Intensity: {w['solarIntensity']['percentage']}%")
    print(f"Condition: {w['weatherState']['value']}")
else:
    print("❌ Weather fetch failed:", res.text)

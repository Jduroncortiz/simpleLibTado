#!/usr/bin/env python3
import json
import requests

try:
    from .auth_manager import get_valid_token
    from .tado_config import HOME_ID, ZONE_ID
except ImportError:
    from auth_manager import get_valid_token
    from tado_config import HOME_ID, ZONE_ID

REQUEST_TIMEOUT = 15


def get_ambient(home_id=None, zone_id=None):
    resolved_home = home_id if home_id is not None else HOME_ID
    resolved_zone = zone_id if zone_id is not None else ZONE_ID
    token = get_valid_token()
    res = requests.get(
        f"https://my.tado.com/api/v2/homes/{resolved_home}/zones/{resolved_zone}/state",
        headers={"Authorization": f"Bearer {token}"},
        timeout=REQUEST_TIMEOUT,
    )
    if res.ok:
        data = res.json()
        return {
            "tempInt": round(data["sensorDataPoints"]["insideTemperature"]["celsius"], 1),
            "humInt": round(data["sensorDataPoints"]["humidity"]["percentage"], 1),
        }
    return {"tempInt": None, "humInt": None}


def get_weather(home_id=None):
    resolved_home = home_id if home_id is not None else HOME_ID
    token = get_valid_token()
    res = requests.get(
        f"https://my.tado.com/api/v2/homes/{resolved_home}/weather",
        headers={"Authorization": f"Bearer {token}"},
        timeout=REQUEST_TIMEOUT,
    )
    if res.ok:
        data = res.json()
        return {
            "tempExt": round(data["outsideTemperature"]["celsius"], 1),
            "intExt": round(data["solarIntensity"]["percentage"], 1),
            "weather": data["weatherState"]["value"],
        }
    return {"tempExt": None, "intExt": None, "weather": "Unknown"}


if __name__ == "__main__":
    try:
        result = {**get_ambient(), **get_weather()}
        print("Content-Type: application/json\n")
        print(json.dumps(result))
    except Exception as e:
        print("Content-Type: application/json\n")
        print(json.dumps({"error": str(e)}))

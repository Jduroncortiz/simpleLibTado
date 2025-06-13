#!/usr/bin/env python3
from auth_manager import get_valid_token
from tado_config import HOME_ID, ZONE_ID
import requests
import json


def get_ambient():
    token = get_valid_token()
    res = requests.get(f"https://my.tado.com/api/v2/homes/{HOME_ID}/zones/{ZONE_ID}/state",
                       headers={"Authorization": f"Bearer {token}"})
    if res.ok:
        data = res.json()
        return {
            "tempInt": round(data["sensorDataPoints"]["insideTemperature"]["celsius"], 1),
            "humInt": round(data["sensorDataPoints"]["humidity"]["percentage"], 1)
        }
    return {"tempInt": None, "humInt": None}

def get_weather():
    token = get_valid_token()
    res = requests.get(f"https://my.tado.com/api/v2/homes/{HOME_ID}/weather",
                       headers={"Authorization": f"Bearer {token}"})
    if res.ok:
        data = res.json()
        return {
            "tempExt": round(data["outsideTemperature"]["celsius"], 1),
            "intExt": round(data["solarIntensity"]["percentage"], 1),
            "weather": data["weatherState"]["value"]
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

import requests

url = "https://api.open-meteo.com/v1/forecast"
params = {
    "latitude": 31.55,
    "longitude": 74.34,
    "hourly": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m,wind_direction_10m",
    "timezone": "Asia/Karachi",
}

r = requests.get(url, params=params)
print("Status:", r.status_code)   # 200 means success

data = r.json()                    # JSON text -> Python dictionary
print(data.keys())
print("First time:", data["hourly"]["time"][0])
print("First temp:", data["hourly"]["temperature_2m"][0])
print("Number of hours:", len(data["hourly"]["time"]))
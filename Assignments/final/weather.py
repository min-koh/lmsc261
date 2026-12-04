import customtkinter as tk
import requests
import json
from datetime import date


# Cities: can convert in open-meteo website

cities = {
    'Boston': {'lat': 42.3601, 'lon': -71.0589},
    'New York': {'lat': 40.7128, 'lon': -74.0060},
    'Philadelphia': {'lat': 39.9526, 'lon': -75.1652},
    'Washington DC': {'lat': 38.9072, 'lon': -77.0369},
    'Atlanta': {'lat': 33.7490, 'lon': -84.3880},
    'Miami': {'lat': 25.7617, 'lon': -80.1918},
    'Nashville': {'lat': 36.1627, 'lon': -86.7816},
    'New Orleans': {'lat': 29.9511, 'lon': -90.0715},
    'Chicago': {'lat': 41.8781, 'lon': -87.6298},
    'Minneapolis': {'lat': 44.9778, 'lon': -93.2650},
    'Houston': {'lat': 29.7604, 'lon': -95.3698},
    'Dallas': {'lat': 32.7767, 'lon': -96.7970},
    'Austin': {'lat': 30.2672, 'lon': -97.7431},
    'Denver': {'lat': 39.7392, 'lon': -104.9903},
    'Phoenix': {'lat': 33.4484, 'lon': -112.0740},
    'Las Vegas': {'lat': 36.1699, 'lon': -115.1398},
    'Los Angeles': {'lat': 34.0522, 'lon': -118.2437},
    'San Francisco': {'lat': 37.7749, 'lon': -122.4194},
    'Portland': {'lat': 45.5152, 'lon': -122.6784},
    'Seattle': {'lat': 47.6062, 'lon': -122.3321},
}

# Weather code

sky_codes = {
    0: '☀️ Clear', 1: '🌤 Mostly clear', 2: '⛅ Partly cloudy', 3: '☁️ Overcast',
    45: '🌫 Fog', 48: '🌫 Freezing fog',
    51: '🌦 Light drizzle', 53: '🌦 Drizzle', 55: '🌧 Heavy drizzle',
    56: '🧊 Light freezing drizzle', 57: '🧊 Freezing drizzle',
    61: '🌧 Light rain', 63: '🌧 Rain', 65: '🌧 Heavy rain',
    66: '🧊 Freezing rain', 67: '🧊 Heavy freezing rain',
    71: '🌨 Light snow', 73: '🌨 Snow', 75: '❄️ Heavy snow', 77: '🌨 Snow grains',
    80: '🌦 Light showers', 81: '🌧 Showers', 82: '⛈ Heavy showers',
    85: '🌨 Light snow showers', 86: '❄️ Heavy snow showers',
    95: '⛈ Thunderstorm', 96: '⛈ Thunderstorm with hail', 99: '⛈ Thunderstorm with heavy hail',
}


# API call functions
## Weather, air: https://open-meteo.com/en/docs

def get_weather(lat, lon):
    queries = {
        'latitude': lat,
        'longitude': lon,
        'current': 'temperature_2m,apparent_temperature',
        'hourly': 'precipitation_probability',
        'daily': 'weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,sunrise,sunset',
        'wind_speed_unit': 'ms',
        'timezone': 'auto',
        'forcast_days': 1
    }
    response = requests.get("https://api.open-meteo.com/v1/forecast", params=queries)
    data = response.json()
    return data

def get_air(lat, lon):
    queries = {
        'latitude': lat,
        'longitude': lon,
        'current': 'pm10,pm2_5',
        'timezone': 'auto'
    }
    response = requests.get("https://air-quality-api.open-meteo.com/v1/air-quality", params=queries)
    data = response.json()
    return data

# Logics
def sky_advice(code):
    return sky_codes.get(code, f"Weather code {code}")

def mask_advice(pm10, pm25):
    # Korea grades: PM10 81+ / PM2.5 36+ = Bad
    if pm25 >= 76 or pm10 >= 151:
        return f"😷 Air quality very bad (PM10 {pm10}, PM2.5 {pm25}) → KF93/N95 mask required, limit time outside"
    elif pm25 >= 36 or pm10 >= 81:
        return f"😷 Air quality bad (PM10 {pm10}, PM2.5 {pm25}) → Wear a mask"
    elif pm25 >= 16 or pm10 >= 31:
        return f"🙂 Air quality moderate (PM10 {pm10}, PM2.5 {pm25}) → Mask optional"
    else:
        return f"😊 Air quality good (PM10 {pm10}, PM2.5 {pm25}) → No mask needed"

def clothes_advice(temp):
    if temp >= 28:
        return "Tank top, T-shirt, shorts"
    elif temp >= 23:
        return "T-shirt, light shirt, cotton pants"
    elif temp >= 20:
        return "Light cardigan, long-sleeve tee"
    elif temp >= 17:
        return "Knit sweater, sweatshirt, jeans"
    elif temp >= 12:
        return "Jacket, cardigan, field jacket"
    elif temp >= 9:
        return "Trench coat, knit sweater"
    elif temp >= 5:
        return "Coat, thermals, leather jacket"
    else:
        return "Puffer jacket, scarf, gloves"

def umbrella_advice(rain_prob):
    if rain_prob >= 60:
        return f"☔ Chance of precipitation {rain_prob}% → Bring an umbrella"
    elif rain_prob >= 30:
        return f"🌂 Chance of precipitation {rain_prob}% → Maybe you could bring an umbrella"
    else:
        return f"☀️ Chance of precipitation {rain_prob}% → No umbrella needed"

def gap_advice(t_max, t_min):
    gap = t_max - t_min
    if gap >= 10:
        return f"⚠️ Daily temperature swing {round(gap)}°C → Bring an extra jacket"
    else:
        return f"Daily temperature swing {round(gap)}°C → No problem"


# When the butten is pressed

def button_pressed():
    today = date.today()
    city = city_sel.get()
    lat = cities[city]['lat']
    lon = cities[city]['lon']

    weather = get_weather(lat, lon)
    formatted = json.dumps(weather, indent=4)

    air = get_air(lat, lon)
    formatted_air = json.dumps(air, indent=4)
    print(formatted_air)


    temp = weather['current']['temperature_2m']
    feels = weather['current']['apparent_temperature']

    daily = weather['daily']
    code = daily['weather_code'][0]
    t_max = daily['temperature_2m_max'][0]
    t_min = daily['temperature_2m_min'][0]
    rain_prob = daily['precipitation_probability_max'][0]
    sunrise = daily['sunrise'][0][11:16]
    sunset = daily['sunset'][0][11:16]

    air = get_air(lat, lon)

    pm10 = air['current']['pm10']
    pm25 = air['current']['pm2_5']

    result = f"🗓️ {today}\n\n"
    result += "Today's Weather\n\n"
    result += f"📍 {city} {sky_advice(code)}\n"
    result += f"Now {temp}°C (feels like {feels}°C)  High {t_max} / Low {t_min}\n\n"
    result += f"👕 Recommended Outfit: {clothes_advice(feels)}\n"
    result += gap_advice(t_max, t_min) + "\n\n"
    result += umbrella_advice(rain_prob) + "\n"
    result += mask_advice(pm10, pm25) + "\n\n"
    result += f"🌅 Sunrise {sunrise}   🌇 Sunset {sunset}"

    print(result)
    result_label.configure(text=result)

# User Interface

root = tk.CTk()
root.geometry("900x400")
root.columnconfigure((0, 1, 2), weight=1)
root.title("How's the Weather Today❓")

city_sel = tk.CTkComboBox(root, values=list(cities.keys()), font=("Courier New", 12))
city_sel.grid(column=0, row=0, sticky='ew', padx=10, pady=10)

submit_button = tk.CTkButton(root, text="Check Today's Weather", font=("Courier New", 13), command=button_pressed)
submit_button.grid(column=2, row=0, sticky='ew', padx=0, pady=0)
# submit_button.grid_columnconfigure(0, weight=1, minsize=50)
# submit_button.grid_rowconfigure(0, weight=1, minsize=10)


result_label = tk.CTkLabel(root, text="Pick a city and press the button", font=("Courier New", 13))
result_label.grid(column=1, row=1, sticky='ew', padx=10, pady=10)
# result_label.grid_columnconfigure(0, weight=1, minsize=200)
# result_label.grid_rowconfigure(0, weight=1, minsize=200) 

root.mainloop()
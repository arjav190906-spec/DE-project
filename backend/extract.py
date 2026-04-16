import requests
from config import OPENWEATHER_API_KEY

def extract_weather(city):
    """
    Extract weather data from OpenWeatherMap API
    """
    print(f"--- [EXTRACT] Fetching weather data for: {city} ---")
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={OPENWEATHER_API_KEY}"
    
    try:
        response = requests.get(url)
        response.raise_for_status() # Raise error for bad status codes
        data = response.json()
        print(f"[EXTRACT] Successfully fetched data for {city}")
        return data
    except requests.exceptions.HTTPError as errh:
        print(f"[EXTRACT] HTTP Error: {errh}")
    except requests.exceptions.ConnectionError as errc:
        print(f"[EXTRACT] Error Connecting: {errc}")
    except requests.exceptions.Timeout as errt:
        print(f"[EXTRACT] Timeout Error: {errt}")
    except requests.exceptions.RequestException as err:
        print(f"[EXTRACT] Error: {err}")
    
    return None

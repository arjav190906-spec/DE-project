from datetime import datetime

def transform_weather(raw_data):
    """
    Transform raw API data into structured format
    Convert Kelvin to Celsius and extract required fields
    """
    if not raw_data:
        return None
    
    print("--- [TRANSFORM] Cleaning and formatting data ---")
    
    try:
        # Extract fields with default values for safety
        city = raw_data.get('name', 'Unknown')
        
        # Temperature conversion: Kelvin to Celsius
        main_data = raw_data.get('main', {})
        kelvin_temp = main_data.get('temp', 273.15)
        celsius_temp = round(kelvin_temp - 273.15, 2)
        
        humidity = main_data.get('humidity', 0)
        
        # Weather description
        weather_list = raw_data.get('weather', [])
        weather_desc = weather_list[0].get('main', 'Unknown') if weather_list else 'Unknown'
        
        # Wind speed
        wind_data = raw_data.get('wind', {})
        wind_speed = wind_data.get('speed', 0.0)
        
        # Structure the data
        transformed_data = {
            "city": city,
            "temperature": celsius_temp,
            "humidity": humidity,
            "weather": weather_desc,
            "wind_speed": wind_speed,
            "timestamp": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        print(f"[TRANSFORM] Data transformed for {city}: {celsius_temp}°C, {weather_desc}")
        return transformed_data
        
    except Exception as e:
        print(f"[TRANSFORM] Error transforming data: {e}")
        return None

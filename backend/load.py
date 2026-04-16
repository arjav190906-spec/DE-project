import mysql.connector
from config import DB_CONFIG

def load_to_mysql(data):
    """
    Load transformed data into MySQL database
    """
    if not data:
        return False
    
    print(f"--- [LOAD] Inserting data for {data['city']} into MySQL ---")
    
    connection = None
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        cursor = connection.cursor()
        
        # Check for duplicates (same city and same weather in the last 30 seconds)
        check_query = """
            SELECT id FROM weather_data 
            WHERE city = %s AND ABS(TIMESTAMPDIFF(SECOND, timestamp, %s)) < 30
            LIMIT 1
        """
        cursor.execute(check_query, (data['city'], data['timestamp']))
        if cursor.fetchone():
            print(f"[LOAD] Duplicate entry detected for {data['city']}, skipping.")
            return True

        # Insert query
        insert_query = """
            INSERT INTO weather_data (city, temperature, humidity, weather, wind_speed, timestamp)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        values = (
            data['city'],
            data['temperature'],
            data['humidity'],
            data['weather'],
            data['wind_speed'],
            data['timestamp']
        )
        
        cursor.execute(insert_query, values)
        connection.commit()
        
        print(f"[LOAD] Successfully loaded data for {data['city']} into MySQL")
        return True
        
    except mysql.connector.Error as err:
        print(f"[LOAD] Database Error: {err}")
        return False
    finally:
        if connection and connection.is_connected():
            cursor.close()
            connection.close()
            print("[LOAD] Database connection closed.")

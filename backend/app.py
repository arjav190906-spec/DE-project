from flask import Flask, jsonify, request
from flask_cors import CORS
import mysql.connector
from config import DB_CONFIG, DEFAULT_CITY, INDIAN_CAPITALS
import extract
import transform
import load
import threading
import time

app = Flask(__name__)
CORS(app)

def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)

@app.route('/data', methods=['GET'])
def get_data():
    """
    Returns last 10 weather records from MySQL
    """
    city = request.args.get('city')
    connection = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        
        if city:
            query = "SELECT * FROM weather_data WHERE city = %s ORDER BY timestamp DESC LIMIT 10"
            cursor.execute(query, (city,))
        else:
            query = "SELECT * FROM weather_data ORDER BY timestamp DESC LIMIT 10"
            cursor.execute(query)
            
        results = cursor.fetchall()
        return jsonify(results)
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if connection and connection.is_connected():
            cursor.close()
            connection.close()

@app.route('/latest', methods=['GET'])
def get_latest():
    """
    Returns most recent weather record
    """
    city = request.args.get('city')
    connection = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        
        if city:
            query = "SELECT * FROM weather_data WHERE city = %s ORDER BY timestamp DESC LIMIT 1"
            cursor.execute(query, (city,))
        else:
            query = "SELECT * FROM weather_data ORDER BY timestamp DESC LIMIT 1"
            cursor.execute(query)
            
        result = cursor.fetchone()
        return jsonify(result if result else {})
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if connection and connection.is_connected():
            cursor.close()
            connection.close()

@app.route('/fetch', methods=['POST'])
def trigger_fetch():
    """
    Manually trigger API fetch and store for a specific city
    """
    data = request.json
    city = data.get('city', DEFAULT_CITY)
    
    success = run_etl(city)
    if success:
        return jsonify({"message": f"Successfully updated weather for {city}"}), 200
    else:
        return jsonify({"message": f"Failed to update weather for {city}"}), 500

@app.route('/all_latest', methods=['GET'])
def get_all_latest():
    """
    Returns the most recent weather record for every city in the database
    """
    connection = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        
        query = """
            SELECT * FROM weather_data 
            WHERE id IN (SELECT MAX(id) FROM weather_data GROUP BY city)
            ORDER BY city ASC
        """
        cursor.execute(query)
        results = cursor.fetchall()
        return jsonify(results)
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if connection and connection.is_connected():
            cursor.close()
            connection.close()

def run_etl(city):
    """
    Executes the full ETL cycle
    """
    print(f"\n--- Starting ETL for {city} ---")
    raw_data = extract.extract_weather(city)
    if raw_data:
        transformed_data = transform.transform_weather(raw_data)
        if transformed_data:
            return load.load_to_mysql(transformed_data)
    return False

def etl_scheduler():
    """
    Background job to run ETL for all Indian capitals every 1 minute
    """
    while True:
        print("\n=== [SCHEDULER] Starting periodic update for all capitals ===")
        for city in INDIAN_CAPITALS:
            run_etl(city)
            # Small delay: 34 capitals * 1s = 34s, well within the 60s sleep
            time.sleep(1) 
            
        print("=== [SCHEDULER] Periodic update complete. Sleeping for 60 seconds... ===")
        time.sleep(60) # 1 minute

if __name__ == '__main__':
    # Start the background ETL scheduler in a separate thread
    scheduler_thread = threading.Thread(target=etl_scheduler, daemon=True)
    scheduler_thread.start()
    
    # Run the Flask app
    print("\n--- Weather ETL Dashboard Server Starting ---")
    app.run(host='0.0.0.0', port=5000, debug=False)

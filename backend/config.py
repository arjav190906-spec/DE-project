import os
from dotenv import load_dotenv

load_dotenv()

# Configuration for Weather ETL Project

# API Configuration
OPENWEATHER_API_KEY = os.getenv('OPENWEATHER_API_KEY', 'demo_key_no_secrets')
DEFAULT_CITY = os.getenv('DEFAULT_CITY', 'Delhi')

# List of Indian State & UT Capitals
INDIAN_CAPITALS = [
    "Amaravati", "Itanagar", "Dispur", "Patna", "Raipur", "Panaji", 
    "Gandhinagar", "Chandigarh", "Shimla", "Ranchi", "Bengaluru", 
    "Thiruvananthapuram", "Bhopal", "Mumbai", "Imphal", "Shillong", 
    "Aizawl", "Kohima", "Bhubaneswar", "Jaipur", "Gangtok", "Chennai", 
    "Hyderabad", "Agartala", "Lucknow", "Dehradun", "Kolkata", 
    "Port Blair", "Daman", "Srinagar", "Leh", "Kavaratti", "Puducherry",
    "Delhi"
]

# MySQL Database Configuration
DB_CONFIG = {
    "host": os.getenv('DB_HOST', 'localhost'),
    "user": os.getenv('DB_USER', 'root'),
    "password": os.getenv('DB_PASSWORD', 'change_me'),
    "database": os.getenv('DB_NAME', 'etl_project')
}

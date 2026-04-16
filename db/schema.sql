-- Create Database
CREATE DATABASE IF NOT EXISTS etl_project;
USE etl_project;

-- Create Weather Data Table
CREATE TABLE IF NOT EXISTS weather_data (
    id INT AUTO_INCREMENT PRIMARY KEY,
    city VARCHAR(100) NOT NULL,
    temperature FLOAT NOT NULL,
    humidity INT NOT NULL,
    weather VARCHAR(100) NOT NULL,
    wind_speed FLOAT NOT NULL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
);

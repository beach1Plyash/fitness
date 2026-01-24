CREATE DATABASE IF NOT EXISTS fitness_db;
USE fitness_db;

CREATE TABLE IF NOT EXISTS fitness_data (
    id INT AUTO_INCREMENT PRIMARY KEY,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,  
    record_date DATE,                               
    record_hour INT,                                
    username VARCHAR(50) NOT NULL,
    steps INT NOT NULL,
    heartbeat INT NOT NULL,
    calories INT NOT NULL DEFAULT 0
);

CREATE INDEX idx_username ON fitness_data(username);
CREATE INDEX idx_record_date ON fitness_data(record_date);
CREATE INDEX idx_record_hour ON fitness_data(record_hour);
CREATE INDEX idx_created_at ON fitness_data(created_at);
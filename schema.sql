CREATE DATABASE IF NOT EXISTS green_campus;
USE green_campus;

CREATE TABLE IF NOT EXISTS resource_records (
    id INT AUTO_INCREMENT PRIMARY KEY,
    resource_type ENUM('Electricity','Water','Waste') NOT NULL,
    quantity DECIMAL(12,2) NOT NULL,
    unit VARCHAR(30) NOT NULL,
    record_date DATE NOT NULL,
    location VARCHAR(120),
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

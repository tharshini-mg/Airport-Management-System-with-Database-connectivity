-- Suresh's Airport Database Setup
CREATE DATABASE IF NOT EXISTS airport_db;
USE airport_db;

CREATE TABLE IF NOT EXISTS flights (
    flightnumber VARCHAR(10) PRIMARY KEY,
    airline VARCHAR(50) NOT NULL,
    source VARCHAR(50) NOT NULL,
    destination VARCHAR(50) NOT NULL,
    departuretime VARCHAR(30) NOT NULL,
    status ENUM('scheduled','delayed','cancelled','landed') DEFAULT 'scheduled',
    capacity INT DEFAULT 180
);

CREATE TABLE IF NOT EXISTS passengers (
    passengerid VARCHAR(36) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    passportnumber VARCHAR(20) NOT NULL,
    flightnumber VARCHAR(10),
    FOREIGN KEY (flightnumber) REFERENCES flights(flightnumber)
);


CREATE DATABASE IF NOT EXISTS FlightDB;

USE FlightDB;

-- 1. USERS TABLE
CREATE TABLE IF NOT EXISTS Users (
    User_ID INT AUTO_INCREMENT PRIMARY KEY,
    User_Name VARCHAR(100) NOT NULL,
    Email VARCHAR(150) UNIQUE,
    Password VARCHAR(255)
);

-- 2. AIRLINES TABLE
CREATE TABLE IF NOT EXISTS Airlines (
    Airline_ID INT AUTO_INCREMENT PRIMARY KEY,
    Airline_Name VARCHAR(100) NOT NULL UNIQUE
);

-- 3. AIRPORTS TABLE
CREATE TABLE IF NOT EXISTS Airports (
    Airport_ID INT AUTO_INCREMENT PRIMARY KEY,
    City VARCHAR(100) NOT NULL UNIQUE,
    Airport_Name VARCHAR(150)
);

-- 4. FLIGHTS TABLE
CREATE TABLE IF NOT EXISTS Flights (
    Flight_ID INT AUTO_INCREMENT PRIMARY KEY,
    Airline_ID INT NOT NULL,
    Source_ID INT NOT NULL,
    Destination_ID INT NOT NULL,
    Departure_Date DATE NOT NULL,
    Departure_Time TIME NOT NULL,
    Arrival_Time TIME NOT NULL,
    Duration_Minutes INT NOT NULL,
    Stops INT NOT NULL DEFAULT 0,
    Price DECIMAL(10,2) NOT NULL,
    Seats_Available INT NOT NULL DEFAULT 0,

    FOREIGN KEY (Airline_ID)
        REFERENCES Airlines(Airline_ID),

    FOREIGN KEY (Source_ID)
        REFERENCES Airports(Airport_ID),

    FOREIGN KEY (Destination_ID)
        REFERENCES Airports(Airport_ID),

    CHECK (Source_ID <> Destination_ID),
    CHECK (Price >= 0),
    CHECK (Seats_Available >= 0)
);

-- 5. BOOKINGS TABLE
CREATE TABLE IF NOT EXISTS Bookings (
    Booking_ID INT AUTO_INCREMENT PRIMARY KEY,
    Flight_ID INT NOT NULL,
    User_ID INT,
    Booking_Date DATETIME DEFAULT CURRENT_TIMESTAMP,
    Number_Of_Seats INT NOT NULL DEFAULT 1,
    Total_Amount DECIMAL(10,2),

    FOREIGN KEY (Flight_ID)
        REFERENCES Flights(Flight_ID),

    FOREIGN KEY (User_ID)
        REFERENCES Users(User_ID)
);

-- 6. PAYMENTS TABLE
CREATE TABLE IF NOT EXISTS Payments (
    Payment_ID INT AUTO_INCREMENT PRIMARY KEY,
    Booking_ID INT NOT NULL,
    Payment_Date DATETIME DEFAULT CURRENT_TIMESTAMP,
    Amount DECIMAL(10,2),
    Payment_Status VARCHAR(30),

    FOREIGN KEY (Booking_ID)
        REFERENCES Bookings(Booking_ID)
);

-- 7. PREDICTIONS TABLE
CREATE TABLE IF NOT EXISTS Predictions (
    Prediction_ID INT AUTO_INCREMENT PRIMARY KEY,
    Source_ID INT NOT NULL,
    Destination_ID INT NOT NULL,
    Airline_ID INT NOT NULL,
    Departure_Date DATE NOT NULL,
    Stops INT NOT NULL,
    Predicted_Price DECIMAL(10,2) NOT NULL,
    Prediction_Date DATETIME DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (Source_ID)
        REFERENCES Airports(Airport_ID),

    FOREIGN KEY (Destination_ID)
        REFERENCES Airports(Airport_ID),

    FOREIGN KEY (Airline_ID)
        REFERENCES Airlines(Airline_ID)
);

-- INSERT AIRLINES
INSERT IGNORE INTO Airlines (Airline_Name)
VALUES
('IndiGo'),
('Air India'),
('Vistara'),
('SpiceJet'),
('AirAsia');

-- INSERT AIRPORTS
INSERT IGNORE INTO Airports (City, Airport_Name)
VALUES
('Bangalore', 'Kempegowda International Airport'),
('Delhi', 'Indira Gandhi International Airport'),
('Mumbai', 'Chhatrapati Shivaji Maharaj International Airport'),
('Chennai', 'Chennai International Airport'),
('Hyderabad', 'Rajiv Gandhi International Airport'),
('Kolkata', 'Netaji Subhas Chandra Bose International Airport');

-- SAMPLE FLIGHTS
INSERT INTO Flights
(
    Airline_ID,
    Source_ID,
    Destination_ID,
    Departure_Date,
    Departure_Time,
    Arrival_Time,
    Duration_Minutes,
    Stops,
    Price,
    Seats_Available
)
SELECT
    A.Airline_ID,
    S.Airport_ID,
    D.Airport_ID,
    '2026-12-15',
    '08:00:00',
    '10:30:00',
    150,
    0,
    4500,
    30
FROM Airlines A
JOIN Airports S ON S.City = 'Bangalore'
JOIN Airports D ON D.City = 'Delhi'
WHERE A.Airline_Name = 'IndiGo';

INSERT INTO Flights
(
    Airline_ID,
    Source_ID,
    Destination_ID,
    Departure_Date,
    Departure_Time,
    Arrival_Time,
    Duration_Minutes,
    Stops,
    Price,
    Seats_Available
)
SELECT
    A.Airline_ID,
    S.Airport_ID,
    D.Airport_ID,
    '2026-12-15',
    '11:00:00',
    '13:15:00',
    135,
    0,
    5200,
    25
FROM Airlines A
JOIN Airports S ON S.City = 'Bangalore'
JOIN Airports D ON D.City = 'Delhi'
WHERE A.Airline_Name = 'Air India';

-- VIEW FOR FLIGHT REPORTS
CREATE OR REPLACE VIEW Flight_Details AS
SELECT
    F.Flight_ID,
    A.Airline_Name,
    S.City AS Source,
    D.City AS Destination,
    F.Departure_Date,
    F.Departure_Time,
    F.Arrival_Time,
    F.Duration_Minutes,
    F.Stops,
    F.Price,
    F.Seats_Available
FROM Flights F
JOIN Airlines A
    ON F.Airline_ID = A.Airline_ID
JOIN Airports S
    ON F.Source_ID = S.Airport_ID
JOIN Airports D
    ON F.Destination_ID = D.Airport_ID;

-- CHECK DATABASE
SHOW TABLES;

SELECT * FROM Airlines;
SELECT * FROM Airports;
SELECT * FROM Flights;

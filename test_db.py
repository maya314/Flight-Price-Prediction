print("Program started")

import mysql.connector

print("Connecting to database...")

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="root",
    database="FlightDB"
)

print("Database connected successfully!")

conn.close()

print("Program finished")
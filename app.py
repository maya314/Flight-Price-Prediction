
from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
import joblib
import pandas as pd
import os
from datetime import date

app = Flask(__name__)
app.secret_key = "flight_project_secret_key"


# -------------------------------
# LOAD MACHINE LEARNING MODEL
# -------------------------------

model = joblib.load("flight_model.pkl")


# -------------------------------
# DATABASE CONNECTION
# -------------------------------

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password=os.getenv("MYSQL_PASSWORD", "root"),
        database="FlightDB"
    )


# -------------------------------
# HOME PAGE
# -------------------------------

@app.route('/')
def home():
    return render_template('index.html')


# -------------------------------
# FLIGHT SEARCH
# -------------------------------

@app.route('/search', methods=['GET', 'POST'])
def search():

    if request.method == 'POST':

        source = request.form.get('source', '').strip()
        destination = request.form.get('destination', '').strip()
        departure_date = request.form.get('date', '').strip()

        print("Source:", source)
        print("Destination:", destination)
        print("Date:", departure_date)

        if not source or not destination or not departure_date:
            flash("Please enter all flight search details.")
            return render_template('search.html')

        conn = None
        cursor = None

        try:
            conn = get_db_connection()
            cursor = conn.cursor(dictionary=True)

            query = """
                SELECT
                    f.Flight_ID,
                    al.Airline_Name,
                    src.City AS Source,
                    dest.City AS Destination,
                    f.Departure_Date,
                    f.Departure_Time,
                    f.Arrival_Time,
                    f.Duration_Minutes,
                    f.Stops,
                    f.Price,
                    f.Seats_Available
                FROM Flights f
                JOIN airlines al
                    ON f.Airline_ID = al.Airline_ID
                JOIN airports src
                    ON f.Source_ID = src.Airport_ID
                JOIN airports dest
                    ON f.Destination_ID = dest.Airport_ID
                WHERE LOWER(TRIM(src.City)) = LOWER(%s)
                AND LOWER(TRIM(dest.City)) = LOWER(%s)
                AND f.Departure_Date = %s
            """

            cursor.execute(
                query,
                (source, destination, departure_date)
            )

            flights = cursor.fetchall()

            return render_template(
                'results.html',
                source=source,
                destination=destination,
                date=departure_date,
                flights=flights,
                prediction=None,
                prediction_details=None
            )

        except mysql.connector.Error as e:
            print("Database Error:", e)

            return render_template(
                'results.html',
                source=source,
                destination=destination,
                date=departure_date,
                flights=[],
                prediction=None,
                prediction_details=None,
                db_error=str(e)
            )

        finally:
            if cursor:
                cursor.close()
            if conn and conn.is_connected():
                conn.close()

    return render_template('search.html')


# -------------------------------
# FLIGHT PRICE PREDICTION
# -------------------------------

@app.route('/predict', methods=['GET', 'POST'])
def predict():

    if request.method == 'POST':

        try:
            airline = request.form.get('airline')
            source = request.form.get('source')
            destination = request.form.get('destination')

            month = int(request.form.get('month'))
            day = int(request.form.get('day'))
            departure_hour = int(request.form.get('departure_hour'))
            stops = int(request.form.get('stops'))
            duration_min = int(request.form.get('duration_min'))

            input_data = pd.DataFrame([{
                'airline': airline,
                'source': source,
                'destination': destination,
                'month': month,
                'day': day,
                'departure_hour': departure_hour,
                'stops': stops,
                'duration_min': duration_min
            }])

            predicted_price = model.predict(input_data)[0]

            return render_template(
                'results.html',
                source=source,
                destination=destination,
                date=f"{day:02d}-{month:02d}",
                flights=[],
                prediction=round(float(predicted_price), 2),
                prediction_details=input_data.to_dict(orient='records')[0]
            )

        except (ValueError, TypeError) as e:
            flash("Please enter valid values in all prediction fields.")
            print("Input Error:", e)
            return redirect(url_for('predict'))

        except Exception as e:
            print("Prediction Error:", e)
            flash("Unable to predict the flight price. Please check your inputs.")
            return redirect(url_for('predict'))

    return render_template('predict.html')


# -------------------------------
# FLIGHT BOOKING
# -------------------------------

@app.route('/book/<int:flight_id>', methods=['POST'])
def book(flight_id):

    conn = None
    cursor = None

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT Seats_Available
            FROM Flights
            WHERE Flight_ID = %s
        """, (flight_id,))

        flight = cursor.fetchone()

        if not flight:
            flash("Flight not found.")
            return redirect(url_for('search'))

        if flight[0] <= 0:
            flash("No seats available.")
            return redirect(url_for('search'))

        cursor.execute("""
            INSERT INTO bookings (Flight_ID, Booking_Date)
            VALUES (%s, %s)
        """, (flight_id, date.today()))

        cursor.execute("""
            UPDATE Flights
            SET Seats_Available = Seats_Available - 1
            WHERE Flight_ID = %s
        """, (flight_id,))

        conn.commit()

        flash("Flight booked successfully!")

    except mysql.connector.Error as e:
        if conn:
            conn.rollback()

        print("Booking Error:", e)
        flash("Booking failed. Please check your bookings table structure.")

    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

    return redirect(url_for('search'))


# -------------------------------
# REPORTS PAGE
# -------------------------------

@app.route('/reports')
def reports():

    conn = None
    cursor = None

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        query = """
            SELECT
                b.Booking_ID,
                b.Booking_Date,
                f.Flight_ID,
                al.Airline_Name,
                src.City AS Source,
                dest.City AS Destination,
                f.Price
            FROM bookings b
            JOIN Flights f
                ON b.Flight_ID = f.Flight_ID
            JOIN airlines al
                ON f.Airline_ID = al.Airline_ID
            JOIN airports src
                ON f.Source_ID = src.Airport_ID
            JOIN airports dest
                ON f.Destination_ID = dest.Airport_ID
            ORDER BY b.Booking_Date DESC
        """

        cursor.execute(query)
        bookings = cursor.fetchall()

        return render_template(
            'reports.html',
            bookings=bookings
        )

    except mysql.connector.Error as e:
        print("Reports Error:", e)

        return render_template(
            'reports.html',
            bookings=[],
            db_error=str(e)
        )

    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


# -------------------------------
# RUN FLASK APPLICATION
# -------------------------------

if __name__ == '__main__':
    app.run(debug=True)

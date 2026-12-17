from datetime import datetime, timedelta
import random
from sklearn.ensemble import RandomForestRegressor
from flask import Flask, render_template, jsonify
import sqlite3
import os
from flask import request, redirect, url_for
app = Flask(__name__)

# Database configuration
DATABASE = os.path.join(
    os.path.dirname(__file__),
    "database",
    "emer_ambulance.db"
)

# Connect to database
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# Create database tables
def init_db():

    conn = get_db()
    cursor = conn.cursor()

    # Patient information
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT NOT NULL,
            age INTEGER,
            address TEXT
        )
    """)

    # Ambulance information
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ambulances (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vehicle_number TEXT UNIQUE,
            driver_name TEXT,
            phone TEXT,
            latitude REAL,
            longitude REAL,
            status TEXT DEFAULT 'Available'
        )
    """)

    # Hospital information
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS hospitals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            address TEXT,
            latitude REAL,
            longitude REAL,
            available_beds INTEGER DEFAULT 0,
            hospital_type TEXT
        )
    """)

    # Emergency requests
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS emergencies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER,
            symptoms TEXT,
            latitude REAL,
            longitude REAL,
            priority TEXT,
            ambulance_id INTEGER,
            hospital_id INTEGER,
            status TEXT DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(patient_id) REFERENCES patients(id),
            FOREIGN KEY(ambulance_id) REFERENCES ambulances(id),
            FOREIGN KEY(hospital_id) REFERENCES hospitals(id)
        )
    """)

    conn.commit()
    conn.close()


# Homepage
@app.route("/")
def home():
    return render_template("index.html")


# System status
@app.route("/api/status")
def system_status():

    conn = get_db()

    patients = conn.execute(
        "SELECT COUNT(*) FROM patients"
    ).fetchone()[0]

    ambulances = conn.execute(
        "SELECT COUNT(*) FROM ambulances"
    ).fetchone()[0]

    hospitals = conn.execute(
        "SELECT COUNT(*) FROM hospitals"
    ).fetchone()[0]

    emergencies = conn.execute(
        "SELECT COUNT(*) FROM emergencies"
    ).fetchone()[0]

    conn.close()

    return jsonify({
        "system": "EMER_AMBULANCE",
        "patients": patients,
        "ambulances": ambulances,
        "hospitals": hospitals,
        "emergencies": emergencies
    })

# Dispatcher dashboard
@app.route("/dispatcher")
def dispatcher():
    conn = get_db()
    emergencies = conn.execute("""
        SELECT
            emergencies.id,
            patients.name,
            patients.phone,
            emergencies.symptoms,
            emergencies.priority,
            emergencies.status,
            emergencies.latitude,
            emergencies.longitude,
            ambulances.vehicle_number,
            ambulances.driver_name
        FROM emergencies
        JOIN patients
            ON emergencies.patient_id = patients.id
        LEFT JOIN ambulances
            ON emergencies.ambulance_id = ambulances.id
        ORDER BY emergencies.id DESC
    """).fetchall()

    conn.close()

    return render_template(
        "dispatcher.html",
        emergencies=emergencies
    )
# Dispatcher reviews emergency priority
@app.route("/dispatcher/update/<int:emergency_id>",
           methods=["POST"])
def update_priority(emergency_id):

    priority = request.form.get("priority")

    allowed = ["Critical", "High", "Medium", "Low"]

    if priority not in allowed:
        return "Invalid priority", 400

    conn = get_db()

    conn.execute("""
        UPDATE emergencies
        SET priority = ?
        WHERE id = ?
    """, (priority, emergency_id))

    conn.commit()
    conn.close()

    return redirect(url_for("dispatcher"))


# Get ambulance information


from flask import request, redirect, url_for, flash

@app.route("/emergency", methods=["GET", "POST"])
def emergency_request():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        age = request.form.get("age", type=int)
        address = request.form.get("address", "").strip()
        emergency_type = request.form.get("emergency_type", "").strip()
        symptoms = request.form.get("symptoms", "").strip()
        latitude = request.form.get("latitude")
        longitude = request.form.get("longitude")
        if not all([name, phone, address, emergency_type, symptoms]):
            return "Please fill in all required fields.", 400

        if age is None or age < 0 or age > 120:
            return "Please enter a valid age.", 400

        if not phone.isdigit() or len(phone) != 10:
            return "Enter a valid 10-digit phone number.", 400

        conn = get_db()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO patients (name, phone, age, address)
            VALUES (?, ?, ?, ?)
        """, (name, phone, age, address))

        patient_id = cursor.lastrowid

        cursor.execute("""
            INSERT INTO emergencies
            (patient_id, symptoms, priority, status)
            VALUES (?, ?, ?, ?)
        """, (
            patient_id,
            emergency_type + ": " + symptoms,
            "Needs Assessment",
            "Pending"
        ))

        emergency_id = cursor.lastrowid

        conn.commit()
        conn.close()

        return render_template(
            "emergency.html",
            submitted=True,
            emergency_id=emergency_id
        )

    return render_template("emergency.html", submitted=False)

@app.route("/api/ambulances")
def get_ambulances():

    conn = get_db()

    data = conn.execute(
        "SELECT * FROM ambulances"
    ).fetchall()

    conn.close()

    return jsonify([dict(row) for row in data])


# Get hospital information
@app.route("/api/hospitals")
def get_hospitals():

    conn = get_db()

    data = conn.execute(
        "SELECT * FROM hospitals"
    ).fetchall()

    conn.close()

    return jsonify([dict(row) for row in data])
# =====================================
# SMART AMBULANCE MANAGEMENT
# =====================================

@app.route("/ambulances", methods=["GET", "POST"])
def ambulances():

    conn = get_db()

    if request.method == "POST":

        vehicle_number = request.form.get("vehicle_number")
        driver_name = request.form.get("driver_name")
        phone = request.form.get("phone")
        latitude = request.form.get("latitude")
        longitude = request.form.get("longitude")

        if not all([vehicle_number, driver_name, phone, latitude, longitude]):
            conn.close()
            return "Please fill in all fields."

        try:
            latitude = float(latitude)
            longitude = float(longitude)

            if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
                raise ValueError

            conn.execute("""
                INSERT INTO ambulances
                (vehicle_number, driver_name, phone,
                 latitude, longitude, status)
                VALUES (?, ?, ?, ?, ?, 'Available')
            """, (
                vehicle_number,
                driver_name,
                phone,
                latitude,
                longitude
            ))

            conn.commit()

        except ValueError:
            conn.close()
            return "Please enter valid GPS coordinates."

        except sqlite3.IntegrityError:
            conn.close()
            return "Unable to register this ambulance. Check the details."

        conn.close()
        return redirect(url_for("ambulances"))

    ambulance_list = conn.execute(
        "SELECT * FROM ambulances ORDER BY id DESC"
    ).fetchall()

    conn.close()

    return render_template(
        "ambulances.html",
        ambulances=ambulance_list
    )
import math

# Calculate distance between two GPS locations
def calculate_distance(lat1, lon1, lat2, lon2):

    earth_radius = 6371

    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)
    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2)
        * math.sin(dlon / 2) ** 2
    )

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return earth_radius * c
@app.route("/dispatcher/allocate/<int:emergency_id>", methods=["POST"])
def allocate_ambulance(emergency_id):
    conn = get_db()

    emergency = conn.execute("""
        SELECT latitude, longitude
        FROM emergencies
        WHERE id = ?
    """, (emergency_id,)).fetchone()

    if not emergency:
        conn.close()
        return "Emergency not found."

    if emergency["latitude"] is None or emergency["longitude"] is None:
        conn.close()
        return "Emergency GPS location is missing. Add coordinates first."

    available_ambulances = conn.execute("""
        SELECT *
        FROM ambulances
        WHERE status = 'Available'
    """).fetchall()

    if not available_ambulances:
        conn.close()
        return "No available ambulances."

    nearest_ambulance = None
    shortest_distance = float("inf")

    for ambulance in available_ambulances:

        if ambulance["latitude"] is None or ambulance["longitude"] is None:
            continue

        distance = calculate_distance(
            emergency["latitude"],
            emergency["longitude"],
            ambulance["latitude"],
            ambulance["longitude"]
        )

        if distance < shortest_distance:
            shortest_distance = distance
            nearest_ambulance = ambulance

    if nearest_ambulance is None:
        conn.close()
        return "No ambulance has valid GPS coordinates."

    conn.execute("""
        UPDATE emergencies
        SET ambulance_id = ?, status = 'Dispatched'
        WHERE id = ?
    """, (nearest_ambulance["id"], emergency_id))

    conn.execute("""
        UPDATE ambulances
        SET status = 'Dispatched'
        WHERE id = ?
    """, (nearest_ambulance["id"],))

    conn.commit()
    conn.close()

    return (
        f"Ambulance {nearest_ambulance['vehicle_number']} "
        f"allocated successfully. Distance: {shortest_distance:.2f} km"
    )


# Start the application
if __name__ == "__main__":
    init_db()

    print("================================")
    print(" EMER_AMBULANCE SYSTEM STARTED")
    print(" Database initialized")
    print("================================")

    app.run(debug=True)

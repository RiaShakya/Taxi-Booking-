import sqlite3
from pathlib import Path

DB_NAME = "Taxi_Booking.db"

def get_connection():
    db_path = Path(DB_NAME)
    conn = sqlite3.connect(db_path, timeout=10)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    with get_connection() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('customer','admin')),
                address TEXT,
                phone TEXT
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS drivers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                phone TEXT NOT NULL,
                license_no TEXT NOT NULL,
                vehicle_no TEXT NOT NULL,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS rides (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER NOT NULL,
                driver_id INTEGER,
                pickup TEXT NOT NULL,
                dropoff TEXT NOT NULL,
                ride_date TEXT NOT NULL,
                ride_time TEXT NOT NULL,
                status TEXT DEFAULT 'requested',
                fare REAL,
                FOREIGN KEY (customer_id) REFERENCES users(id),
                FOREIGN KEY (driver_id) REFERENCES drivers(id)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS vehicles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                driver_id INTEGER NOT NULL,
                vehicle_number TEXT NOT NULL UNIQUE,
                model TEXT,
                capacity INTEGER,
                FOREIGN KEY (driver_id) REFERENCES drivers(id)
            )
        """)

        cursor.execute("PRAGMA table_info(rides)")
        columns = [col[1] for col in cursor.fetchall()]

        # payment_method column
        if "payment_method" not in columns:
            cursor.execute("ALTER TABLE rides ADD COLUMN payment_method TEXT DEFAULT 'cash'")
            print("Added payment_method column to rides table.")

        # payment_status column
        if "payment_status" not in columns:
            cursor.execute("ALTER TABLE rides ADD COLUMN payment_status TEXT DEFAULT 'none'")
            print("Added payment_status column to rides table.")

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ride_id INTEGER NOT NULL,
                amount REAL NOT NULL,
                payment_method TEXT,
                status TEXT DEFAULT 'paid',
                payment_date TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (ride_id) REFERENCES rides(id)
            )
        """)

        cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'admin'")
        if cursor.fetchone()[0] == 0:
            cursor.execute("""
                INSERT INTO users (name, email, username, password, role)
                VALUES ('System Admin', 'admin@gmail.com', 'admin', 'admin123', 'admin')
            """)
            print("Default admin created.")

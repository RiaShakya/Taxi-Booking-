from database import get_connection

class DriverModel:
    @staticmethod
    def login(username, password):
        """Check username & password in drivers table"""
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "SELECT * FROM drivers WHERE username=? AND password=?",
            (username, password)
        )
        driver = cur.fetchone()
        conn.close()
        return driver

    @staticmethod
    def get_all_drivers():
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT id, name, email, username, phone, license_no FROM drivers")
        drivers = cur.fetchall()
        conn.close()
        return drivers

    @staticmethod
    def get_driver_by_id(driver_id):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM drivers WHERE id=?", (driver_id,))
        driver = cur.fetchone()
        conn.close()
        return driver

    @staticmethod
    def add_driver(name, email, phone, license_no, vehicle_no, username, password):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO drivers(name, email, phone, license_no, vehicle_no, username, password) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (name, email, phone, license_no, vehicle_no, username, password)
        )
        conn.commit()
        conn.close()

    @staticmethod
    def update_driver(driver_id, name, email, phone, license_no, vehicle_no, username, password):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            """UPDATE drivers SET name=?, email=?, phone=?, license_no=?, vehicle_no=?, username=?, password=? 
               WHERE id=?""",
            (name, email, phone, license_no, vehicle_no, username, password, driver_id)
        )
        conn.commit()
        conn.close()

    @staticmethod
    def update_driver_profile(driver_id, name, email, phone):
        """Update driver profile (basic info only)"""
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "UPDATE drivers SET name=?, email=?, phone=? WHERE id=?",
            (name, email, phone, driver_id)
        )
        conn.commit()
        conn.close()

    @staticmethod
    def update_driver_full_profile(driver_id, name, email, phone, license_no, vehicle_no):
        """Update driver profile with license and vehicle info"""
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "UPDATE drivers SET name=?, email=?, phone=?, license_no=?, vehicle_no=? WHERE id=?",
            (name, email, phone, license_no, vehicle_no, driver_id)
        )
        conn.commit()
        conn.close()

    @staticmethod
    def delete_driver(driver_id):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM drivers WHERE id=?", (driver_id,))
        conn.commit()
        conn.close()

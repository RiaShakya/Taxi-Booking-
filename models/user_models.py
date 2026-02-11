from database import get_connection

class UserModel:
    @staticmethod
    def login(username, password):
        """
        Check username & password in users table (for customer/admin)
        Returns user tuple if valid, else None
        """
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM users WHERE username=? AND password=?", (username, password)
        )
        user = cursor.fetchone()
        conn.close()
        return user

    @staticmethod
    def get_all_drivers():
        """
        Return a list of all drivers with correct column order for admin dashboard
        Returns: (id, name, email, username, phone, license_no)
        """
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, email, username, phone, license_no FROM drivers")
        drivers = cursor.fetchall()
        conn.close()
        return drivers

    @staticmethod
    def get_driver_by_id(driver_id):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM drivers WHERE id=?", (driver_id,))
        driver = cursor.fetchone()
        conn.close()
        return driver

    @staticmethod
    def register(name, email, username, password, role, address="", phone="", license_no="", vehicle_no=""):
        """
        Insert a new user (customer or driver)
        """
        conn = get_connection()
        cursor = conn.cursor()
        if role == "driver":
            cursor.execute(
                "INSERT INTO drivers(name, email, phone, license_no, vehicle_no, username, password) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (name, email, phone, license_no, vehicle_no, username, password)
            )
        else:  # customer/admin
            cursor.execute(
                "INSERT INTO users(name, email, username, password, role, address, phone) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (name, email, username, password, role, address, phone)
            )
        conn.commit()
        conn.close()

    @staticmethod
    def update_user(user_id, name, email, username, address, phone):
        """Update user profile"""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE users SET name=?, email=?, username=?, address=?, phone=? WHERE id=?",
            (name, email, username, address, phone, user_id)
        )
        conn.commit()
        conn.close()

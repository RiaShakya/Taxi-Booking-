from datetime import datetime
from database import get_connection

class RideModel:
    @staticmethod
    def create_ride(customer_id, pickup, dropoff, ride_date, ride_time, payment_method="cash"):
        datetime.strptime(ride_date, "%Y-%m-%d")
        datetime.strptime(ride_time, "%H:%M")

        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO rides
                (customer_id, pickup, dropoff, ride_date, ride_time, status, payment_method, payment_status)
                VALUES (?, ?, ?, ?, ?, 'requested', ?, 'none')
            """, (customer_id, pickup, dropoff, ride_date, ride_time, payment_method))
            conn.commit()
            return cur.lastrowid

    @staticmethod
    def get_customer_rides(customer_id):
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT
                    r.id,
                    r.pickup,
                    r.dropoff,
                    COALESCE(d.name, 'Not Assigned') AS driver_name,
                    r.ride_date,
                    r.ride_time,
                    r.status,
                    r.fare,
                    r.payment_method,
                    r.payment_status
                FROM rides r
                LEFT JOIN drivers d ON r.driver_id = d.id
                WHERE r.customer_id = ?
                ORDER BY r.id DESC
            """, (customer_id,))
            return cur.fetchall()

    @staticmethod
    def mark_as_paid(ride_id, payment_method, amount):
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute("""
                UPDATE rides
                SET payment_status=?, fare=?
                WHERE id=?
            """, (payment_method, amount, ride_id))

            cur.execute("""
                INSERT INTO payments (ride_id, amount, payment_method, status)
                VALUES (?, ?, ?, 'paid')
            """, (ride_id, amount, payment_method))
            conn.commit()

    @staticmethod
    def assign_driver(ride_id, driver_id):
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute("UPDATE rides SET driver_id=?, status='assigned' WHERE id=?", (driver_id, ride_id))
            conn.commit()
        return True, "Driver assigned"

    @staticmethod
    def get_unassigned_rides():
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT r.id, u.name, r.pickup, r.dropoff, r.ride_date, r.ride_time, r.status
                FROM rides r
                JOIN users u ON r.customer_id = u.id
                WHERE r.driver_id IS NULL AND r.status != 'cancelled'
            """)
            return cur.fetchall()

    @staticmethod
    def get_driver_rides(driver_id):
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT id, pickup, dropoff, ride_date, ride_time, status, fare, payment_status
                FROM rides
                WHERE driver_id=?
            """, (driver_id,))
            return cur.fetchall()

    @staticmethod
    def get_all_rides_for_admin():
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT r.id, u_c.name as customer_name,
                       d.name as driver_name,
                       r.pickup, r.dropoff, r.ride_date, r.ride_time,
                       r.status, r.fare, r.payment_method, r.payment_status
                FROM rides r
                LEFT JOIN users u_c ON r.customer_id = u_c.id
                LEFT JOIN drivers d ON r.driver_id = d.id
                ORDER BY r.id DESC
            """)
            return cur.fetchall()

    @staticmethod
    def cancel_ride(ride_id, customer_id):
        """
        Cancel a ride if it belongs to the given customer and is still in 'requested' status.

        Returns True if cancelled, False otherwise.
        """
        with get_connection() as conn:
            cur = conn.cursor()

            cur.execute(
                "SELECT status, customer_id FROM rides WHERE id=?",
                (ride_id,)
            )
            row = cur.fetchone()
            if not row:
                return False

            status, db_customer_id = row
            if db_customer_id != customer_id or status != "requested":
                return False

            cur.execute(
                "UPDATE rides SET status='cancelled' WHERE id=?",
                (ride_id,)
            )
            conn.commit()

        return True

    @staticmethod
    def update_ride(ride_id, customer_id, pickup, dropoff, ride_date, ride_time):
        """
        Update a ride if it belongs to the given customer and is still in 'requested' status.
        Returns True if updated, False otherwise.
        """
        # Validate date and time format
        datetime.strptime(ride_date, "%Y-%m-%d")
        datetime.strptime(ride_time, "%H:%M")

        with get_connection() as conn:
            cur = conn.cursor()

            # Check if ride exists and belongs to customer
            cur.execute(
                "SELECT status, customer_id FROM rides WHERE id=?",
                (ride_id,)
            )
            row = cur.fetchone()
            if not row:
                return False

            status, db_customer_id = row
            if db_customer_id != customer_id or status != "requested":
                return False

            # Update the ride
            cur.execute("""
                UPDATE rides 
                SET pickup=?, dropoff=?, ride_date=?, ride_time=?
                WHERE id=?
            """, (pickup, dropoff, ride_date, ride_time, ride_id))
            conn.commit()

        return True

    @staticmethod
    def complete_ride(ride_id, distance_km):
        fare_per_km = 20
        fare = distance_km * fare_per_km

        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute("""
                UPDATE rides
                SET status='completed', fare=?
                WHERE id=?
            """, (fare, ride_id))
            conn.commit()

        return fare

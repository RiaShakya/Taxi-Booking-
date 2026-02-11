import tkinter as tk
from tkinter import ttk, messagebox
from database import get_connection
from models.ride_model import RideModel

class PaymentPopup:
    def __init__(self, root, ride_id, user=None, fare=None, on_success=None):
        self.root = root
        self.user = user
        self.ride_id = ride_id
        self.fare = fare
        self.on_success = on_success

        self.win = tk.Toplevel(root)
        self.win.title("Payment")
        self.win.geometry("480x530")
        self.win.config(bg="#1e3a5f")
        self.win.grab_set()

        self.pickup, self.dropoff, self.fare, self.is_paid = self._fetch_ride()

        tk.Label(self.win, text="💳 Payment", font=("Segoe UI Bold", 22), bg="#1e3a5f", fg="#f59e0b").pack(pady=15)

        card = tk.Frame(self.win, bg="#ffffff", padx=30, pady=25)
        card.pack(padx=20, pady=10, fill="both", expand=True)

        tk.Label(card, text="Payment Details", font=("Segoe UI Bold", 16), fg="#1e3a5f", bg="#ffffff").pack(pady=(0, 15))

        info_frame = tk.Frame(card, bg="#f8fafc", padx=15, pady=10)
        info_frame.pack(fill="x", pady=5)
        tk.Label(info_frame, text=f"📍 From: {self.pickup}", font=("Segoe UI", 11), fg="#1e3a5f", bg="#f8fafc").pack(anchor="w")
        tk.Label(info_frame, text=f"🎯 To: {self.dropoff}", font=("Segoe UI", 11), fg="#1e3a5f", bg="#f8fafc").pack(anchor="w")

        fare_frame = tk.Frame(card, bg="#f59e0b", padx=20, pady=15)
        fare_frame.pack(fill="x", pady=15)
        tk.Label(fare_frame, text=f"💰 Fare: Rs {self.fare}", font=("Segoe UI Bold", 18), fg="#1e3a5f", bg="#f59e0b").pack()

        if self.is_paid:
            tk.Label(card, text="✅ Already paid!", font=("Segoe UI Bold", 12), fg="#10b981", bg="#ffffff").pack(pady=10)
            close_btn = tk.Button(card, text="Close", font=("Segoe UI Bold", 11), bg="#6b7280", fg="#ffffff",
                                 relief="flat", cursor="hand2", padx=20, pady=8, command=self.win.destroy)
            close_btn.pack(pady=10)
            return

        tk.Label(card, text="Payment Method:", font=("Segoe UI Semibold", 12), fg="#1e3a5f", bg="#ffffff").pack(pady=(10, 5))
        self.method_var = tk.StringVar()
        method_frame = tk.Frame(card, bg="#ffffff")
        method_frame.pack(pady=5)
        for text, value in [("💵 Cash", "cash"), ("💳 Online", "online")]:
            rb = tk.Radiobutton(method_frame, text=text, variable=self.method_var, value=value,
                               font=("Segoe UI", 11), bg="#ffffff", fg="#1e3a5f", selectcolor="#f59e0b")
            rb.pack(side="left", padx=15)

        pay_btn = tk.Button(card, text="💳 Pay Now", font=("Segoe UI Bold", 12), bg="#1e3a5f", fg="#ffffff",
                           activebackground="#f59e0b", relief="flat", cursor="hand2", padx=30, pady=10, command=self.process_payment)
        pay_btn.pack(pady=15)
        pay_btn.bind("<Enter>", lambda e: pay_btn.config(bg="#f59e0b", fg="#1e3a5f"))
        pay_btn.bind("<Leave>", lambda e: pay_btn.config(bg="#1e3a5f", fg="#ffffff"))

    def _fetch_ride(self):
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT pickup, dropoff, fare, payment_status FROM rides WHERE id=?", (self.ride_id,))
            row = cur.fetchone()
            if not row:
                return None, None, 0, False
            return row[0], row[1], row[2] or 0, row[3] != "none"

    def process_payment(self):
        if not self.method_var.get():
            messagebox.showwarning("Error", "Select a payment method.")
            return
        try:
            RideModel.mark_as_paid(self.ride_id, self.method_var.get(), self.fare)
            messagebox.showinfo("Success", "🎉 Payment completed!")
            self.win.destroy()
            if self.on_success:
                self.on_success()
        except Exception as e:
            messagebox.showerror("Error", f"Payment failed: {e}")

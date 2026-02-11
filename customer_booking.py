import tkinter as tk
from tkinter import ttk, messagebox
from models.ride_model import RideModel

class CustomerBookingPage:
    def __init__(self, root, user):
        self.root = root
        self.user = user
        self.show()

    def clear(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def show(self):
        self.clear()
        self.root.configure(bg="#1e3a5f")

        main_frame = tk.Frame(self.root, bg="#1e3a5f")
        main_frame.pack(fill="both", expand=True)

        header = tk.Frame(main_frame, bg="#1e3a5f", height=80)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="🚕 Book Your Ride", font=("Segoe UI Bold", 26),
                bg="#1e3a5f", fg="#f59e0b").pack(pady=20)

        tk.Frame(main_frame, bg="#f59e0b", height=3).pack(fill="x")

        card = tk.Frame(main_frame, bg="#ffffff", padx=40, pady=35)
        card.place(relx=0.5, rely=0.55, anchor="center")

        tk.Label(card, text="Where would you like to go?", font=("Segoe UI Bold", 14),
                bg="#ffffff", fg="#1e3a5f").pack(pady=(0, 20))

        def create_field(parent, label_text, width=38):
            tk.Label(parent, text=label_text, font=("Segoe UI Semibold", 11), bg="#ffffff", fg="#1e3a5f").pack(anchor="w")
            entry_frame = tk.Frame(parent, bg="#1e3a5f", padx=2, pady=2)
            entry_frame.pack(fill="x", pady=(3, 12))
            entry = tk.Entry(entry_frame, width=width, font=("Segoe UI", 11), bg="#f8fafc", fg="#1e3a5f", relief="flat")
            entry.pack(ipady=8, padx=1, pady=1)
            return entry

        self.pickup = create_field(card, "📍 Pickup Location")
        self.dropoff = create_field(card, "🎯 Drop-off Location")
        self.date_entry = create_field(card, "📅 Date (YYYY-MM-DD)", 20)
        self.time_entry = create_field(card, "⏰ Time (HH:MM)", 20)

        btn_frame = tk.Frame(card, bg="#ffffff")
        btn_frame.pack(pady=(15, 5))
        
        book_btn = tk.Button(btn_frame, text="🚀 Book Ride Now", font=("Segoe UI Bold", 12),
                            bg="#1e3a5f", fg="#ffffff", activebackground="#f59e0b", relief="flat",
                            cursor="hand2", padx=30, pady=10, command=self.proceed_payment)
        book_btn.pack()
        book_btn.bind("<Enter>", lambda e: book_btn.config(bg="#f59e0b", fg="#1e3a5f"))
        book_btn.bind("<Leave>", lambda e: book_btn.config(bg="#1e3a5f", fg="#ffffff"))

    def proceed_payment(self):
        pickup = self.pickup.get().strip()
        dropoff = self.dropoff.get().strip()
        ride_date = self.date_entry.get().strip()
        ride_time = self.time_entry.get().strip()

        if not pickup or not dropoff or not ride_date or not ride_time:
            messagebox.showwarning("Warning", "Please fill all fields")
            return

        ride_id = RideModel.create_ride(customer_id=self.user["id"], pickup=pickup,
                                       dropoff=dropoff, ride_date=ride_date, ride_time=ride_time)
        if ride_id is None:
            messagebox.showerror("Error", "Failed to create booking")
            return

        messagebox.showinfo("Success", "🎉 Ride booked successfully!\nYou can pay after the ride is completed.")

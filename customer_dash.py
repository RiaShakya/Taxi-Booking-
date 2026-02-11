import tkinter as tk
from tkinter import ttk, messagebox
from models.ride_model import RideModel

class CustomerDashboard:
    def __init__(self, root, user):
        self.root = root
        self.user = user
        self.content = None
        self.tree = None
        self.setup_styles()
        self.build_layout()
        self.show_home()

    def setup_styles(self):
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Treeview", font=("Segoe UI", 10), rowheight=28)
        style.configure("Treeview.Heading", font=("Segoe UI Semibold", 10), background="#1e3a5f", foreground="#ffffff")

    def clear_root(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def build_layout(self):
        self.clear_root()
        self.root.configure(bg="#1e3a5f")

        # Header
        header = tk.Frame(self.root, bg="#1e3a5f", height=70)
        header.pack(side="top", fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="🚕 Customer Dashboard", font=("Segoe UI Bold", 24),
                fg="#f59e0b", bg="#1e3a5f").pack(side="left", padx=25, pady=15)
        tk.Label(header, text=f"👤 {self.user['name']}", font=("Segoe UI", 12),
                fg="#ffffff", bg="#1e3a5f").pack(side="right", padx=25)

        tk.Frame(self.root, bg="#f59e0b", height=3).pack(fill="x")

        # Sidebar
        sidebar = tk.Frame(self.root, bg="#1e3a5f", width=200)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(sidebar, text="Menu", font=("Segoe UI Bold", 14), bg="#1e3a5f", fg="#f59e0b").pack(pady=(25, 15))

        buttons = [("🏠 Home", self.show_home), ("🚕 Book Taxi", self.show_book_taxi),
                  ("📋 My Bookings", self.show_bookings), ("👤 Profile", self.show_profile)]
        
        for text, cmd in buttons:
            btn = tk.Button(sidebar, text=text, font=("Segoe UI Semibold", 11), bg="#1e3a5f", fg="#ffffff",
                          activebackground="#f59e0b", relief="flat", cursor="hand2", width=16, pady=10,
                          bd=0, highlightthickness=1, highlightbackground="#f59e0b", command=cmd)
            btn.pack(pady=6, padx=15)
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg="#f59e0b", fg="#1e3a5f"))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg="#1e3a5f", fg="#ffffff"))

        from select_type import SelectPage
        logout_btn = tk.Button(sidebar, text="🚪 Logout", font=("Segoe UI Semibold", 11), bg="#1e3a5f", fg="#ffffff",
                              activebackground="#f59e0b", relief="flat", cursor="hand2", width=16, pady=10,
                              bd=0, highlightthickness=1, highlightbackground="#f59e0b",
                              command=lambda: SelectPage(self.root))
        logout_btn.pack(pady=(30, 15), padx=15)
        logout_btn.bind("<Enter>", lambda e: logout_btn.config(bg="#f59e0b", fg="#1e3a5f"))
        logout_btn.bind("<Leave>", lambda e: logout_btn.config(bg="#1e3a5f", fg="#ffffff"))

        self.content = tk.Frame(self.root, bg="#ffffff")
        self.content.pack(side="right", expand=True, fill="both")

    def clear_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    def show_home(self):
        self.clear_content()
        tk.Label(self.content, text=f"Welcome, {self.user['name']}! 👋", font=("Segoe UI Bold", 26),
                fg="#1e3a5f", bg="#ffffff").pack(pady=(50, 15))
        tk.Label(self.content, text="Ready to book your next ride?", font=("Segoe UI", 14),
                fg="#6b7280", bg="#ffffff").pack(pady=5)

        card_frame = tk.Frame(self.content, bg="#ffffff")
        card_frame.pack(pady=40)
        
        for text, icon, cmd in [("Book a Ride", "🚕", self.show_book_taxi), ("View Bookings", "📋", self.show_bookings)]:
            card = tk.Frame(card_frame, bg="#1e3a5f", padx=30, pady=25)
            card.pack(side="left", padx=20)
            tk.Label(card, text=icon, font=("Segoe UI", 36), bg="#1e3a5f", fg="#f59e0b").pack()
            tk.Label(card, text=text, font=("Segoe UI Bold", 12), bg="#1e3a5f", fg="#ffffff").pack(pady=(10, 0))
            card.bind("<Button-1>", lambda e, c=cmd: c())
            for child in card.winfo_children():
                child.bind("<Button-1>", lambda e, c=cmd: c())
            card.bind("<Enter>", lambda e, c=card: c.config(cursor="hand2"))

    def show_profile(self):
        self.clear_content()
        from profile import ProfilePage
        ProfilePage(self.content, self.user, "customer")

    def show_book_taxi(self):
        self.clear_content()
        tk.Label(self.content, text="🚕 Book a Taxi", font=("Segoe UI Bold", 22),
                fg="#1e3a5f", bg="#ffffff").pack(pady=(20, 15))

        form = tk.Frame(self.content, bg="#ffffff", padx=40, pady=30)
        form.pack(pady=10)

        def create_field(parent, label):
            tk.Label(parent, text=label, font=("Segoe UI Semibold", 11), bg="#ffffff", fg="#1e3a5f").pack(anchor="w")
            entry = tk.Entry(parent, font=("Segoe UI", 11), bg="#f0f4f8", fg="#1e3a5f", relief="solid",
                           highlightthickness=1, highlightbackground="#1e3a5f", highlightcolor="#f59e0b")
            entry.pack(fill="x", pady=(2, 12), ipady=8)
            return entry

        pickup_entry = create_field(form, "📍 Pickup Location")
        drop_entry = create_field(form, "🎯 Drop-off Location")
        date_entry = create_field(form, "📅 Date (YYYY-MM-DD)")
        time_entry = create_field(form, "⏰ Time (HH:MM)")

        def submit_booking():
            pickup, dropoff = pickup_entry.get().strip(), drop_entry.get().strip()
            ride_date, ride_time = date_entry.get().strip(), time_entry.get().strip()
            if not all([pickup, dropoff, ride_date, ride_time]):
                messagebox.showwarning("Warning", "All fields are required.")
                return
            ride_id = RideModel.create_ride(customer_id=self.user["id"], pickup=pickup, dropoff=dropoff,
                                           ride_date=ride_date, ride_time=ride_time, payment_method="none")
            if ride_id is None:
                messagebox.showerror("Error", "Failed to create booking.")
                return
            messagebox.showinfo("Success", "🎉 Ride booked successfully!")
            for e in [pickup_entry, drop_entry, date_entry, time_entry]:
                e.delete(0, tk.END)

        book_btn = tk.Button(form, text="🚀 Book Ride Now", font=("Segoe UI Bold", 12), bg="#1e3a5f", fg="#ffffff",
                            activebackground="#f59e0b", relief="flat", cursor="hand2", padx=30, pady=10, command=submit_booking)
        book_btn.pack(pady=(10, 5))
        book_btn.bind("<Enter>", lambda e: book_btn.config(bg="#f59e0b", fg="#1e3a5f"))
        book_btn.bind("<Leave>", lambda e: book_btn.config(bg="#1e3a5f", fg="#ffffff"))

    def show_bookings(self):
        self.clear_content()
        tk.Label(self.content, text="📋 My Bookings", font=("Segoe UI Bold", 22),
                fg="#1e3a5f", bg="#ffffff").pack(pady=(20, 15))

        columns = ("id", "pickup", "dropoff", "date", "time", "status", "driver", "fare", "payment_status")
        tree_frame = tk.Frame(self.content, bg="#ffffff")
        tree_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=10)
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)

        for col in columns:
            self.tree.heading(col, text=col.capitalize())
            self.tree.column(col, width=150 if col in ("pickup", "dropoff", "driver") else 100,
                           anchor="w" if col in ("pickup", "dropoff", "driver") else "center")

        self.tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")
        self.load_bookings()

        btn_frame = tk.Frame(self.content, bg="#ffffff")
        btn_frame.pack(pady=15)

        for text, cmd in [("❌ Cancel", self.cancel_selected), ("✏️ Update", self.update_selected), ("💳 Pay", self.pay_selected)]:
            btn = tk.Button(btn_frame, text=text, font=("Segoe UI Bold", 11), bg="#1e3a5f", fg="#ffffff",
                          activebackground="#f59e0b", relief="flat", cursor="hand2", padx=20, pady=8, command=cmd)
            btn.pack(side="left", padx=8)
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg="#f59e0b", fg="#1e3a5f"))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg="#1e3a5f", fg="#ffffff"))

    def load_bookings(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        bookings = RideModel.get_customer_rides(self.user['id'])
        for b in bookings:
            self.tree.insert("", tk.END, values=(b[0], b[1], b[2], b[4], b[5], b[6], b[3] or "Not Assigned", b[7], b[9]))

    def _get_selected_ride(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a booking")
            return None
        return self.tree.item(selected[0])["values"]

    def cancel_selected(self):
        ride = self._get_selected_ride()
        if not ride:
            return
        status = ride[5]
        if status == "cancelled":
            messagebox.showwarning("Warning", "This booking is already cancelled.")
            return
        if status != "requested":
            messagebox.showwarning("Warning", "Only 'requested' bookings can be cancelled.")
            return
        if not messagebox.askyesno("Confirm", "Cancel this booking?"):
            return
        if RideModel.cancel_ride(ride[0], self.user['id']):
            messagebox.showinfo("Success", "Booking cancelled.")
            self.load_bookings()
        else:
            messagebox.showwarning("Warning", "Failed to cancel booking.")

    def pay_selected(self):
        ride = self._get_selected_ride()
        if not ride:
            return
        ride_id, pickup, dropoff, date, time, status, driver, fare, payment_status = ride
        if status == "cancelled":
            messagebox.showwarning("Warning", "Cannot pay for a cancelled ride.")
            return
        if status != "completed":
            messagebox.showwarning("Warning", "You can only pay for completed rides.")
            return
        if payment_status != "none":
            messagebox.showinfo("Info", "This ride is already paid.")
            return
        from payment import PaymentPopup
        PaymentPopup(self.root, ride_id=ride_id, user=self.user, fare=fare, on_success=self.load_bookings)

    def update_selected(self):
        ride = self._get_selected_ride()
        if not ride:
            return
        ride_id, pickup, dropoff, date, time, status, driver, fare, payment_status = ride
        if status != "requested":
            messagebox.showwarning("Warning", "Only 'requested' rides can be updated.")
            return

        win = tk.Toplevel(self.root)
        win.title("Update Booking")
        win.geometry("400x350")
        win.config(bg="#1e3a5f")
        win.grab_set()

        tk.Label(win, text="✏️ Update Booking", font=("Segoe UI Bold", 20), bg="#1e3a5f", fg="#f59e0b").pack(pady=15)

        card = tk.Frame(win, bg="#ffffff", padx=30, pady=20)
        card.pack(padx=20, pady=10, fill="both", expand=True)

        def create_field(parent, label, default="", width=30):
            tk.Label(parent, text=label, font=("Segoe UI Semibold", 10), bg="#ffffff", fg="#1e3a5f").pack(anchor="w")
            frame = tk.Frame(parent, bg="#1e3a5f", padx=2, pady=2)
            frame.pack(fill="x", pady=(2, 8))
            entry = tk.Entry(frame, font=("Segoe UI", 10), bg="#f8fafc", fg="#1e3a5f", relief="flat", width=width)
            entry.pack(ipady=6, padx=1, pady=1)
            entry.insert(0, default)
            return entry

        pickup_e = create_field(card, "📍 Pickup", pickup)
        dropoff_e = create_field(card, "🎯 Drop-off", dropoff)
        date_e = create_field(card, "📅 Date", date)
        time_e = create_field(card, "⏰ Time", time)

        def save():
            if RideModel.update_ride(ride_id, self.user['id'], pickup_e.get().strip(), dropoff_e.get().strip(),
                                    date_e.get().strip(), time_e.get().strip()):
                messagebox.showinfo("Success", "🎉 Booking updated!")
                win.destroy()
                self.load_bookings()
            else:
                messagebox.showwarning("Warning", "Update failed.")

        save_btn = tk.Button(card, text="💾 Save", font=("Segoe UI Bold", 11), bg="#1e3a5f", fg="#ffffff",
                            activebackground="#f59e0b", relief="flat", cursor="hand2", padx=20, pady=8, command=save)
        save_btn.pack(pady=10)
        save_btn.bind("<Enter>", lambda e: save_btn.config(bg="#f59e0b", fg="#1e3a5f"))
        save_btn.bind("<Leave>", lambda e: save_btn.config(bg="#1e3a5f", fg="#ffffff"))

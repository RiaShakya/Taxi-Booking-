import tkinter as tk
from tkinter import ttk, messagebox
from models.ride_model import RideModel
from select_type import SelectPage

class DriverDashboard:
    def __init__(self, root, user):
        self.root = root
        self.user = user
        self.tree = None
        self.content = None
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

        header = tk.Frame(self.root, bg="#1e3a5f", height=70)
        header.pack(side="top", fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="🚗 Driver Dashboard", font=("Segoe UI Bold", 24),
                fg="#f59e0b", bg="#1e3a5f").pack(side="left", padx=25, pady=15)
        tk.Label(header, text=f"🚗 {self.user['name']}", font=("Segoe UI", 12),
                fg="#ffffff", bg="#1e3a5f").pack(side="right", padx=25)

        tk.Frame(self.root, bg="#f59e0b", height=3).pack(fill="x")

        sidebar = tk.Frame(self.root, bg="#1e3a5f", width=200)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(sidebar, text="Menu", font=("Segoe UI Bold", 14), bg="#1e3a5f", fg="#f59e0b").pack(pady=(25, 15))

        for text, cmd in [("🏠 Home", self.show_home), ("📋 Assigned Rides", self.view_assigned_rides), ("👤 Profile", self.show_profile)]:
            btn = tk.Button(sidebar, text=text, font=("Segoe UI Semibold", 11), bg="#1e3a5f", fg="#ffffff",
                          activebackground="#f59e0b", relief="flat", cursor="hand2", width=16, pady=10,
                          highlightthickness=1, highlightbackground="#f59e0b", command=cmd)
            btn.pack(pady=6, padx=15)
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg="#f59e0b", fg="#1e3a5f"))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg="#1e3a5f", fg="#ffffff"))

        logout_btn = tk.Button(sidebar, text="🚪 Logout", font=("Segoe UI Semibold", 11), bg="#1e3a5f", fg="#ffffff",
                              activebackground="#f59e0b", relief="flat", cursor="hand2", width=16, pady=10,
                              highlightthickness=1, highlightbackground="#f59e0b", command=lambda: SelectPage(self.root))
        logout_btn.pack(pady=(30, 15), padx=15)
        logout_btn.bind("<Enter>", lambda e: logout_btn.config(bg="#f59e0b", fg="#1e3a5f"))
        logout_btn.bind("<Leave>", lambda e: logout_btn.config(bg="#1e3a5f", fg="#ffffff"))

        self.content = tk.Frame(self.root, bg="#ffffff")
        self.content.pack(side="right", expand=True, fill="both")

    def show_profile(self):
        self.clear_content()
        from profile import ProfilePage
        ProfilePage(self.content, self.user, "driver")

    def clear_content(self):
        if self.content:
            for widget in self.content.winfo_children():
                widget.destroy()

    def show_home(self):
        self.clear_content()
        tk.Label(self.content, text=f"Welcome, {self.user['name']}! 🚗", font=("Segoe UI Bold", 26),
                fg="#1e3a5f", bg="#ffffff").pack(pady=(50, 15))
        tk.Label(self.content, text="Ready to hit the road?", font=("Segoe UI", 14),
                fg="#6b7280", bg="#ffffff").pack(pady=5)

        card = tk.Frame(self.content, bg="#1e3a5f", padx=40, pady=30)
        card.pack(pady=40)
        tk.Label(card, text="📋", font=("Segoe UI", 48), bg="#1e3a5f", fg="#f59e0b").pack()
        tk.Label(card, text="View Assigned Rides", font=("Segoe UI Bold", 14), bg="#1e3a5f", fg="#ffffff").pack(pady=(10, 0))
        card.bind("<Button-1>", lambda e: self.view_assigned_rides())
        for child in card.winfo_children():
            child.bind("<Button-1>", lambda e: self.view_assigned_rides())
        card.bind("<Enter>", lambda e: card.config(cursor="hand2"))

    def view_assigned_rides(self):
        self.clear_content()
        tk.Label(self.content, text="📋 Assigned Rides", font=("Segoe UI Bold", 22),
                fg="#1e3a5f", bg="#ffffff").pack(pady=(20, 15))

        columns = ("id", "pickup", "dropoff", "date", "time", "status", "fare", "payment_status")
        tree_frame = tk.Frame(self.content, bg="#ffffff")
        tree_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=12)
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)

        for col in columns:
            self.tree.heading(col, text=col.capitalize())
            self.tree.column(col, width=150 if col in ("pickup", "dropoff") else 100,
                           anchor="w" if col in ("pickup", "dropoff") else "center")

        self.tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")
        self.load_rides()

        complete_btn = tk.Button(self.content, text="✅ Complete Ride", font=("Segoe UI Bold", 12),
                                bg="#1e3a5f", fg="#ffffff", activebackground="#f59e0b", relief="flat",
                                cursor="hand2", padx=30, pady=10, command=self.complete_ride)
        complete_btn.pack(pady=15)
        complete_btn.bind("<Enter>", lambda e: complete_btn.config(bg="#f59e0b", fg="#1e3a5f"))
        complete_btn.bind("<Leave>", lambda e: complete_btn.config(bg="#1e3a5f", fg="#ffffff"))

    def load_rides(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for r in RideModel.get_driver_rides(self.user["id"]):
            self.tree.insert("", tk.END, values=(r[0], r[1], r[2], r[3], r[4], r[5], r[6] or "Pending", r[7]))

    def complete_ride(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Error", "Select a ride")
            return
        values = self.tree.item(selected[0])["values"]
        ride_id = values[0]
        status = values[5]
        if status == "cancelled":
            messagebox.showwarning("Warning", "Cannot complete a cancelled ride.")
            return
        if status == "completed":
            messagebox.showinfo("Info", "This ride is already completed.")
            return

        win = tk.Toplevel(self.root)
        win.title("Complete Ride")
        win.geometry("450x300")
        win.config(bg="#1e3a5f")
        win.grab_set()

        tk.Label(win, text="✅ Complete Ride", font=("Segoe UI Bold", 18), bg="#1e3a5f", fg="#f59e0b").pack(pady=15)
        
        card = tk.Frame(win, bg="#ffffff", padx=30, pady=20)
        card.pack(padx=20, pady=10, fill="x")
        
        tk.Label(card, text="Distance (KM):", font=("Segoe UI Semibold", 11), bg="#ffffff", fg="#1e3a5f").pack(anchor="w")
        frame = tk.Frame(card, bg="#1e3a5f", padx=2, pady=2)
        frame.pack(fill="x", pady=5)
        km_entry = tk.Entry(frame, font=("Segoe UI", 11), bg="#f8fafc", fg="#1e3a5f", relief="flat")
        km_entry.pack(ipady=8, padx=1, pady=1, fill="x")

        def confirm():
            try:
                km = float(km_entry.get())
                if km <= 0:
                    raise ValueError
                fare = RideModel.complete_ride(ride_id, km)
                messagebox.showinfo("Success", f"🎉 Ride completed!\nFare: Rs {fare}")
                win.destroy()
                self.load_rides()
            except:
                messagebox.showerror("Error", "Enter valid distance")

        submit_btn = tk.Button(card, text="Submit", font=("Segoe UI Bold", 11), bg="#1e3a5f", fg="#ffffff",
                              activebackground="#f59e0b", relief="flat", cursor="hand2", padx=20, pady=8, command=confirm)
        submit_btn.pack(pady=10)
        submit_btn.bind("<Enter>", lambda e: submit_btn.config(bg="#f59e0b", fg="#1e3a5f"))
        submit_btn.bind("<Leave>", lambda e: submit_btn.config(bg="#1e3a5f", fg="#ffffff"))
import tkinter as tk
from tkinter import ttk, messagebox
from select_type import SelectPage
from models.ride_model import RideModel
from models.user_models import UserModel
from models.driver_model import DriverModel

class AdminDashboard:
    def __init__(self, root, user):
        self.root = root
        self.user = user
        self.content = None
        self.trip_tree = None
        self.driver_tree = None
        self.selected_driver_id = None
        self.driver_var = None
        self.driver_menu = None
        self.driver_id_map = {}
        self.entries = []
        self.current_vehicle_no = None
        self.setup_styles()
        self.show_dashboard()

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

    def clear_content(self):
        if self.content:
            for widget in self.content.winfo_children():
                widget.destroy()

    def _build_base_layout(self):
        self.clear_root()
        self.root.configure(bg="#1e3a5f")

        header = tk.Frame(self.root, bg="#1e3a5f", height=70)
        header.pack(side="top", fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="⚙️ Admin Dashboard", font=("Segoe UI Bold", 24),
                fg="#f59e0b", bg="#1e3a5f").pack(side="left", padx=25, pady=15)
        tk.Label(header, text=f"⚙️ {self.user['name']}", font=("Segoe UI", 12),
                fg="#ffffff", bg="#1e3a5f").pack(side="right", padx=25)

        tk.Frame(self.root, bg="#f59e0b", height=3).pack(fill="x")

        sidebar = tk.Frame(self.root, bg="#1e3a5f", width=200)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(sidebar, text="Menu", font=("Segoe UI Bold", 14), bg="#1e3a5f", fg="#f59e0b").pack(pady=(25, 15))

        for text, cmd in [("🏠 Home", self.show_dashboard), ("🚗 Assign Driver", self.show_assign_driver_page),
                         ("👥 Manage Drivers", self.show_manage_drivers), ("📊 Trip History", self.show_trip_history)]:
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

    def show_dashboard(self):
        self._build_base_layout()
        tk.Label(self.content, text=f"Welcome, Admin {self.user['name']}! ⚙️", font=("Segoe UI Bold", 26),
                fg="#1e3a5f", bg="#ffffff").pack(pady=(50, 15))
        tk.Label(self.content, text="Manage your taxi fleet efficiently", font=("Segoe UI", 14),
                fg="#6b7280", bg="#ffffff").pack(pady=5)

        card_frame = tk.Frame(self.content, bg="#ffffff")
        card_frame.pack(pady=40)
        
        for text, icon, cmd in [("Assign Drivers", "🚗", self.show_assign_driver_page),
                                ("Manage Drivers", "👥", self.show_manage_drivers),
                                ("Trip History", "📊", self.show_trip_history)]:
            card = tk.Frame(card_frame, bg="#1e3a5f", padx=25, pady=20)
            card.pack(side="left", padx=15)
            tk.Label(card, text=icon, font=("Segoe UI", 32), bg="#1e3a5f", fg="#f59e0b").pack()
            tk.Label(card, text=text, font=("Segoe UI Bold", 11), bg="#1e3a5f", fg="#ffffff").pack(pady=(8, 0))
            card.bind("<Button-1>", lambda e, c=cmd: c())
            for child in card.winfo_children():
                child.bind("<Button-1>", lambda e, c=cmd: c())
            card.bind("<Enter>", lambda e, c=card: c.config(cursor="hand2"))

    def show_assign_driver_page(self):
        self._build_base_layout()
        tk.Label(self.content, text="🚗 Assign Driver", font=("Segoe UI Bold", 22),
                fg="#1e3a5f", bg="#ffffff").pack(pady=(20, 15))

        columns = ("id", "customer", "pickup", "dropoff", "date", "time", "status", "driver")
        tree_frame = tk.Frame(self.content, bg="#ffffff")
        tree_frame.pack(fill="x", padx=20, pady=10)
        
        self.trip_tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=7)
        for col in columns:
            self.trip_tree.heading(col, text=col.capitalize())
            self.trip_tree.column(col, width=120)
        self.trip_tree.pack(fill="x")
        self._load_unassigned_trips()

        select_frame = tk.Frame(self.content, bg="#ffffff")
        select_frame.pack(pady=15)
        tk.Label(select_frame, text="Select Driver:", font=("Segoe UI Semibold", 12),
                fg="#1e3a5f", bg="#ffffff").pack(side="left", padx=10)
        self.driver_var = tk.StringVar()
        self.driver_id_map = {}
        self.driver_menu = ttk.Combobox(select_frame, textvariable=self.driver_var, width=40, state="readonly")
        self.driver_menu.pack(side="left", padx=10)
        self._load_drivers_for_assign()

        assign_btn = tk.Button(self.content, text="✅ Assign Driver", font=("Segoe UI Bold", 12),
                              bg="#1e3a5f", fg="#ffffff", activebackground="#f59e0b", relief="flat",
                              cursor="hand2", padx=30, pady=10, command=self.assign_driver)
        assign_btn.pack(pady=10)
        assign_btn.bind("<Enter>", lambda e: assign_btn.config(bg="#f59e0b", fg="#1e3a5f"))
        assign_btn.bind("<Leave>", lambda e: assign_btn.config(bg="#1e3a5f", fg="#ffffff"))

    def _load_unassigned_trips(self):
        for row in self.trip_tree.get_children():
            self.trip_tree.delete(row)
        for t in RideModel.get_unassigned_rides():
            self.trip_tree.insert("", tk.END, values=(t[0], t[1], t[2], t[3], t[4], t[5], t[6], "Not Assigned"))

    def _load_drivers_for_assign(self):
        drivers = UserModel.get_all_drivers()
        labels = []
        self.driver_id_map.clear()
        for d in drivers:
            label = f"{d[1]} - {d[2]}"
            labels.append(label)
            self.driver_id_map[label] = d[0]
        self.driver_menu["values"] = labels

    def assign_driver(self):
        selected = self.trip_tree.selection()
        if not selected:
            messagebox.showwarning("Error", "Please select a trip")
            return
        driver_label = self.driver_var.get()
        if not driver_label:
            messagebox.showwarning("Error", "Please select a driver")
            return
        ride_id = self.trip_tree.item(selected[0])["values"][0]
        ok, msg = RideModel.assign_driver(ride_id, self.driver_id_map[driver_label])
        if ok:
            messagebox.showinfo("Success", msg)
            self._load_unassigned_trips()
        else:
            messagebox.showwarning("Warning", msg)

    def show_trip_history(self):
        self.clear_content()
        tk.Label(self.content, text="📊 Trip History", font=("Segoe UI Bold", 22),
                fg="#1e3a5f", bg="#ffffff").pack(pady=(20, 15))

        columns = ("id", "customer", "driver", "pickup", "dropoff", "date", "time", "status", "fare", "payment_method", "payment_status")
        tree_frame = tk.Frame(self.content, bg="#ffffff")
        tree_frame.pack(fill="both", expand=True, padx=20, pady=10)

        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=10)
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)

        for col in columns:
            self.tree.heading(col, text=col.capitalize())
            self.tree.column(col, width=120 if col in ("pickup", "dropoff", "customer", "driver") else 80)

        self.tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")
        self.load_trip_history()

    def load_trip_history(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for r in RideModel.get_all_rides_for_admin():
            self.tree.insert("", tk.END, values=(r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8] or "Pending", r[9], r[10]))

    def show_manage_drivers(self):
        self._build_base_layout()
        tk.Label(self.content, text="👥 Manage Drivers", font=("Segoe UI Bold", 22),
                fg="#1e3a5f", bg="#ffffff").pack(pady=(20, 10))

        columns = ("id", "name", "email", "username", "phone", "license")
        tree_frame = tk.Frame(self.content, bg="#ffffff")
        tree_frame.pack(fill="x", padx=20, pady=10)

        self.driver_tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=6)
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.driver_tree.yview)
        self.driver_tree.configure(yscrollcommand=vsb.set)
        for col in columns:
            self.driver_tree.heading(col, text=col.capitalize())
            self.driver_tree.column(col, width=130)
        self.driver_tree.pack(side="left", fill="x", expand=True)
        vsb.pack(side="right", fill="y")
        self.driver_tree.bind("<<TreeviewSelect>>", self.on_driver_select)

        form = tk.Frame(self.content, bg="#ffffff", padx=25, pady=20)
        form.pack(pady=10, padx=20, fill="x")

        labels = ["Name:", "Email:", "Username:", "Password:", "Phone:", "License No:"]
        self.entries = []
        for i, text in enumerate(labels):
            row, col = i // 2, (i % 2) * 2
            tk.Label(form, text=text, bg="#ffffff", fg="#1e3a5f", font=("Segoe UI Semibold", 10)).grid(row=row, column=col, sticky="e", padx=5, pady=5)
            e = tk.Entry(form, width=25, show="*" if text == "Password:" else "", font=("Segoe UI", 10))
            e.grid(row=row, column=col+1, pady=5, padx=5)
            self.entries.append(e)

        self.d_name, self.d_email, self.d_username, self.d_password, self.d_phone, self.d_license = self.entries
        self.selected_driver_id = None
        self.load_drivers()

        btn_frame = tk.Frame(self.content, bg="#ffffff")
        btn_frame.pack(pady=10)

        for text, cmd in [("➕ Add", self.add_driver), ("✏️ Update", self.update_driver), ("🗑️ Delete", self.delete_driver)]:
            btn = tk.Button(btn_frame, text=text, font=("Segoe UI Bold", 11), bg="#1e3a5f", fg="#ffffff",
                          activebackground="#f59e0b", relief="flat", cursor="hand2", padx=20, pady=8, command=cmd)
            btn.pack(side="left", padx=8)
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg="#f59e0b", fg="#1e3a5f"))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg="#1e3a5f", fg="#ffffff"))

    def load_drivers(self):
        for row in self.driver_tree.get_children():
            self.driver_tree.delete(row)
        for d in UserModel.get_all_drivers():
            self.driver_tree.insert("", tk.END, values=d[:6])

    def on_driver_select(self, event):
        selected = self.driver_tree.selection()
        if not selected:
            return
        values = self.driver_tree.item(selected[0])["values"]
        self.selected_driver_id = values[0]
        full = UserModel.get_driver_by_id(self.selected_driver_id)
        if not full:
            return
        _, name, email, phone, license_no, vehicle_no, username, password = full[:8]
        self.current_vehicle_no = vehicle_no
        for entry, val in zip(self.entries, [name, email, username, password, phone, license_no]):
            entry.delete(0, tk.END)
            entry.insert(0, val)

    def add_driver(self):
        name, email, username = self.d_name.get().strip(), self.d_email.get().strip(), self.d_username.get().strip()
        password, phone, license_no = self.d_password.get().strip(), self.d_phone.get().strip(), self.d_license.get().strip()
        if not all([name, email, username, password]):
            messagebox.showwarning("Error", "Name, Email, Username, and Password are required.")
            return
        try:
            DriverModel.add_driver(name=name, email=email, phone=phone, license_no=license_no,
                                  vehicle_no="N/A", username=username, password=password)
            messagebox.showinfo("Success", "🎉 Driver added!")
            self.load_drivers()
        except Exception as e:
            messagebox.showerror("Error", f"Failed: {e}")

    def update_driver(self):
        if not self.selected_driver_id:
            messagebox.showwarning("Error", "Select a driver first.")
            return
        name, email, username = self.d_name.get().strip(), self.d_email.get().strip(), self.d_username.get().strip()
        password, phone, license_no = self.d_password.get().strip(), self.d_phone.get().strip(), self.d_license.get().strip()
        if not all([name, email, username]):
            messagebox.showwarning("Error", "Name, Email, and Username are required.")
            return
        try:
            DriverModel.update_driver(driver_id=self.selected_driver_id, name=name, email=email, phone=phone,
                                     license_no=license_no, vehicle_no=self.current_vehicle_no or "N/A",
                                     username=username, password=password)
            messagebox.showinfo("Success", "Driver updated!")
            self.load_drivers()
        except Exception as e:
            messagebox.showerror("Error", f"Failed: {e}")

    def delete_driver(self):
        if not self.selected_driver_id:
            messagebox.showwarning("Error", "Select a driver first.")
            return
        if not messagebox.askyesno("Confirm", "Delete this driver?"):
            return
        try:
            DriverModel.delete_driver(self.selected_driver_id)
            messagebox.showinfo("Success", "Driver deleted!")
            self.selected_driver_id = None
            self.load_drivers()
        except Exception as e:
            messagebox.showerror("Error", f"Failed: {e}")

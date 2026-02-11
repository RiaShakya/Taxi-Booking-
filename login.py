import tkinter as tk
from tkinter import ttk, messagebox

from admin_dash import AdminDashboard
from models.user_models import UserModel
from models.driver_model import DriverModel

class LoginPage:
    def __init__(self, root, role=None):
        self.root = root
        self.role = role

        for w in root.winfo_children():
            w.destroy()

        root.configure(bg="#1e3a5f")

        main = tk.Frame(root, bg="#1e3a5f")
        main.pack(fill="both", expand=True)

        # Header
        header = tk.Frame(main, bg="#1e3a5f", height=80)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        role_icons = {"customer": "👤", "driver": "🚗", "admin": "⚙️"}
        icon = role_icons.get(self.role, "🔐")
        
        tk.Label(header, text=f"{icon} {self.role.capitalize()} Login", font=("Segoe UI Bold", 26),
                bg="#1e3a5f", fg="#f59e0b").pack(pady=20)

        tk.Frame(main, bg="#f59e0b", height=3).pack(fill="x")

        # Card
        card = tk.Frame(main, bg="#ffffff", padx=40, pady=35)

        card.place( relx=0.5, rely=0.55, anchor="center", width=420)

        tk.Label( card, text="Sign In", font=("Segoe UI Bold", 20), bg="#ffffff", fg="#1e3a5f").pack(pady=(0, 20))

        # Username
        tk.Label(card, text="Username", font=("Segoe UI Semibold", 11), bg="#ffffff", fg="#1e3a5f").pack(anchor="w")
        user_frame = tk.Frame(card, bg="#1e3a5f", padx=2, pady=2)
        user_frame.pack(fill="x", pady=(3, 12))
        self.username_entry = tk.Entry(user_frame, font=("Segoe UI", 11), bg="#f8fafc", fg="#1e3a5f", relief="flat")
        self.username_entry.pack(ipady=8, padx=1, pady=1, fill="x")

        # Password
        tk.Label(card, text="Password", font=("Segoe UI Semibold", 11), bg="#ffffff", fg="#1e3a5f").pack(anchor="w")
        pass_frame = tk.Frame(card, bg="#1e3a5f", padx=2, pady=2)
        pass_frame.pack(fill="x", pady=(3, 15))
        self.pass_entry = tk.Entry(pass_frame, font=("Segoe UI", 11), bg="#f8fafc", fg="#1e3a5f", relief="flat", show="*")
        self.pass_entry.pack(ipady=8, padx=1, pady=1, fill="x")

        def create_btn(parent, text, color, cmd):
            btn = tk.Button(parent, text=text, font=("Segoe UI Bold", 11), bg=color, fg="#ffffff",
                          activebackground="#f59e0b", relief="flat", cursor="hand2", width=20, pady=8, command=cmd)
            btn.pack(pady=5)
            btn.bind("<Enter>", lambda e: btn.config(bg="#f59e0b"))
            btn.bind("<Leave>", lambda e: btn.config(bg=color))
            return btn

        create_btn(card, "🔓 Login", "#1e3a5f", self.login_fun)
        if self.role != "admin":
            create_btn(card, "📝 Register", "#1e3a5f", self.open_register)
        create_btn(card, "← Back", "#6b7280", self.back)

    def back(self):
        from select_type import SelectPage
        for widget in self.root.winfo_children():
            widget.destroy()
        SelectPage(self.root)

    def open_register(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        if self.role == "customer":
            from register import RegisterPage
            RegisterPage(self.root)
        elif self.role == "driver":
            from driver_register import DriverRegisterPage
            DriverRegisterPage(self.root)

    def login_fun(self):
        username = self.username_entry.get().strip()
        password = self.pass_entry.get().strip()

        if not username or not password:
            messagebox.showwarning("Validation Error", "Please enter username and password.")
            return

        if self.role in ("customer", "admin"):
            user = UserModel.login(username, password)
        elif self.role == "driver":
            user = DriverModel.login(username, password)
        else:
            messagebox.showerror("Error", "Invalid role")
            return

        if not user:
            messagebox.showerror("Error", "Invalid username or password")
            return

        if self.role == "driver":
            user = {"id": user[0], "name": user[1], "email": user[2], "phone": user[3], "role": "driver"}
        else:
            user = {"id": user[0], "name": user[1], "email": user[2], "username": user[3],
                   "role": user[5], "address": user[6], "phone": user[7]}

        for widget in self.root.winfo_children():
            widget.destroy()

        if user["role"] == "customer":
            from customer_dash import CustomerDashboard
            CustomerDashboard(self.root, user)
        elif user["role"] == "driver":
            from driver_dash import DriverDashboard
            DriverDashboard(self.root, user)
        elif user["role"] == "admin":
            AdminDashboard(self.root, user)

import tkinter as tk
from tkinter import ttk, messagebox
from models.user_models import UserModel
from select_type import SelectPage

class DriverRegisterPage:
    def __init__(self, root):
        self.root = root
        self.role = "driver"
        self.build_form()

    def build_form(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        self.root.geometry("900x700")
        self.root.configure(bg="#1e3a5f")

        main = tk.Frame(self.root, bg="#1e3a5f")
        main.pack(fill="both", expand=True)

        header = tk.Frame(main, bg="#1e3a5f", height=80)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="🚗 Driver Registration", font=("Segoe UI Bold", 26),
                bg="#1e3a5f", fg="#f59e0b").pack(pady=20)
        tk.Frame(main, bg="#f59e0b", height=3).pack(fill="x")

        card = tk.Frame(main, bg="#ffffff", padx=50, pady=25)
        card.place(relx=0.5, rely=0.55, anchor="center", width=450)

        tk.Label(card, text="Join Our Team", font=("Segoe UI Bold", 18), bg="#ffffff", fg="#1e3a5f").pack(pady=(0, 12))

        labels = ["Name", "Email", "Username", "Password", "Phone", "License No", "Vehicle No"]
        self.entries = {}

        for text in labels:
            tk.Label(card, text=text, font=("Segoe UI Semibold", 10), bg="#ffffff", fg="#1e3a5f").pack(anchor="w")
            e = tk.Entry(card, font=("Segoe UI", 10), bg="#f0f4f8", fg="#1e3a5f", relief="solid",
                        highlightthickness=1, highlightbackground="#1e3a5f", highlightcolor="#f59e0b",
                        show="*" if text == "Password" else "")
            e.pack(fill="x", pady=(2, 8), ipady=6)
            self.entries[text.lower().replace(" ", "_")] = e

        btn_frame = tk.Frame(card, bg="#ffffff")
        btn_frame.pack(pady=(12, 5))

        def create_btn(parent, text, color, cmd):
            btn = tk.Button(parent, text=text, font=("Segoe UI Bold", 11), bg=color, fg="#ffffff",
                          activebackground="#f59e0b", relief="flat", cursor="hand2", padx=20, pady=8, command=cmd)
            btn.pack(side="left", padx=5)
            btn.bind("<Enter>", lambda e: btn.config(bg="#f59e0b"))
            btn.bind("<Leave>", lambda e: btn.config(bg=color))

        create_btn(btn_frame, "✓ Register", "#1e3a5f", self.register_driver)
        create_btn(btn_frame, "← Back", "#6b7280", self.go_back)

    def register_driver(self):
        data = {k: e.get().strip() for k, e in self.entries.items()}
        if not all([data["name"], data["email"], data["username"], data["password"]]):
            messagebox.showwarning("Error", "Name, Email, Username and Password are required.")
            return
        if len(data["password"]) < 6:
            messagebox.showwarning("Error", "Password must be at least 6 characters long.")
            return
        if data["phone"] and (not data["phone"].isdigit() or len(data["phone"]) != 10):
            messagebox.showwarning("Error", "Phone number must be exactly 10 digits.")
            return
        try:
            UserModel.register(name=data["name"], email=data["email"], username=data["username"],
                              password=data["password"], role=self.role, address="",
                              phone=data.get("phone"), license_no=data.get("license_no"), vehicle_no=data.get("vehicle_no"))
            messagebox.showinfo("Success", "🎉 Driver registered successfully!")
            self.go_back()
        except Exception as e:
            messagebox.showerror("Error", f"Registration failed: {e}")

    def go_back(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        SelectPage(self.root)

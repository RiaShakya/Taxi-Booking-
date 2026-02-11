import tkinter as tk
from tkinter import messagebox
from models.user_models import UserModel
from models.driver_model import DriverModel

class ProfilePage:
    def __init__(self, parent_frame, user, dashboard_type):
        self.parent_frame = parent_frame
        self.user = user
        self.dashboard_type = dashboard_type
        self.entries = {}
        self.build_ui()

    def build_ui(self):
        for widget in self.parent_frame.winfo_children():
            widget.destroy()
        self.parent_frame.configure(bg="#ffffff")

        tk.Label(self.parent_frame, text="👤 Profile", font=("Segoe UI Bold", 22),
                bg="#ffffff", fg="#1e3a5f").pack(pady=(20, 15))

        card = tk.Frame(self.parent_frame, bg="#ffffff", padx=35, pady=30)
        card.pack(pady=10, padx=30, fill="x")

        tk.Label(card, text="Your Information", font=("Segoe UI Bold", 16),
                bg="#ffffff", fg="#1e3a5f").pack(pady=(0, 20))

        if self.dashboard_type == "driver":
            fields = ["Name", "Email", "Phone", "License No", "Vehicle No"]
        else:
            fields = ["Name", "Email", "Username", "Phone", "Address"]
        
        for field in fields:
            frame = tk.Frame(card, bg="#ffffff")
            frame.pack(pady=5)
            tk.Label(frame, text=f"{field}:", font=("Segoe UI Semibold", 11),
                    bg="#ffffff", fg="#1e3a5f", width=12, anchor="e").pack(side="left", padx=(0, 10))
            entry = tk.Entry(frame, font=("Segoe UI", 11), bg="#f0f4f8", fg="#1e3a5f", relief="solid",
                           highlightthickness=1, highlightbackground="#1e3a5f", highlightcolor="#f59e0b", width=35)
            entry.pack(side="left", ipady=6)
            self.entries[field.lower().replace(" ", "_")] = entry

        self.load_user_data()

        btn_frame = tk.Frame(card, bg="#ffffff")
        btn_frame.pack(pady=(25, 10))

        update_btn = tk.Button(btn_frame, text="💾 Update Profile", font=("Segoe UI Bold", 11),
                              bg="#1e3a5f", fg="#ffffff", activebackground="#f59e0b", relief="flat",
                              cursor="hand2", padx=20, pady=8, command=self.update_profile)
        update_btn.pack(side="left", padx=8)
        update_btn.bind("<Enter>", lambda e: update_btn.config(bg="#f59e0b", fg="#1e3a5f"))
        update_btn.bind("<Leave>", lambda e: update_btn.config(bg="#1e3a5f", fg="#ffffff"))

    def load_user_data(self):
        if self.dashboard_type == "driver":
            driver_data = DriverModel.get_driver_by_id(self.user["id"] if isinstance(self.user, dict) else self.user[0])
            if driver_data:
                data = {
                    "name": driver_data[1] or "",
                    "email": driver_data[2] or "",
                    "phone": driver_data[3] or "",
                    "license_no": driver_data[4] or "",
                    "vehicle_no": driver_data[5] or ""
                }
            else:
                data = {"name": "", "email": "", "phone": "", "license_no": "", "vehicle_no": ""}
        else:
            if isinstance(self.user, dict):
                data = {"name": self.user.get("name") or "", "email": self.user.get("email") or "",
                       "username": self.user.get("username") or "", "phone": self.user.get("phone") or "",
                       "address": self.user.get("address") or ""}
            else:
                data = {"name": self.user[1] if len(self.user) > 1 else "", "email": self.user[2] if len(self.user) > 2 else "",
                       "username": self.user[3] if len(self.user) > 3 else "", "phone": self.user[7] if len(self.user) > 7 else "",
                       "address": self.user[6] if len(self.user) > 6 else ""}

        for key, entry in self.entries.items():
            entry.delete(0, tk.END)
            entry.insert(0, data.get(key) or "")

    def update_profile(self):
        data = {k: e.get().strip() for k, e in self.entries.items()}
        try:
            user_id = self.user["id"] if isinstance(self.user, dict) else self.user[0]
            if self.dashboard_type in ("customer", "admin"):
                UserModel.update_user(user_id=user_id, name=data["name"], email=data["email"],
                                     username=data["username"], address=data.get("address", ""), phone=data["phone"])
                if isinstance(self.user, dict):
                    self.user.update({"name": data["name"], "email": data["email"], "username": data["username"],
                                     "phone": data["phone"], "address": data.get("address", "")})
            elif self.dashboard_type == "driver":
                DriverModel.update_driver_full_profile(driver_id=user_id, name=data["name"], email=data["email"], 
                                                       phone=data["phone"], license_no=data["license_no"], 
                                                       vehicle_no=data["vehicle_no"])
                if isinstance(self.user, dict):
                    self.user.update({"name": data["name"], "email": data["email"], "phone": data["phone"]})
            messagebox.showinfo("Success", "🎉 Profile updated!")
        except Exception as e:
            messagebox.showerror("Error", f"Update failed: {e}")

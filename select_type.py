import tkinter as tk
from tkinter import ttk

class SelectPage:
    def __init__(self, root):
        self.root = root
        self.resize_after_id = None

        for w in self.root.winfo_children():
            w.destroy()

        self.root.configure(bg="#1e3a5f")

        main = tk.Frame(self.root, bg="#1e3a5f")
        main.pack(fill="both", expand=True)

        # Header
        header = tk.Frame(main, bg="#1e3a5f", height=100)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        tk.Label(header, text="🚕 Taxi Booking System", font=("Segoe UI Bold", 32),
                bg="#1e3a5f", fg="#f59e0b").pack(pady=25)

        tk.Frame(main, bg="#f59e0b", height=3).pack(fill="x")

        # Card
        card = tk.Frame(main, bg="#ffffff", padx=50, pady=40)
        card.place(relx=0.5, rely=0.55, anchor="center")

        tk.Label(card, text="Welcome!", font=("Segoe UI Bold", 22),
                bg="#ffffff", fg="#1e3a5f").pack(pady=(0, 5))

        tk.Label(card, text="Select your role to continue", font=("Segoe UI", 12),
                bg="#ffffff", fg="#6b7280").pack(pady=(0, 25))

        def create_btn(parent, text, cmd):
            btn = tk.Button(parent, text=text, font=("Segoe UI Bold", 12), bg="#1e3a5f", fg="#ffffff",
                          activebackground="#f59e0b", activeforeground="#ffffff", relief="flat",
                          cursor="hand2", width=22, pady=10, command=cmd)
            btn.pack(pady=8)
            btn.bind("<Enter>", lambda e: btn.config(bg="#f59e0b"))
            btn.bind("<Leave>", lambda e: btn.config(bg="#1e3a5f"))
            return btn

        create_btn(card, "👤 Customer", lambda: self.open_login("customer"))
        create_btn(card, "🚗 Driver", lambda: self.open_login("driver"))
        create_btn(card, "⚙️ Admin", lambda: self.open_login("admin"))

    def open_login(self, role):
        if self.resize_after_id:
            self.root.after_cancel(self.resize_after_id)
            self.resize_after_id = None
        self.root.unbind("<Configure>")
        from login import LoginPage
        for w in self.root.winfo_children():
            w.destroy()
        LoginPage(self.root, role=role)

    def resize_bg(self, event):
        pass

    def update_background(self):
        pass

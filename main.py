import tkinter as tk 
from database import init_db
from select_type import SelectPage

class Main:
    def __init__(self):
        init_db()

        self.root = tk.Tk()
        self.root.title("Taxi Booking System")
        self.root.geometry("900x600")   
        self.root.resizable(True, True) 

        SelectPage(self.root)
        self.root.mainloop()

if __name__ == "__main__":
    Main()

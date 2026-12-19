import tkinter as tk
import traceback
import sys
import os
import threading
import time
from splash import SplashPage
from login import LoginPage
from yearsel import YearSelectionPage  # ✅ IMPORT YEAR SELECTION PAGE
from userinter import UserPage
from userinter1 import UserPage1  # ✅ IMPORT FIRST YEAR USER PAGE
from userinter2 import UserPage2  # ✅ IMPORT SECOND YEAR USER PAGE
from datacsv import DataCSVPage
from datacsv1 import DataCSVPage1  # ✅ IMPORT FIRST YEAR DATA CSV PAGE
from datacsv2 import DataCSVPage2  # ✅ IMPORT SECOND YEAR DATA CSV PAGE
from seatallocate import SeatAllocate
from hall import HallPage

# ✅ IMPORT FLASK BACKEND
from seatallocate import run_flask_backend


def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


class MainApp(tk.Tk):
    def __init__(self):
        super().__init__()
        
        # SET WINDOW ICON
        try:
            if sys.platform.startswith('win'):
                icon_path = resource_path("logo.ico")
                self.iconbitmap(icon_path)
            else:
                icon_path = resource_path("logo.png")
                self.app_icon = tk.PhotoImage(file=icon_path)
                self.iconphoto(True, self.app_icon)
        except Exception as e:
            print(f"Icon loading failed: {e}")
        
        self.title("Exam Hall Seating Arrangement System")
        self.geometry("1200x750")  # ✅ INCREASED SIZE FOR YEAR SELECTION PAGE
        
        # ✅ START FLASK BACKEND IN SEPARATE THREAD
        print("🚀 Starting Flask backend server...")
        backend_thread = threading.Thread(target=run_flask_backend, daemon=True)
        backend_thread.start()
        print("✅ Flask backend started on http://localhost:5000")
        
        # Give backend time to initialize
        time.sleep(1.5)
        
        container = tk.Frame(self)
        container.pack(fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)
        
        self.frames = {}
        
        # ✅ UPDATED PAGE ORDER - NOW INCLUDES ALL YEAR PAGES
        pages = [
            ("SplashPage", SplashPage),
            ("LoginPage", LoginPage),
            ("YearSelectionPage", YearSelectionPage),  # ✅ ADDED YEAR SELECTION
            ("UserPage", UserPage),  # Third Year
            ("UserPage1", UserPage1),  # ✅ ADDED FIRST YEAR USER PAGE
            ("UserPage2", UserPage2),  # ✅ ADDED SECOND YEAR USER PAGE
            ("DataCSVPage", DataCSVPage),  # Third Year
            ("DataCSVPage1", DataCSVPage1),  # ✅ ADDED FIRST YEAR DATA CSV PAGE
            ("DataCSVPage2", DataCSVPage2),  # ✅ ADDED SECOND YEAR DATA CSV PAGE
            ("HallPage", HallPage),
            ("SeatAllocate", SeatAllocate),
        ]
        
        for page_name, PageClass in pages:
            try:
                frame = PageClass(container, self)
                self.frames[page_name] = frame
                frame.grid(row=0, column=0, sticky="nsew")
            except Exception:
                print(f"Error loading {page_name}:")
                traceback.print_exc()
        
        # ✅ ALWAYS START WITH SPLASH PAGE
        self.show_frame("SplashPage")
        
        # ✅ START SPLASH ANIMATION AFTER UI IS READY
        self.after(100, self.start_splash)
        
        # ✅ RESET TO SPLASH ON WINDOW CLOSE/REOPEN
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def start_splash(self):
        if "SplashPage" in self.frames:
            self.frames["SplashPage"].start_splash()
    
    def show_frame(self, name):
        if name in self.frames:
            self.frames[name].tkraise()
        else:
            print(f"Warning: Frame '{name}' not found!")
    
    def on_closing(self):
        """Reset to splash page before closing"""
        self.show_frame("SplashPage")
        self.destroy()


if __name__ == "__main__":
    print("=" * 60)
    print("EXHASEAR - Exam Hall Seating Arrangement System")
    print("=" * 60)
    print("\n📋 Navigation Flow:")
    print("   1. Splash Screen")
    print("   2. Login Page")
    print("   3. Year Selection Page")
    print("   4. User Interface (First, Second, or Third Year)")
    print("   5. Student Data Management (with Major/Minor subjects)")
    print("   6. Additional Pages (Hall, Seat Allocate)")
    print("\n🎓 Year-specific Features:")
    print("   • Third Year: Blue theme - subjects only")
    print("   • Second Year: Purple theme - major & minor subjects")
    print("   • First Year: Green theme - major & minor subjects")
    print("\n🚀 Starting application...\n")
    
    app = MainApp()
    app.mainloop()
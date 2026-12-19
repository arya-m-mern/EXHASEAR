import tkinter as tk
import traceback
import sys
import os
import threading
import time

from splash import SplashPage
from login import LoginPage
from userinter import UserPage
from datacsv import DataCSVPage
from hall import HallPage
# ✅ Don't import SeatAllocate here - import after backend starts


# ✅ REQUIRED FOR PYINSTALLER (DO NOT REMOVE)
def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS  # PyInstaller temp folder
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


# ✅ START FLASK BACKEND BEFORE GUI
def start_backend():
    """Start Flask backend in background thread"""
    try:
        from seatallocate import run_flask_backend
        print("🚀 Starting integrated Flask backend...")
        backend_thread = threading.Thread(target=run_flask_backend, daemon=True)
        backend_thread.start()
        time.sleep(2)  # Wait for backend to initialize
        print("✅ Backend started on http://localhost:5000")
    except Exception as e:
        print(f"⚠️ Backend startup error: {e}")


class MainApp(tk.Tk):
    def __init__(self):
        super().__init__()

        # ✅ SET WINDOW ICON (WORKS FOR BOTH .PY AND .EXE)
        try:
            if sys.platform.startswith('win'):
                # Windows uses .ico format
                icon_path = resource_path("logo.ico")
                self.iconbitmap(icon_path)
            else:
                # Linux/Mac use .png
                icon_path = resource_path("logo.png")
                self.app_icon = tk.PhotoImage(file=icon_path)
                self.iconphoto(True, self.app_icon)
        except Exception as e:
            print(f"Icon loading failed: {e}")

        self.title("Exam Hall Seating Arrangement System")
        self.geometry("900x650")

        container = tk.Frame(self)
        container.pack(fill="both", expand=True)

        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.frames = {}

        # ✅ Import SeatAllocate dynamically after backend starts
        from seatallocate import SeatAllocate

        pages = [
            ("SplashPage", SplashPage),
            ("LoginPage", LoginPage),
            ("UserPage", UserPage),
            ("DataCSVPage", DataCSVPage),
            ("HallPage", HallPage),
            ("SeatAllocate", SeatAllocate),  # ✅ Import after backend starts
        ]

        for page_name, PageClass in pages:
            try:
                frame = PageClass(container, self)
                self.frames[page_name] = frame
                frame.grid(row=0, column=0, sticky="nsew")
            except Exception:
                traceback.print_exc()

        # ✅ ALWAYS START WITH SPLASH PAGE
        self.show_frame("SplashPage")
        
        # ✅ START SPLASH ANIMATION AFTER UI IS READY
        self.after(100, self.start_splash)
        
        # ✅ RESET TO SPLASH ON WINDOW CLOSE
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

    def start_splash(self):
        if "SplashPage" in self.frames:
            self.frames["SplashPage"].start_splash()

    def show_frame(self, name):
        if name in self.frames:
            self.frames[name].tkraise()
    
    def on_closing(self):
        """Clean up and close application"""
        try:
            # Reset to splash page before closing
            self.show_frame("SplashPage")
        except:
            pass
        finally:
            self.destroy()


if __name__ == "__main__":
    # ✅ START BACKEND FIRST
    start_backend()
    
    # ✅ THEN START GUI
    # Import SeatAllocate AFTER backend starts
    from seatallocate import SeatAllocate
    
    app = MainApp()
    app.mainloop()
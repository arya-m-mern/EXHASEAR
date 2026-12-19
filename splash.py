import tkinter as tk
import os
import sys


def resource_path(relative_path):
    """Get absolute path to resource for PyInstaller"""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


class SplashPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.transition_done = False

        # Dark background
        self.configure(bg="#0f172a")

        # ✅ RESET STATE ON INIT
        self.animate_count = 0
        self.countdown = 3

        # Center everything
        center_frame = tk.Frame(self, bg="#0f172a")
        center_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        # =========================
        # APP LOGO IMAGE
        # =========================
        try:
            logo_path = resource_path("logo.png")
            self.logo_img = tk.PhotoImage(file=logo_path)

            tk.Label(
                center_frame,
                image=self.logo_img,
                bg="#0f172a"
            ).pack(pady=(0, 10))
        except Exception as e:
            print(f"Logo image not found: {e}")

        # =========================
        # APP ICON (EMOJI)
        # =========================
        tk.Label(
            center_frame,
            text="🎓",
            font=("Arial", 80),
            bg="#0f172a",
            fg="#3b82f6"
        ).pack(pady=(0, 20))

        # Title
        tk.Label(
            center_frame,
            text="EXHASEAR",
            font=("Arial", 28, "bold"),
            bg="#0f172a",
            fg="white"
        ).pack(pady=(0, 10))

        # Version
        tk.Label(
            center_frame,
            text="Version 1.0",
            font=("Arial", 12),
            bg="#0f172a",
            fg="#64748b"
        ).pack(pady=(0, 30))

        # Loading indicator
        self.status_label = tk.Label(
            center_frame,
            text="Loading",
            font=("Arial", 14),
            bg="#0f172a",
            fg="#3b82f6"
        )
        self.status_label.pack(pady=20)

        # Progress counter
        self.countdown_label = tk.Label(
            center_frame,
            text="",
            font=("Arial", 10),
            bg="#0f172a",
            fg="#64748b"
        )
        self.countdown_label.pack(pady=10)

    def start_splash(self):
        """Call this method to start the splash screen animations"""
        # ✅ RESET STATE WHEN SPLASH STARTS
        self.transition_done = False
        self.animate_count = 0
        self.countdown = 3
        
        print("Splash screen started")
        self.animate_loading()
        self.countdown_timer()

    def animate_loading(self):
        """Animate loading dots"""
        if self.transition_done:
            return

        dots = "." * ((self.animate_count % 4))
        self.status_label.config(text=f"Loading{dots}")
        self.animate_count += 1
        self.after(300, self.animate_loading)

    def countdown_timer(self):
        """Show countdown"""
        if self.countdown > 0:
            self.countdown_label.config(text=f"Starting in {self.countdown}s")
            self.countdown -= 1
            self.after(1000, self.countdown_timer)
        else:
            self.navigate_to_login_page()

    def navigate_to_login_page(self):
        """Navigate to LoginPage"""
        if not self.transition_done:
            self.transition_done = True
            print("Transitioning to LoginPage...")
            self.controller.show_frame("LoginPage")
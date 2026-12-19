import tkinter as tk
from tkinter import messagebox
import math


class YearSelectionPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        # Premium color scheme
        self.bg_gradient_top = "#0f172a"
        self.bg_gradient_bottom = "#1e1b4b"
        self.card_bg = "#1e293b"
        self.accent_color = "#6366f1"
        self.accent_hover = "#4f46e5"
        self.accent_light = "#818cf8"
        self.accent_third = "#8b5cf6"
        self.accent_second = "#3b82f6"
        self.accent_first = "#10b981"
        self.text_light = "#94a3b8"
        self.border_color = "#475569"

        self.configure(bg=self.bg_gradient_top)

        # Animation variables
        self.animation_angle = 0
        self.pulse_value = 0
        self.wave_offset = 0

        # Create animated background
        self.create_animated_background()
        self.create_widgets()
        
        # Start animation
        self.animate_background()

    def create_animated_background(self):
        """Create attractive animated background with motion effects"""
        self.canvas = tk.Canvas(self, bg=self.bg_gradient_top, highlightthickness=0)
        self.canvas.place(x=0, y=0, relwidth=1, relheight=1)
        
        # Create gradient background layers
        self.canvas.create_rectangle(0, 0, 1200, 800, fill="#0f172a", outline="")
        
        # Animated gradient circles (will pulse)
        self.circle1 = self.canvas.create_oval(600, -150, 1200, 450, fill="#1e1b4b", outline="", stipple="gray50")
        self.circle2 = self.canvas.create_oval(650, -100, 1150, 400, fill="#312e81", outline="", stipple="gray25")
        self.circle3 = self.canvas.create_oval(-200, 400, 400, 1000, fill="#1e1b4b", outline="", stipple="gray50")
        
        # Floating particles/stars
        self.particles = []
        for i in range(30):
            x = (i * 40) % 1200
            y = (i * 60) % 800
            size = 2 + (i % 4)
            particle = self.canvas.create_oval(x, y, x+size, y+size, fill="#818cf8", outline="")
            self.particles.append({'id': particle, 'x': x, 'y': y, 'speed': 0.3 + (i % 3) * 0.2})
        
        # Diagonal animated lines (gradient effect)
        self.diagonal_lines = []
        for i in range(0, 500, 60):
            line = self.canvas.create_line(
                -100 + i, 400, 
                250 + i, 850, 
                fill="#1e1b4b", 
                width=40, 
                smooth=True
            )
            self.diagonal_lines.append({'id': line, 'offset': i})
        
        # Glowing rings (will rotate)
        self.ring1 = self.canvas.create_oval(80, 480, 200, 600, fill="", outline="#4f46e5", width=4)
        self.ring2 = self.canvas.create_oval(90, 490, 190, 590, fill="", outline="#312e81", width=2)
        self.ring3 = self.canvas.create_oval(100, 500, 180, 580, fill="", outline="#1e1b4b", width=2)
        
        # Animated wave pattern at bottom
        self.wave_points = []
        for i in range(0, 1200, 20):
            self.wave_points.extend([i, 650 + math.sin(i * 0.02) * 30])
        self.wave_points.extend([1200, 800, 0, 800])
        self.wave = self.canvas.create_polygon(self.wave_points, fill="#1e1b4b", outline="", smooth=True)
        
        # Hexagon pattern (top right)
        self.hexagons = []
        for row in range(3):
            for col in range(3):
                x = 800 + col * 80 + (row % 2) * 40
                y = 100 + row * 70
                hex_points = self.create_hexagon_points(x, y, 25)
                hexagon = self.canvas.create_polygon(hex_points, fill="", outline="#1e1b4b", width=2)
                self.hexagons.append({'id': hexagon, 'x': x, 'y': y})
        
        # Gradient orbs (will pulse)
        self.orb1 = self.canvas.create_oval(900, 500, 1000, 600, fill="#1e1b4b", outline="#312e81", width=2, stipple="gray25")
        self.orb2 = self.canvas.create_oval(200, 150, 280, 230, fill="#1e1b4b", outline="#312e81", width=2, stipple="gray25")
        
        # Connecting dots pattern
        self.dots = []
        for x in range(50, 350, 50):
            for y in range(50, 350, 50):
                dot = self.canvas.create_oval(x-3, y-3, x+3, y+3, fill="#1e1b4b", outline="")
                self.dots.append({'id': dot, 'x': x, 'y': y})

    def create_hexagon_points(self, x, y, size):
        """Create hexagon points for polygon"""
        points = []
        for i in range(6):
            angle = math.pi / 3 * i
            points.extend([
                x + size * math.cos(angle),
                y + size * math.sin(angle)
            ])
        return points

    def animate_background(self):
        """Animate background elements for motion effect"""
        self.animation_angle += 0.02
        self.pulse_value = math.sin(self.animation_angle) * 10
        self.wave_offset += 0.05
        
        # Animate particles (floating up)
        for particle in self.particles:
            particle['y'] -= particle['speed']
            if particle['y'] < -10:
                particle['y'] = 810
            self.canvas.coords(
                particle['id'],
                particle['x'], particle['y'],
                particle['x'] + 3, particle['y'] + 3
            )
            # Add slight pulsing opacity effect
            if self.animation_angle % 3.14 < 0.1:
                current_color = "#818cf8" if int(self.animation_angle) % 2 == 0 else "#4f46e5"
                self.canvas.itemconfig(particle['id'], fill=current_color)
        
        # Pulse the large circles
        scale = 1 + self.pulse_value * 0.01
        self.canvas.coords(self.circle1, 600-self.pulse_value*2, -150-self.pulse_value, 
                          1200+self.pulse_value*2, 450+self.pulse_value)
        
        # Animate wave
        new_wave_points = []
        for i in range(0, 1200, 20):
            new_wave_points.extend([
                i, 
                650 + math.sin(i * 0.02 + self.wave_offset) * 30
            ])
        new_wave_points.extend([1200, 800, 0, 800])
        self.canvas.coords(self.wave, *new_wave_points)
        
        # Rotate hexagons
        rotation_speed = self.animation_angle * 0.5
        for hex_data in self.hexagons:
            new_points = self.create_hexagon_points(
                hex_data['x'], 
                hex_data['y'], 
                25 + math.sin(rotation_speed) * 2
            )
            self.canvas.coords(hex_data['id'], *new_points)
        
        # Pulse orbs
        orb_pulse = math.sin(self.animation_angle * 2) * 5
        self.canvas.coords(self.orb1, 900-orb_pulse, 500-orb_pulse, 1000+orb_pulse, 600+orb_pulse)
        self.canvas.coords(self.orb2, 200-orb_pulse, 150-orb_pulse, 280+orb_pulse, 230+orb_pulse)
        
        # Animate diagonal lines (subtle movement)
        for i, line_data in enumerate(self.diagonal_lines):
            offset = math.sin(self.animation_angle + i * 0.5) * 10
            base_offset = line_data['offset']
            self.canvas.coords(
                line_data['id'],
                -100 + base_offset + offset, 400,
                250 + base_offset + offset, 850
            )
        
        # Animate dots (subtle pulse)
        dot_pulse = abs(math.sin(self.animation_angle * 1.5)) * 2
        for dot_data in self.dots:
            self.canvas.coords(
                dot_data['id'],
                dot_data['x'] - 3 - dot_pulse/2,
                dot_data['y'] - 3 - dot_pulse/2,
                dot_data['x'] + 3 + dot_pulse/2,
                dot_data['y'] + 3 + dot_pulse/2
            )
        
        # Continue animation
        self.after(30, self.animate_background)

    def create_widgets(self):
        # Main container
        main_container = tk.Frame(self, bg=self.bg_gradient_top)
        main_container.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        main_container.lift()

        # Top section with logo and branding
        top_section = tk.Frame(main_container, bg=self.bg_gradient_top)
        top_section.pack(pady=(0, 40))

        # Animated logo container
        logo_outer = tk.Frame(top_section, bg=self.accent_light, width=100, height=100)
        logo_outer.pack()
        logo_outer.pack_propagate(False)
        
        logo_inner = tk.Frame(logo_outer, bg=self.accent_color, width=95, height=95)
        logo_inner.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        logo_inner.pack_propagate(False)
        
        tk.Label(
            logo_inner,
            text="🎓",
            font=("Arial", 52),
            bg=self.accent_color,
            fg="white"
        ).place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        # App name with modern styling
        tk.Label(
            top_section,
            text="SELECT YOUR YEAR",
            font=("Helvetica", 38, "bold"),
            bg=self.bg_gradient_top,
            fg="white"
        ).pack(pady=(30, 10))

        # Premium tagline
        tk.Label(
            top_section,
            text="✨ Choose your academic year to continue ✨",
            font=("Helvetica", 14, "italic"),
            bg=self.bg_gradient_top,
            fg=self.accent_light
        ).pack()

        # Year buttons container
        buttons_container = tk.Frame(main_container, bg=self.bg_gradient_top)
        buttons_container.pack(pady=(20, 0))

        # Year configurations - COLORS EXCHANGED BETWEEN THIRD AND SECOND YEAR
        years_config = [
            {
                "text": "THIRD YEAR",
                "emoji": "🥇",
                "color": self.accent_second,  # Blue
                "hover": "#2563eb",
                "gradient": "#60a5fa",
                "description": "Advanced Studies",
                "page": "UserPage"
            },
            {
                "text": "SECOND YEAR",
                "emoji": "🥈",
                "color": self.accent_third,  # Purple
                "hover": "#7c3aed",
                "gradient": "#a78bfa",
                "description": "Intermediate Level",
                "page": "UserPage2"
            },
            {
                "text": "FIRST YEAR",
                "emoji": "🥉",
                "color": self.accent_first,  # Green
                "hover": "#059669",
                "gradient": "#34d399",
                "description": "Foundation Year",
                "page": "UserPage1"
            }
        ]

        for config in years_config:
            self.create_year_button(buttons_container, config)

        # Premium footer with logout option
        footer_frame = tk.Frame(main_container, bg=self.bg_gradient_top)
        footer_frame.pack(pady=(50, 0))

        # Info badge
        info_frame = tk.Frame(footer_frame, bg="#1e293b", highlightbackground=self.accent_color, highlightthickness=1)
        info_frame.pack()

        tk.Label(
            info_frame,
            text="💡  Select your year to access personalized dashboard",
            font=("Helvetica", 10, "bold"),
            bg="#1e293b",
            fg=self.accent_light,
            padx=25,
            pady=10
        ).pack()

        # Logout button
        logout_btn = tk.Button(
            footer_frame,
            text="← BACK TO LOGIN",
            font=("Helvetica", 10, "bold"),
            bg=self.bg_gradient_top,
            fg=self.text_light,
            relief=tk.FLAT,
            bd=0,
            cursor="hand2",
            activebackground=self.bg_gradient_top,
            activeforeground="white",
            command=self.go_back_to_login
        )
        logout_btn.pack(pady=(20, 0))

        # Hover effect for logout
        logout_btn.bind("<Enter>", lambda e: logout_btn.config(fg="white"))
        logout_btn.bind("<Leave>", lambda e: logout_btn.config(fg=self.text_light))

    def create_year_button(self, parent, config):
        """Create premium year selection button with gradient and animation"""
        # Outer shadow layer (bottom)
        shadow_layer = tk.Frame(parent, bg="#0a0a1a", width=560, height=150)
        shadow_layer.pack(pady=20)
        shadow_layer.pack_propagate(False)

        # Middle shadow layer
        shadow_middle = tk.Frame(shadow_layer, bg="#131320", width=550, height=140)
        shadow_middle.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        shadow_middle.pack_propagate(False)

        # Main button card
        button_card = tk.Frame(
            shadow_middle, 
            bg=self.card_bg, 
            highlightbackground=config["color"],
            highlightthickness=3,
            width=540, 
            height=130
        )
        button_card.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        button_card.pack_propagate(False)

        # Content container
        content_frame = tk.Frame(button_card, bg=self.card_bg)
        content_frame.pack(expand=True, fill=tk.BOTH, padx=30, pady=20)

        # Left section with emoji
        left_section = tk.Frame(content_frame, bg=self.card_bg)
        left_section.pack(side=tk.LEFT, fill=tk.Y)

        # Emoji background circle
        emoji_bg = tk.Frame(left_section, bg=config["color"], width=80, height=80)
        emoji_bg.pack()
        emoji_bg.pack_propagate(False)

        emoji_inner = tk.Frame(emoji_bg, bg=config["gradient"], width=75, height=75)
        emoji_inner.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        emoji_inner.pack_propagate(False)

        tk.Label(
            emoji_inner,
            text=config["emoji"],
            font=("Arial", 42),
            bg=config["gradient"],
            fg="white"
        ).place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        # Middle section with text
        middle_section = tk.Frame(content_frame, bg=self.card_bg)
        middle_section.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=30)

        tk.Label(
            middle_section,
            text=config["text"],
            font=("Helvetica", 24, "bold"),
            bg=self.card_bg,
            fg="white",
            anchor=tk.W
        ).pack(anchor=tk.W, pady=(10, 5))

        tk.Label(
            middle_section,
            text=config["description"],
            font=("Helvetica", 12),
            bg=self.card_bg,
            fg=self.text_light,
            anchor=tk.W
        ).pack(anchor=tk.W)

        # Right section with arrow
        right_section = tk.Frame(content_frame, bg=self.card_bg)
        right_section.pack(side=tk.RIGHT, fill=tk.Y)

        arrow_container = tk.Frame(right_section, bg=config["color"], width=60, height=60)
        arrow_container.pack(pady=10)
        arrow_container.pack_propagate(False)

        tk.Label(
            arrow_container,
            text="→",
            font=("Arial", 32, "bold"),
            bg=config["color"],
            fg="white"
        ).place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        # Click binding for all widgets
        def on_click(event):
            self.controller.show_frame(config["page"])

        for widget in [button_card, content_frame, left_section, middle_section, 
                      right_section, emoji_bg, emoji_inner, arrow_container]:
            widget.bind("<Button-1>", on_click)
            widget.config(cursor="hand2")

        # Hover effects
        def on_enter(event):
            button_card.config(
                highlightbackground=config["hover"],
                highlightthickness=4
            )
            arrow_container.config(bg=config["hover"])

        def on_leave(event):
            button_card.config(
                highlightbackground=config["color"],
                highlightthickness=3
            )
            arrow_container.config(bg=config["color"])

        for widget in [button_card, content_frame, left_section, middle_section, 
                      right_section, emoji_bg, emoji_inner, arrow_container]:
            widget.bind("<Enter>", on_enter)
            widget.bind("<Leave>", on_leave)

    def go_back_to_login(self):
        """Navigate back to login page"""
        self.controller.show_frame("LoginPage")
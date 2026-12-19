import tkinter as tk
from tkinter import messagebox


class UserPage2(tk.Frame):

    def __init__(self, parent, controller):
        super().__init__(parent)

        self.controller = controller

        # Color scheme - Purple/Violet theme for Second Year
        self.bg_color = "#8b5cf6"
        self.primary_color = "#6b21a8"
        self.secondary_color = "#7c3aed"
        self.accent_color = "#a78bfa"
        self.text_color = "#1f2937"

        self.configure(bg=self.bg_color)

        self.create_widgets()

    def create_widgets(self):
        # Header
        header_frame = tk.Frame(self, bg=self.primary_color, height=120)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)

        tk.Label(
            header_frame,
            text="Exam Hall Seating\nArrangement System",
            font=("Helvetica", 28, "bold"),
            bg=self.primary_color,
            fg="white",
            justify=tk.CENTER
        ).pack(pady=20)

        tk.Label(
            header_frame,
            text="Second Year - Manage your exam seating efficiently",
            font=("Helvetica", 12),
            bg=self.primary_color,
            fg="#f3e8ff"
        ).pack()

        # Content
        content_frame = tk.Frame(self, bg=self.bg_color)
        content_frame.pack(expand=True, fill=tk.BOTH, pady=40)

        button_container = tk.Frame(content_frame, bg=self.bg_color)
        button_container.place(relx=0.5, rely=0.4, anchor=tk.CENTER)

        # Main menu buttons for Second Year
        buttons_config = [
            {
                "text": "📊 STUDENT DETAILS",
                "description": "Upload and manage second year student data",
                "page": "DataCSVPage2"
            },
            {
                "text": "🏛️ HALL CONFIGURATION",
                "description": "Configure hall layouts and capacity",
                "page": "HallPage"
            },
            {
                "text": "📋 SEATS ALLOCATION",
                "description": "Set exam type and allocate seats",
                "page": "SeatAllocate"
            }
        ]

        for config in buttons_config:
            self.create_menu_button(button_container, config)

        # ✨ UNIQUE YEAR SELECTION BUTTON - Placed at bottom
        self.create_year_selection_button()

        # Footer
        footer = tk.Label(
            self,
            text="© 2026 Exam Seating System | Version 1.0 | Second Year",
            font=("Helvetica", 9),
            bg=self.bg_color,
            fg="#ddd6fe"
        )
        footer.pack(side=tk.BOTTOM, pady=10)

    def create_menu_button(self, parent, config):
        btn_frame = tk.Frame(parent, bg=self.bg_color)
        btn_frame.pack(pady=15)

        shadow = tk.Frame(btn_frame, bg="#c4b5fd", width=420, height=92)
        shadow.pack()
        shadow.pack_propagate(False)

        main = tk.Frame(shadow, bg="white", width=416, height=88)
        main.place(x=2, y=2)
        main.pack_propagate(False)

        stripe = tk.Frame(main, bg=self.accent_color, width=6)
        stripe.pack(side=tk.LEFT, fill=tk.Y)

        content = tk.Frame(main, bg="white")
        content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=20, pady=15)

        title = tk.Label(
            content,
            text=config["text"],
            font=("Helvetica", 16, "bold"),
            bg="white",
            fg=self.text_color
        )
        title.pack(anchor=tk.W)

        desc = tk.Label(
            content,
            text=config["description"],
            font=("Helvetica", 10),
            bg="white",
            fg="#6b7280"
        )
        desc.pack(anchor=tk.W, pady=(5, 0))

        arrow = tk.Label(
            main,
            text="→",
            font=("Helvetica", 24),
            bg="white",
            fg=self.accent_color
        )
        arrow.pack(side=tk.RIGHT, padx=15)

        # Modified click handler to show work in progress for specific buttons
        def on_button_click(event, page):
            if page == "HallPage" or page == "SeatAllocate":
                messagebox.showinfo("Work in Progress", "This feature is currently under development.")
            else:
                self.controller.show_frame(page)

        for widget in (main, content, title, desc, arrow):
            widget.bind(
                "<Button-1>",
                lambda e, p=config["page"]: on_button_click(e, p)
            )
            widget.config(cursor="hand2")

    def create_year_selection_button(self):
        """Create a unique, eye-catching Year Selection button at the bottom"""
        # Container frame positioned at bottom
        container = tk.Frame(self, bg=self.bg_color)
        container.pack(side=tk.BOTTOM, pady=(10, 60))

        # Outer glow effect (multiple shadow layers) - Different colors for Second Year
        glow_outer = tk.Frame(container, bg="#ec4899", width=510, height=85)
        glow_outer.pack()
        glow_outer.pack_propagate(False)

        glow_middle = tk.Frame(glow_outer, bg="#f472b6", width=505, height=80)
        glow_middle.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        glow_middle.pack_propagate(False)

        # Main gradient button card - Pink theme for second year
        main_button = tk.Frame(
            glow_middle,
            bg="#db2777",
            width=500,
            height=75,
            highlightbackground="#ffffff",
            highlightthickness=2
        )
        main_button.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        main_button.pack_propagate(False)

        # Inner gradient effect
        inner_gradient = tk.Frame(main_button, bg="#be185d", width=496, height=71)
        inner_gradient.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        inner_gradient.pack_propagate(False)

        # Content layout
        content_layout = tk.Frame(inner_gradient, bg="#be185d")
        content_layout.pack(expand=True, fill=tk.BOTH)

        # Left section with animated icon
        left_icon = tk.Frame(content_layout, bg="#be185d", width=100)
        left_icon.pack(side=tk.LEFT, fill=tk.Y)

        # Icon with circular background
        icon_circle = tk.Frame(left_icon, bg="#f472b6", width=55, height=55)
        icon_circle.pack(pady=10, padx=20)
        icon_circle.pack_propagate(False)

        icon_label = tk.Label(
            icon_circle,
            text="🎓",
            font=("Arial", 32),
            bg="#f472b6",
            fg="white"
        )
        icon_label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        # Center section with text
        center_text = tk.Frame(content_layout, bg="#be185d")
        center_text.pack(side=tk.LEFT, expand=True, fill=tk.BOTH, padx=10)

        title_label = tk.Label(
            center_text,
            text="✨ CHANGE YEAR SELECTION ✨",
            font=("Helvetica", 18, "bold"),
            bg="#be185d",
            fg="white"
        )
        title_label.pack(pady=(15, 2))

        subtitle_label = tk.Label(
            center_text,
            text="Switch between academic years",
            font=("Helvetica", 10, "italic"),
            bg="#be185d",
            fg="#fce7f3"
        )
        subtitle_label.pack()

        # Right section with pulsing arrow
        right_arrow = tk.Frame(content_layout, bg="#be185d", width=80)
        right_arrow.pack(side=tk.RIGHT, fill=tk.Y)

        arrow_bg = tk.Frame(right_arrow, bg="#ec4899", width=50, height=50)
        arrow_bg.pack(pady=12, padx=15)
        arrow_bg.pack_propagate(False)

        arrow_label = tk.Label(
            arrow_bg,
            text="⟫",
            font=("Arial", 28, "bold"),
            bg="#ec4899",
            fg="white"
        )
        arrow_label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        # Click binding for navigation
        def on_click(event):
            self.controller.show_frame("YearSelectionPage")

        clickable_widgets = [
            main_button, inner_gradient, content_layout, left_icon, 
            icon_circle, icon_label, center_text, title_label, 
            subtitle_label, right_arrow, arrow_bg, arrow_label
        ]

        for widget in clickable_widgets:
            widget.bind("<Button-1>", on_click)
            widget.config(cursor="hand2")

        # Hover animation effects
        def on_enter(event):
            main_button.config(highlightbackground="#fbbf24", highlightthickness=3)
            inner_gradient.config(bg="#db2777")
            content_layout.config(bg="#db2777")
            left_icon.config(bg="#db2777")
            center_text.config(bg="#db2777")
            right_arrow.config(bg="#db2777")
            title_label.config(bg="#db2777", fg="#fef08a")
            subtitle_label.config(bg="#db2777", fg="#fef3c7")
            icon_label.config(bg="#fbcfe8")
            icon_circle.config(bg="#fbcfe8")
            arrow_bg.config(bg="#f472b6")
            arrow_label.config(bg="#f472b6", text="⟫⟫")

        def on_leave(event):
            main_button.config(highlightbackground="#ffffff", highlightthickness=2)
            inner_gradient.config(bg="#be185d")
            content_layout.config(bg="#be185d")
            left_icon.config(bg="#be185d")
            center_text.config(bg="#be185d")
            right_arrow.config(bg="#be185d")
            title_label.config(bg="#be185d", fg="white")
            subtitle_label.config(bg="#be185d", fg="#fce7f3")
            icon_label.config(bg="#f472b6")
            icon_circle.config(bg="#f472b6")
            arrow_bg.config(bg="#ec4899")
            arrow_label.config(bg="#ec4899", text="⟫")

        for widget in clickable_widgets:
            widget.bind("<Enter>", on_enter)
            widget.bind("<Leave>", on_leave)
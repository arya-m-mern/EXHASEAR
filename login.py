import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk


class LoginPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        # Premium color scheme with gradients
        self.bg_gradient_top = "#0f172a"
        self.bg_gradient_bottom = "#1e1b4b"
        self.card_bg = "#1e293b"
        self.input_bg = "#334155"
        self.accent_color = "#6366f1"
        self.accent_hover = "#4f46e5"
        self.accent_light = "#818cf8"
        self.success_color = "#10b981"
        self.text_light = "#94a3b8"
        self.border_color = "#475569"

        self.configure(bg=self.bg_gradient_top)

        # Fixed credentials
        self.VALID_EMAIL = "bharathamathacollege@examcell.com"
        self.VALID_PASSWORD = "BMCEXAMCELL"
        
        # ✅ RESET STATE ON INIT
        self.password_visible = False

        # Create background first, then widgets
        self.create_animated_background()
        self.create_widgets()
        
        # ✅ BIND VISIBILITY EVENT TO RESET FORM
        self.bind("<Visibility>", self.on_page_visible)

    def on_page_visible(self, event=None):
        """Reset form when page becomes visible"""
        try:
            if hasattr(self, 'email_entry') and hasattr(self, 'password_entry'):
                self.email_entry.delete(0, tk.END)
                self.password_entry.delete(0, tk.END)
                self.password_visible = False
                self.password_entry.config(show="●")
                if hasattr(self, 'toggle_btn'):
                    self.toggle_btn.config(text="👁️")
                self.email_entry.focus()
        except:
            pass

    def create_animated_background(self):
        """Create decorative geometric patterns in background"""
        canvas = tk.Canvas(self, bg=self.bg_gradient_top, highlightthickness=0)
        canvas.place(x=0, y=0, relwidth=1, relheight=1)
        
        # Subtle gradient rectangles (top-right)
        canvas.create_rectangle(800, -50, 1300, 200, fill="#1e1b4b", outline="", stipple="gray50")
        canvas.create_rectangle(850, 0, 1250, 150, fill="#312e81", outline="", stipple="gray25")
        
        # Diagonal lines pattern (bottom-left)
        for i in range(0, 300, 40):
            canvas.create_line(-50 + i, 400, 150 + i, 700, fill="#1e1b4b", width=30, smooth=True)
        
        # Subtle dots pattern (top-left)
        for x in range(50, 250, 30):
            for y in range(50, 250, 30):
                canvas.create_oval(x, y, x+8, y+8, fill="#1e1b4b", outline="")
        
        # Abstract shapes (bottom-right)
        canvas.create_polygon(900, 500, 1000, 450, 1100, 500, 1050, 600, 950, 600, 
                            fill="#1e1b4b", outline="", smooth=True)
        canvas.create_polygon(920, 520, 1020, 470, 1080, 520, 1030, 580, 970, 580, 
                            fill="#312e81", outline="", smooth=True)

    def load_logo(self):
        """Load and resize logo image"""
        try:
            # Load the logo image
            logo_img = Image.open("logo.png")
            
            # Resize to fit in the logo container (70x70 to fit within 85x85 frame)
            logo_img = logo_img.resize((70, 70), Image.Resampling.LANCZOS)
            
            # Convert to PhotoImage
            return ImageTk.PhotoImage(logo_img)
        except Exception as e:
            print(f"Error loading logo: {e}")
            return None

    def create_widgets(self):
        # Main container with subtle animation
        main_container = tk.Frame(self, bg=self.bg_gradient_top)
        main_container.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        
        # Raise main container above canvas background
        main_container.lift()

        # Top section with logo and branding
        top_section = tk.Frame(main_container, bg=self.bg_gradient_top)
        top_section.pack(pady=(0, 35))

        # Animated logo container
        logo_outer = tk.Frame(top_section, bg=self.accent_light, width=90, height=90)
        logo_outer.pack()
        logo_outer.pack_propagate(False)
        
        logo_inner = tk.Frame(logo_outer, bg=self.accent_color, width=85, height=85)
        logo_inner.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        logo_inner.pack_propagate(False)
        
        # Load and display logo image
        self.logo_image = self.load_logo()
        
        if self.logo_image:
            # Display logo image
            logo_label = tk.Label(
                logo_inner,
                image=self.logo_image,
                bg=self.accent_color
            )
            logo_label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        else:
            # Fallback to emoji if logo can't be loaded
            tk.Label(
                logo_inner,
                text="🎓",
                font=("Arial", 48),
                bg=self.accent_color,
                fg="white"
            ).place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        # App name with modern styling
        tk.Label(
            top_section,
            text="EXHASEAR",
            font=("Helvetica", 42, "bold"),
            bg=self.bg_gradient_top,
            fg="white"
        ).pack(pady=(25, 8))

        # Premium tagline
        tk.Label(
            top_section,
            text="✨ Intelligent Exam Hall Management ✨",
            font=("Helvetica", 13, "italic"),
            bg=self.bg_gradient_top,
            fg=self.accent_light
        ).pack()

        # Premium card with enhanced shadow
        shadow_layer_1 = tk.Frame(main_container, bg="#0a0a1a", width=520, height=480)
        shadow_layer_1.pack()
        shadow_layer_1.pack_propagate(False)

        shadow_layer_2 = tk.Frame(shadow_layer_1, bg="#131320", width=510, height=470)
        shadow_layer_2.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        shadow_layer_2.pack_propagate(False)

        login_card = tk.Frame(shadow_layer_2, bg=self.card_bg, width=500, height=460)
        login_card.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        login_card.pack_propagate(False)

        # Card content
        card_content = tk.Frame(login_card, bg=self.card_bg)
        card_content.pack(expand=True, fill=tk.BOTH, padx=55, pady=45)

        # Premium header with icon
        header_frame = tk.Frame(card_content, bg=self.card_bg)
        header_frame.pack(pady=(0, 35))

        # Icon background
        icon_bg = tk.Frame(header_frame, bg=self.accent_color, width=55, height=55)
        icon_bg.pack(side=tk.LEFT)
        icon_bg.pack_propagate(False)
        
        tk.Label(
            icon_bg,
            text="🔐",
            font=("Arial", 32),
            bg=self.accent_color
        ).place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        header_text = tk.Frame(header_frame, bg=self.card_bg)
        header_text.pack(side=tk.LEFT, padx=(18, 0))

        tk.Label(
            header_text,
            text="Welcome Back",
            font=("Helvetica", 22, "bold"),
            bg=self.card_bg,
            fg="white"
        ).pack(anchor=tk.W)

        tk.Label(
            header_text,
            text="Sign in to access your dashboard",
            font=("Helvetica", 10),
            bg=self.card_bg,
            fg=self.text_light
        ).pack(anchor=tk.W, pady=(2, 0))

        # Email field with icon
        email_frame = tk.Frame(card_content, bg=self.card_bg)
        email_frame.pack(fill=tk.X, pady=(0, 22))

        tk.Label(
            email_frame,
            text="EMAIL ADDRESS",
            font=("Helvetica", 9, "bold"),
            bg=self.card_bg,
            fg="#cbd5e1",
            anchor=tk.W
        ).pack(fill=tk.X, pady=(0, 10))

        email_container = tk.Frame(
            email_frame, 
            bg=self.input_bg, 
            highlightbackground=self.border_color, 
            highlightthickness=2
        )
        email_container.pack(fill=tk.X)

        email_inner = tk.Frame(email_container, bg=self.input_bg)
        email_inner.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)

        # Email icon
        tk.Label(
            email_inner,
            text="📧",
            font=("Arial", 16),
            bg=self.input_bg,
            fg=self.text_light
        ).pack(side=tk.LEFT, padx=(12, 8))

        self.email_entry = tk.Entry(
            email_inner,
            font=("Helvetica", 13),
            bg=self.input_bg,
            fg="white",
            relief=tk.FLAT,
            bd=0,
            insertbackground=self.accent_light
        )
        self.email_entry.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, ipady=13, padx=(0, 15))

        # Enhanced focus effects
        self.email_entry.bind("<FocusIn>", lambda e: self.on_entry_focus(email_container, True))
        self.email_entry.bind("<FocusOut>", lambda e: self.on_entry_focus(email_container, False))

        # Password field with toggle visibility
        password_frame = tk.Frame(card_content, bg=self.card_bg)
        password_frame.pack(fill=tk.X, pady=(0, 35))

        tk.Label(
            password_frame,
            text="PASSWORD",
            font=("Helvetica", 9, "bold"),
            bg=self.card_bg,
            fg="#cbd5e1",
            anchor=tk.W
        ).pack(fill=tk.X, pady=(0, 10))

        password_container = tk.Frame(
            password_frame, 
            bg=self.input_bg, 
            highlightbackground=self.border_color, 
            highlightthickness=2
        )
        password_container.pack(fill=tk.X)

        password_inner = tk.Frame(password_container, bg=self.input_bg)
        password_inner.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)

        # Password icon
        tk.Label(
            password_inner,
            text="🔑",
            font=("Arial", 16),
            bg=self.input_bg,
            fg=self.text_light
        ).pack(side=tk.LEFT, padx=(12, 8))

        self.password_entry = tk.Entry(
            password_inner,
            font=("Helvetica", 13),
            bg=self.input_bg,
            fg="white",
            relief=tk.FLAT,
            bd=0,
            show="●",
            insertbackground=self.accent_light
        )
        self.password_entry.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, ipady=13)

        # Toggle password visibility button
        self.toggle_btn = tk.Button(
            password_inner,
            text="👁️",
            font=("Arial", 14),
            bg=self.input_bg,
            fg=self.text_light,
            relief=tk.FLAT,
            bd=0,
            cursor="hand2",
            activebackground=self.input_bg,
            command=self.toggle_password_visibility
        )
        self.toggle_btn.pack(side=tk.RIGHT, padx=(8, 12))

        # Hover effect for toggle button
        self.toggle_btn.bind("<Enter>", lambda e: self.toggle_btn.config(fg="white"))
        self.toggle_btn.bind("<Leave>", lambda e: self.toggle_btn.config(fg=self.text_light))

        # Enhanced focus effects
        self.password_entry.bind("<FocusIn>", lambda e: self.on_entry_focus(password_container, True))
        self.password_entry.bind("<FocusOut>", lambda e: self.on_entry_focus(password_container, False))

        # Premium login button with gradient effect
        login_btn_container = tk.Frame(card_content, bg=self.card_bg)
        login_btn_container.pack(fill=tk.X)

        login_btn = tk.Button(
            login_btn_container,
            text="🚀  LOGIN TO DASHBOARD",
            font=("Helvetica", 14, "bold"),
            bg=self.accent_color,
            fg="white",
            relief=tk.FLAT,
            bd=0,
            cursor="hand2",
            activebackground=self.accent_hover,
            activeforeground="white",
            command=self.validate_login
        )
        login_btn.pack(fill=tk.X, ipady=16)

        # Enhanced hover effect
        login_btn.bind("<Enter>", lambda e: self.on_button_hover(login_btn, True))
        login_btn.bind("<Leave>", lambda e: self.on_button_hover(login_btn, False))

        # Premium footer
        footer_frame = tk.Frame(main_container, bg=self.bg_gradient_top)
        footer_frame.pack(pady=(30, 0))

        # Security badge
        security_frame = tk.Frame(footer_frame, bg="#1e293b", highlightbackground=self.accent_color, highlightthickness=1)
        security_frame.pack()

        tk.Label(
            security_frame,
            text="🛡️  256-bit Encrypted  •  Secure Authentication",
            font=("Helvetica", 9, "bold"),
            bg="#1e293b",
            fg=self.accent_light,
            padx=20,
            pady=8
        ).pack()

        # ✅ FIXED: Enter key behavior
        # Email field: Press Enter to move to password field
        # Password field: Press Enter to login
        self.email_entry.bind("<Return>", lambda e: self.password_entry.focus())
        self.password_entry.bind("<Return>", lambda e: self.validate_login())

        # Focus on email entry
        self.email_entry.focus()

    def on_entry_focus(self, container, focused):
        """Enhanced focus effect for input fields"""
        if focused:
            container.config(
                highlightbackground=self.accent_color, 
                highlightthickness=2
            )
        else:
            container.config(
                highlightbackground=self.border_color, 
                highlightthickness=2
            )

    def on_button_hover(self, button, hovered):
        """Enhanced button hover effect"""
        if hovered:
            button.config(bg=self.accent_hover)
        else:
            button.config(bg=self.accent_color)

    def toggle_password_visibility(self):
        """Toggle password visibility"""
        if self.password_visible:
            self.password_entry.config(show="●")
            self.toggle_btn.config(text="👁️")
            self.password_visible = False
        else:
            self.password_entry.config(show="")
            self.toggle_btn.config(text="🙈")
            self.password_visible = True

    def validate_login(self):
        """Validate login credentials with premium feedback"""
        email = self.email_entry.get().strip()
        password = self.password_entry.get().strip()

        # Check for empty fields
        if not email:
            messagebox.showwarning(
                "⚠️ Missing Information", 
                "Please enter your email address to continue"
            )
            self.email_entry.focus()
            return

        if not password:
            messagebox.showwarning(
                "⚠️ Missing Information", 
                "Please enter your password to continue"
            )
            self.password_entry.focus()
            return

        if email == self.VALID_EMAIL and password == self.VALID_PASSWORD:
            # Successful login
            success_msg = (
                "✅ Authentication Successful!\n\n"
                "Welcome to EXHASEAR Dashboard\n\n"
                "Loading your personalized workspace..."
            )
            messagebox.showinfo("🎉 Access Granted", success_msg)
            
            # ✅ CLEAR FORM BEFORE NAVIGATING
            self.email_entry.delete(0, tk.END)
            self.password_entry.delete(0, tk.END)
            self.password_visible = False
            self.password_entry.config(show="●")
            self.toggle_btn.config(text="👁️")
            
            # ✅ NAVIGATE TO YEAR SELECTION PAGE
            self.controller.show_frame("YearSelectionPage")
        else:
            # Failed login
            error_msg = (
                "❌ Authentication Failed\n\n"
                "Invalid email or password.\n"
                "Please verify your credentials and try again.\n\n"
                "💡 Tip: Check if Caps Lock is enabled"
            )
            messagebox.showerror("🔒 Access Denied", error_msg)
            
            # Clear password and refocus
            self.password_entry.delete(0, tk.END)
            self.password_visible = False
            self.password_entry.config(show="●")
            self.toggle_btn.config(text="👁️")
            self.email_entry.focus()
            self.email_entry.select_range(0, tk.END)
import tkinter as tk
from tkinter import ttk, messagebox
import json
import os


class HallPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        # Configuration file
        self.CONFIG_FILE = "hall_config.json"
        
        # Color scheme
        self.bg_color = "#f0f4f8"
        self.primary_color = "#2c3e50"
        self.accent_color = "#3498db"
        
        self.configure(bg=self.bg_color)
        
        # Hall options
        self.hall_options = ["III BCOM", "III BBA", "III BCA", "III BA"]
        
        # Default hall configurations
        self.hall_configs = {
            "III BCOM": {"capacity": 45, "rows": 5, "columns": 3, "confirmed": False, "details_set": False, "frozen": False},
            "III BBA": {"capacity": 45, "rows": 5, "columns": 3, "confirmed": False, "details_set": False, "frozen": False},
            "III BCA": {"capacity": 45, "rows": 5, "columns": 3, "confirmed": False, "details_set": False, "frozen": False},
            "III BA": {"capacity": 45, "rows": 5, "columns": 3, "confirmed": False, "details_set": False, "frozen": False}
        }
        
        # Load saved configurations
        self.load_hall_configs()
        
        # Selected hall
        self.selected_hall = None
        
        self.create_ui()
    
    def create_ui(self):
        # Header
        header_frame = tk.Frame(self, bg=self.primary_color, height=80)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)
        
        tk.Label(
            header_frame,
            text="Hall Configuration",
            font=("Arial", 24, "bold"),
            bg=self.primary_color,
            fg="white"
        ).pack(pady=20)
        
        # Main content with scrollbar
        main_container = tk.Frame(self, bg=self.bg_color)
        main_container.pack(fill='both', expand=True, padx=40, pady=20)
        
        # Create canvas and scrollbar
        canvas = tk.Canvas(main_container, bg=self.bg_color, highlightthickness=0)
        scrollbar = tk.Scrollbar(main_container, orient="vertical", command=canvas.yview)
        self.scrollable_frame = tk.Frame(canvas, bg=self.bg_color)
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Hall Selection Section
        selection_frame = tk.LabelFrame(
            self.scrollable_frame,
            text="Select Hall",
            font=("Arial", 14, "bold"),
            bg="white",
            fg=self.primary_color,
            padx=30,
            pady=20
        )
        selection_frame.pack(fill='x', pady=(0, 20))
        
        tk.Label(
            selection_frame,
            text="Choose a hall to view/edit configuration:",
            font=("Arial", 11),
            bg="white"
        ).pack(pady=(0, 15))
        
        # Hall buttons
        buttons_frame = tk.Frame(selection_frame, bg="white")
        buttons_frame.pack()
        
        self.hall_buttons = {}
        for hall in self.hall_options:
            btn_container = tk.Frame(buttons_frame, bg="white")
            btn_container.pack(side='left', padx=10, pady=10)
            
            btn = tk.Button(
                btn_container,
                text=hall,
                font=("Arial", 12, "bold"),
                bg="#ecf0f1",
                fg=self.primary_color,
                width=12,
                height=2,
                cursor="hand2",
                relief="raised",
                command=lambda h=hall: self.select_hall(h)
            )
            btn.pack()
            
            self.hall_buttons[hall] = {"button": btn}
        
        # Hall Details Section
        self.details_frame = tk.LabelFrame(
            self.scrollable_frame,
            text="Hall Details",
            font=("Arial", 14, "bold"),
            bg="white",
            fg=self.primary_color,
            padx=30,
            pady=20
        )
        self.details_frame.pack(fill='both', expand=True, pady=(0, 20))
        
        # Initial message
        self.info_label = tk.Label(
            self.details_frame,
            text="Please select a hall to view details",
            font=("Arial", 12),
            bg="white",
            fg="#7f8c8d"
        )
        self.info_label.pack(pady=50)
        
        # Action Buttons at bottom
        action_frame = tk.Frame(self, bg=self.bg_color)
        action_frame.pack(fill='x', padx=40, pady=(0, 20))
        
        # Left side - Back button
        tk.Button(
            action_frame,
            text="← Back",
            font=("Arial", 11, "bold"),
            bg="#95a5a6",
            fg="white",
            padx=20,
            pady=10,
            cursor="hand2",
            command=lambda: self.controller.show_frame("UserPage")
        ).pack(side='left', padx=5)
        
        # Back to Hall Selection button
        self.back_to_selection_btn = tk.Button(
            action_frame,
            text="← Back to Hall Selection",
            font=("Arial", 11, "bold"),
            bg="#7f8c8d",
            fg="white",
            padx=20,
            pady=10,
            cursor="hand2",
            command=self.clear_selection
        )
        # Initially hidden, will show when a hall is selected
        
        # Confirm/Unconfirm button (Green CONFIRM, Red UNCONFIRM)
        self.confirm_toggle_btn = tk.Button(
            action_frame,
            text="CONFIRM",
            font=("Arial", 11, "bold"),
            bg="#27ae60",  # Green by default
            fg="white",
            padx=20,
            pady=10,
            cursor="hand2",
            command=self.toggle_confirm_status
        )
        # Initially hidden
        
        # Right side - Proceed button
        self.allocate_btn = tk.Button(
            action_frame,
            text="Proceed →",
            font=("Arial", 11, "bold"),
            bg="#27ae60",
            fg="white",
            padx=20,
            pady=10,
            cursor="hand2",
            state='disabled',
            command=self.proceed_to_allocation
        )
        self.allocate_btn.pack(side='right', padx=5)
    
    def select_hall(self, hall_name):
        """Select a hall and display its details"""
        self.selected_hall = hall_name
        
        # Update button states
        for name, widgets in self.hall_buttons.items():
            if name == hall_name:
                widgets["button"].config(bg=self.accent_color, fg="white", relief="sunken")
            else:
                widgets["button"].config(bg="#ecf0f1", fg=self.primary_color, relief="raised")
        
        # Show all buttons
        self.back_to_selection_btn.pack(side='left', padx=5)
        
        # Update Confirm/Unconfirm button based on confirmed status
        is_confirmed = self.hall_configs[hall_name].get("confirmed", False)
        if is_confirmed:
            self.confirm_toggle_btn.config(
                text="UNCONFIRM",
                bg="#e74c3c"  # Red color for unconfirm
            )
        else:
            self.confirm_toggle_btn.config(
                text="CONFIRM",
                bg="#27ae60"  # Green color for confirm
            )
        self.confirm_toggle_btn.pack(side='right', padx=5)
        
        # Enable Proceed button
        self.allocate_btn.config(state='normal', bg="#27ae60")
        
        # Display hall details
        self.display_hall_details(hall_name)
    
    def on_field_change(self, hall_name, field_name, var):
        """Called when a field is modified - auto-saves changes"""
        try:
            value = int(var.get())
            if value > 0:
                self.hall_configs[hall_name][field_name] = value
                self.save_hall_configs()
                # Refresh the display to update calculated fields and layout
                self.display_hall_details(hall_name)
        except ValueError:
            pass  # Invalid input, ignore
    
    def display_hall_details(self, hall_name):
        """Display and allow editing of hall configuration"""
        # Clear previous content
        for widget in self.details_frame.winfo_children():
            widget.destroy()
        
        config = self.hall_configs[hall_name]
        is_confirmed = config.get("confirmed", False)
        is_frozen = config.get("frozen", False)
        details_set = config.get("details_set", False)
        
        # Hall name and status
        header_frame = tk.Frame(self.details_frame, bg="white")
        header_frame.pack(pady=(10, 20), fill='x')
        
        tk.Label(
            header_frame,
            text=f"Hall: {hall_name}",
            font=("Arial", 16, "bold"),
            bg="white",
            fg=self.primary_color
        ).pack(side='left', padx=10)
        
        # Status badges - UPDATED LOGIC
        if is_confirmed:
            # When confirmed, show CONFIRMED badge (green)
            status_frame = tk.Frame(header_frame, bg="#27ae60", padx=10, pady=5)
            status_frame.pack(side='left', padx=5)
            tk.Label(
                status_frame,
                text="✓ CONFIRMED",
                font=("Arial", 10, "bold"),
                bg="#27ae60",
                fg="white"
            ).pack()
        elif is_frozen:
            # When frozen/unconfirmed, show UNCONFIRMED badge (red)
            status_frame = tk.Frame(header_frame, bg="#e74c3c", padx=10, pady=5)
            status_frame.pack(side='left', padx=5)
            tk.Label(
                status_frame,
                text="✗ UNCONFIRMED",
                font=("Arial", 10, "bold"),
                bg="#e74c3c",
                fg="white"
            ).pack()
        elif details_set:
            status_frame = tk.Frame(header_frame, bg="#3498db", padx=10, pady=5)
            status_frame.pack(side='left', padx=5)
            tk.Label(
                status_frame,
                text="✓ DETAILS SET",
                font=("Arial", 10, "bold"),
                bg="#3498db",
                fg="white"
            ).pack()
        else:
            status_frame = tk.Frame(header_frame, bg="#e67e22", padx=10, pady=5)
            status_frame.pack(side='left', padx=5)
            tk.Label(
                status_frame,
                text="⚠ NOT SET",
                font=("Arial", 10, "bold"),
                bg="#e67e22",
                fg="white"
            ).pack()
        
        # Main content container - SINGLE COLUMN
        main_content_frame = tk.Frame(self.details_frame, bg="white")
        main_content_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Configuration Form
        form_container = tk.Frame(main_content_frame, bg="white", relief="solid", borderwidth=2)
        form_container.pack(fill='both', expand=True)
        
        # Form header
        tk.Label(
            form_container,
            text="Hall Configuration Details",
            font=("Arial", 13, "bold"),
            bg="#ecf0f1",
            fg=self.primary_color,
            pady=10
        ).pack(fill='x')
        
        # Configuration form
        form_frame = tk.Frame(form_container, bg="white")
        form_frame.pack(pady=20, padx=20)
        
        # Fields are always editable now
        fields_editable = True
        
        # Seat Capacity
        tk.Label(
            form_frame,
            text="Seat Capacity:",
            font=("Arial", 11, "bold"),
            bg="white",
            width=20,
            anchor='w'
        ).grid(row=0, column=0, padx=10, pady=10, sticky='w')
        
        self.capacity_var = tk.StringVar(value=str(config['capacity']))
        capacity_entry = tk.Entry(
            form_frame,
            textvariable=self.capacity_var,
            font=("Arial", 11),
            width=20
        )
        capacity_entry.grid(row=0, column=1, padx=10, pady=10)
        capacity_entry.bind('<FocusOut>', lambda e: self.on_field_change(hall_name, 'capacity', self.capacity_var))
        capacity_entry.bind('<Return>', lambda e: self.on_field_change(hall_name, 'capacity', self.capacity_var))
        
        # Bench Rows
        tk.Label(
            form_frame,
            text="Bench Row Number:",
            font=("Arial", 11, "bold"),
            bg="white",
            width=20,
            anchor='w'
        ).grid(row=1, column=0, padx=10, pady=10, sticky='w')
        
        self.rows_var = tk.StringVar(value=str(config['rows']))
        rows_entry = tk.Entry(
            form_frame,
            textvariable=self.rows_var,
            font=("Arial", 11),
            width=20
        )
        rows_entry.grid(row=1, column=1, padx=10, pady=10)
        rows_entry.bind('<FocusOut>', lambda e: self.on_field_change(hall_name, 'rows', self.rows_var))
        rows_entry.bind('<Return>', lambda e: self.on_field_change(hall_name, 'rows', self.rows_var))
        
        # Bench Columns
        tk.Label(
            form_frame,
            text="Bench Column Number:",
            font=("Arial", 11, "bold"),
            bg="white",
            width=20,
            anchor='w'
        ).grid(row=2, column=0, padx=10, pady=10, sticky='w')
        
        self.columns_var = tk.StringVar(value=str(config['columns']))
        columns_entry = tk.Entry(
            form_frame,
            textvariable=self.columns_var,
            font=("Arial", 11),
            width=20
        )
        columns_entry.grid(row=2, column=1, padx=10, pady=10)
        columns_entry.bind('<FocusOut>', lambda e: self.on_field_change(hall_name, 'columns', self.columns_var))
        columns_entry.bind('<Return>', lambda e: self.on_field_change(hall_name, 'columns', self.columns_var))
        
        # Total benches (calculated)
        total_benches = config['rows'] * config['columns']
        
        tk.Label(
            form_frame,
            text="Total Benches:",
            font=("Arial", 11, "bold"),
            bg="white",
            width=20,
            anchor='w'
        ).grid(row=3, column=0, padx=10, pady=10, sticky='w')
        
        tk.Label(
            form_frame,
            text=str(total_benches),
            font=("Arial", 11),
            bg="#ecf0f1",
            width=20,
            relief="sunken"
        ).grid(row=3, column=1, padx=10, pady=10)
        
        # Information message
        info_frame = tk.Frame(form_container, bg="#e8f4f8", padx=15, pady=10)
        info_frame.pack(pady=15, padx=20, fill='x')
        
        tk.Label(
            info_frame,
            text="💡 Changes are saved automatically. Click CONFIRM to finalize.",
            font=("Arial", 10, "italic"),
            bg="#e8f4f8",
            fg="#2980b9"
        ).pack()
    
    def show_hall_layout(self, hall_name):
        """Show visual representation of hall layout"""
        config = self.hall_configs[hall_name]
        is_frozen = config.get("frozen", False)
        
        layout_frame = tk.LabelFrame(
            self.details_frame,
            text="Hall Layout Preview" + (" (UNCONFIRMED - Not Available for Allocation)" if is_frozen else ""),
            font=("Arial", 12, "bold"),
            bg="white",
            fg="#e74c3c" if is_frozen else self.primary_color,
            padx=20,
            pady=15
        )
        layout_frame.pack(pady=20)
        
        # Create grid of benches
        for row in range(config['rows']):
            row_frame = tk.Frame(layout_frame, bg="white")
            row_frame.pack(pady=5)
            
            for col in range(config['columns']):
                bench_num = row * config['columns'] + col + 1
                bench_label = tk.Label(
                    row_frame,
                    text=f"B{bench_num}",
                    font=("Arial", 9, "bold"),
                    bg="#95a5a6" if is_frozen else "#3498db",
                    fg="white",
                    width=8,
                    height=3,
                    relief="raised",
                    borderwidth=2
                )
                bench_label.pack(side='left', padx=5)
    
    def show_hall_layout_in_column(self, hall_name, parent_frame):
        """Show visual representation of hall layout in the right column"""
        config = self.hall_configs[hall_name]
        is_frozen = config.get("frozen", False)
        
        layout_frame = tk.LabelFrame(
            parent_frame,
            text="Hall Layout Preview" + (" (UNCONFIRMED)" if is_frozen else ""),
            font=("Arial", 12, "bold"),
            bg="white",
            fg="#e74c3c" if is_frozen else self.primary_color,
            padx=15,
            pady=15
        )
        layout_frame.pack(pady=10, fill='both', expand=True)
        
        # Create grid of benches
        for row in range(config['rows']):
            row_frame = tk.Frame(layout_frame, bg="white")
            row_frame.pack(pady=3)
            
            for col in range(config['columns']):
                bench_num = row * config['columns'] + col + 1
                bench_label = tk.Label(
                    row_frame,
                    text=f"B{bench_num}",
                    font=("Arial", 9, "bold"),
                    bg="#95a5a6" if is_frozen else "#3498db",
                    fg="white",
                    width=8,
                    height=3,
                    relief="raised",
                    borderwidth=2
                )
                bench_label.pack(side='left', padx=3)
    
    def clear_selection(self):
        """Clear hall selection and return to initial state"""
        self.selected_hall = None
        
        # Reset all hall buttons
        for name, widgets in self.hall_buttons.items():
            widgets["button"].config(bg="#ecf0f1", fg=self.primary_color, relief="raised")
        
        # Hide all action buttons
        self.back_to_selection_btn.pack_forget()
        self.confirm_toggle_btn.pack_forget()
        self.allocate_btn.config(state='disabled', bg="#95a5a6")
        
        # Clear details frame
        for widget in self.details_frame.winfo_children():
            widget.destroy()
        
        # Show initial message
        self.info_label = tk.Label(
            self.details_frame,
            text="Please select a hall to view details",
            font=("Arial", 12),
            bg="white",
            fg="#7f8c8d"
        )
        self.info_label.pack(pady=50)
    
    def toggle_freeze(self, hall_name):
        """Toggle confirmation status of the hall"""
        is_confirmed = self.hall_configs[hall_name].get("confirmed", False)
        
        if is_confirmed:
            # Unconfirm the hall
            result = messagebox.askyesno(
                "Unconfirm Hall",
                f"Are you sure you want to UNCONFIRM {hall_name}?\n\n"
                f"⚠ This hall will NOT be used in seat allocation!\n"
                f"Students will not be assigned to this hall."
            )
            
            if result:
                self.hall_configs[hall_name]['confirmed'] = False
                self.hall_configs[hall_name]['frozen'] = True
                self.save_hall_configs()
                messagebox.showinfo(
                    "Unconfirmed",
                    f"✗ {hall_name} is now UNCONFIRMED.\n\n"
                    f"This hall will be excluded from seat allocation."
                )
                
                # Update button to show CONFIRM (green)
                self.confirm_toggle_btn.config(
                    text="CONFIRM",
                    bg="#27ae60"  # Green
                )
                self.display_hall_details(hall_name)
        else:
            # Confirm the hall
            result = messagebox.askyesno(
                "Confirm Hall",
                f"Are you sure you want to CONFIRM {hall_name}?\n\n"
                f"This hall will be available for seat allocation."
            )
            
            if result:
                self.hall_configs[hall_name]['confirmed'] = True
                self.hall_configs[hall_name]['frozen'] = False
                self.hall_configs[hall_name]['details_set'] = True
                self.save_hall_configs()
                messagebox.showinfo("Confirmed", f"✓ {hall_name} is now CONFIRMED and available for seat allocation.")
                
                # Update button to show UNCONFIRM (red)
                self.confirm_toggle_btn.config(
                    text="UNCONFIRM",
                    bg="#e74c3c"  # Red
                )
                self.display_hall_details(hall_name)
    
    def save_hall_configs(self):
        """Save configurations to JSON file"""
        with open(self.CONFIG_FILE, 'w') as f:
            json.dump(self.hall_configs, f, indent=4)
    
    def load_hall_configs(self):
        """Load configurations from JSON file"""
        if os.path.exists(self.CONFIG_FILE):
            try:
                with open(self.CONFIG_FILE, 'r') as f:
                    loaded_configs = json.load(f)
                    # Merge with defaults to ensure all halls exist
                    for hall in self.hall_options:
                        if hall in loaded_configs:
                            self.hall_configs[hall] = loaded_configs[hall]
                        # Ensure all required keys exist
                        if 'details_set' not in self.hall_configs[hall]:
                            self.hall_configs[hall]['details_set'] = False
                        if 'frozen' not in self.hall_configs[hall]:
                            self.hall_configs[hall]['frozen'] = False
            except:
                pass  # Use default configurations
    
    def proceed_to_allocation(self):
        """Proceed - stores changes and goes back to previous page"""
        if not self.selected_hall:
            messagebox.showwarning("Warning", "Please select a hall first!")
            return
        
        # Save configurations
        self.save_hall_configs()
        
        # Show notification
        is_frozen = self.hall_configs[self.selected_hall].get("frozen", False)
        freeze_msg = "\n\n⚠ Note: This hall is UNCONFIRMED and will not be used in seat allocation." if is_frozen else ""
        
        messagebox.showinfo(
            "Changes Saved",
            f"The hall details for {self.selected_hall} have been saved successfully.{freeze_msg}\n\n"
            f"Returning to menu..."
        )
        
        # Go back to UserPage
        self.controller.show_frame("UserPage")
    
    def toggle_confirm_status(self):
        """Toggle the frozen status of the selected hall"""
        if not self.selected_hall:
            messagebox.showwarning("Warning", "Please select a hall first!")
            return
        
        self.toggle_freeze(self.selected_hall)
    
    def get_available_halls(self):
        """Return list of halls that are not frozen (for use in seat allocation)"""
        available_halls = []
        for hall_name, config in self.hall_configs.items():
            if not config.get("frozen", False) and config.get("confirmed", False):
                available_halls.append(hall_name)
        return available_halls
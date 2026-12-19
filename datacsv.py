import csv
import tkinter as tk
from tkinter import ttk, messagebox
import os


class StudentDataSystem:

    def __init__(self):
        self.students = []
        self.csv_file = 'students.csv'
        
    def add_student(self, reg_no, department, subjects):
        """Add a student to the system"""
        # Check if student already exists
        for student in self.students:
            if student['reg_no'] == reg_no:
                return False
                
        student = {
            'id': len(self.students) + 1,
            'reg_no': reg_no,
            'department': department,
            'subjects': subjects
        }
        self.students.append(student)
        self.save_students_to_csv()
        return True
        
    def remove_student(self, reg_no):
        """Remove a student by registration number"""
        print(f"Attempting to remove student: {reg_no}")
        print(f"Students before removal: {len(self.students)}")
        
        # Find and remove the student
        student_found = False
        for i, student in enumerate(self.students):
            if student['reg_no'] == reg_no:
                self.students.pop(i)
                student_found = True
                print(f"Student {reg_no} found and removed")
                break
        
        if student_found:
            # Re-index the IDs after deletion
            for idx, student in enumerate(self.students):
                student['id'] = idx + 1
            
            print(f"Students after removal: {len(self.students)}")
            print(f"Remaining students: {[s['reg_no'] for s in self.students]}")
            
            # Save to CSV
            save_result = self.save_students_to_csv()
            print(f"Save result: {save_result}")
            return True
        
        print(f"Student {reg_no} not found")
        return False
    
    def get_departments(self):
        """Get list of unique departments"""
        departments = set(s['department'] for s in self.students)
        return sorted(list(departments))
    
    def get_students_by_department(self, department):
        """Get all students from a specific department"""
        return [s for s in self.students if s['department'] == department]
        
    def save_students_to_csv(self):
        """Save all students to a CSV file"""
        try:
            print(f"Saving {len(self.students)} students to CSV...")
            
            # Always write to the file, even if empty
            with open(self.csv_file, 'w', newline='', encoding='utf-8') as file:
                fieldnames = ['id', 'reg_no', 'department', 'subjects']
                writer = csv.DictWriter(file, fieldnames=fieldnames)
                writer.writeheader()
                
                # Write each student
                for student in self.students:
                    row = {
                        'id': student['id'],
                        'reg_no': student['reg_no'],
                        'department': student['department'],
                        'subjects': '|'.join(student['subjects'])
                    }
                    writer.writerow(row)
                    print(f"Wrote student: {row['reg_no']}")
            
            print("CSV save completed successfully")
            return True
            
        except Exception as e:
            print(f"Error saving to CSV: {e}")
            return False
                
    def load_students_from_csv(self):
        """Load students from CSV file"""
        try:
            if not os.path.exists(self.csv_file):
                print("CSV file does not exist")
                self.students = []
                return False
                
            with open(self.csv_file, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                self.students = []
                
                for row in reader:
                    student = {
                        'id': int(row['id']),
                        'reg_no': row['reg_no'],
                        'department': row['department'],
                        'subjects': row['subjects'].split('|') if row['subjects'] else []
                    }
                    self.students.append(student)
                
                print(f"Loaded {len(self.students)} students from CSV")
                return True
                
        except FileNotFoundError:
            print("CSV file not found")
            self.students = []
            return False
        except Exception as e:
            print(f"Error loading from CSV: {e}")
            return False


class DataCSVPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.configure(bg='#f0f4f8')

        self.system = StudentDataSystem()
        self.system.load_students_from_csv()
        
        self.subject_entries = []
        self.current_trees = {}  # Store references to all tree widgets

        self.setup_ui()
        self.refresh_displays()

        
    def setup_ui(self):
        # Title
        title_frame = tk.Frame(self, bg='#2c3e50', pady=15)
        title_frame.pack(fill='x')
        
        title_label = tk.Label(title_frame, text="Student Data Management", 
                              font=('Arial', 24, 'bold'), fg='white', bg='#2c3e50')
        title_label.pack()
        
        subtitle_label = tk.Label(title_frame, 
                                 text="Manage student information by department",
                                 font=('Arial', 11), fg='#ecf0f1', bg='#2c3e50')
        subtitle_label.pack()
        
        # Main container
        main_container = tk.Frame(self, bg='#f0f4f8')
        main_container.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Left Panel with scrollbar
        left_panel = tk.Frame(main_container, bg='#f0f4f8', width=400)
        left_panel.pack(side='left', fill='y', padx=(0, 10))
        left_panel.pack_propagate(False)
        
        self.create_student_form(left_panel)
        
        # Right Panel with scrollbar
        right_panel = tk.Frame(main_container, bg='#f0f4f8')
        right_panel.pack(side='right', fill='both', expand=True, padx=(10, 0))
        
        self.create_view_toggle(right_panel)
        
        # Create a frame for the display container with scrollbar
        self.display_outer_frame = tk.Frame(right_panel, bg='#f0f4f8')
        self.display_outer_frame.pack(fill='both', expand=True)
        
        # Back button at bottom
        back_frame = tk.Frame(self, bg='#f0f4f8')
        back_frame.pack(side='bottom', pady=10)
        
        tk.Button(
            back_frame,
            text="← Back to Menu",
            font=("Arial", 12, "bold"),
            bg='#95a5a6',
            fg='white',
            padx=20,
            pady=10,
            cursor='hand2',
            command=lambda: self.controller.show_frame("UserPage")
        ).pack()
        
    def create_student_form(self, parent):
        canvas = tk.Canvas(parent, bg='#f0f4f8', highlightthickness=0)
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#f0f4f8')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        frame = tk.LabelFrame(scrollable_frame, text="Add Student", font=('Arial', 12, 'bold'),
                             bg='white', fg='#2c3e50', padx=20, pady=15)
        frame.pack(fill='both', expand=True)
        
        # Registration Number
        tk.Label(frame, text="Registration Number:", bg='white', 
                font=('Arial', 10)).grid(row=0, column=0, sticky='w', pady=5)
        self.student_reg_no = tk.Entry(frame, font=('Arial', 10), width=25)
        self.student_reg_no.grid(row=0, column=1, pady=5, padx=10)
        
        # Department
        tk.Label(frame, text="Department:", bg='white', 
                font=('Arial', 10)).grid(row=1, column=0, sticky='w', pady=5)
        self.student_dept = tk.Entry(frame, font=('Arial', 10), width=25)
        self.student_dept.grid(row=1, column=1, pady=5, padx=10)
        
        # Subjects Section
        tk.Label(frame, text="Subjects:", bg='white', 
                font=('Arial', 10, 'bold')).grid(row=2, column=0, sticky='w', pady=(15, 5))
        
        self.subjects_container = tk.Frame(frame, bg='white')
        self.subjects_container.grid(row=3, column=0, columnspan=2, sticky='ew', pady=5)
        
        self.add_subject_entry()
        
        add_subject_btn = tk.Button(frame, text="+ Add Another Subject", 
                                    command=self.add_subject_entry,
                                    bg='#27ae60', fg='white', font=('Arial', 9),
                                    padx=10, pady=5, cursor='hand2')
        add_subject_btn.grid(row=4, column=0, columnspan=2, pady=5)
        
        # Buttons
        btn_frame = tk.Frame(frame, bg='white')
        btn_frame.grid(row=6, column=0, columnspan=2, pady=15)
        
        tk.Button(btn_frame, text="Add Student", command=self.add_student,
                 bg='#3498db', fg='white', font=('Arial', 10, 'bold'),
                 padx=20, pady=8, cursor='hand2').pack(side='left', padx=5)
        
        tk.Button(btn_frame, text="Clear Form", command=self.clear_form,
                 bg='#95a5a6', fg='white', font=('Arial', 10, 'bold'),
                 padx=20, pady=8, cursor='hand2').pack(side='left', padx=5)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def add_subject_entry(self):
        entry_frame = tk.Frame(self.subjects_container, bg='white')
        entry_frame.pack(fill='x', pady=2)
        
        tk.Label(entry_frame, text=f"Subject {len(self.subject_entries) + 1}:", 
                bg='white', font=('Arial', 9)).pack(side='left', padx=(0, 5))
        
        subject_entry = tk.Entry(entry_frame, font=('Arial', 10), width=20)
        subject_entry.pack(side='left', padx=5)
        
        if len(self.subject_entries) > 0:
            remove_btn = tk.Button(entry_frame, text="✕", command=lambda: self.remove_subject_entry(entry_frame),
                                  bg='#e74c3c', fg='white', font=('Arial', 8, 'bold'),
                                  padx=5, pady=2, cursor='hand2')
            remove_btn.pack(side='left', padx=2)
        
        self.subject_entries.append(subject_entry)
    
    def remove_subject_entry(self, entry_frame):
        for widget in entry_frame.winfo_children():
            if isinstance(widget, tk.Entry) and widget in self.subject_entries:
                self.subject_entries.remove(widget)
        entry_frame.destroy()
        self.update_subject_labels()
    
    def update_subject_labels(self):
        for i, entry_frame in enumerate(self.subjects_container.winfo_children()):
            label = entry_frame.winfo_children()[0]
            if isinstance(label, tk.Label):
                label.config(text=f"Subject {i + 1}:")
    
    def create_view_toggle(self, parent):
        toggle_frame = tk.Frame(parent, bg='#ecf0f1', pady=12)
        toggle_frame.pack(fill='x', pady=(0, 10))
        
        tk.Label(toggle_frame, text="View Mode:", font=('Arial', 11, 'bold'),
                bg='#ecf0f1', fg='#2c3e50').pack(side='left', padx=(10, 15))
        
        self.view_mode = tk.StringVar(value="all")
        
        tk.Radiobutton(toggle_frame, text="All Students", variable=self.view_mode,
                      value="all", command=self.refresh_displays, bg='#ecf0f1',
                      font=('Arial', 10), cursor='hand2', 
                      selectcolor='#3498db').pack(side='left', padx=5)
        
        tk.Radiobutton(toggle_frame, text="By Department", variable=self.view_mode,
                      value="department", command=self.refresh_displays, bg='#ecf0f1',
                      font=('Arial', 10), cursor='hand2',
                      selectcolor='#3498db').pack(side='left', padx=5)
        
    def create_all_students_view(self, parent):
        frame = tk.LabelFrame(parent, text="All Students", font=('Arial', 12, 'bold'),
                             bg='white', fg='#2c3e50', padx=15, pady=15)
        frame.pack(fill='both', expand=True)
        
        info_frame = tk.Frame(frame, bg='#ecf0f1', pady=8)
        info_frame.pack(fill='x', padx=10, pady=(0, 10))
        
        tk.Label(info_frame, text=f"Total Students: {len(self.system.students)}",
                font=('Arial', 11, 'bold'), bg='#ecf0f1', fg='#2c3e50').pack()
        
        tree_frame = tk.Frame(frame, bg='white')
        tree_frame.pack(fill='both', expand=True, padx=10, pady=(0, 10))
        
        scrollbar_y = ttk.Scrollbar(tree_frame)
        scrollbar_y.pack(side='right', fill='y')
        
        scrollbar_x = ttk.Scrollbar(tree_frame, orient='horizontal')
        scrollbar_x.pack(side='bottom', fill='x')
        
        tree = ttk.Treeview(tree_frame, 
                           columns=('Reg No', 'Department', 'Subjects'),
                           show='headings', 
                           yscrollcommand=scrollbar_y.set,
                           xscrollcommand=scrollbar_x.set)
        scrollbar_y.config(command=tree.yview)
        scrollbar_x.config(command=tree.xview)
        
        tree.heading('Reg No', text='Registration No')
        tree.heading('Department', text='Department')
        tree.heading('Subjects', text='Subjects')
        
        tree.column('Reg No', width=150)
        tree.column('Department', width=150)
        tree.column('Subjects', width=350)
        
        for student in self.system.students:
            subjects_str = ', '.join(student['subjects'])
            tree.insert('', 'end', values=(
                student['reg_no'],
                student['department'],
                subjects_str
            ))
        
        tree.pack(fill='both', expand=True)
        
        # Store tree reference
        self.current_trees['all'] = tree
        
        tk.Button(frame, text="Delete Selected Student", 
                 command=lambda: self.delete_student_from_view('all'),
                 bg='#e74c3c', fg='white', font=('Arial', 10, 'bold'),
                 padx=15, pady=8, cursor='hand2').pack(pady=10)
    
    def create_department_views(self, parent):
        # Clear tree references for department view
        self.current_trees.clear()
        
        # Create canvas and scrollbar for department views
        canvas = tk.Canvas(parent, bg='#f0f4f8', highlightthickness=0)
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#f0f4f8')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Enable mouse wheel scrolling
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        departments = self.system.get_departments()
        
        if not departments:
            tk.Label(scrollable_frame, text="No departments found. Add students to see department tables.",
                    font=('Arial', 12), bg='#f0f4f8', fg='#7f8c8d').pack(pady=50)
        else:
            for dept in departments:
                students = self.system.get_students_by_department(dept)
                self.create_department_table(scrollable_frame, dept, students)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def create_department_table(self, parent, department, students):
        frame = tk.LabelFrame(parent, text=f"{department} Department", 
                             font=('Arial', 12, 'bold'),
                             bg='white', fg='#2c3e50', padx=15, pady=15)
        frame.pack(fill='x', padx=10, pady=10)
        
        info_frame = tk.Frame(frame, bg='#d5e8f7', pady=8)
        info_frame.pack(fill='x', padx=10, pady=(0, 10))
        
        tk.Label(info_frame, text=f"Students in {department}: {len(students)}",
                font=('Arial', 10, 'bold'), bg='#d5e8f7', fg='#2c3e50').pack()
        
        tree_frame = tk.Frame(frame, bg='white')
        tree_frame.pack(fill='both', expand=True, padx=10, pady=(0, 10))
        
        scrollbar_x = ttk.Scrollbar(tree_frame, orient='horizontal')
        scrollbar_x.pack(side='bottom', fill='x')
        
        tree = ttk.Treeview(tree_frame, 
                           columns=('Reg No', 'Subjects'),
                           show='headings',
                           height=min(len(students), 5),
                           xscrollcommand=scrollbar_x.set)
        scrollbar_x.config(command=tree.xview)
        
        tree.heading('Reg No', text='Registration No')
        tree.heading('Subjects', text='Subjects')
        
        tree.column('Reg No', width=150)
        tree.column('Subjects', width=400)
        
        for student in students:
            subjects_str = ', '.join(student['subjects'])
            tree.insert('', 'end', values=(
                student['reg_no'],
                subjects_str
            ))
        
        tree.pack(fill='both', expand=True)
        
        # Store tree reference with department key
        self.current_trees[department] = tree
        
        tk.Button(frame, text="Delete Selected Student", 
                 command=lambda d=department: self.delete_student_from_view(d),
                 bg='#e74c3c', fg='white', font=('Arial', 9, 'bold'),
                 padx=12, pady=6, cursor='hand2').pack(pady=8)
        
    def add_student(self):
        reg_no = self.student_reg_no.get().strip()
        dept = self.student_dept.get().strip()
        
        subjects = []
        for entry in self.subject_entries:
            subject = entry.get().strip()
            if subject:
                subjects.append(subject)
        
        if not all([reg_no, dept]):
            messagebox.showerror("Error", "Registration Number and Department are required!")
            return
        
        if not subjects:
            messagebox.showerror("Error", "At least one subject is required!")
            return
        
        # Check if student already exists
        for student in self.system.students:
            if student['reg_no'] == reg_no:
                messagebox.showerror("Error", f"Student with Registration Number {reg_no} already exists!")
                return
            
        if self.system.add_student(reg_no, dept, subjects):
            messagebox.showinfo("Success", f"Student {reg_no} added successfully with {len(subjects)} subject(s)!")
            self.clear_form()
            self.refresh_displays()
        else:
            messagebox.showerror("Error", "Failed to add student!")
    
    def clear_form(self):
        self.student_reg_no.delete(0, 'end')
        self.student_dept.delete(0, 'end')
        
        for entry_frame in self.subjects_container.winfo_children()[1:]:
            entry_frame.destroy()
        
        self.subject_entries = self.subject_entries[:1]
        if self.subject_entries:
            self.subject_entries[0].delete(0, 'end')
        self.update_subject_labels()
    
    def delete_student_from_view(self, view_key):
        """Delete student using the stored tree reference"""
        if view_key not in self.current_trees:
            messagebox.showerror("Error", "Tree reference not found!")
            return
            
        tree = self.current_trees[view_key]
        self.delete_student(tree)
            
    def delete_student(self, tree):
        """Delete student from the system and refresh the display"""
        selection = tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a student to delete!")
            return
            
        item = tree.item(selection[0])
        reg_no = item['values'][0]
        
        print(f"\n=== DELETE OPERATION STARTED ===")
        print(f"Deleting student: {reg_no}")
        print(f"Current students in memory: {[s['reg_no'] for s in self.system.students]}")
        
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete student {reg_no}?\n\nThis action cannot be undone."):
            # Perform the deletion
            if self.system.remove_student(reg_no):
                print(f"After deletion, students in memory: {[s['reg_no'] for s in self.system.students]}")
                messagebox.showinfo("Success", f"Student {reg_no} has been deleted successfully!")
                
                # Refresh the entire display to show updated data
                self.refresh_displays()
            else:
                messagebox.showerror("Error", f"Failed to delete student {reg_no}!")
        else:
            print("Delete operation cancelled by user")
                
    def refresh_displays(self):
        """Refresh the display area with current data"""
        print(f"\n=== REFRESH DISPLAYS ===")
        print(f"Students in memory before refresh: {[s['reg_no'] for s in self.system.students]}")
        
        # DO NOT reload from CSV - use current in-memory data
        # The data is already correct in memory after deletion
        
        # Clear current tree references
        self.current_trees.clear()
        
        # Clear all widgets in the display area
        for widget in self.display_outer_frame.winfo_children():
            widget.destroy()
        
        # Recreate the view based on current mode
        if self.view_mode.get() == "all":
            self.create_all_students_view(self.display_outer_frame)
        else:
            self.create_department_views(self.display_outer_frame)
        
        print(f"Display refreshed with {len(self.system.students)} students")
        
        # Force update of the display
        self.display_outer_frame.update_idletasks()
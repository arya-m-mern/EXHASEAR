import sys
import os
import csv
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import requests
import json
import datetime
from collections import defaultdict
from typing import Dict, List, Optional, Tuple
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, mm
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.pdfgen import canvas as rl_canvas
from PIL import Image, ImageDraw, ImageFont
import io


import threading
import time
from flask import Flask, request, jsonify
from flask_cors import CORS
import logging

# Suppress Flask console output
log = logging.getLogger('werkzeug')
log.setLevel(logging.ERROR)

# ============================================================================
# FLASK BACKEND - INTEGRATED (Auto-starts with GUI)
# ============================================================================

flask_app = Flask(__name__)
CORS(flask_app)

# Configuration
CSV_FILE = "students.csv"
HALL_CONFIG_FILE = "hall_config.json"
HALL_ORDER = ["III BBA", "III BCOM", "III BCA", "III BA"]

def load_students_from_csv():
    students = []
    try:
        with open(CSV_FILE, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                students.append(row)
        return students
    except FileNotFoundError:
        return []

def load_hall_configs():
    if os.path.exists(HALL_CONFIG_FILE):
        with open(HALL_CONFIG_FILE, 'r') as f:
            data = json.load(f)
            halls = {}
            for hall_name, hall_data in data.items():
                if isinstance(hall_data, dict):
                    halls[hall_name] = {
                        "name": hall_data.get("name", hall_name),
                        "rows": hall_data.get("rows", 5),
                        "columns": hall_data.get("columns", 3),
                        "capacity": hall_data.get("capacity", 45)
                    }
            return halls
    return {}

def save_hall_configs(configs):
    with open(HALL_CONFIG_FILE, 'w') as f:
        json.dump(configs, f, indent=4)

def get_students_per_bench(exam_type):
    return 3 if exam_type in ["INTERNAL", "MODEL"] else 2

def parse_subjects(subjects_str):
    if not subjects_str:
        return []
    subjects_str = subjects_str.strip().strip('[]')
    if '|' in subjects_str:
        subjects = subjects_str.split('|')
    elif ',' in subjects_str:
        subjects = subjects_str.split(',')
    else:
        subjects = [subjects_str] if subjects_str else []
    return [s.strip().strip('[]').strip() for s in subjects if s.strip()]

def can_place_student(bench, student, exam_type, hall_grid, row_idx, col_idx, students_per_bench):
    student_dept = student.get('department', '')
    student_subject = student.get('subject', 'GENERAL')
    for seated in bench:
        if seated.get('department') == student_dept:
            return False
        if seated.get('subject') == student_subject:
            return False
    bench_fill_ratio = len(bench) / students_per_bench
    if bench_fill_ratio < 0.67:
        rows = len(hall_grid)
        cols = len(hall_grid[0]) if rows > 0 else 0
        adjacent_positions = [
            (row_idx - 1, col_idx), (row_idx + 1, col_idx),
            (row_idx, col_idx - 1), (row_idx, col_idx + 1),
        ]
        for adj_row, adj_col in adjacent_positions:
            if 0 <= adj_row < rows and 0 <= adj_col < cols:
                adjacent_bench = hall_grid[adj_row][adj_col]
                for seated in adjacent_bench:
                    if seated.get('department') == student_dept:
                        return False
    return True

def allocate_to_single_hall(all_students, hall_config, students_per_bench, exam_type):
    rows = hall_config.get('rows', 5)
    columns = hall_config.get('columns', 3)
    hall_grid = [[[] for _ in range(columns)] for _ in range(rows)]
    remaining = all_students.copy()
    for col_idx in range(columns):
        for row_idx in range(rows):
            bench = hall_grid[row_idx][col_idx]
            attempts = 0
            max_attempts = len(remaining) * 3 if remaining else 0
            while len(bench) < students_per_bench and remaining and attempts < max_attempts:
                attempts += 1
                placed = False
                for i in range(len(remaining)):
                    student = remaining[i]
                    if can_place_student(bench, student, exam_type, hall_grid, row_idx, col_idx, students_per_bench):
                        bench.append(student)
                        remaining.pop(i)
                        placed = True
                        break
                if not placed:
                    break
            if not remaining:
                return hall_grid, remaining
    if remaining:
        for col_idx in range(columns):
            for row_idx in range(rows):
                bench = hall_grid[row_idx][col_idx]
                while len(bench) < students_per_bench and remaining:
                    placed = False
                    for i in range(len(remaining)):
                        student = remaining[i]
                        student_dept = student.get('department', '')
                        can_place = True
                        for seated in bench:
                            if seated.get('department') == student_dept:
                                can_place = False
                                break
                        if can_place:
                            bench.append(student)
                            remaining.pop(i)
                            placed = True
                            break
                    if not placed:
                        break
                    if not remaining:
                        break
                if not remaining:
                    break
            if not remaining:
                break
    return hall_grid, remaining

def allocate_students_to_halls(students, selected_halls, students_per_bench, exam_type):
    students_by_dept = defaultdict(list)
    for student in students:
        dept = student.get('department', '')
        if dept:
            students_by_dept[dept].append(student)
    for dept in students_by_dept:
        students_by_dept[dept].sort(key=lambda x: str(x.get('reg_no', '')))
    sorted_students = []
    for dept in HALL_ORDER:
        if dept in students_by_dept:
            sorted_students.extend(students_by_dept[dept])
    for dept, studs in students_by_dept.items():
        if dept not in HALL_ORDER:
            sorted_students.extend(studs)
    hall_allocations = []
    remaining_students = sorted_students
    for hall_config in selected_halls:
        if not remaining_students:
            break
        hall_grid, remaining_students = allocate_to_single_hall(
            remaining_students, hall_config, students_per_bench, exam_type
        )
        num_rows = hall_config.get("rows", 5)
        num_cols = hall_config.get("columns", 3)
        capacity = num_rows * num_cols * students_per_bench
        seated_count = sum(len(bench) for row in hall_grid for bench in row)
        rows_structure = []
        for row_idx, row in enumerate(hall_grid):
            row_benches = []
            for col_idx, bench in enumerate(row):
                bench_students = []
                for student in bench:
                    student_data = {
                        "name": student.get("reg_no", "N/A"),
                        "roll_no": student.get("roll_no", "N/A"),
                        "reg_no": student.get("reg_no", "N/A"),
                        "department": student.get("department", "N/A"),
                        "subject": student.get("subject", "N/A"),
                        "subjects": parse_subjects(student.get("subjects", ""))
                    }
                    bench_students.append(student_data)
                row_benches.append({"students": bench_students})
            rows_structure.append({"benches": row_benches})
        hall_allocations.append({
            "hall_name": hall_config.get("name", "Unknown Hall"),
            "capacity": capacity,
            "seated_count": seated_count,
            "rows": rows_structure
        })
    return hall_allocations, remaining_students

# Flask API Routes
@flask_app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({"status": "ok", "message": "Backend is running"})

@flask_app.route('/api/students', methods=['GET'])
def get_students():
    students = load_students_from_csv()
    return jsonify({"students": students, "count": len(students)})

@flask_app.route('/api/allocate', methods=['POST'])
def allocate():
    try:
        data = request.json
        departments = data.get('departments', [])
        exam_type = data.get('exam_type')
        hall_names = data.get('halls', 'auto')
        subject_filters = data.get('subject_filters', {})
        if not departments or not exam_type:
            return jsonify({"error": "Missing required parameters"}), 400
        all_students = load_students_from_csv()
        if not all_students:
            return jsonify({"error": "No students found"}), 400
        filtered_students = [s for s in all_students if s.get('department', '').strip() in departments]
        if subject_filters:
            subject_filtered = []
            for student in filtered_students:
                dept = student.get('department', '').strip()
                student_subjects = parse_subjects(student.get('subjects', ''))
                if dept in subject_filters and subject_filters[dept]:
                    allowed_subjects = [s.strip() for s in subject_filters[dept]]
                    matched = None
                    for subj in student_subjects:
                        if subj in allowed_subjects:
                            matched = subj
                            break
                    if matched:
                        student['subject'] = matched
                        subject_filtered.append(student)
                else:
                    student['subject'] = student_subjects[0] if student_subjects else 'GENERAL'
                    subject_filtered.append(student)
            filtered_students = subject_filtered
        else:
            for student in filtered_students:
                subjects = parse_subjects(student.get('subjects', ''))
                student['subject'] = subjects[0] if subjects else 'GENERAL'
        all_halls = load_hall_configs()
        if not all_halls:
            return jsonify({"error": "No halls configured"}), 400
        if hall_names == "auto":
            selected_halls = []
            for hall_name in HALL_ORDER:
                if hall_name in all_halls:
                    selected_halls.append(all_halls[hall_name])
        else:
            selected_halls = [all_halls[name] for name in hall_names if name in all_halls]
        students_per_bench = get_students_per_bench(exam_type)
        hall_allocations, remaining = allocate_students_to_halls(
            filtered_students, selected_halls, students_per_bench, exam_type
        )
        return jsonify({
            "allocations": hall_allocations,
            "remaining_students": remaining,
            "remaining_count": len(remaining),
            "total_students": len(filtered_students),
            "status": "success",
            "exam_type": exam_type,
            "students_per_bench": students_per_bench
        })
    except Exception as e:
        return jsonify({"error": f"Server error: {str(e)}"}), 500

def run_flask_backend():
    flask_app.run(debug=False, port=5000, use_reloader=False, threaded=True)


def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


class SeatAllocate(tk.Frame):
    """Sequential Seat Allocation - Students sorted by department then reg_no"""

    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.API_BASE = "http://localhost:5000/api"
        self.EXAM_TYPES = ["INTERNAL", "MODEL", "UNIVERSITY"]
        self.HALL_ORDER = ["III BBA", "III BCOM", "III BCA", "III BA"]
        self.CSV_PATH = resource_path('students.csv')

        self.DEPT_COLORS = {
            "III BBA": "#FF6B6B",
            "III BCOM": "#5385AF",
            "III BCA": "#9B59B6",
            "III BA": "#F39C12",
            "III BCOM CA": "#5385AF",
            "III BCOM FA": "#12308A",
        }

        self.allocation_data = None
        self.dept_subject_vars: Dict[str, Dict[str, tk.BooleanVar]] = {}
        self.dept_subjects_cache: Dict[str, List[str]] = {}
        self.main_canvas = None
        self.main_scroll_handler = None
        self.exam_var = tk.StringVar(value="")

        self.create_ui()

    def get_students_per_bench(self, exam_type: str) -> int:
        return 3 if exam_type in ["INTERNAL", "MODEL"] else 2

    def find_csv_file(self) -> Optional[str]:
        possible_paths = ['students.csv', 'data/students.csv', './students.csv']
        for csv_path in possible_paths:
            try:
                with open(csv_path, 'r', encoding='utf-8') as file:
                    reader = csv.DictReader(file)
                    headers = reader.fieldnames
                    if headers and 'department' in headers:
                        return csv_path
            except (FileNotFoundError, PermissionError):
                continue
        return None

    def get_department_branches(self) -> List[str]:
        csv_path = self.find_csv_file()
        if not csv_path:
            return self.HALL_ORDER
        try:
            self.CSV_PATH = csv_path
            departments = set()
            with open(csv_path, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    dept = (row.get('department') or '').strip()
                    if dept:
                        departments.add(dept)
            if not departments:
                return self.HALL_ORDER
            return sorted(list(departments))
        except Exception as e:
            print(f"Error reading departments: {e}")
            return self.HALL_ORDER

    def parse_subject_string(self, subject_str: str) -> List[str]:
        if not subject_str:
            return []
        subject_str = subject_str.strip().strip('[]')
        if '|' in subject_str:
            subjects = subject_str.split('|')
        elif ',' in subject_str:
            subjects = subject_str.split(',')
        else:
            subjects = [subject_str]
        return [s.strip() for s in subjects if s.strip()]

    def get_department_color(self, department: str) -> str:
        """Get color for department - FIXED: handles empty/None department"""
        if not department or not department.strip():
            return "#8CEC1E"
        if department in self.DEPT_COLORS:
            return self.DEPT_COLORS[department]
        dept_upper = department.upper().replace(" ", "")
        for dept_key in self.DEPT_COLORS:
            key_upper = dept_key.upper().replace(" ", "")
            if key_upper in dept_upper or dept_upper in key_upper:
                return self.DEPT_COLORS[dept_key]
        return "#8CEC1E"

    def fetch_subjects_from_csv(self, department: str) -> List[str]:
        if department in self.dept_subjects_cache:
            return self.dept_subjects_cache[department]
        if not self.CSV_PATH:
            return []
        try:
            subjects = set()
            with open(self.CSV_PATH, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    dept_value = (row.get('department') or '').strip()
                    if dept_value == department:
                        subject_data = (row.get('subjects') or '').strip()
                        subjects_list = self.parse_subject_string(subject_data)
                        subjects.update(subjects_list)
            result = sorted(list(subjects))
            self.dept_subjects_cache[department] = result
            return result
        except Exception as e:
            print(f"Error fetching subjects: {e}")
            return []

    def load_subjects_for_department(self, department: str, container: tk.Frame):
        for widget in container.winfo_children():
            widget.destroy()
        subjects = self.fetch_subjects_from_csv(department)
        if not subjects:
            self.show_no_subjects_error(container, department)
            return
        if department not in self.dept_subject_vars:
            self.dept_subject_vars[department] = {}
        tk.Label(container, text=f"Select Exam Subjects for {department}", font=("Arial", 10, "bold"), bg="#ffffff", fg="#252427").pack(anchor='w', pady=(10, 5), padx=10)
        subject_canvas = tk.Canvas(container, bg="#f9f9f9", height=120, highlightthickness=1, highlightbackground="#ddd")
        scrollbar = tk.Scrollbar(container, orient="vertical", command=subject_canvas.yview)
        subject_frame = tk.Frame(subject_canvas, bg="#f9f9f9")
        subject_frame.bind("<Configure>", lambda e: subject_canvas.configure(scrollregion=subject_canvas.bbox("all")))
        subject_canvas.create_window((0, 0), window=subject_frame, anchor="nw")
        subject_canvas.configure(yscrollcommand=scrollbar.set)
        for subject in subjects:
            self.create_subject_checkbox(subject_frame, department, subject)
        subject_canvas.pack(side='left', fill='both', expand=True, padx=(10, 0), pady=5)
        scrollbar.pack(side='right', fill='y', pady=5, padx=(0, 5))
        btn_frame = tk.Frame(container, bg="#f9f9f9")
        btn_frame.pack(fill='x', padx=10, pady=10)
        tk.Button(btn_frame, text="All", font=("Arial", 8), bg="#28a745", fg="white", padx=8, pady=3, command=lambda: self.select_all_subjects(department)).pack(side='left', padx=2)
        tk.Button(btn_frame, text="None", font=("Arial", 8), bg="#6c757d", fg="white", padx=8, pady=3, command=lambda: self.deselect_all_subjects(department)).pack(side='left', padx=2)
        container.update_idletasks()

    def create_subject_checkbox(self, parent: tk.Frame, department: str, subject: str):
        if subject not in self.dept_subject_vars[department]:
            self.dept_subject_vars[department][subject] = tk.BooleanVar(value=False)
        var = self.dept_subject_vars[department][subject]
        cb = tk.Checkbutton(parent, text=subject, variable=var, font=("Arial", 9), bg="#f9f9f9", anchor='w')
        cb.pack(fill='x', padx=10, pady=2)

    def show_no_subjects_error(self, container: tk.Frame, department: str):
        tk.Label(container, text="No subjects found", font=("Arial", 9, "bold"), bg="#fff3cd", fg="#856404").pack(pady=10, padx=10)

    def select_all_subjects(self, department: str):
        if department in self.dept_subject_vars:
            for var in self.dept_subject_vars[department].values():
                var.set(True)

    def deselect_all_subjects(self, department: str):
        if department in self.dept_subject_vars:
            for var in self.dept_subject_vars[department].values():
                var.set(False)

    def get_selected_subjects(self, department: str) -> List[str]:
        if department not in self.dept_subject_vars:
            return []
        return [subject for subject, var in self.dept_subject_vars[department].items() if var.get()]

    def on_department_toggle(self, department: str, var: tk.BooleanVar, subject_container: tk.Frame):
        if var.get():
            subject_container.pack(fill='x', pady=(0, 5), padx=5)
            self.load_subjects_for_department(department, subject_container)
            subject_container.update()
            self.update_idletasks()
        else:
            subject_container.pack_forget()
            for widget in subject_container.winfo_children():
                widget.destroy()

    def create_ui(self):
        for widget in self.winfo_children():
            widget.destroy()
        self.exam_var.set("")
        departments = self.get_department_branches()
        if departments:
            self.HALL_ORDER = departments
        header_frame = tk.Frame(self, bg="#2c3e50")
        header_frame.pack(fill='x')
        tk.Label(header_frame, text="SEQUENTIAL SEATING ALLOCATION", font=("Arial", 18, "bold"), bg="#2c3e50", fg="white").pack(pady=15)
        tk.Label(header_frame, text="Sequential by Reg No | Column-by-Column | Mixed Departments on Benches", font=("Arial", 10), bg="#2c3e50", fg="#ecf0f1").pack(pady=(0, 15))
        canvas, content_frame = self._create_scrollable_container()
        inner_frame = tk.Frame(content_frame, bg="#f0f4f8")
        inner_frame.pack(padx=40, pady=30, fill='both', expand=True)
        self._create_exam_type_section(inner_frame)
        self._create_department_section(inner_frame)
        self._create_generate_section(inner_frame)
        self._create_navigation_section(inner_frame)
        self.bind("<FocusIn>", lambda e: self._ensure_scroll_binding())
        self.bind("<Visibility>", lambda e: self._ensure_scroll_binding())

    def _create_scrollable_container(self) -> Tuple[tk.Canvas, tk.Frame]:
        main_container = tk.Frame(self, bg="#f0f4f8")
        main_container.pack(fill='both', expand=True)
        canvas = tk.Canvas(main_container, bg="#f0f4f8")
        scrollbar = tk.Scrollbar(main_container, orient="vertical", command=canvas.yview)
        content_frame = tk.Frame(canvas, bg="#f0f4f8")
        content_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=content_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.main_canvas = canvas

        def _on_mousewheel(event):
            try:
                canvas.yview_scroll(int(-1*(event.delta/120)), "units")
            except:
                pass

        self.bind("<MouseWheel>", _on_mousewheel)
        canvas.bind("<MouseWheel>", _on_mousewheel)
        content_frame.bind("<MouseWheel>", _on_mousewheel)
        main_container.bind("<MouseWheel>", _on_mousewheel)
        self.main_scroll_handler = _on_mousewheel
        return canvas, content_frame

    def _rebind_main_scroll(self):
        try:
            if self.main_canvas and self.main_canvas.winfo_exists():
                def _on_mousewheel(event):
                    try:
                        if self.main_canvas and self.main_canvas.winfo_exists():
                            self.main_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
                    except:
                        pass
                self.main_scroll_handler = _on_mousewheel
                self.main_canvas.bind_all("<MouseWheel>", self.main_scroll_handler)
        except:
            pass

    def _ensure_scroll_binding(self):
        if self.main_canvas and self.main_scroll_handler:
            try:
                self.main_canvas.bind_all("<MouseWheel>", self.main_scroll_handler)
            except:
                pass

    def _create_exam_type_section(self, parent: tk.Frame):
        exam_frame = tk.LabelFrame(parent, text="Step 1: Select Exam Type", font=("Arial", 12, "bold"), bg="white", fg="#2c3e50", padx=30, pady=20)
        exam_frame.pack(fill='x', pady=10)
        exam_info = {"INTERNAL": "3 students per bench", "MODEL": "3 students per bench", "UNIVERSITY": "2 students per bench"}
        for exam_type in self.EXAM_TYPES:
            frame = tk.Frame(exam_frame, bg="white")
            frame.pack(anchor='w', pady=3)
            rb = tk.Radiobutton(frame, text=exam_type, variable=self.exam_var, value=exam_type, font=("Arial", 11, "bold"), bg="white", activebackground="white", selectcolor="white")
            rb.pack(side='left')
            tk.Label(frame, text=f"  ({exam_info[exam_type]})", font=("Arial", 9, "italic"), bg="white", fg="#666").pack(side='left')

    def _create_department_section(self, parent: tk.Frame):
        dept_frame = tk.LabelFrame(parent, text="Step 2: Select Departments & Subjects", font=("Arial", 12, "bold"), bg="white", fg="#2c3e50", padx=30, pady=20)
        dept_frame.pack(fill='x', pady=10)
        self.dept_vars = {}
        self.subject_containers = {}
        for dept in self.HALL_ORDER:
            self._create_department_row(dept_frame, dept)
        btn_container = tk.Frame(dept_frame, bg="white")
        btn_container.pack(fill='x', pady=(15, 0))
        tk.Button(btn_container, text="Select All", font=("Arial", 9, "bold"), bg="#007bff", fg="white", padx=15, pady=6, command=self.select_all_departments).pack(side='left', padx=5)
        tk.Button(btn_container, text="Deselect All", font=("Arial", 9, "bold"), bg="#6c757d", fg="white", padx=15, pady=6, command=self.deselect_all_departments).pack(side='left', padx=5)

    def _create_department_row(self, parent: tk.Frame, dept: str):
        dept_container = tk.Frame(parent, bg="#f9f9f9", relief="solid", bd=1)
        dept_container.pack(fill='x', pady=8, padx=5)
        dept_color = self.get_department_color(dept)
        dept_header = tk.Frame(dept_container, bg=dept_color)
        dept_header.pack(fill='x')
        var = tk.BooleanVar()
        self.dept_vars[dept] = var
        subject_container = tk.Frame(dept_container, bg="#f9f9f9")
        self.subject_containers[dept] = subject_container
        text_color = "#000" if dept_color in ["#F39C12"] else "#fff"
        cb = tk.Checkbutton(dept_header, text=f"   {dept}", variable=var, font=("Arial", 11, "bold"), bg=dept_color, fg=text_color, selectcolor=dept_color, activebackground=dept_color, activeforeground=text_color, command=lambda d=dept, v=var, sc=subject_container: self.on_department_toggle(d, v, sc))
        cb.pack(side='left', padx=10, pady=10)

    def _create_generate_section(self, parent: tk.Frame):
        generate_frame = tk.Frame(parent, bg="#f0f4f8")
        generate_frame.pack(pady=30)
        tk.Button(generate_frame, text="Generate Sequential Seating", font=("Arial", 13, "bold"), bg="#28a745", fg="white", width=35, height=2, command=self.generate_seating).pack()
        tk.Label(generate_frame, text="Students seated sequentially by registration number within department", font=("Arial", 9, "italic"), bg="#f0f4f8", fg="#666").pack(pady=(10, 0))

    def _create_navigation_section(self, parent: tk.Frame):
        button_frame = tk.Frame(parent, bg="#f0f4f8")
        button_frame.pack(pady=20)
        tk.Button(button_frame, text="<- Back", font=("Arial", 11), bg="#6c757d", fg="white", padx=20, pady=10, command=lambda: self.controller.show_frame("HallPage")).pack(side='left', padx=10)
        tk.Button(button_frame, text="Menu", font=("Arial", 11), bg="#495057", fg="white", padx=20, pady=10, command=lambda: self.controller.show_frame("UserPage")).pack(side='left', padx=10)

    def select_all_departments(self):
        for dept, var in self.dept_vars.items():
            if not var.get():
                var.set(True)
                self.on_department_toggle(dept, var, self.subject_containers[dept])

    def deselect_all_departments(self):
        for dept, var in self.dept_vars.items():
            if var.get():
                var.set(False)
                self.on_department_toggle(dept, var, self.subject_containers[dept])

    def generate_seating(self):
        exam_type = self.exam_var.get()
        if not exam_type:
            messagebox.showerror("Error", "Please select exam type")
            return
        selected_depts = [dept for dept, var in self.dept_vars.items() if var.get()]
        if not selected_depts:
            messagebox.showerror("Error", "Please select at least one department")
            return
        subject_filters = {}
        for dept in selected_depts:
            selected_subjects = self.get_selected_subjects(dept)
            if selected_subjects:
                subject_filters[dept] = selected_subjects
        loading = self._create_loading_dialog()
        try:
            payload = {"exam_type": exam_type, "departments": selected_depts, "halls": "auto"}
            if subject_filters:
                payload["subject_filters"] = subject_filters
            response = requests.post(f"{self.API_BASE}/allocate", json=payload, timeout=30)
            loading.destroy()
            if response.status_code == 200:
                data = response.json()
                allocations = data.get('allocations', [])
                if allocations:
                    self.show_visual_seating(allocations, data.get('total_students', 0), data.get('remaining_students', []), exam_type)
                else:
                    messagebox.showwarning("No Results", "No allocations generated")
            else:
                error = response.json().get('error', 'Unknown error')
                messagebox.showerror("Error", f"{error}")
        except requests.exceptions.ConnectionError:
            loading.destroy()
            messagebox.showerror("Connection Error", "Cannot connect to backend!\n\nPlease ensure:\n1. Backend server is running\n2. Server is on http://localhost:5000")
        except Exception as e:
            loading.destroy()
            messagebox.showerror("Error", f"Error: {str(e)}")

    def _create_loading_dialog(self) -> tk.Toplevel:
        loading = tk.Toplevel(self)
        loading.title("Generating...")
        loading.geometry("450x180")
        loading.configure(bg="#f8f9fa")
        loading.transient(self)
        loading.grab_set()
        loading.update_idletasks()
        x = (loading.winfo_screenwidth() // 2) - (loading.winfo_width() // 2)
        y = (loading.winfo_screenheight() // 2) - (loading.winfo_height() // 2)
        loading.geometry(f"+{x}+{y}")
        tk.Label(loading, text="Generating sequential seating...", font=("Arial", 12, "bold"), bg="#f8f9fa").pack(pady=30)
        tk.Label(loading, text="Sequential: BBA-001, BBA-002... then BCOM-001...", font=("Arial", 9), bg="#f8f9fa", fg="#666").pack(pady=5)
        tk.Label(loading, text="Column-by-column with mixed departments on benches", font=("Arial", 9), bg="#f8f9fa", fg="#666").pack(pady=5)
        loading.update()
        return loading

    def show_visual_seating(self, allocations: List, total_students: int, remaining: List, exam_type: str):
        win = tk.Toplevel(self)
        win.title(f"Sequential Seating - {exam_type}")
        win.geometry("1400x850")
        win.configure(bg="#f0f4f8")
        win.update_idletasks()
        x = (win.winfo_screenwidth() // 2) - (win.winfo_width() // 2)
        y = (win.winfo_screenheight() // 2) - (win.winfo_height() // 2)
        win.geometry(f"+{x}+{y}")
        header = tk.Frame(win, bg="#2c3e50")
        header.pack(fill='x')
        tk.Label(header, text=f"SEQUENTIAL SEATING - {exam_type}", font=("Arial", 20, "bold"), bg="#2c3e50", fg="white").pack(pady=15)
        total_seated = sum(a["seated_count"] for a in allocations)
        info_text = f"Total: {total_students} | Seated: {total_seated} | Remaining: {len(remaining)}"
        tk.Label(header, text=info_text, font=("Arial", 11), bg="#2c3e50", fg="#ecf0f1").pack(pady=(0, 5))
        tk.Label(header, text="Sequential by Reg No - Column-by-Column", font=("Arial", 9, "italic"), bg="#2c3e50", fg="#95a5a6").pack(pady=(0, 15))
        main_container = tk.Frame(win, bg="#f0f4f8")
        main_container.pack(fill='both', expand=True, padx=20, pady=20)
        canvas = tk.Canvas(main_container, bg="#f0f4f8", highlightthickness=0)
        v_scrollbar = tk.Scrollbar(main_container, orient="vertical", command=canvas.yview)
        h_scrollbar = tk.Scrollbar(main_container, orient="horizontal", command=canvas.xview)
        scroll_frame = tk.Frame(canvas, bg="#f0f4f8")
        scroll_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)

        def _on_popup_mousewheel(event):
            try:
                if canvas.winfo_exists():
                    canvas.yview_scroll(int(-1*(event.delta/120)), "units")
            except:
                pass

        win.bind_all("<MouseWheel>", _on_popup_mousewheel)
        canvas.grid(row=0, column=0, sticky="nsew")
        v_scrollbar.grid(row=0, column=1, sticky="ns")
        h_scrollbar.grid(row=1, column=0, sticky="ew")
        main_container.grid_rowconfigure(0, weight=1)
        main_container.grid_columnconfigure(0, weight=1)
        for idx, hall_data in enumerate(allocations):
            self.create_visual_hall(scroll_frame, hall_data, exam_type)
            if idx < len(allocations) - 1:
                tk.Frame(scroll_frame, height=3, bg="#bdc3c7").pack(fill='x', pady=20, padx=30)
        if remaining and len(remaining) > 0:
            warning_frame = tk.Frame(scroll_frame, bg="#fff3cd", relief="solid", bd=2)
            warning_frame.pack(fill='x', pady=10, padx=30)
            tk.Label(warning_frame, text=f"WARNING: {len(remaining)} students could not be seated", font=("Arial", 11, "bold"), bg="#fff3cd", fg="#856404").pack(pady=10)
            tk.Label(warning_frame, text="Possible reasons: Insufficient capacity or subject constraints", font=("Arial", 9), bg="#fff3cd", fg="#856404").pack(pady=(0, 10))

        def on_closing():
            try:
                win.unbind_all("<MouseWheel>")
            except:
                pass
            win.destroy()

        button_frame = tk.Frame(scroll_frame, bg="#f0f4f8")
        button_frame.pack(pady=30)
        tk.Button(button_frame, text="Save to File", font=("Arial", 12, "bold"), bg="#007bff", fg="white", padx=30, pady=12, command=lambda: self.save_seating(allocations, exam_type)).pack(side='left', padx=10)
        tk.Button(button_frame, text="Export as PDF", font=("Arial", 12, "bold"), bg="#28a745", fg="white", padx=30, pady=12, command=lambda: self.export_to_pdf(allocations, exam_type)).pack(side='left', padx=10)
        tk.Button(button_frame, text="Save as Image", font=("Arial", 12, "bold"), bg="#fd7e14", fg="white", padx=30, pady=12, command=lambda: self.export_as_image(allocations, exam_type)).pack(side='left', padx=10)
        tk.Button(button_frame, text="Close", font=("Arial", 12, "bold"), bg="#dc3545", fg="white", padx=30, pady=12, command=on_closing).pack(side='left', padx=10)
        win.protocol("WM_DELETE_WINDOW", on_closing)

    def create_visual_hall(self, parent: tk.Frame, hall_data: Dict, exam_type: str):
        hall_frame = tk.Frame(parent, bg="white", relief="solid", bd=2)
        hall_frame.pack(fill='x', pady=10, padx=30)
        hall_header = tk.Frame(hall_frame, bg="#3498db")
        hall_header.pack(fill='x')
        hall_name = hall_data.get("hall_name", "Unknown")
        seated = hall_data.get("seated_count", 0)
        capacity = hall_data.get("capacity", 0)
        util = (seated / capacity * 100) if capacity > 0 else 0
        tk.Label(hall_header, text=f"  {hall_name}", font=("Arial", 16, "bold"), bg="#3498db", fg="white").pack(side='left', pady=12, padx=20)
        tk.Label(hall_header, text=f"Seated: {seated}/{capacity} ({util:.1f}%)", font=("Arial", 11, "bold"), bg="#3498db", fg="white").pack(side='right', pady=12, padx=20)
        legend_frame = tk.Frame(hall_frame, bg="#ecf0f1")
        legend_frame.pack(fill='x', pady=5)
        tk.Label(legend_frame, text="Legend:", font=("Arial", 9, "bold"), bg="#ecf0f1").pack(side='left', padx=10)
        depts_in_hall = set()
        for row in hall_data.get('rows', []):
            for bench in row.get('benches', []):
                for student in bench.get('students', []):
                    dept = student.get('department', '')
                    if dept and dept != 'N/A':
                        depts_in_hall.add(dept)
        for dept in sorted(depts_in_hall):
            color = self.get_department_color(dept)
            fg = "#000" if color in ["#F39C12"] else "#fff"
            tk.Label(legend_frame, text=f"  {dept}  ", bg=color, font=("Arial", 8, "bold"), relief="solid", bd=1, fg=fg).pack(side='left', padx=5)
        students_per_bench = self.get_students_per_bench(exam_type)
        tk.Label(legend_frame, text=f"  {students_per_bench} per bench  ", bg="#95a5a6", fg="white", font=("Arial", 8, "bold"), relief="solid", bd=1).pack(side='right', padx=10)
        seating_frame = tk.Frame(hall_frame, bg="white", padx=15, pady=15)
        seating_frame.pack(fill='both', expand=True)
        rows = hall_data.get("rows", [])
        num_benches = len(rows[0].get("benches", [])) if rows else 0
        students_per_bench = self.get_students_per_bench(exam_type)
        seating_grid = tk.Frame(seating_frame, bg="white")
        seating_grid.pack(fill='both', expand=True)
        tk.Label(seating_grid, text="", width=4, bg="white").grid(row=0, column=0, padx=(0, 15), sticky='w')
        for col_idx in range(num_benches):
            header_frame = tk.Frame(seating_grid, bg="#34495e", relief="raised", bd=2)
            header_frame.grid(row=0, column=col_idx + 1, padx=8, pady=(0, 10), sticky='ew')
            tk.Label(header_frame, text=f"Bench {col_idx + 1}", font=("Arial", 10, "bold"), bg="#34495e", fg="white", pady=5).pack(fill='both', expand=True)
        for row_idx, row_data in enumerate(rows):
            tk.Label(seating_grid, text=f"R{row_idx + 1}", font=("Arial", 9, "bold"), bg="#34495e", fg="white", width=4, relief="raised").grid(row=row_idx + 1, column=0, padx=(0, 15), pady=3, sticky='w')
            benches = row_data.get("benches", [])
            for bench_idx, bench_data in enumerate(benches):
                bench_container = tk.Frame(seating_grid, bg="white")
                bench_container.grid(row=row_idx + 1, column=bench_idx + 1, padx=8, pady=3, sticky='ew')
                self.create_visual_bench_grid(bench_container, bench_data, bench_idx, students_per_bench)
        seating_grid.grid_columnconfigure(0, weight=0, minsize=50)
        for col_idx in range(num_benches):
            seating_grid.grid_columnconfigure(col_idx + 1, weight=1, uniform="bench")

    def create_visual_bench_grid(self, parent: tk.Frame, bench_data: Dict, bench_idx: int, students_per_bench: int):
        bench_frame = tk.Frame(parent, bg="#ecf0f1", relief="ridge", bd=2)
        bench_frame.pack(fill='both', expand=True)
        students = bench_data.get("students", [])
        if not students:
            tk.Label(bench_frame, text="[Empty]", font=("Arial", 8, "italic"), bg="#ecf0f1", fg="#999", width=12, height=4, padx=3, pady=2).pack(side='left', padx=1, pady=2)
        else:
            for student in students:
                dept = student.get("department", "")
                dept_color = self.get_department_color(dept)
                reg_no = student.get("reg_no", "N/A")
                subject = student.get("subject", "N/A")
                if len(subject) > 12:
                    subject = subject[:10] + ".."
                fg = "#000" if dept_color in ["#F39C12"] else "#fff"
                student_box = tk.Label(bench_frame, text=f"{reg_no}\n{subject}", font=("Arial", 8, "bold"), bg=dept_color, fg=fg, relief="solid", bd=1, width=12, height=3, padx=3, pady=3)
                student_box.pack(side='left', padx=1, pady=2)

    # ============================================================================
    # FIX 1: hex_to_rgb - fully guarded against empty/invalid hex strings
    # ============================================================================
    def hex_to_rgb(self, hex_color: str) -> Tuple[int, int, int]:
        """Convert hex color to RGB tuple - FIXED: handles empty/invalid strings"""
        try:
            if not hex_color:
                return (140, 236, 30)
            hex_color = str(hex_color).strip()
            if not hex_color:
                return (140, 236, 30)
            hex_color = hex_color.lstrip('#')
            if len(hex_color) != 6:
                return (140, 236, 30)
            # Validate all chars are valid hex
            int(hex_color, 16)  # will raise ValueError if invalid
            return (
                int(hex_color[0:2], 16),
                int(hex_color[2:4], 16),
                int(hex_color[4:6], 16)
            )
        except (ValueError, TypeError, AttributeError):
            return (140, 236, 30)

    def _color_to_reportlab(self, hex_color: str):
        """Convert hex color string to ReportLab color - FIXED"""
        r, g, b = self.hex_to_rgb(hex_color)
        return colors.Color(r / 255.0, g / 255.0, b / 255.0)

    # ============================================================================
    # FIX 2: export_as_image - fully debugged image export
    # ============================================================================
    def export_as_image(self, allocations: List, exam_type: str):
        """Export seating arrangement as a high-quality image - FULLY FIXED"""
        try:
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = filedialog.asksaveasfilename(
                defaultextension=".png",
                initialfile=f"Seating_Sequential_{exam_type}_{timestamp}.png",
                filetypes=[("PNG files", "*.png"), ("JPEG files", "*.jpg"), ("All files", "*.*")]
            )
            if not filename:
                return

            # Layout constants
            margin = 60
            header_height = 160
            hall_spacing = 60
            bench_width = 180
            bench_height = 100
            row_label_width = 55
            col_gap = 20
            row_gap = 15
            header_row_height = 45
            hall_header_h = 90
            legend_height = 50
            legend_gap = 15

            # Guard: skip halls with no rows
            valid_allocs = [h for h in allocations if h.get('rows')]

            if not valid_allocs:
                messagebox.showerror("Error", "No valid allocation data to export.")
                return

            max_benches = max(
                len(hall['rows'][0].get('benches', [])) for hall in valid_allocs
            )
            if max_benches == 0:
                messagebox.showerror("Error", "No bench data found.")
                return

            img_width = (margin * 2) + row_label_width + col_gap + (max_benches * bench_width) + ((max_benches - 1) * col_gap)
            img_width = max(img_width, 800)

            total_height = margin + header_height
            for hall in valid_allocs:
                num_rows = len(hall.get('rows', []))
                total_height += hall_header_h + legend_height + legend_gap
                total_height += header_row_height + (num_rows * (bench_height + row_gap))
                total_height += hall_spacing

            total_height += margin

            img = Image.new('RGB', (img_width, total_height), color='#f0f4f8')
            draw = ImageDraw.Draw(img)

            # Load fonts with fallback
            def load_font(size):
                for font_name in ["arial.ttf", "Arial.ttf", "DejaVuSans.ttf", "LiberationSans-Regular.ttf"]:
                    try:
                        return ImageFont.truetype(font_name, size)
                    except (IOError, OSError):
                        continue
                return ImageFont.load_default()

            title_font   = load_font(26)
            header_font  = load_font(18)
            info_font    = load_font(13)
            label_font   = load_font(11)
            student_font = load_font(10)
            small_font   = load_font(9)

            # ---- Main header background ----
            draw.rectangle([0, 0, img_width, header_height], fill='#2c3e50')

            title_text = f"SEQUENTIAL SEATING - {exam_type}"
            try:
                title_bbox = draw.textbbox((0, 0), title_text, font=title_font)
                title_w = title_bbox[2] - title_bbox[0]
            except AttributeError:
                title_w = len(title_text) * 14
            draw.text(((img_width - title_w) // 2, margin + 10), title_text, fill='white', font=title_font)

            total_seated = sum(a.get("seated_count", 0) for a in allocations)
            info_text = f"Total Seated: {total_seated}  |  Exam: {exam_type}  |  Sequential by Reg No"
            try:
                info_bbox = draw.textbbox((0, 0), info_text, font=info_font)
                info_w = info_bbox[2] - info_bbox[0]
            except AttributeError:
                info_w = len(info_text) * 7
            draw.text(((img_width - info_w) // 2, margin + 55), info_text, fill='#ecf0f1', font=info_font)

            gen_text = f"Generated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            try:
                gen_bbox = draw.textbbox((0, 0), gen_text, font=small_font)
                gen_w = gen_bbox[2] - gen_bbox[0]
            except AttributeError:
                gen_w = len(gen_text) * 6
            draw.text(((img_width - gen_w) // 2, margin + 85), gen_text, fill='#95a5a6', font=small_font)

            y_pos = header_height + margin

            # ---- Draw each hall ----
            for hall_data in valid_allocs:
                hall_name = hall_data.get("hall_name", "Unknown")
                seated    = hall_data.get("seated_count", 0)
                capacity  = hall_data.get("capacity", 0)
                util      = (seated / capacity * 100) if capacity > 0 else 0

                # Hall header bar
                draw.rectangle([margin, y_pos, img_width - margin, y_pos + hall_header_h],
                               fill='#3498db', outline='#2980b9', width=2)
                draw.text((margin + 15, y_pos + 15), f"  {hall_name}", fill='white', font=header_font)
                cap_text = f"Seated: {seated}/{capacity} ({util:.1f}%)"
                try:
                    cap_bbox = draw.textbbox((0, 0), cap_text, font=info_font)
                    cap_w = cap_bbox[2] - cap_bbox[0]
                except AttributeError:
                    cap_w = len(cap_text) * 7
                draw.text((img_width - margin - cap_w - 15, y_pos + 20), cap_text, fill='white', font=info_font)
                y_pos += hall_header_h + 5

                # Legend bar
                draw.rectangle([margin, y_pos, img_width - margin, y_pos + legend_height],
                               fill='#ecf0f1', outline='#bdc3c7', width=1)
                draw.text((margin + 10, y_pos + (legend_height // 2) - 6), "Legend:", fill='#2c3e50', font=label_font)

                depts_in_hall = set()
                for row in hall_data.get('rows', []):
                    for bench in row.get('benches', []):
                        for student in bench.get('students', []):
                            dept = student.get('department', '')
                            if dept and dept != 'N/A':
                                depts_in_hall.add(dept)

                legend_x = margin + 80
                for dept in sorted(depts_in_hall):
                    color_hex = self.get_department_color(dept)
                    rgb = self.hex_to_rgb(color_hex)
                    box_y1 = y_pos + 10
                    box_y2 = y_pos + legend_height - 10
                    draw.rectangle([legend_x, box_y1, legend_x + 110, box_y2], fill=rgb, outline='#000', width=1)
                    fg_color = (0, 0, 0) if color_hex in ["#F39C12"] else (255, 255, 255)
                    # Truncate dept label if too long
                    dept_label = dept if len(dept) <= 12 else dept[:11] + "."
                    draw.text((legend_x + 5, box_y1 + 5), dept_label, fill=fg_color, font=small_font)
                    legend_x += 125

                y_pos += legend_height + legend_gap

                # Seating grid
                rows_data = hall_data.get("rows", [])
                num_benches = len(rows_data[0].get("benches", [])) if rows_data else 0

                # Bench header row
                x_start = margin + row_label_width + col_gap
                for col_idx in range(num_benches):
                    bx1 = x_start + col_idx * (bench_width + col_gap)
                    bx2 = bx1 + bench_width
                    draw.rectangle([bx1, y_pos, bx2, y_pos + header_row_height],
                                   fill='#34495e', outline='#2c3e50', width=2)
                    bench_label = f"Bench {col_idx + 1}"
                    try:
                        bl_bbox = draw.textbbox((0, 0), bench_label, font=label_font)
                        bl_w = bl_bbox[2] - bl_bbox[0]
                    except AttributeError:
                        bl_w = len(bench_label) * 6
                    draw.text((bx1 + (bench_width - bl_w) // 2, y_pos + 14), bench_label, fill='white', font=label_font)

                y_pos += header_row_height + 5

                # Data rows
                for row_idx, row_data in enumerate(rows_data):
                    row_y1 = y_pos
                    row_y2 = y_pos + bench_height

                    # Row label
                    draw.rectangle([margin, row_y1, margin + row_label_width, row_y2],
                                   fill='#34495e', outline='#2c3e50', width=1)
                    row_label = f"R{row_idx + 1}"
                    try:
                        rl_bbox = draw.textbbox((0, 0), row_label, font=label_font)
                        rl_w = rl_bbox[2] - rl_bbox[0]
                        rl_h = rl_bbox[3] - rl_bbox[1]
                    except AttributeError:
                        rl_w, rl_h = 20, 12
                    draw.text((margin + (row_label_width - rl_w) // 2, row_y1 + (bench_height - rl_h) // 2), row_label, fill='white', font=label_font)

                    # Benches
                    benches = row_data.get("benches", [])
                    for bench_idx, bench_data in enumerate(benches):
                        bx1 = x_start + bench_idx * (bench_width + col_gap)
                        bx2 = bx1 + bench_width

                        draw.rectangle([bx1, row_y1, bx2, row_y2],
                                       fill='#ecf0f1', outline='#7f8c8d', width=2)

                        students = bench_data.get("students", [])
                        if not students:
                            draw.text((bx1 + 10, row_y1 + bench_height // 2 - 8), "[Empty]", fill='#999999', font=student_font)
                        else:
                            n = len(students)
                            s_width = (bench_width - 4) // n
                            for s_idx, student in enumerate(students):
                                dept      = student.get("department", "")
                                color_hex = self.get_department_color(dept)
                                rgb       = self.hex_to_rgb(color_hex)
                                fg_color  = (0, 0, 0) if color_hex in ["#F39C12"] else (255, 255, 255)

                                sx1 = bx1 + 2 + s_idx * s_width
                                sy1 = row_y1 + 2
                                sx2 = sx1 + s_width - 2
                                sy2 = row_y2 - 2
                                draw.rectangle([sx1, sy1, sx2, sy2], fill=rgb, outline='#000000', width=1)

                                reg_no  = str(student.get("reg_no", "N/A"))
                                subject = str(student.get("subject", "N/A"))
                                if len(subject) > 11:
                                    subject = subject[:9] + ".."

                                # Reg no - centered
                                try:
                                    rn_bbox = draw.textbbox((0, 0), reg_no, font=student_font)
                                    rn_w = rn_bbox[2] - rn_bbox[0]
                                except AttributeError:
                                    rn_w = len(reg_no) * 5
                                box_w = sx2 - sx1
                                draw.text((sx1 + max(0, (box_w - rn_w) // 2), sy1 + 12), reg_no, fill=fg_color, font=student_font)

                                # Subject - centered
                                try:
                                    subj_bbox = draw.textbbox((0, 0), subject, font=small_font)
                                    subj_w = subj_bbox[2] - subj_bbox[0]
                                except AttributeError:
                                    subj_w = len(subject) * 5
                                draw.text((sx1 + max(0, (box_w - subj_w) // 2), sy1 + 40), subject, fill=fg_color, font=small_font)

                    y_pos += bench_height + row_gap

                y_pos += hall_spacing

            img.save(filename, quality=95)
            messagebox.showinfo("Success", f"Image saved successfully!\n\nFile: {filename}")

        except ImportError:
            messagebox.showerror("Missing Library", "PIL (Pillow) library required.\n\nInstall: pip install Pillow")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export image: {str(e)}")

    # ============================================================================
    # FIX 3: export_to_pdf - VISUAL seating chart using reportlab canvas
    # ============================================================================
    def export_to_pdf(self, allocations: List, exam_type: str):
        """Export seating as a VISUAL PDF matching the on-screen layout - FULLY REWRITTEN"""
        try:
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                initialfile=f"Seating_Sequential_{exam_type}_{timestamp}.pdf",
                filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
            )
            if not filename:
                return

            from reportlab.pdfgen import canvas as pdf_canvas
            from reportlab.lib.pagesizes import landscape, A4
            from reportlab.lib import colors as rl_colors

            page_w, page_h = landscape(A4)
            c = pdf_canvas.Canvas(filename, pagesize=(page_w, page_h))

            margin       = 30
            bench_w      = 0  # calculated dynamically per hall
            bench_h      = 65
            row_label_w  = 35
            col_gap      = 8
            row_gap      = 8
            hdr_row_h    = 22
            hall_hdr_h   = 40
            legend_h     = 28
            hall_gap     = 30
            page_margin  = 30

            def draw_page_header(c, exam_type, page_num):
                """Draw top banner on each page"""
                c.setFillColor(colors.HexColor('#2c3e50'))
                c.rect(0, page_h - 45, page_w, 45, fill=1, stroke=0)
                c.setFillColor(rl_colors.white)
                c.setFont("Helvetica-Bold", 14)
                c.drawCentredString(page_w / 2, page_h - 28, f"SEQUENTIAL SEATING - {exam_type}")
                c.setFont("Helvetica", 8)
                c.setFillColor(rl_colors.Color(0.6, 0.6, 0.6))
                c.drawRightString(page_w - page_margin, 10, f"Page {page_num}  |  Generated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}")

            valid_allocs = [h for h in allocations if h.get('rows')]
            page_num = 1

            for hall_idx, hall_data in enumerate(valid_allocs):
                hall_name = hall_data.get("hall_name", "Unknown")
                seated    = hall_data.get("seated_count", 0)
                capacity  = hall_data.get("capacity", 0)
                util      = (seated / capacity * 100) if capacity > 0 else 0

                rows_data   = hall_data.get("rows", [])
                num_benches = len(rows_data[0].get("benches", [])) if rows_data else 0
                num_rows    = len(rows_data)

                if num_benches == 0:
                    continue

                # Dynamic bench width to fill page
                avail_w = page_w - 2 * margin - row_label_w - col_gap
                bench_w = max(80, (avail_w - (num_benches - 1) * col_gap) / num_benches)

                # Calculate total height needed for this hall
                hall_content_h = (hall_hdr_h + 5 + legend_h + 10 +
                                  hdr_row_h + 5 +
                                  num_rows * (bench_h + row_gap))

                # Start new page
                draw_page_header(c, exam_type, page_num)

                # y starts below header banner
                y = page_h - 45 - page_margin

                # ---- Hall header bar ----
                c.setFillColor(colors.HexColor('#3498db'))
                c.rect(margin, y - hall_hdr_h, page_w - 2 * margin, hall_hdr_h, fill=1, stroke=0)
                c.setFillColor(rl_colors.white)
                c.setFont("Helvetica-Bold", 13)
                c.drawString(margin + 12, y - hall_hdr_h + 24, f"  {hall_name}")
                c.setFont("Helvetica", 10)
                cap_str = f"Seated: {seated}/{capacity} ({util:.1f}%)"
                c.drawRightString(page_w - margin - 12, y - hall_hdr_h + 24, cap_str)
                y -= hall_hdr_h + 5

                # ---- Legend bar ----
                c.setFillColor(colors.HexColor('#ecf0f1'))
                c.rect(margin, y - legend_h, page_w - 2 * margin, legend_h, fill=1, stroke=1)
                c.setFillColor(rl_colors.black)
                c.setFont("Helvetica-Bold", 9)
                c.drawString(margin + 8, y - legend_h + 8, "Legend:")

                depts_in_hall = set()
                for row in rows_data:
                    for bench in row.get('benches', []):
                        for student in bench.get('students', []):
                            dept = student.get('department', '')
                            if dept and dept != 'N/A':
                                depts_in_hall.add(dept)

                lx = margin + 70
                for dept in sorted(depts_in_hall):
                    ch = self.get_department_color(dept)
                    c.setFillColor(colors.HexColor(ch))
                    c.rect(lx, y - legend_h + 6, 90, 16, fill=1, stroke=1)
                    fg = rl_colors.black if ch == "#F39C12" else rl_colors.white
                    c.setFillColor(fg)
                    c.setFont("Helvetica-Bold", 7)
                    dept_label = dept if len(dept) <= 13 else dept[:12] + "."
                    c.drawString(lx + 4, y - legend_h + 11, dept_label)
                    lx += 100

                y -= legend_h + 10

                # ---- Bench column headers ----
                x_start = margin + row_label_w + col_gap
                for col_idx in range(num_benches):
                    bx = x_start + col_idx * (bench_w + col_gap)
                    c.setFillColor(colors.HexColor('#34495e'))
                    c.rect(bx, y - hdr_row_h, bench_w, hdr_row_h, fill=1, stroke=1)
                    c.setFillColor(rl_colors.white)
                    c.setFont("Helvetica-Bold", 9)
                    c.drawCentredString(bx + bench_w / 2, y - hdr_row_h + 7, f"Bench {col_idx + 1}")

                y -= hdr_row_h + 5

                # ---- Data rows ----
                for row_idx, row_data in enumerate(rows_data):
                    ry1 = y - bench_h  # bottom of bench box
                    ry_top = y         # top of bench box

                    # Row label
                    c.setFillColor(colors.HexColor('#34495e'))
                    c.rect(margin, ry1, row_label_w, bench_h, fill=1, stroke=1)
                    c.setFillColor(rl_colors.white)
                    c.setFont("Helvetica-Bold", 9)
                    c.drawCentredString(margin + row_label_w / 2, ry1 + bench_h / 2 - 5, f"R{row_idx + 1}")

                    # Benches in this row
                    benches = row_data.get("benches", [])
                    for bench_idx, bench_data in enumerate(benches):
                        bx = x_start + bench_idx * (bench_w + col_gap)

                        # Bench background
                        c.setFillColor(colors.HexColor('#ecf0f1'))
                        c.rect(bx, ry1, bench_w, bench_h, fill=1, stroke=1)

                        students = bench_data.get("students", [])
                        if not students:
                            c.setFillColor(rl_colors.Color(0.6, 0.6, 0.6))
                            c.setFont("Helvetica-Oblique", 8)
                            c.drawCentredString(bx + bench_w / 2, ry1 + bench_h / 2 - 4, "[Empty]")
                        else:
                            n = len(students)
                            sw = (bench_w - 4) / n
                            for s_idx, student in enumerate(students):
                                dept      = student.get("department", "")
                                color_hex = self.get_department_color(dept)
                                reg_no    = str(student.get("reg_no", "N/A"))
                                subject   = str(student.get("subject", "N/A"))
                                if len(subject) > 10:
                                    subject = subject[:8] + ".."

                                sx = bx + 2 + s_idx * sw
                                sy = ry1 + 2
                                sw2 = sw - 2
                                sh2 = bench_h - 4

                                c.setFillColor(colors.HexColor(color_hex))
                                c.rect(sx, sy, sw2, sh2, fill=1, stroke=1)

                                fg = rl_colors.black if color_hex == "#F39C12" else rl_colors.white
                                c.setFillColor(fg)

                                # Reg no
                                c.setFont("Helvetica-Bold", 8)
                                c.drawCentredString(sx + sw2 / 2, sy + sh2 - 18, reg_no)

                                # Subject
                                c.setFont("Helvetica", 7)
                                c.drawCentredString(sx + sw2 / 2, sy + sh2 - 32, subject)

                                # Department (abbreviated)
                                dept_short = dept.replace("III ", "").strip() if dept else ""
                                if len(dept_short) > 8:
                                    dept_short = dept_short[:7] + "."
                                c.setFont("Helvetica-Oblique", 6)
                                c.drawCentredString(sx + sw2 / 2, sy + 6, dept_short)

                    y -= bench_h + row_gap

                # Save page and start new one for next hall
                c.showPage()
                page_num += 1

            # Summary page
            draw_page_header(c, exam_type, page_num)
            c.setFillColor(colors.HexColor('#2c3e50'))
            c.setFont("Helvetica-Bold", 16)
            c.drawCentredString(page_w / 2, page_h - 80, "SEATING SUMMARY")

            total_seated   = sum(a.get("seated_count", 0) for a in allocations)
            total_capacity = sum(a.get("capacity", 0) for a in allocations)
            overall_util   = (total_seated / total_capacity * 100) if total_capacity > 0 else 0

            sy = page_h - 120
            c.setFont("Helvetica", 11)
            c.setFillColor(rl_colors.black)
            summary_lines = [
                f"Exam Type:          {exam_type}",
                f"Total Halls:        {len(allocations)}",
                f"Total Capacity:     {total_capacity}",
                f"Total Seated:       {total_seated}",
                f"Overall Utilization:{overall_util:.1f}%",
                f"Generated:          {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            ]
            for line in summary_lines:
                c.drawString(page_w / 2 - 120, sy, line)
                sy -= 22

            sy -= 20
            c.setFont("Helvetica-Bold", 11)
            c.drawString(page_w / 2 - 120, sy, "Hall-wise Breakdown:")
            sy -= 18
            c.setFont("Helvetica", 10)
            for hall in allocations:
                s = hall.get("seated_count", 0)
                cap = hall.get("capacity", 0)
                u = (s / cap * 100) if cap > 0 else 0
                c.drawString(page_w / 2 - 120, sy, f"  {hall.get('hall_name','?'):25s}  Seated: {s}/{cap}  ({u:.1f}%)")
                sy -= 16

            c.showPage()
            c.save()
            messagebox.showinfo("Success", f"PDF exported successfully!\n\nFile: {filename}\n\nTotal Seated: {total_seated}/{total_capacity}")

        except ImportError:
            messagebox.showerror("Missing Library", "ReportLab library required.\n\nInstall: pip install reportlab")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export PDF: {str(e)}")

    def save_seating(self, allocations: List, exam_type: str):
        try:
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = filedialog.asksaveasfilename(
                defaultextension=".txt",
                initialfile=f"Seating_Sequential_{exam_type}_{timestamp}.txt",
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
            )
            if not filename:
                return
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("=" * 80 + "\n")
                f.write(f"SEQUENTIAL SEATING ARRANGEMENT - {exam_type}\n")
                f.write(f"Generated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Allocation: Sequential by Reg No (Column by Column)\n")
                f.write("=" * 80 + "\n\n")
                total_seated = 0
                total_capacity = 0
                for hall_data in allocations:
                    f.write(f"\n{'='*80}\n")
                    f.write(f"HALL: {hall_data.get('hall_name', 'Unknown')}\n")
                    seated = hall_data.get('seated_count', 0)
                    capacity = hall_data.get('capacity', 0)
                    util = (seated / capacity * 100) if capacity > 0 else 0
                    total_seated += seated
                    total_capacity += capacity
                    f.write(f"Seated: {seated}/{capacity} ({util:.1f}% utilization)\n")
                    f.write(f"{'='*80}\n\n")
                    rows = hall_data.get("rows", [])
                    for row_idx, row_data in enumerate(rows):
                        f.write(f"\nRow {row_idx + 1}:\n")
                        f.write("-" * 80 + "\n")
                        benches = row_data.get("benches", [])
                        for bench_idx, bench_data in enumerate(benches):
                            f.write(f"\n  Bench {bench_idx + 1}:\n")
                            students = bench_data.get("students", [])
                            if not students:
                                f.write("    [Empty]\n")
                                continue
                            for student in students:
                                f.write(f"    - Reg No: {student.get('reg_no','N/A')}  Roll: {student.get('roll_no','N/A')}\n")
                                f.write(f"      Dept: {student.get('department','N/A')}  Subject: {student.get('subject','N/A')}\n\n")
                f.write("\n" + "=" * 80 + "\n")
                f.write("SUMMARY\n")
                f.write("=" * 80 + "\n")
                f.write(f"Total Halls: {len(allocations)}\n")
                f.write(f"Total Capacity: {total_capacity}\n")
                f.write(f"Total Seated: {total_seated}\n")
                overall_util = (total_seated / total_capacity * 100) if total_capacity > 0 else 0
                f.write(f"Overall Utilization: {overall_util:.1f}%\n")
                f.write("=" * 80 + "\n")
            messagebox.showinfo("Success", f"Seating saved!\n\nFile: {filename}\n\nTotal Seated: {total_seated}/{total_capacity}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save: {str(e)}")
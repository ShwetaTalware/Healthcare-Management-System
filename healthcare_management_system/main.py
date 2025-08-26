import tkinter as tk
from tkinter import ttk, messagebox, PhotoImage
from ttkthemes import ThemedTk
from PIL import Image, ImageTk
from modules.database import Database
import datetime
import os

class HealthcareApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Healthcare Management System")
        self.root.geometry("1200x700")
        self.root.resizable(True, True)
        
        # Initialize database
        self.db = Database()
        
        # Style configuration
        self.style = ttk.Style()
        self.style.configure('TFrame', background='#f0f8ff')
        self.style.configure('TLabel', background='#f0f8ff', font=('Arial', 10))
        self.style.configure('TButton', font=('Arial', 10), padding=5)
        self.style.configure('Header.TLabel', font=('Arial', 14, 'bold'))
        self.style.configure('Title.TLabel', font=('Arial', 18, 'bold'), foreground='#2e8b57')
        
        # Main container
        self.main_frame = ttk.Frame(self.root)
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Header
        self.header_frame = ttk.Frame(self.main_frame)
        self.header_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.title_label = ttk.Label(
            self.header_frame, 
            text="Healthcare Management System",
            style='Title.TLabel'
        )
        self.title_label.pack()
        
        # Navigation
        self.nav_frame = ttk.Frame(self.main_frame)
        self.nav_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.create_nav_buttons()
        
        # Content area
        self.content_frame = ttk.Frame(self.main_frame)
        self.content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Show dashboard by default
        self.show_dashboard()
        
    def create_nav_buttons(self):
        buttons = [
            ("Dashboard", self.show_dashboard),
            ("Patients", self.show_patients),
            ("Doctors", self.show_doctors),
            ("Appointments", self.show_appointments),
            ("Medical Records", self.show_medical_records),
            ("Reports", self.show_reports),
            ("Exit", self.exit_app)
        ]
        
        for text, command in buttons:
            btn = ttk.Button(
                self.nav_frame,
                text=text,
                command=command,
                width=15
            )
            btn.pack(side=tk.LEFT, padx=5)
    
    def clear_content(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()
    
    def show_dashboard(self):
        self.clear_content()
        
        # Dashboard content
        welcome_label = ttk.Label(
            self.content_frame,
            text="Welcome to Healthcare Management System",
            style='Header.TLabel'
        )
        welcome_label.pack(pady=20)
        
        # Stats frame
        stats_frame = ttk.Frame(self.content_frame)
        stats_frame.pack(fill=tk.X, pady=20)
        
        # Get stats from database
        total_patients = self.db.fetch_one("SELECT COUNT(*) FROM patients")[0]
        total_doctors = self.db.fetch_one("SELECT COUNT(*) FROM doctors")[0]
        today_appointments = self.db.fetch_one(
            "SELECT COUNT(*) FROM appointments WHERE DATE(appointment_date) = %s",
            (datetime.date.today(),)
        )[0]
        
        stats = [
            ("Total Patients", total_patients, "#4682b4"),
            ("Total Doctors", total_doctors, "#5f9ea0"),
            ("Today's Appointments", today_appointments, "#daa520")
        ]
        
        for text, value, color in stats:
            frame = ttk.Frame(stats_frame, relief=tk.RAISED, borderwidth=1)
            frame.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5)
            
            label = ttk.Label(frame, text=text, style='TLabel')
            label.pack(pady=5)
            
            value_label = ttk.Label(
                frame,
                text=str(value),
                font=('Arial', 24, 'bold'),
                foreground=color
            )
            value_label.pack(pady=5)
    
    def show_patients(self):
        self.clear_content()
        
        # Patients management frame
        management_frame = ttk.Frame(self.content_frame)
        management_frame.pack(fill=tk.X, pady=10)
        
        # Add patient button
        add_btn = ttk.Button(
            management_frame,
            text="Add New Patient",
            command=self.show_add_patient_form
        )
        add_btn.pack(side=tk.LEFT, padx=5)
        
        # Search frame
        search_frame = ttk.Frame(self.content_frame)
        search_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(search_frame, text="Search:").pack(side=tk.LEFT, padx=5)
        
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=30)
        search_entry.pack(side=tk.LEFT, padx=5)
        
        search_btn = ttk.Button(
            search_frame,
            text="Search",
            command=self.search_patients
        )
        search_btn.pack(side=tk.LEFT, padx=5)
        
        # Patients table
        table_frame = ttk.Frame(self.content_frame)
        table_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ("ID", "Name", "DOB", "Age", "Gender", "Blood Type", "Phone", "Email")
        self.patients_table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse"
        )
        
        for col in columns:
            self.patients_table.heading(col, text=col)
            self.patients_table.column(col, width=100, anchor=tk.CENTER)
        
        self.patients_table.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.patients_table.yview
        )
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.patients_table.configure(yscrollcommand=scrollbar.set)
        
        # Action buttons
        action_frame = ttk.Frame(self.content_frame)
        action_frame.pack(fill=tk.X, pady=10)
        
        view_btn = ttk.Button(
            action_frame,
            text="View Details",
            command=self.view_patient_details
        )
        view_btn.pack(side=tk.LEFT, padx=5)
        
        edit_btn = ttk.Button(
            action_frame,
            text="Edit",
            command=self.edit_patient
        )
        edit_btn.pack(side=tk.LEFT, padx=5)
        
        delete_btn = ttk.Button(
            action_frame,
            text="Delete",
            command=self.delete_patient
        )
        delete_btn.pack(side=tk.LEFT, padx=5)
        
        # Load patients data
        self.load_patients_data()
    
    def load_patients_data(self, search_term=None):
        # Clear existing data
        for item in self.patients_table.get_children():
            self.patients_table.delete(item)
        
        # Fetch data from database
        if search_term:
            query = """
                SELECT patient_id, CONCAT(first_name, ' ', last_name), dob, 
                       calculate_age(dob), gender, blood_type, phone, email
                FROM patients
                WHERE first_name LIKE %s OR last_name LIKE %s OR phone LIKE %s OR email LIKE %s
            """
            params = (f"%{search_term}%", f"%{search_term}%", f"%{search_term}%", f"%{search_term}%")
            patients = self.db.fetch_all(query, params)
        else:
            query = """
                SELECT patient_id, CONCAT(first_name, ' ', last_name), dob, 
                       calculate_age(dob), gender, blood_type, phone, email
                FROM patients
            """
            patients = self.db.fetch_all(query)
        
        # Insert data into table
        if patients:
            for patient in patients:
                self.patients_table.insert("", tk.END, values=patient)
    
    def search_patients(self):
        search_term = self.search_var.get()
        self.load_patients_data(search_term)
    
    def show_add_patient_form(self):
        self.clear_content()
        
        # Form frame
        form_frame = ttk.Frame(self.content_frame)
        form_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Form fields
        fields = [
            ("First Name:", "entry"),
            ("Last Name:", "entry"),
            ("Date of Birth:", "entry"),
            ("Gender:", "combobox", ["Male", "Female", "Other"]),
            ("Blood Type:", "combobox", ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]),
            ("Phone:", "entry"),
            ("Email:", "entry"),
            ("Address:", "text")
        ]
        
        self.patient_form_vars = {}
        
        for i, (label_text, field_type, *options) in enumerate(fields):
            frame = ttk.Frame(form_frame)
            frame.grid(row=i, column=0, sticky="ew", pady=5)
            
            label = ttk.Label(frame, text=label_text, width=15)
            label.pack(side=tk.LEFT, padx=5)
            
            if field_type == "entry":
                var = tk.StringVar()
                entry = ttk.Entry(frame, textvariable=var, width=30)
                entry.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5)
                self.patient_form_vars[label_text] = var
            elif field_type == "combobox":
                var = tk.StringVar()
                combobox = ttk.Combobox(frame, textvariable=var, values=options[0], width=28)
                combobox.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5)
                self.patient_form_vars[label_text] = var
            elif field_type == "text":
                var = tk.StringVar()
                text = tk.Text(frame, width=30, height=4)
                text.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5)
                self.patient_form_vars[label_text] = text
        
        # Buttons frame
        buttons_frame = ttk.Frame(form_frame)
        buttons_frame.grid(row=len(fields), column=0, sticky="e", pady=10)
        
        save_btn = ttk.Button(
            buttons_frame,
            text="Save Patient",
            command=self.save_patient
        )
        save_btn.pack(side=tk.LEFT, padx=5)
        
        cancel_btn = ttk.Button(
            buttons_frame,
            text="Cancel",
            command=self.show_patients
        )
        cancel_btn.pack(side=tk.LEFT, padx=5)
    
    def save_patient(self):
        # Get form data
        try:
            first_name = self.patient_form_vars["First Name:"].get()
            last_name = self.patient_form_vars["Last Name:"].get()
            dob = self.patient_form_vars["Date of Birth:"].get()
            gender = self.patient_form_vars["Gender:"].get()
            blood_type = self.patient_form_vars["Blood Type:"].get()
            phone = self.patient_form_vars["Phone:"].get()
            email = self.patient_form_vars["Email:"].get()
            address = self.patient_form_vars["Address:"].get("1.0", tk.END).strip()
            
            # Validate required fields
            if not all([first_name, last_name, dob, gender]):
                messagebox.showerror("Error", "Please fill in all required fields")
                return
            
            # Call stored procedure with exception handling
            result = self.db.call_procedure(
                "add_patient",
                (first_name, last_name, dob, gender, blood_type, phone, email, address)
            )
            
            if result:
                messagebox.showinfo("Success", "Patient added successfully")
                self.show_patients()
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save patient: {str(e)}")
    
    def view_patient_details(self):
        selected_item = self.patients_table.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select a patient first")
            return
        
        patient_id = self.patients_table.item(selected_item)["values"][0]
        
        # Fetch patient details
        query = """
            SELECT p.*, calculate_age(p.dob) as age
            FROM patients p
            WHERE p.patient_id = %s
        """
        patient = self.db.fetch_one(query, (patient_id,))
        
        if not patient:
            messagebox.showerror("Error", "Patient not found")
            return
        
        # Create details window
        details_window = tk.Toplevel(self.root)
        details_window.title("Patient Details")
        details_window.geometry("600x500")
        
        # Header
        header_frame = ttk.Frame(details_window)
        header_frame.pack(fill=tk.X, padx=10, pady=10)
        
        name = f"{patient[1]} {patient[2]}"
        ttk.Label(
            header_frame,
            text=name,
            style='Header.TLabel'
        ).pack()
        
        # Details frame
        details_frame = ttk.Frame(details_window)
        details_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Patient details
        labels = [
            ("Patient ID:", patient[0]),
            ("Date of Birth:", patient[3]),
            ("Age:", patient[9]),
            ("Gender:", patient[4]),
            ("Blood Type:", patient[5]),
            ("Phone:", patient[6]),
            ("Email:", patient[7]),
            ("Address:", patient[8]),
            ("Registration Date:", patient[10])
        ]
        
        for i, (label_text, value) in enumerate(labels):
            frame = ttk.Frame(details_frame)
            frame.grid(row=i, column=0, sticky="w", pady=2)
            
            ttk.Label(frame, text=label_text, width=15).pack(side=tk.LEFT)
            ttk.Label(frame, text=value).pack(side=tk.LEFT)
        
        # Appointments section
        ttk.Label(
            details_frame,
            text="Appointments:",
            style='Header.TLabel'
        ).grid(row=len(labels), column=0, sticky="w", pady=(10, 5))
        
        # Call procedure with cursor
        appointments = self.db.call_procedure("get_patient_appointments", (patient_id,))
        
        if appointments and appointments[0]:
            for i, appt in enumerate(appointments[0]):
                appt_frame = ttk.Frame(details_frame)
                appt_frame.grid(row=len(labels)+1+i, column=0, sticky="w", pady=2)
                
                ttk.Label(appt_frame, text=f"#{appt[0]} - {appt[1]}").pack(side=tk.LEFT)
                ttk.Label(appt_frame, text=f" on {appt[2]}").pack(side=tk.LEFT)
                ttk.Label(appt_frame, text=f" ({appt[4]})").pack(side=tk.LEFT)
        else:
            ttk.Label(
                details_frame,
                text="No appointments found",
                foreground="gray"
            ).grid(row=len(labels)+1, column=0, sticky="w")
    
    def edit_patient(self):
        selected_item = self.patients_table.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select a patient first")
            return
        
        patient_id = self.patients_table.item(selected_item)["values"][0]
        
        # Fetch patient details
        query = "SELECT * FROM patients WHERE patient_id = %s"
        patient = self.db.fetch_one(query, (patient_id,))
        
        if not patient:
            messagebox.showerror("Error", "Patient not found")
            return
        
        # Show edit form with existing data
        self.clear_content()
        
        # Form frame
        form_frame = ttk.Frame(self.content_frame)
        form_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Form fields
        fields = [
            ("First Name:", "entry", patient[1]),
            ("Last Name:", "entry", patient[2]),
            ("Date of Birth:", "entry", patient[3]),
            ("Gender:", "combobox", ["Male", "Female", "Other"], patient[4]),
            ("Blood Type:", "combobox", ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"], patient[5]),
            ("Phone:", "entry", patient[6]),
            ("Email:", "entry", patient[7]),
            ("Address:", "text", patient[8])
        ]
        
        self.patient_form_vars = {}
        self.editing_patient_id = patient_id
        
        for i, (label_text, field_type, *options) in enumerate(fields):
            frame = ttk.Frame(form_frame)
            frame.grid(row=i, column=0, sticky="ew", pady=5)
            
            label = ttk.Label(frame, text=label_text, width=15)
            label.pack(side=tk.LEFT, padx=5)
            
            if field_type == "entry":
                var = tk.StringVar(value=options[0])
                entry = ttk.Entry(frame, textvariable=var, width=30)
                entry.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5)
                self.patient_form_vars[label_text] = var
            elif field_type == "combobox":
                var = tk.StringVar(value=options[-1])
                combobox = ttk.Combobox(frame, textvariable=var, values=options[0], width=28)
                combobox.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5)
                self.patient_form_vars[label_text] = var
            elif field_type == "text":
                text = tk.Text(frame, width=30, height=4)
                text.insert("1.0", options[0])
                text.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5)
                self.patient_form_vars[label_text] = text
        
        # Buttons frame
        buttons_frame = ttk.Frame(form_frame)
        buttons_frame.grid(row=len(fields), column=0, sticky="e", pady=10)
        
        update_btn = ttk.Button(
            buttons_frame,
            text="Update Patient",
            command=self.update_patient
        )
        update_btn.pack(side=tk.LEFT, padx=5)
        
        cancel_btn = ttk.Button(
            buttons_frame,
            text="Cancel",
            command=self.show_patients
        )
        cancel_btn.pack(side=tk.LEFT, padx=5)
    
    def update_patient(self):
        # Get form data
        try:
            first_name = self.patient_form_vars["First Name:"].get()
            last_name = self.patient_form_vars["Last Name:"].get()
            dob = self.patient_form_vars["Date of Birth:"].get()
            gender = self.patient_form_vars["Gender:"].get()
            blood_type = self.patient_form_vars["Blood Type:"].get()
            phone = self.patient_form_vars["Phone:"].get()
            email = self.patient_form_vars["Email:"].get()
            address = self.patient_form_vars["Address:"].get("1.0", tk.END).strip()
            
            # Validate required fields
            if not all([first_name, last_name, dob, gender]):
                messagebox.showerror("Error", "Please fill in all required fields")
                return
            
            # Update query
            query = """
                UPDATE patients
                SET first_name = %s, last_name = %s, dob = %s, gender = %s,
                    blood_type = %s, phone = %s, email = %s, address = %s
                WHERE patient_id = %s
            """
            params = (
                first_name, last_name, dob, gender,
                blood_type, phone, email, address,
                self.editing_patient_id
            )
            
            if self.db.execute_query(query, params):
                messagebox.showinfo("Success", "Patient updated successfully")
                self.show_patients()
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update patient: {str(e)}")
    
    def delete_patient(self):
        selected_item = self.patients_table.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select a patient first")
            return
        
        patient_id = self.patients_table.item(selected_item)["values"][0]
        patient_name = self.patients_table.item(selected_item)["values"][1]
        
        # Confirm deletion
        if not messagebox.askyesno("Confirm", f"Delete patient {patient_name}?"):
            return
        
        # Delete query with nested query to check for appointments first
        query = """
            DELETE FROM patients
            WHERE patient_id = %s
            AND NOT EXISTS (
                SELECT 1 FROM appointments
                WHERE patient_id = %s AND status = 'Scheduled'
            )
        """
        params = (patient_id, patient_id)
        
        if self.db.execute_query(query, params):
            if self.db.cursor.rowcount > 0:
                messagebox.showinfo("Success", "Patient deleted successfully")
                self.load_patients_data()
            else:
                messagebox.showerror(
                    "Error", 
                    "Cannot delete patient with scheduled appointments"
                )
    
    def show_doctors(self):
        self.clear_content()
        
        # Doctors management frame
        management_frame = ttk.Frame(self.content_frame)
        management_frame.pack(fill=tk.X, pady=10)
        
        # Add doctor button
        add_btn = ttk.Button(
            management_frame,
            text="Add New Doctor",
            command=self.show_add_doctor_form
        )
        add_btn.pack(side=tk.LEFT, padx=5)
        
        # Doctors table
        table_frame = ttk.Frame(self.content_frame)
        table_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ("ID", "Name", "Specialization", "Phone", "Email", "Hire Date")
        self.doctors_table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse"
        )
        
        for col in columns:
            self.doctors_table.heading(col, text=col)
            self.doctors_table.column(col, width=120, anchor=tk.CENTER)
        
        self.doctors_table.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.doctors_table.yview
        )
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.doctors_table.configure(yscrollcommand=scrollbar.set)
        
        # Action buttons
        action_frame = ttk.Frame(self.content_frame)
        action_frame.pack(fill=tk.X, pady=10)
        
        view_btn = ttk.Button(
            action_frame,
            text="View Details",
            command=self.view_doctor_details
        )
        view_btn.pack(side=tk.LEFT, padx=5)
        
        edit_btn = ttk.Button(
            action_frame,
            text="Edit",
            command=self.edit_doctor
        )
        edit_btn.pack(side=tk.LEFT, padx=5)
        
        delete_btn = ttk.Button(
            action_frame,
            text="Delete",
            command=self.delete_doctor
        )
        delete_btn.pack(side=tk.LEFT, padx=5)
        
        # Load doctors data
        self.load_doctors_data()
    
    def load_doctors_data(self):
        # Clear existing data
        for item in self.doctors_table.get_children():
            self.doctors_table.delete(item)
        
        # Fetch data from database
        query = """
            SELECT doctor_id, CONCAT(first_name, ' ', last_name), 
                   specialization, phone, email, hire_date
            FROM doctors
        """
        doctors = self.db.fetch_all(query)
        
        # Insert data into table
        if doctors:
            for doctor in doctors:
                self.doctors_table.insert("", tk.END, values=doctor)
    
    def show_add_doctor_form(self):
        self.clear_content()
        
        # Form frame
        form_frame = ttk.Frame(self.content_frame)
        form_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Form fields
        fields = [
            ("First Name:", "entry"),
            ("Last Name:", "entry"),
            ("Specialization:", "entry"),
            ("Phone:", "entry"),
            ("Email:", "entry"),
            ("Hire Date:", "entry")
        ]
        
        self.doctor_form_vars = {}
        
        for i, (label_text, field_type) in enumerate(fields):
            frame = ttk.Frame(form_frame)
            frame.grid(row=i, column=0, sticky="ew", pady=5)
            
            label = ttk.Label(frame, text=label_text, width=15)
            label.pack(side=tk.LEFT, padx=5)
            
            var = tk.StringVar()
            entry = ttk.Entry(frame, textvariable=var, width=30)
            entry.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5)
            self.doctor_form_vars[label_text] = var
        
        # Buttons frame
        buttons_frame = ttk.Frame(form_frame)
        buttons_frame.grid(row=len(fields), column=0, sticky="e", pady=10)
        
        save_btn = ttk.Button(
            buttons_frame,
            text="Save Doctor",
            command=self.save_doctor
        )
        save_btn.pack(side=tk.LEFT, padx=5)
        
        cancel_btn = ttk.Button(
            buttons_frame,
            text="Cancel",
            command=self.show_doctors
        )
        cancel_btn.pack(side=tk.LEFT, padx=5)
    
    def save_doctor(self):
        # Get form data
        try:
            first_name = self.doctor_form_vars["First Name:"].get()
            last_name = self.doctor_form_vars["Last Name:"].get()
            specialization = self.doctor_form_vars["Specialization:"].get()
            phone = self.doctor_form_vars["Phone:"].get()
            email = self.doctor_form_vars["Email:"].get()
            hire_date = self.doctor_form_vars["Hire Date:"].get()
            
            # Validate required fields
            if not all([first_name, last_name, specialization, hire_date]):
                messagebox.showerror("Error", "Please fill in all required fields")
                return
            
            # Insert query
            query = """
                INSERT INTO doctors 
                (first_name, last_name, specialization, phone, email, hire_date)
                VALUES (%s, %s, %s, %s, %s, %s)
            """
            params = (first_name, last_name, specialization, phone, email, hire_date)
            
            if self.db.execute_query(query, params):
                messagebox.showinfo("Success", "Doctor added successfully")
                self.show_doctors()
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save doctor: {str(e)}")
    
    def view_doctor_details(self):
        selected_item = self.doctors_table.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select a doctor first")
            return
        
        doctor_id = self.doctors_table.item(selected_item)["values"][0]
        
        # Fetch doctor details with join query
        query = """
            SELECT d.*, COUNT(a.appointment_id) as total_appointments
            FROM doctors d
            LEFT JOIN appointments a ON d.doctor_id = a.doctor_id
            WHERE d.doctor_id = %s
            GROUP BY d.doctor_id
        """
        doctor = self.db.fetch_one(query, (doctor_id,))
        
        if not doctor:
            messagebox.showerror("Error", "Doctor not found")
            return
        
        # Create details window
        details_window = tk.Toplevel(self.root)
        details_window.title("Doctor Details")
        details_window.geometry("500x400")
        
        # Header
        header_frame = ttk.Frame(details_window)
        header_frame.pack(fill=tk.X, padx=10, pady=10)
        
        name = doctor[1] + " " + doctor[2]
        ttk.Label(
            header_frame,
            text=name,
            style='Header.TLabel'
        ).pack()
        
        # Details frame
        details_frame = ttk.Frame(details_window)
        details_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Doctor details
        labels = [
            ("Doctor ID:", doctor[0]),
            ("Specialization:", doctor[3]),
            ("Phone:", doctor[4]),
            ("Email:", doctor[5]),
            ("Hire Date:", doctor[6]),
            ("Total Appointments:", doctor[7])
        ]
        
        for i, (label_text, value) in enumerate(labels):
            frame = ttk.Frame(details_frame)
            frame.grid(row=i, column=0, sticky="w", pady=2)
            
            ttk.Label(frame, text=label_text, width=20).pack(side=tk.LEFT)
            ttk.Label(frame, text=value).pack(side=tk.LEFT)
    
    def edit_doctor(self):
        selected_item = self.doctors_table.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select a doctor first")
            return
        
        doctor_id = self.doctors_table.item(selected_item)["values"][0]
        
        # Fetch doctor details
        query = "SELECT * FROM doctors WHERE doctor_id = %s"
        doctor = self.db.fetch_one(query, (doctor_id,))
        
        if not doctor:
            messagebox.showerror("Error", "Doctor not found")
            return
        
        # Show edit form with existing data
        self.clear_content()
        
        # Form frame
        form_frame = ttk.Frame(self.content_frame)
        form_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Form fields
        fields = [
            ("First Name:", "entry", doctor[1]),
            ("Last Name:", "entry", doctor[2]),
            ("Specialization:", "entry", doctor[3]),
            ("Phone:", "entry", doctor[4]),
            ("Email:", "entry", doctor[5]),
            ("Hire Date:", "entry", doctor[6])
        ]
        
        self.doctor_form_vars = {}
        self.editing_doctor_id = doctor_id
        
        for i, (label_text, field_type, default_value) in enumerate(fields):
            frame = ttk.Frame(form_frame)
            frame.grid(row=i, column=0, sticky="ew", pady=5)
            
            label = ttk.Label(frame, text=label_text, width=15)
            label.pack(side=tk.LEFT, padx=5)
            
            var = tk.StringVar(value=default_value)
            entry = ttk.Entry(frame, textvariable=var, width=30)
            entry.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5)
            self.doctor_form_vars[label_text] = var
        
        # Buttons frame
        buttons_frame = ttk.Frame(form_frame)
        buttons_frame.grid(row=len(fields), column=0, sticky="e", pady=10)
        
        update_btn = ttk.Button(
            buttons_frame,
            text="Update Doctor",
            command=self.update_doctor
        )
        update_btn.pack(side=tk.LEFT, padx=5)
        
        cancel_btn = ttk.Button(
            buttons_frame,
            text="Cancel",
            command=self.show_doctors
        )
        cancel_btn.pack(side=tk.LEFT, padx=5)
    
    def update_doctor(self):
        # Get form data
        try:
            first_name = self.doctor_form_vars["First Name:"].get()
            last_name = self.doctor_form_vars["Last Name:"].get()
            specialization = self.doctor_form_vars["Specialization:"].get()
            phone = self.doctor_form_vars["Phone:"].get()
            email = self.doctor_form_vars["Email:"].get()
            hire_date = self.doctor_form_vars["Hire Date:"].get()
            
            # Validate required fields
            if not all([first_name, last_name, specialization, hire_date]):
                messagebox.showerror("Error", "Please fill in all required fields")
                return
            
            # Update query
            query = """
                UPDATE doctors
                SET first_name = %s, last_name = %s, specialization = %s,
                    phone = %s, email = %s, hire_date = %s
                WHERE doctor_id = %s
            """
            params = (
                first_name, last_name, specialization,
                phone, email, hire_date,
                self.editing_doctor_id
            )
            
            if self.db.execute_query(query, params):
                messagebox.showinfo("Success", "Doctor updated successfully")
                self.show_doctors()
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update doctor: {str(e)}")
    
    def delete_doctor(self):
        selected_item = self.doctors_table.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select a doctor first")
            return
        
        doctor_id = self.doctors_table.item(selected_item)["values"][0]
        doctor_name = self.doctors_table.item(selected_item)["values"][1]
        
        # Confirm deletion
        if not messagebox.askyesno("Confirm", f"Delete doctor {doctor_name}?"):
            return
        
        # Delete query with nested query to check for appointments first
        query = """
            DELETE FROM doctors
            WHERE doctor_id = %s
            AND NOT EXISTS (
                SELECT 1 FROM appointments
                WHERE doctor_id = %s AND status = 'Scheduled'
            )
        """
        params = (doctor_id, doctor_id)
        
        if self.db.execute_query(query, params):
            if self.db.cursor.rowcount > 0:
                messagebox.showinfo("Success", "Doctor deleted successfully")
                self.load_doctors_data()
            else:
                messagebox.showerror(
                    "Error", 
                    "Cannot delete doctor with scheduled appointments"
                )
    
    def show_appointments(self):
        self.clear_content()
        
        # Appointments management frame
        management_frame = ttk.Frame(self.content_frame)
        management_frame.pack(fill=tk.X, pady=10)
        
        # Add appointment button
        add_btn = ttk.Button(
            management_frame,
            text="Add New Appointment",
            command=self.show_add_appointment_form
        )
        add_btn.pack(side=tk.LEFT, padx=5)
        
        # Filter frame
        filter_frame = ttk.Frame(self.content_frame)
        filter_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(filter_frame, text="Filter by status:").pack(side=tk.LEFT, padx=5)
        
        self.filter_var = tk.StringVar(value="All")
        filter_options = ["All", "Scheduled", "Completed", "Cancelled"]
        filter_menu = ttk.OptionMenu(
            filter_frame,
            self.filter_var,
            "All",
            *filter_options,
            command=self.filter_appointments
        )
        filter_menu.pack(side=tk.LEFT, padx=5)
        
        # Appointments table
        table_frame = ttk.Frame(self.content_frame)
        table_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ("ID", "Patient", "Doctor", "Date", "Purpose", "Status")
        self.appointments_table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse"
        )
        
        for col in columns:
            self.appointments_table.heading(col, text=col)
            self.appointments_table.column(col, width=120, anchor=tk.CENTER)
        
        self.appointments_table.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.appointments_table.yview
        )
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.appointments_table.configure(yscrollcommand=scrollbar.set)
        
        # Action buttons
        action_frame = ttk.Frame(self.content_frame)
        action_frame.pack(fill=tk.X, pady=10)
        
        view_btn = ttk.Button(
            action_frame,
            text="View Details",
            command=self.view_appointment_details
        )
        view_btn.pack(side=tk.LEFT, padx=5)
        
        edit_btn = ttk.Button(
            action_frame,
            text="Edit",
            command=self.edit_appointment
        )
        edit_btn.pack(side=tk.LEFT, padx=5)
        
        delete_btn = ttk.Button(
            action_frame,
            text="Delete",
            command=self.delete_appointment
        )
        delete_btn.pack(side=tk.LEFT, padx=5)
        
        # Load appointments data
        self.load_appointments_data()
    
    def load_appointments_data(self, status_filter="All"):
        # Clear existing data
        for item in self.appointments_table.get_children():
            self.appointments_table.delete(item)
        
        # Fetch data from database with join queries
        if status_filter == "All":
            query = """
                SELECT a.appointment_id, 
                       CONCAT(p.first_name, ' ', p.last_name),
                       CONCAT(d.first_name, ' ', d.last_name),
                       a.appointment_date, a.purpose, a.status
                FROM appointments a
                JOIN patients p ON a.patient_id = p.patient_id
                JOIN doctors d ON a.doctor_id = d.doctor_id
                ORDER BY a.appointment_date DESC
            """
            appointments = self.db.fetch_all(query)
        else:
            query = """
                SELECT a.appointment_id, 
                       CONCAT(p.first_name, ' ', p.last_name),
                       CONCAT(d.first_name, ' ', d.last_name),
                       a.appointment_date, a.purpose, a.status
                FROM appointments a
                JOIN patients p ON a.patient_id = p.patient_id
                JOIN doctors d ON a.doctor_id = d.doctor_id
                WHERE a.status = %s
                ORDER BY a.appointment_date DESC
            """
            appointments = self.db.fetch_all(query, (status_filter,))
        
        # Insert data into table
        if appointments:
            for appt in appointments:
                self.appointments_table.insert("", tk.END, values=appt)
    
    def filter_appointments(self, *args):
        status_filter = self.filter_var.get()
        self.load_appointments_data(status_filter)
    
    def show_add_appointment_form(self):
        self.clear_content()
        
        # Form frame
        form_frame = ttk.Frame(self.content_frame)
        form_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Form fields
        fields = [
            ("Patient:", "combobox", self.get_patient_names()),
            ("Doctor:", "combobox", self.get_doctor_names()),
            ("Date:", "entry"),
            ("Time:", "entry"),
            ("Purpose:", "text"),
            ("Status:", "combobox", ["Scheduled", "Completed", "Cancelled"])
        ]
        
        self.appointment_form_vars = {}
        
        for i, (label_text, field_type, *options) in enumerate(fields):
            frame = ttk.Frame(form_frame)
            frame.grid(row=i, column=0, sticky="ew", pady=5)
            
            label = ttk.Label(frame, text=label_text, width=15)
            label.pack(side=tk.LEFT, padx=5)
            
            if field_type == "entry":
                var = tk.StringVar()
                entry = ttk.Entry(frame, textvariable=var, width=30)
                entry.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5)
                self.appointment_form_vars[label_text] = var
            elif field_type == "combobox":
                var = tk.StringVar()
                combobox = ttk.Combobox(frame, textvariable=var, values=options[0], width=28)
                combobox.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5)
                self.appointment_form_vars[label_text] = var
            elif field_type == "text":
                text = tk.Text(frame, width=30, height=4)
                text.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5)
                self.appointment_form_vars[label_text] = text
        
        # Buttons frame
        buttons_frame = ttk.Frame(form_frame)
        buttons_frame.grid(row=len(fields), column=0, sticky="e", pady=10)
        
        save_btn = ttk.Button(
            buttons_frame,
            text="Save Appointment",
            command=self.save_appointment
        )
        save_btn.pack(side=tk.LEFT, padx=5)
        
        cancel_btn = ttk.Button(
            buttons_frame,
            text="Cancel",
            command=self.show_appointments
        )
        cancel_btn.pack(side=tk.LEFT, padx=5)
    
    def get_patient_names(self):
        query = "SELECT patient_id, CONCAT(first_name, ' ', last_name) FROM patients"
        patients = self.db.fetch_all(query)
        return [f"{name} (ID: {id})" for id, name in patients]
    
    def get_doctor_names(self):
        query = "SELECT doctor_id, CONCAT(first_name, ' ', last_name) FROM doctors"
        doctors = self.db.fetch_all(query)
        return [f"{name} (ID: {id})" for id, name in doctors]
    
    def save_appointment(self):
        # Get form data
        try:
            patient_str = self.appointment_form_vars["Patient:"].get()
            doctor_str = self.appointment_form_vars["Doctor:"].get()
            date_str = self.appointment_form_vars["Date:"].get()
            time_str = self.appointment_form_vars["Time:"].get()
            purpose = self.appointment_form_vars["Purpose:"].get("1.0", tk.END).strip()
            status = self.appointment_form_vars["Status:"].get()
            
            # Extract IDs from strings
            patient_id = int(patient_str.split("(ID: ")[1][:-1])
            doctor_id = int(doctor_str.split("(ID: ")[1][:-1])
            
            # Combine date and time
            datetime_str = f"{date_str} {time_str}"
            appointment_datetime = datetime.datetime.strptime(datetime_str, "%Y-%m-%d %H:%M")
            
            # Validate required fields
            if not all([patient_str, doctor_str, date_str, time_str, status]):
                messagebox.showerror("Error", "Please fill in all required fields")
                return
            
            # Insert query
            query = """
                INSERT INTO appointments 
                (patient_id, doctor_id, appointment_date, purpose, status)
                VALUES (%s, %s, %s, %s, %s)
            """
            params = (patient_id, doctor_id, appointment_datetime, purpose, status)
            
            if self.db.execute_query(query, params):
                messagebox.showinfo("Success", "Appointment added successfully")
                self.show_appointments()
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save appointment: {str(e)}")
    
    def view_appointment_details(self):
        selected_item = self.appointments_table.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select an appointment first")
            return
        
        appointment_id = self.appointments_table.item(selected_item)["values"][0]
        
        # Fetch appointment details with join queries
        query = """
            SELECT a.*, 
                   CONCAT(p.first_name, ' ', p.last_name) as patient_name,
                   CONCAT(d.first_name, ' ', d.last_name) as doctor_name
            FROM appointments a
            JOIN patients p ON a.patient_id = p.patient_id
            JOIN doctors d ON a.doctor_id = d.doctor_id
            WHERE a.appointment_id = %s
        """
        appointment = self.db.fetch_one(query, (appointment_id,))
        
        if not appointment:
            messagebox.showerror("Error", "Appointment not found")
            return
        
        # Create details window
        details_window = tk.Toplevel(self.root)
        details_window.title("Appointment Details")
        details_window.geometry("500x400")
        
        # Header
        header_frame = ttk.Frame(details_window)
        header_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(
            header_frame,
            text=f"Appointment #{appointment[0]}",
            style='Header.TLabel'
        ).pack()
        
        # Details frame
        details_frame = ttk.Frame(details_window)
        details_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Appointment details
        labels = [
            ("Patient:", appointment[6]),
            ("Doctor:", appointment[7]),
            ("Date:", appointment[3]),
            ("Status:", appointment[5]),
            ("Purpose:", appointment[4]),
            ("Notes:", appointment[6] if len(appointment) > 6 else "")
        ]
        
        for i, (label_text, value) in enumerate(labels):
            frame = ttk.Frame(details_frame)
            frame.grid(row=i, column=0, sticky="w", pady=2)
            
            ttk.Label(frame, text=label_text, width=10).pack(side=tk.LEFT)
            ttk.Label(frame, text=value).pack(side=tk.LEFT)
    
    def edit_appointment(self):
        selected_item = self.appointments_table.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select an appointment first")
            return
        
        appointment_id = self.appointments_table.item(selected_item)["values"][0]
        
        # Fetch appointment details
        query = "SELECT * FROM appointments WHERE appointment_id = %s"
        appointment = self.db.fetch_one(query, (appointment_id,))
        
        if not appointment:
            messagebox.showerror("Error", "Appointment not found")
            return
        
        # Show edit form with existing data
        self.clear_content()
        
        # Form frame
        form_frame = ttk.Frame(self.content_frame)
        form_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Get patient and doctor names
        patient_name = self.get_patient_name(appointment[1])
        doctor_name = self.get_doctor_name(appointment[2])
        
        # Form fields
        fields = [
            ("Patient:", "combobox", self.get_patient_names(), patient_name),
            ("Doctor:", "combobox", self.get_doctor_names(), doctor_name),
            ("Date:", "entry", appointment[3].strftime("%Y-%m-%d")),
            ("Time:", "entry", appointment[3].strftime("%H:%M")),
            ("Purpose:", "text", appointment[4]),
            ("Status:", "combobox", ["Scheduled", "Completed", "Cancelled"], appointment[5]),
            ("Notes:", "text", appointment[6] if len(appointment) > 6 else "")
        ]
        
        self.appointment_form_vars = {}
        self.editing_appointment_id = appointment_id
        
        for i, (label_text, field_type, *options) in enumerate(fields):
            frame = ttk.Frame(form_frame)
            frame.grid(row=i, column=0, sticky="ew", pady=5)
            
            label = ttk.Label(frame, text=label_text, width=15)
            label.pack(side=tk.LEFT, padx=5)
            
            if field_type == "entry":
                var = tk.StringVar(value=options[0])
                entry = ttk.Entry(frame, textvariable=var, width=30)
                entry.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5)
                self.appointment_form_vars[label_text] = var
            elif field_type == "combobox":
                var = tk.StringVar(value=options[-1])
                combobox = ttk.Combobox(frame, textvariable=var, values=options[0], width=28)
                combobox.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5)
                self.appointment_form_vars[label_text] = var
            elif field_type == "text":
                text = tk.Text(frame, width=30, height=4)
                text.insert("1.0", options[-1])
                text.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5)
                self.appointment_form_vars[label_text] = text
        
        # Buttons frame
        buttons_frame = ttk.Frame(form_frame)
        buttons_frame.grid(row=len(fields), column=0, sticky="e", pady=10)
        
        update_btn = ttk.Button(
            buttons_frame,
            text="Update Appointment",
            command=self.update_appointment
        )
        update_btn.pack(side=tk.LEFT, padx=5)
        
        cancel_btn = ttk.Button(
            buttons_frame,
            text="Cancel",
            command=self.show_appointments
        )
        cancel_btn.pack(side=tk.LEFT, padx=5)
    
    def get_patient_name(self, patient_id):
        query = "SELECT CONCAT(first_name, ' ', last_name) FROM patients WHERE patient_id = %s"
        result = self.db.fetch_one(query, (patient_id,))
        return f"{result[0]} (ID: {patient_id})" if result else ""
    
    def get_doctor_name(self, doctor_id):
        query = "SELECT CONCAT(first_name, ' ', last_name) FROM doctors WHERE doctor_id = %s"
        result = self.db.fetch_one(query, (doctor_id,))
        return f"{result[0]} (ID: {doctor_id})" if result else ""
    
    def update_appointment(self):
        # Get form data
        try:
            patient_str = self.appointment_form_vars["Patient:"].get()
            doctor_str = self.appointment_form_vars["Doctor:"].get()
            date_str = self.appointment_form_vars["Date:"].get()
            time_str = self.appointment_form_vars["Time:"].get()
            purpose = self.appointment_form_vars["Purpose:"].get("1.0", tk.END).strip()
            status = self.appointment_form_vars["Status:"].get()
            notes = self.appointment_form_vars["Notes:"].get("1.0", tk.END).strip()
            
            # Extract IDs from strings
            patient_id = int(patient_str.split("(ID: ")[1][:-1])
            doctor_id = int(doctor_str.split("(ID: ")[1][:-1])
            
            # Combine date and time
            datetime_str = f"{date_str} {time_str}"
            appointment_datetime = datetime.datetime.strptime(datetime_str, "%Y-%m-%d %H:%M")
            
            # Validate required fields
            if not all([patient_str, doctor_str, date_str, time_str, status]):
                messagebox.showerror("Error", "Please fill in all required fields")
                return
            
            # Update query
            query = """
                UPDATE appointments
                SET patient_id = %s, doctor_id = %s, appointment_date = %s,
                    purpose = %s, status = %s, notes = %s
                WHERE appointment_id = %s
            """
            params = (
                patient_id, doctor_id, appointment_datetime,
                purpose, status, notes,
                self.editing_appointment_id
            )
            
            if self.db.execute_query(query, params):
                messagebox.showinfo("Success", "Appointment updated successfully")
                self.show_appointments()
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update appointment: {str(e)}")
    
    def delete_appointment(self):
        selected_item = self.appointments_table.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select an appointment first")
            return
        
        appointment_id = self.appointments_table.item(selected_item)["values"][0]
        appointment_date = self.appointments_table.item(selected_item)["values"][3]
        
        # Confirm deletion
        if not messagebox.askyesno("Confirm", f"Delete appointment on {appointment_date}?"):
            return
        
        # Delete query
        query = "DELETE FROM appointments WHERE appointment_id = %s"
        params = (appointment_id,)
        
        if self.db.execute_query(query, params):
            messagebox.showinfo("Success", "Appointment deleted successfully")
            self.load_appointments_data()
    
    def show_medical_records(self):
        self.clear_content()
        
        # Medical records management frame
        management_frame = ttk.Frame(self.content_frame)
        management_frame.pack(fill=tk.X, pady=10)
        
        # Add record button
        add_btn = ttk.Button(
            management_frame,
            text="Add New Record",
            command=self.show_add_medical_record_form
        )
        add_btn.pack(side=tk.LEFT, padx=5)
        
        # Filter frame
        filter_frame = ttk.Frame(self.content_frame)
        filter_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(filter_frame, text="Filter by patient:").pack(side=tk.LEFT, padx=5)
        
        self.record_filter_var = tk.StringVar(value="All Patients")
        filter_options = ["All Patients"] + self.get_patient_names()
        filter_menu = ttk.OptionMenu(
            filter_frame,
            self.record_filter_var,
            "All Patients",
            *filter_options,
            command=self.filter_medical_records
        )
        filter_menu.pack(side=tk.LEFT, padx=5)
        
        # Medical records table
        table_frame = ttk.Frame(self.content_frame)
        table_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ("ID", "Patient", "Doctor", "Visit Date", "Diagnosis")
        self.medical_records_table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse"
        )
        
        for col in columns:
            self.medical_records_table.heading(col, text=col)
            self.medical_records_table.column(col, width=120, anchor=tk.CENTER)
        
        self.medical_records_table.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.medical_records_table.yview
        )
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.medical_records_table.configure(yscrollcommand=scrollbar.set)
        
        # Action buttons
        action_frame = ttk.Frame(self.content_frame)
        action_frame.pack(fill=tk.X, pady=10)
        
        view_btn = ttk.Button(
            action_frame,
            text="View Details",
            command=self.view_medical_record_details
        )
        view_btn.pack(side=tk.LEFT, padx=5)
        
        edit_btn = ttk.Button(
            action_frame,
            text="Edit",
            command=self.edit_medical_record
        )
        edit_btn.pack(side=tk.LEFT, padx=5)
        
        delete_btn = ttk.Button(
            action_frame,
            text="Delete",
            command=self.delete_medical_record
        )
        delete_btn.pack(side=tk.LEFT, padx=5)
        
        # Load medical records data
        self.load_medical_records_data()
    
    def load_medical_records_data(self, patient_filter=None):
        # Clear existing data
        for item in self.medical_records_table.get_children():
            self.medical_records_table.delete(item)
        
        # Fetch data from database with join queries
        if not patient_filter or patient_filter == "All Patients":
            query = """
                SELECT r.record_id, 
                       CONCAT(p.first_name, ' ', p.last_name),
                       CONCAT(d.first_name, ' ', d.last_name),
                       r.visit_date, r.diagnosis
                FROM medical_records r
                JOIN patients p ON r.patient_id = p.patient_id
                JOIN doctors d ON r.doctor_id = d.doctor_id
                ORDER BY r.visit_date DESC
            """
            records = self.db.fetch_all(query)
        else:
            patient_id = int(patient_filter.split("(ID: ")[1][:-1])
            query = """
                SELECT r.record_id, 
                       CONCAT(p.first_name, ' ', p.last_name),
                       CONCAT(d.first_name, ' ', d.last_name),
                       r.visit_date, r.diagnosis
                FROM medical_records r
                JOIN patients p ON r.patient_id = p.patient_id
                JOIN doctors d ON r.doctor_id = d.doctor_id
                WHERE r.patient_id = %s
                ORDER BY r.visit_date DESC
            """
            records = self.db.fetch_all(query, (patient_id,))
        
        # Insert data into table
        if records:
            for record in records:
                self.medical_records_table.insert("", tk.END, values=record)
    
    def filter_medical_records(self, *args):
        patient_filter = self.record_filter_var.get()
        self.load_medical_records_data(patient_filter)
    
    def show_add_medical_record_form(self):
        self.clear_content()
        
        # Form frame
        form_frame = ttk.Frame(self.content_frame)
        form_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Form fields
        fields = [
            ("Patient:", "combobox", self.get_patient_names()),
            ("Doctor:", "combobox", self.get_doctor_names()),
            ("Visit Date:", "entry"),
            ("Diagnosis:", "text"),
            ("Prescription:", "text"),
            ("Notes:", "text")
        ]
        
        self.medical_record_form_vars = {}
        
        for i, (label_text, field_type, *options) in enumerate(fields):
            frame = ttk.Frame(form_frame)
            frame.grid(row=i, column=0, sticky="ew", pady=5)
            
            label = ttk.Label(frame, text=label_text, width=15)
            label.pack(side=tk.LEFT, padx=5)
            
            if field_type == "entry":
                var = tk.StringVar()
                entry = ttk.Entry(frame, textvariable=var, width=30)
                entry.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5)
                self.medical_record_form_vars[label_text] = var
            elif field_type == "combobox":
                var = tk.StringVar()
                combobox = ttk.Combobox(frame, textvariable=var, values=options[0], width=28)
                combobox.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5)
                self.medical_record_form_vars[label_text] = var
            elif field_type == "text":
                text = tk.Text(frame, width=30, height=4)
                text.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5)
                self.medical_record_form_vars[label_text] = text
        
        # Buttons frame
        buttons_frame = ttk.Frame(form_frame)
        buttons_frame.grid(row=len(fields), column=0, sticky="e", pady=10)
        
        save_btn = ttk.Button(
            buttons_frame,
            text="Save Record",
            command=self.save_medical_record
        )
        save_btn.pack(side=tk.LEFT, padx=5)
        
        cancel_btn = ttk.Button(
            buttons_frame,
            text="Cancel",
            command=self.show_medical_records
        )
        cancel_btn.pack(side=tk.LEFT, padx=5)
    
    def save_medical_record(self):
        # Get form data
        try:
            patient_str = self.medical_record_form_vars["Patient:"].get()
            doctor_str = self.medical_record_form_vars["Doctor:"].get()
            visit_date = self.medical_record_form_vars["Visit Date:"].get()
            diagnosis = self.medical_record_form_vars["Diagnosis:"].get("1.0", tk.END).strip()
            prescription = self.medical_record_form_vars["Prescription:"].get("1.0", tk.END).strip()
            notes = self.medical_record_form_vars["Notes:"].get("1.0", tk.END).strip()
            
            # Extract IDs from strings
            patient_id = int(patient_str.split("(ID: ")[1][:-1])
            doctor_id = int(doctor_str.split("(ID: ")[1][:-1])
            
            # Validate required fields
            if not all([patient_str, doctor_str, visit_date, diagnosis]):
                messagebox.showerror("Error", "Please fill in all required fields")
                return
            
            # Insert query
            query = """
                INSERT INTO medical_records 
                (patient_id, doctor_id, visit_date, diagnosis, prescription, notes)
                VALUES (%s, %s, %s, %s, %s, %s)
            """
            params = (patient_id, doctor_id, visit_date, diagnosis, prescription, notes)
            
            if self.db.execute_query(query, params):
                messagebox.showinfo("Success", "Medical record added successfully")
                self.show_medical_records()
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save medical record: {str(e)}")
    
    def view_medical_record_details(self):
        selected_item = self.medical_records_table.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select a record first")
            return
        
        record_id = self.medical_records_table.item(selected_item)["values"][0]
        
        # Fetch record details with join queries
        query = """
            SELECT r.*, 
                   CONCAT(p.first_name, ' ', p.last_name) as patient_name,
                   CONCAT(d.first_name, ' ', d.last_name) as doctor_name
            FROM medical_records r
            JOIN patients p ON r.patient_id = p.patient_id
            JOIN doctors d ON r.doctor_id = d.doctor_id
            WHERE r.record_id = %s
        """
        record = self.db.fetch_one(query, (record_id,))
        
        if not record:
            messagebox.showerror("Error", "Record not found")
            return
        
        # Create details window
        details_window = tk.Toplevel(self.root)
        details_window.title("Medical Record Details")
        details_window.geometry("600x500")
        
        # Header
        header_frame = ttk.Frame(details_window)
        header_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(
            header_frame,
            text=f"Medical Record #{record[0]}",
            style='Header.TLabel'
        ).pack()
        
        # Details frame
        details_frame = ttk.Frame(details_window)
        details_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Record details
        labels = [
            ("Patient:", record[6]),
            ("Doctor:", record[7]),
            ("Visit Date:", record[3]),
            ("Diagnosis:", record[4]),
            ("Prescription:", record[5]),
            ("Notes:", record[6] if len(record) > 6 else "")
        ]
        
        for i, (label_text, value) in enumerate(labels):
            frame = ttk.Frame(details_frame)
            frame.grid(row=i, column=0, sticky="w", pady=2)
            
            ttk.Label(frame, text=label_text, width=15).pack(side=tk.LEFT)
            
            if label_text in ["Diagnosis", "Prescription", "Notes"]:
                text = tk.Text(frame, width=50, height=4, wrap=tk.WORD)
                text.insert("1.0", value)
                text.config(state="disabled")
                text.pack(side=tk.LEFT)
            else:
                ttk.Label(frame, text=value).pack(side=tk.LEFT)
    
    def edit_medical_record(self):
        selected_item = self.medical_records_table.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select a record first")
            return
        
        record_id = self.medical_records_table.item(selected_item)["values"][0]
        
        # Fetch record details
        query = "SELECT * FROM medical_records WHERE record_id = %s"
        record = self.db.fetch_one(query, (record_id,))
        
        if not record:
            messagebox.showerror("Error", "Record not found")
            return
        
        # Show edit form with existing data
        self.clear_content()
        
        # Form frame
        form_frame = ttk.Frame(self.content_frame)
        form_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Get patient and doctor names
        patient_name = self.get_patient_name(record[1])
        doctor_name = self.get_doctor_name(record[2])
        
        # Form fields
        fields = [
            ("Patient:", "combobox", self.get_patient_names(), patient_name),
            ("Doctor:", "combobox", self.get_doctor_names(), doctor_name),
            ("Visit Date:", "entry", record[3]),
            ("Diagnosis:", "text", record[4]),
            ("Prescription:", "text", record[5]),
            ("Notes:", "text", record[6] if len(record) > 6 else "")
        ]
        
        self.medical_record_form_vars = {}
        self.editing_record_id = record_id
        
        for i, (label_text, field_type, *options) in enumerate(fields):
            frame = ttk.Frame(form_frame)
            frame.grid(row=i, column=0, sticky="ew", pady=5)
            
            label = ttk.Label(frame, text=label_text, width=15)
            label.pack(side=tk.LEFT, padx=5)
            
            if field_type == "entry":
                var = tk.StringVar(value=options[0])
                entry = ttk.Entry(frame, textvariable=var, width=30)
                entry.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5)
                self.medical_record_form_vars[label_text] = var
            elif field_type == "combobox":
                var = tk.StringVar(value=options[-1])
                combobox = ttk.Combobox(frame, textvariable=var, values=options[0], width=28)
                combobox.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5)
                self.medical_record_form_vars[label_text] = var
            elif field_type == "text":
                text = tk.Text(frame, width=30, height=4)
                text.insert("1.0", options[-1])
                text.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5)
                self.medical_record_form_vars[label_text] = text
        
        # Buttons frame
        buttons_frame = ttk.Frame(form_frame)
        buttons_frame.grid(row=len(fields), column=0, sticky="e", pady=10)
        
        update_btn = ttk.Button(
            buttons_frame,
            text="Update Record",
            command=self.update_medical_record
        )
        update_btn.pack(side=tk.LEFT, padx=5)
        
        cancel_btn = ttk.Button(
            buttons_frame,
            text="Cancel",
            command=self.show_medical_records
        )
        cancel_btn.pack(side=tk.LEFT, padx=5)
    
    def update_medical_record(self):
        # Get form data
        try:
            patient_str = self.medical_record_form_vars["Patient:"].get()
            doctor_str = self.medical_record_form_vars["Doctor:"].get()
            visit_date = self.medical_record_form_vars["Visit Date:"].get()
            diagnosis = self.medical_record_form_vars["Diagnosis:"].get("1.0", tk.END).strip()
            prescription = self.medical_record_form_vars["Prescription:"].get("1.0", tk.END).strip()
            notes = self.medical_record_form_vars["Notes:"].get("1.0", tk.END).strip()
            
            # Extract IDs from strings
            patient_id = int(patient_str.split("(ID: ")[1][:-1])
            doctor_id = int(doctor_str.split("(ID: ")[1][:-1])
            
            # Validate required fields
            if not all([patient_str, doctor_str, visit_date, diagnosis]):
                messagebox.showerror("Error", "Please fill in all required fields")
                return
            
            # Update query
            query = """
                UPDATE medical_records
                SET patient_id = %s, doctor_id = %s, visit_date = %s,
                    diagnosis = %s, prescription = %s, notes = %s
                WHERE record_id = %s
            """
            params = (
                patient_id, doctor_id, visit_date,
                diagnosis, prescription, notes,
                self.editing_record_id
            )
            
            if self.db.execute_query(query, params):
                messagebox.showinfo("Success", "Medical record updated successfully")
                self.show_medical_records()
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update medical record: {str(e)}")
    
    def delete_medical_record(self):
        selected_item = self.medical_records_table.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select a record first")
            return
        
        record_id = self.medical_records_table.item(selected_item)["values"][0]
        patient_name = self.medical_records_table.item(selected_item)["values"][1]
        
        # Confirm deletion
        if not messagebox.askyesno("Confirm", f"Delete medical record for {patient_name}?"):
            return
        
        # Delete query
        query = "DELETE FROM medical_records WHERE record_id = %s"
        params = (record_id,)
        
        if self.db.execute_query(query, params):
            messagebox.showinfo("Success", "Medical record deleted successfully")
            self.load_medical_records_data()
    
    def show_reports(self):
        self.clear_content()
        
        # Reports content
        welcome_label = ttk.Label(
            self.content_frame,
            text="Healthcare System Reports",
            style='Header.TLabel'
        )
        welcome_label.pack(pady=20)
        
        # Reports frame
        reports_frame = ttk.Frame(self.content_frame)
        reports_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Report buttons
        reports = [
            ("Patient Demographics", self.show_patient_demographics),
            ("Doctor Specializations", self.show_doctor_specializations),
            ("Appointment Statistics", self.show_appointment_stats),
            ("Medical Conditions", self.show_medical_conditions)
        ]
        
        for i, (text, command) in enumerate(reports):
            btn = ttk.Button(
                reports_frame,
                text=text,
                command=command,
                width=25
            )
            btn.grid(row=i//2, column=i%2, padx=10, pady=10, sticky="nsew")
        
        # Configure grid weights
        for i in range(2):
            reports_frame.grid_columnconfigure(i, weight=1)
        for i in range((len(reports)+1)//2):
            reports_frame.grid_rowconfigure(i, weight=1)
    
    def show_patient_demographics(self):
        report_window = tk.Toplevel(self.root)
        report_window.title("Patient Demographics Report")
        report_window.geometry("800x600")
        
        # Header
        header_frame = ttk.Frame(report_window)
        header_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(
            header_frame,
            text="Patient Demographics",
            style='Header.TLabel'
        ).pack()
        
        # Content frame
        content_frame = ttk.Frame(report_window)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Age distribution
        ttk.Label(
            content_frame,
            text="Age Distribution:",
            style='Header.TLabel'
        ).pack(anchor=tk.W, pady=(0, 5))
        
        age_query = """
            SELECT 
                CASE 
                    WHEN calculate_age(dob) < 18 THEN 'Under 18'
                    WHEN calculate_age(dob) BETWEEN 18 AND 30 THEN '18-30'
                    WHEN calculate_age(dob) BETWEEN 31 AND 45 THEN '31-45'
                    WHEN calculate_age(dob) BETWEEN 46 AND 60 THEN '46-60'
                    ELSE 'Over 60'
                END as age_group,
                COUNT(*) as count
            FROM patients
            GROUP BY age_group
            ORDER BY age_group
        """
        age_data = self.db.fetch_all(age_query)
        
        age_frame = ttk.Frame(content_frame)
        age_frame.pack(fill=tk.X, pady=5)
        
        for age_group, count in age_data:
            frame = ttk.Frame(age_frame)
            frame.pack(fill=tk.X, pady=2)
            
            ttk.Label(frame, text=f"{age_group}:", width=10).pack(side=tk.LEFT)
            ttk.Label(frame, text=str(count)).pack(side=tk.LEFT)
        
        # Gender distribution
        ttk.Label(
            content_frame,
            text="Gender Distribution:",
            style='Header.TLabel'
        ).pack(anchor=tk.W, pady=(10, 5))
        
        gender_query = """
            SELECT gender, COUNT(*) as count
            FROM patients
            GROUP BY gender
        """
        gender_data = self.db.fetch_all(gender_query)
        
        gender_frame = ttk.Frame(content_frame)
        gender_frame.pack(fill=tk.X, pady=5)
        
        for gender, count in gender_data:
            frame = ttk.Frame(gender_frame)
            frame.pack(fill=tk.X, pady=2)
            
            ttk.Label(frame, text=f"{gender}:", width=10).pack(side=tk.LEFT)
            ttk.Label(frame, text=str(count)).pack(side=tk.LEFT)
        
        # Blood type distribution
        ttk.Label(
            content_frame,
            text="Blood Type Distribution:",
            style='Header.TLabel'
        ).pack(anchor=tk.W, pady=(10, 5))
        
        blood_query = """
            SELECT blood_type, COUNT(*) as count
            FROM patients
            WHERE blood_type IS NOT NULL
            GROUP BY blood_type
            ORDER BY blood_type
        """
        blood_data = self.db.fetch_all(blood_query)
        
        blood_frame = ttk.Frame(content_frame)
        blood_frame.pack(fill=tk.X, pady=5)
        
        for blood_type, count in blood_data:
            frame = ttk.Frame(blood_frame)
            frame.pack(fill=tk.X, pady=2)
            
            ttk.Label(frame, text=f"{blood_type}:", width=10).pack(side=tk.LEFT)
            ttk.Label(frame, text=str(count)).pack(side=tk.LEFT)
    
    def show_doctor_specializations(self):
        report_window = tk.Toplevel(self.root)
        report_window.title("Doctor Specializations Report")
        report_window.geometry("800x600")
        
        # Header
        header_frame = ttk.Frame(report_window)
        header_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(
            header_frame,
            text="Doctor Specializations",
            style='Header.TLabel'
        ).pack()
        
        # Content frame
        content_frame = ttk.Frame(report_window)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Specialization distribution
        ttk.Label(
            content_frame,
            text="Specialization Distribution:",
            style='Header.TLabel'
        ).pack(anchor=tk.W, pady=(0, 5))
        
        spec_query = """
            SELECT specialization, COUNT(*) as count
            FROM doctors
            GROUP BY specialization
            ORDER BY count DESC
        """
        spec_data = self.db.fetch_all(spec_query)
        
        spec_frame = ttk.Frame(content_frame)
        spec_frame.pack(fill=tk.X, pady=5)
        
        for specialization, count in spec_data:
            frame = ttk.Frame(spec_frame)
            frame.pack(fill=tk.X, pady=2)
            
            ttk.Label(frame, text=f"{specialization}:", width=30).pack(side=tk.LEFT)
            ttk.Label(frame, text=str(count)).pack(side=tk.LEFT)
        
        # Doctors by hire date
        ttk.Label(
            content_frame,
            text="Doctors by Hire Year:",
            style='Header.TLabel'
        ).pack(anchor=tk.W, pady=(10, 5))
        
        hire_query = """
            SELECT YEAR(hire_date) as year, COUNT(*) as count
            FROM doctors
            GROUP BY year
            ORDER BY year
        """
        hire_data = self.db.fetch_all(hire_query)
        
        hire_frame = ttk.Frame(content_frame)
        hire_frame.pack(fill=tk.X, pady=5)
        
        for year, count in hire_data:
            frame = ttk.Frame(hire_frame)
            frame.pack(fill=tk.X, pady=2)
            
            ttk.Label(frame, text=f"{year}:", width=10).pack(side=tk.LEFT)
            ttk.Label(frame, text=str(count)).pack(side=tk.LEFT)
    
    def show_appointment_stats(self):
        report_window = tk.Toplevel(self.root)
        report_window.title("Appointment Statistics Report")
        report_window.geometry("800x600")
        
        # Header
        header_frame = ttk.Frame(report_window)
        header_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(
            header_frame,
            text="Appointment Statistics",
            style='Header.TLabel'
        ).pack()
        
        # Content frame
        content_frame = ttk.Frame(report_window)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Appointment status
        ttk.Label(
            content_frame,
            text="Appointment Status:",
            style='Header.TLabel'
        ).pack(anchor=tk.W, pady=(0, 5))
        
        status_query = """
            SELECT status, COUNT(*) as count
            FROM appointments
            GROUP BY status
        """
        status_data = self.db.fetch_all(status_query)
        
        status_frame = ttk.Frame(content_frame)
        status_frame.pack(fill=tk.X, pady=5)
        
        for status, count in status_data:
            frame = ttk.Frame(status_frame)
            frame.pack(fill=tk.X, pady=2)
            
            ttk.Label(frame, text=f"{status}:", width=15).pack(side=tk.LEFT)
            ttk.Label(frame, text=str(count)).pack(side=tk.LEFT)
        
        # Appointments by month
        ttk.Label(
            content_frame,
            text="Appointments by Month:",
            style='Header.TLabel'
        ).pack(anchor=tk.W, pady=(10, 5))
        
        month_query = """
            SELECT 
                DATE_FORMAT(appointment_date, '%Y-%m') as month,
                COUNT(*) as count
            FROM appointments
            GROUP BY month
            ORDER BY month
        """
        month_data = self.db.fetch_all(month_query)
        
        month_frame = ttk.Frame(content_frame)
        month_frame.pack(fill=tk.X, pady=5)
        
        for month, count in month_data:
            frame = ttk.Frame(month_frame)
            frame.pack(fill=tk.X, pady=2)
            
            ttk.Label(frame, text=f"{month}:", width=10).pack(side=tk.LEFT)
            ttk.Label(frame, text=str(count)).pack(side=tk.LEFT)
        
        # Busiest doctors
        ttk.Label(
            content_frame,
            text="Busiest Doctors:",
            style='Header.TLabel'
        ).pack(anchor=tk.W, pady=(10, 5))
        
        doctor_query = """
            SELECT 
                CONCAT(d.first_name, ' ', d.last_name) as doctor_name,
                COUNT(*) as appointment_count
            FROM appointments a
            JOIN doctors d ON a.doctor_id = d.doctor_id
            GROUP BY doctor_name
            ORDER BY appointment_count DESC
            LIMIT 5
        """
        doctor_data = self.db.fetch_all(doctor_query)
        
        doctor_frame = ttk.Frame(content_frame)
        doctor_frame.pack(fill=tk.X, pady=5)
        
        for doctor, count in doctor_data:
            frame = ttk.Frame(doctor_frame)
            frame.pack(fill=tk.X, pady=2)
            
            ttk.Label(frame, text=f"{doctor}:", width=30).pack(side=tk.LEFT)
            ttk.Label(frame, text=str(count)).pack(side=tk.LEFT)
    
    def show_medical_conditions(self):
        report_window = tk.Toplevel(self.root)
        report_window.title("Medical Conditions Report")
        report_window.geometry("800x600")
        
        # Header
        header_frame = ttk.Frame(report_window)
        header_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(
            header_frame,
            text="Common Medical Conditions",
            style='Header.TLabel'
        ).pack()
        
        # Content frame
        content_frame = ttk.Frame(report_window)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Common diagnoses
        ttk.Label(
            content_frame,
            text="Most Common Diagnoses:",
            style='Header.TLabel'
        ).pack(anchor=tk.W, pady=(0, 5))
        
        diag_query = """
            SELECT 
                diagnosis,
                COUNT(*) as count
            FROM medical_records
            GROUP BY diagnosis
            ORDER BY count DESC
            LIMIT 10
        """
        diag_data = self.db.fetch_all(diag_query)
        
        diag_frame = ttk.Frame(content_frame)
        diag_frame.pack(fill=tk.X, pady=5)
        
        for diagnosis, count in diag_data:
            frame = ttk.Frame(diag_frame)
            frame.pack(fill=tk.X, pady=2)
            
            ttk.Label(frame, text=f"{diagnosis}:", width=50).pack(side=tk.LEFT)
            ttk.Label(frame, text=str(count)).pack(side=tk.LEFT)
        
        # Conditions by age group
        ttk.Label(
            content_frame,
            text="Conditions by Age Group:",
            style='Header.TLabel'
        ).pack(anchor=tk.W, pady=(10, 5))
        
        age_diag_query = """
            SELECT 
                CASE 
                    WHEN calculate_age(p.dob) < 18 THEN 'Under 18'
                    WHEN calculate_age(p.dob) BETWEEN 18 AND 30 THEN '18-30'
                    WHEN calculate_age(p.dob) BETWEEN 31 AND 45 THEN '31-45'
                    WHEN calculate_age(p.dob) BETWEEN 46 AND 60 THEN '46-60'
                    ELSE 'Over 60'
                END as age_group,
                r.diagnosis,
                COUNT(*) as count
            FROM medical_records r
            JOIN patients p ON r.patient_id = p.patient_id
            GROUP BY age_group, r.diagnosis
            ORDER BY age_group, count DESC
        """
        age_diag_data = self.db.fetch_all(age_diag_query)
        
        age_diag_frame = ttk.Frame(content_frame)
        age_diag_frame.pack(fill=tk.X, pady=5)
        
        current_age_group = None
        for age_group, diagnosis, count in age_diag_data:
            if age_group != current_age_group:
                current_age_group = age_group
                ttk.Label(
                    age_diag_frame,
                    text=f"{age_group}:",
                    font=('Arial', 10, 'bold')
                ).pack(anchor=tk.W, pady=(5, 2))
            
            frame = ttk.Frame(age_diag_frame)
            frame.pack(fill=tk.X, pady=1, padx=20)
            
            ttk.Label(frame, text=f"{diagnosis}:", width=40).pack(side=tk.LEFT)
            ttk.Label(frame, text=str(count)).pack(side=tk.LEFT)
    
    def exit_app(self):
        if messagebox.askokcancel("Exit", "Do you want to exit the application?"):
            self.db.close()
            self.root.destroy()

if __name__ == "__main__":
    root = ThemedTk(theme="arc")  # Using a modern theme
    app = HealthcareApp(root)
    root.mainloop()
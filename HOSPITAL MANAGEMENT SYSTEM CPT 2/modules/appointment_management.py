import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry


class AppointmentManagement:
    """Appointment Management Module"""
    
    def __init__(self, parent, db):
        """Initialize appointment management page"""
        self.parent = parent
        self.db = db
        self.selected_appointment = None
        
        # Create main layout
        self.create_layout()
        self.load_appointments()
    
    def create_layout(self):
        """Create the appointment management layout"""
        # Create main canvas with scrollbars for entire page
        main_canvas = tk.Canvas(self.parent, bg="white", highlightthickness=0)
        main_scrollbar_y = tk.Scrollbar(self.parent, orient="vertical", command=main_canvas.yview)
        main_scrollbar_x = tk.Scrollbar(self.parent, orient="horizontal", command=main_canvas.xview)
        
        scrollable_frame = tk.Frame(main_canvas, bg="white")
        scrollable_frame.bind(
            "<Configure>",
            lambda e: main_canvas.configure(scrollregion=main_canvas.bbox("all"))
        )
        
        main_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        main_canvas.configure(yscrollcommand=main_scrollbar_y.set, xscrollcommand=main_scrollbar_x.set)
        
        main_scrollbar_y.pack(side="right", fill="y")
        main_scrollbar_x.pack(side="bottom", fill="x")
        main_canvas.pack(side="left", fill="both", expand=True)
        
        # Enable mousewheel scrolling
        def _on_mousewheel(event):
            main_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        main_canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        # Title
        title = tk.Label(scrollable_frame,
                        text="Appointment Management",
                        font=("Arial", 18, "bold"),
                        bg="white",
                        fg="#333")
        title.pack(pady=10)
        
        # Main container
        container = tk.Frame(scrollable_frame, bg="white")
        container.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Left panel - Form with scrollbar
        left_panel = tk.Frame(container, bg="white", relief="groove", borderwidth=2)
        left_panel.pack(side="left", fill="both", padx=(0, 10), pady=5)
        
        self.create_form(left_panel)
        
        # Right panel - Table
        right_panel = tk.Frame(container, bg="white", relief="groove", borderwidth=2)
        right_panel.pack(side="right", fill="both", expand=True, pady=5)
        
        self.create_table(right_panel)
    
    def create_form(self, parent):
        """Create appointment input form"""
        form_title = tk.Label(parent,
                             text="Appointment Details",
                             font=("Arial", 14, "bold"),
                             bg="white",
                             fg="#2196F3")
        form_title.pack(pady=10)
        
        # Create canvas with scrollbars for form
        form_canvas = tk.Canvas(parent, bg="white", highlightthickness=0, height=400)
        form_scrollbar_y = tk.Scrollbar(parent, orient="vertical", command=form_canvas.yview)
        
        form_container = tk.Frame(form_canvas, bg="white")
        form_container.bind(
            "<Configure>",
            lambda e: form_canvas.configure(scrollregion=form_canvas.bbox("all"))
        )
        
        form_canvas.create_window((0, 0), window=form_container, anchor="nw")
        form_canvas.configure(yscrollcommand=form_scrollbar_y.set)
        
        form_scrollbar_y.pack(side="right", fill="y")
        form_canvas.pack(side="left", fill="both", expand=True, padx=5)
        
        # Form fields
        form_frame = tk.Frame(form_container, bg="white")
        form_frame.pack(padx=20, pady=10)
        
        # Patient Selection
        tk.Label(form_frame, text="Patient *", font=("Arial", 10), bg="white", anchor="w").grid(row=0, column=0, sticky="w", pady=5)
        self.patient_var = tk.StringVar()
        self.patient_combo = ttk.Combobox(form_frame, textvariable=self.patient_var, width=23, state="readonly")
        self.patient_combo.grid(row=0, column=1, pady=5, padx=5)
        self.load_patients()
        
        # Doctor Selection
        tk.Label(form_frame, text="Doctor *", font=("Arial", 10), bg="white", anchor="w").grid(row=1, column=0, sticky="w", pady=5)
        self.doctor_var = tk.StringVar()
        self.doctor_combo = ttk.Combobox(form_frame, textvariable=self.doctor_var, width=23, state="readonly")
        self.doctor_combo.grid(row=1, column=1, pady=5, padx=5)
        self.load_doctors()
        
        # Appointment Date
        tk.Label(form_frame, text="Date *", font=("Arial", 10), bg="white", anchor="w").grid(row=2, column=0, sticky="w", pady=5)
        try:
            self.date_entry = DateEntry(form_frame, font=("Arial", 10), width=23, 
                                       background='#2196F3', foreground='white', 
                                       borderwidth=2, date_pattern='yyyy-mm-dd')
            self.date_entry.grid(row=2, column=1, pady=5, padx=5)
        except:
            # Fallback if tkcalendar is not available
            self.date_entry = tk.Entry(form_frame, font=("Arial", 10), width=25)
            self.date_entry.grid(row=2, column=1, pady=5, padx=5)
            self.date_entry.insert(0, "YYYY-MM-DD")
        
        # Appointment Time
        tk.Label(form_frame, text="Time *", font=("Arial", 10), bg="white", anchor="w").grid(row=3, column=0, sticky="w", pady=5)
        time_frame = tk.Frame(form_frame, bg="white")
        time_frame.grid(row=3, column=1, sticky="w", pady=5, padx=5)
        
        self.hour_var = tk.StringVar(value="09")
        self.minute_var = tk.StringVar(value="00")
        
        hour_spin = tk.Spinbox(time_frame, from_=0, to=23, textvariable=self.hour_var, 
                              width=5, font=("Arial", 10), format="%02.0f")
        hour_spin.pack(side="left", padx=2)
        tk.Label(time_frame, text=":", font=("Arial", 12, "bold"), bg="white").pack(side="left")
        minute_spin = tk.Spinbox(time_frame, from_=0, to=59, textvariable=self.minute_var, 
                                width=5, font=("Arial", 10), format="%02.0f")
        minute_spin.pack(side="left", padx=2)
        
        # Status
        tk.Label(form_frame, text="Status *", font=("Arial", 10), bg="white", anchor="w").grid(row=4, column=0, sticky="w", pady=5)
        self.status_var = tk.StringVar(value="Scheduled")
        status_values = ["Scheduled", "Completed", "Cancelled", "No-Show"]
        status_combo = ttk.Combobox(form_frame, textvariable=self.status_var, values=status_values, width=23, state="readonly")
        status_combo.grid(row=4, column=1, pady=5, padx=5)
        
        # Reason
        tk.Label(form_frame, text="Reason", font=("Arial", 10), bg="white", anchor="w").grid(row=5, column=0, sticky="w", pady=5)
        self.reason_entry = tk.Entry(form_frame, font=("Arial", 10), width=25)
        self.reason_entry.grid(row=5, column=1, pady=5, padx=5)
        
        # Notes
        tk.Label(form_frame, text="Notes", font=("Arial", 10), bg="white", anchor="w").grid(row=6, column=0, sticky="nw", pady=5)
        self.notes_text = tk.Text(form_frame, font=("Arial", 10), width=25, height=4)
        self.notes_text.grid(row=6, column=1, pady=5, padx=5)
        
        # Buttons
        button_frame = tk.Frame(form_container, bg="white")
        button_frame.pack(pady=15)
        
        tk.Button(button_frame, text="Schedule", font=("Arial", 10, "bold"),
                 bg="#4CAF50", fg="white", padx=15, pady=8,
                 cursor="hand2", command=self.add_appointment).grid(row=0, column=0, padx=5)
        
        tk.Button(button_frame, text="Update Status", font=("Arial", 10, "bold"),
                 bg="#2196F3", fg="white", padx=15, pady=8,
                 cursor="hand2", command=self.update_appointment).grid(row=0, column=1, padx=5)
        
        tk.Button(button_frame, text="Delete", font=("Arial", 10, "bold"),
                 bg="#f44336", fg="white", padx=15, pady=8,
                 cursor="hand2", command=self.delete_appointment).grid(row=0, column=2, padx=5)
        
        tk.Button(button_frame, text="Clear", font=("Arial", 10, "bold"),
                 bg="#757575", fg="white", padx=15, pady=8,
                 cursor="hand2", command=self.clear_form).grid(row=0, column=3, padx=5)
    
    def create_table(self, parent):
        """Create appointment table"""
        # Table title
        table_title = tk.Label(parent,
                              text="Appointments List",
                              font=("Arial", 12, "bold"),
                              bg="white",
                              fg="#333")
        table_title.pack(pady=10)
        
        # Table frame with scrollbar
        table_frame = tk.Frame(parent, bg="white")
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Scrollbars
        scroll_y = tk.Scrollbar(table_frame, orient="vertical")
        scroll_x = tk.Scrollbar(table_frame, orient="horizontal")
        
        # Treeview
        self.appointment_table = ttk.Treeview(table_frame,
                                             columns=("ID", "Patient", "Doctor", "Date", "Time", "Status", "Reason"),
                                             show="headings",
                                             yscrollcommand=scroll_y.set,
                                             xscrollcommand=scroll_x.set)
        
        scroll_y.config(command=self.appointment_table.yview)
        scroll_x.config(command=self.appointment_table.xview)
        
        scroll_y.pack(side="right", fill="y")
        scroll_x.pack(side="bottom", fill="x")
        self.appointment_table.pack(fill="both", expand=True)
        
        # Define columns
        self.appointment_table.heading("ID", text="ID")
        self.appointment_table.heading("Patient", text="Patient")
        self.appointment_table.heading("Doctor", text="Doctor")
        self.appointment_table.heading("Date", text="Date")
        self.appointment_table.heading("Time", text="Time")
        self.appointment_table.heading("Status", text="Status")
        self.appointment_table.heading("Reason", text="Reason")
        
        self.appointment_table.column("ID", width=50, anchor="center")
        self.appointment_table.column("Patient", width=120)
        self.appointment_table.column("Doctor", width=120)
        self.appointment_table.column("Date", width=100, anchor="center")
        self.appointment_table.column("Time", width=80, anchor="center")
        self.appointment_table.column("Status", width=100, anchor="center")
        self.appointment_table.column("Reason", width=150)
        
        # Bind selection event
        self.appointment_table.bind("<<TreeviewSelect>>", self.on_appointment_select)
        
        # Refresh button
        refresh_btn = tk.Button(parent, text="🔄 Refresh", font=("Arial", 9),
                               bg="#607D8B", fg="white", command=self.load_appointments)
        refresh_btn.pack(pady=5)
    
    def load_patients(self):
        """Load patients into combobox"""
        patients = self.db.get_all_patients()
        patient_list = [f"{p[0]} - {p[1]}" for p in patients]
        self.patient_combo['values'] = patient_list
    
    def load_doctors(self):
        """Load doctors into combobox"""
        doctors = self.db.get_all_doctors()
        doctor_list = [f"{d[0]} - {d[1]} ({d[2]})" for d in doctors]
        self.doctor_combo['values'] = doctor_list
    
    def add_appointment(self):
        """Add new appointment"""
        # Validate inputs
        if not self.patient_var.get() or not self.doctor_var.get():
            messagebox.showerror("Error", "Please select patient and doctor")
            return
        
        # Extract patient and doctor IDs
        try:
            patient_id = int(self.patient_var.get().split(" - ")[0])
            doctor_id = int(self.doctor_var.get().split(" - ")[0])
        except:
            messagebox.showerror("Error", "Invalid patient or doctor selection")
            return
        
        # Get date
        try:
            appointment_date = self.date_entry.get()
        except:
            appointment_date = self.date_entry.get()
        
        # Get time
        appointment_time = f"{self.hour_var.get()}:{self.minute_var.get()}"
        
        # Add to database
        success, message = self.db.add_appointment(
            patient_id,
            doctor_id,
            appointment_date,
            appointment_time,
            self.status_var.get(),
            self.reason_entry.get(),
            self.notes_text.get("1.0", "end-1c")
        )
        
        if success:
            messagebox.showinfo("Success", message)
            self.clear_form()
            self.load_appointments()
        else:
            messagebox.showerror("Error", message)
    
    def update_appointment(self):
        """Update appointment status"""
        if not self.selected_appointment:
            messagebox.showerror("Error", "Please select an appointment to update")
            return
        
        success, message = self.db.update_appointment_status(
            self.selected_appointment,
            self.status_var.get()
        )
        
        if success:
            messagebox.showinfo("Success", message)
            self.clear_form()
            self.load_appointments()
        else:
            messagebox.showerror("Error", message)
    
    def delete_appointment(self):
        """Delete selected appointment"""
        if not self.selected_appointment:
            messagebox.showerror("Error", "Please select an appointment to delete")
            return
        
        if messagebox.askyesno("Confirm", "Are you sure you want to delete this appointment?"):
            success, message = self.db.delete_appointment(self.selected_appointment)
            
            if success:
                messagebox.showinfo("Success", message)
                self.clear_form()
                self.load_appointments()
            else:
                messagebox.showerror("Error", message)
    
    def load_appointments(self):
        """Load all appointments into table"""
        # Clear table
        for item in self.appointment_table.get_children():
            self.appointment_table.delete(item)
        
        # Load data
        appointments = self.db.get_all_appointments()
        for appointment in appointments:
            # Add color coding based on status
            self.appointment_table.insert("", "end", values=(
                appointment[0],  # ID
                appointment[1],  # Patient name
                appointment[2],  # Doctor name
                appointment[3],  # Date
                appointment[4],  # Time
                appointment[5],  # Status
                appointment[6]   # Reason
            ))
    
    def on_appointment_select(self, event):
        """Handle appointment selection from table"""
        selection = self.appointment_table.selection()
        if selection:
            item = self.appointment_table.item(selection[0])
            self.selected_appointment = item['values'][0]
            
            # Update status combobox
            self.status_var.set(item['values'][5])
    
    def clear_form(self):
        """Clear all form fields"""
        self.patient_var.set("")
        self.doctor_var.set("")
        try:
            self.date_entry.set_date("")
        except:
            self.date_entry.delete(0, "end")
        self.hour_var.set("09")
        self.minute_var.set("00")
        self.status_var.set("Scheduled")
        self.reason_entry.delete(0, "end")
        self.notes_text.delete("1.0", "end")
        self.selected_appointment = None
        
        # Clear table selection
        for item in self.appointment_table.selection():
            self.appointment_table.selection_remove(item)

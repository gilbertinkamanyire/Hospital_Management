import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
from PIL import Image, ImageTk
import os


class PatientManagement:
    """Patient Management Module"""
    
    def __init__(self, parent, db):
        """Initialize patient management page"""
        self.parent = parent
        self.db = db
        self.selected_patient = None
        
        # Create patient images directory
        self.image_dir = "patient_images"
        if not os.path.exists(self.image_dir):
            os.makedirs(self.image_dir)
        
        # Create main layout
        self.create_layout()
        self.load_patients()
    
    def create_layout(self):
        """Create the patient management layout"""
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
                        text="Patient Management",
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
        """Create patient input form"""
        form_title = tk.Label(parent,
                             text="Patient Information",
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
        
        # Name
        tk.Label(form_frame, text="Name *", font=("Arial", 10), bg="white",
                anchor="w").grid(row=1, column=0, sticky="w", pady=5)
        self.name_entry = tk.Entry(form_frame, font=("Arial", 10), width=25)
        self.name_entry.grid(row=1, column=1, pady=5, padx=5)
        
        # Age
        tk.Label(form_frame, text="Age *", font=("Arial", 10), bg="white",
                anchor="w").grid(row=2, column=0, sticky="w", pady=5)
        self.age_entry = tk.Entry(form_frame, font=("Arial", 10), width=25)
        self.age_entry.grid(row=2, column=1, pady=5, padx=5)
        
        # Gender
        tk.Label(form_frame, text="Gender *", font=("Arial", 10), bg="white",
                anchor="w").grid(row=3, column=0, sticky="w", pady=5)
        self.gender_var = tk.StringVar(value="Male")
        gender_frame = tk.Frame(form_frame, bg="white")
        gender_frame.grid(row=3, column=1, sticky="w", pady=5, padx=5)
        tk.Radiobutton(gender_frame, text="Male", variable=self.gender_var,
                      value="Male", bg="white").pack(side="left", padx=5)
        tk.Radiobutton(gender_frame, text="Female", variable=self.gender_var,
                      value="Female", bg="white").pack(side="left", padx=5)
        tk.Radiobutton(gender_frame, text="Other", variable=self.gender_var,
                      value="Other", bg="white").pack(side="left", padx=5)
        
        # Phone
        tk.Label(form_frame, text="Phone *", font=("Arial", 10), bg="white",
                anchor="w").grid(row=4, column=0, sticky="w", pady=5)
        self.phone_entry = tk.Entry(form_frame, font=("Arial", 10), width=25)
        self.phone_entry.grid(row=4, column=1, pady=5, padx=5)
        
        # Email
        tk.Label(form_frame, text="Email", font=("Arial", 10), bg="white",
                anchor="w").grid(row=5, column=0, sticky="w", pady=5)
        self.email_entry = tk.Entry(form_frame, font=("Arial", 10), width=25)
        self.email_entry.grid(row=5, column=1, pady=5, padx=5)
        
        # Blood Group
        tk.Label(form_frame, text="Blood Group", font=("Arial", 10), bg="white",
                anchor="w").grid(row=6, column=0, sticky="w", pady=5)
        self.blood_group_var = tk.StringVar()
        blood_groups = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
        blood_combo = ttk.Combobox(form_frame, textvariable=self.blood_group_var,
                                  values=blood_groups, width=23, state="readonly")
        blood_combo.grid(row=6, column=1, pady=5, padx=5)
        
        # Address
        tk.Label(form_frame, text="Address", font=("Arial", 10), bg="white",
                anchor="w").grid(row=7, column=0, sticky="w", pady=5)
        self.address_entry = tk.Entry(form_frame, font=("Arial", 10), width=25)
        self.address_entry.grid(row=7, column=1, pady=5, padx=5)
        
        # Medical History
        tk.Label(form_frame, text="Medical History", font=("Arial", 10),
                bg="white", anchor="w").grid(row=8, column=0, sticky="nw", pady=5)
        self.medical_history_text = scrolledtext.ScrolledText(form_frame,
                                                             font=("Arial", 10),
                                                             width=25, height=4)
        self.medical_history_text.grid(row=8, column=1, pady=5, padx=5)
        
        # Buttons
        button_frame = tk.Frame(form_container, bg="white")
        button_frame.pack(pady=15)
        
        tk.Button(button_frame, text="Add Patient", font=("Arial", 10, "bold"),
                 bg="#4CAF50", fg="white", padx=15, pady=8,
                 cursor="hand2", command=self.add_patient).grid(row=0, column=0,
                                                               padx=5)
        
        tk.Button(button_frame, text="Update", font=("Arial", 10, "bold"),
                 bg="#2196F3", fg="white", padx=15, pady=8,
                 cursor="hand2", command=self.update_patient).grid(row=0, column=1,
                                                                  padx=5)
        
        tk.Button(button_frame, text="Delete", font=("Arial", 10, "bold"),
                 bg="#f44336", fg="white", padx=15, pady=8,
                 cursor="hand2", command=self.delete_patient).grid(row=0, column=2,
                                                                  padx=5)
        
        tk.Button(button_frame, text="Clear", font=("Arial", 10, "bold"),
                 bg="#757575", fg="white", padx=15, pady=8,
                 cursor="hand2", command=self.clear_form).grid(row=0, column=3,
                                                              padx=5)
    
    def create_table(self, parent):
        """Create patient table"""
        # Search frame
        search_frame = tk.Frame(parent, bg="white")
        search_frame.pack(pady=10, padx=10, fill="x")
        
        tk.Label(search_frame, text="Search:", font=("Arial", 10), bg="white").pack(side="left", padx=5)
        self.search_entry = tk.Entry(search_frame, font=("Arial", 10), width=30)
        self.search_entry.pack(side="left", padx=5)
        tk.Button(search_frame, text="Search", font=("Arial", 9),
                 bg="#2196F3", fg="white", command=self.search_patients).pack(side="left", padx=5)
        tk.Button(search_frame, text="Show All", font=("Arial", 9),
                 bg="#607D8B", fg="white", command=self.load_patients).pack(side="left", padx=5)
        
        # Table frame with scrollbar
        table_frame = tk.Frame(parent, bg="white")
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Scrollbars
        scroll_y = tk.Scrollbar(table_frame, orient="vertical")
        scroll_x = tk.Scrollbar(table_frame, orient="horizontal")
        
        # Treeview
        self.patient_table = ttk.Treeview(table_frame,
                                         columns=("ID", "Name", "Age", "Gender", "Phone", "Blood Group"),
                                         show="headings",
                                         yscrollcommand=scroll_y.set,
                                         xscrollcommand=scroll_x.set)
        
        scroll_y.config(command=self.patient_table.yview)
        scroll_x.config(command=self.patient_table.xview)
        
        scroll_y.pack(side="right", fill="y")
        scroll_x.pack(side="bottom", fill="x")
        self.patient_table.pack(fill="both", expand=True)
        
        # Define columns
        self.patient_table.heading("ID", text="ID")
        self.patient_table.heading("Name", text="Name")
        self.patient_table.heading("Age", text="Age")
        self.patient_table.heading("Gender", text="Gender")
        self.patient_table.heading("Phone", text="Phone")
        self.patient_table.heading("Blood Group", text="Blood Group")
        
        self.patient_table.column("ID", width=50, anchor="center")
        self.patient_table.column("Name", width=150)
        self.patient_table.column("Age", width=60, anchor="center")
        self.patient_table.column("Gender", width=80, anchor="center")
        self.patient_table.column("Phone", width=120)
        self.patient_table.column("Blood Group", width=100, anchor="center")
        
        # Bind selection event
        self.patient_table.bind("<<TreeviewSelect>>", self.on_patient_select)
    
    def add_patient(self):
        """Add new patient"""
        # Validate inputs
        if not self.name_entry.get() or not self.age_entry.get() or not self.phone_entry.get():
            messagebox.showerror("Error", "Please fill all required fields (marked with *)")
            return
        
        try:
            age = int(self.age_entry.get())
            if age <= 0 or age > 150:
                messagebox.showerror("Error", "Please enter a valid age")
                return
        except ValueError:
            messagebox.showerror("Error", "Age must be a number")
            return
        
        # Add to database
        success, message = self.db.add_patient(
            self.name_entry.get(),
            age,
            self.gender_var.get(),
            self.phone_entry.get(),
            self.email_entry.get(),
            self.address_entry.get(),
            self.blood_group_var.get(),
            self.medical_history_text.get("1.0", "end-1c")
        )
        
        if success:
            messagebox.showinfo("Success", message)
            self.clear_form()
            self.load_patients()
        else:
            messagebox.showerror("Error", message)
    
    def update_patient(self):
        """Update selected patient"""
        if not self.selected_patient:
            messagebox.showerror("Error", "Please select a patient to update")
            return
        
        # Validate inputs
        if not self.name_entry.get() or not self.age_entry.get() or not self.phone_entry.get():
            messagebox.showerror("Error", "Please fill all required fields")
            return
        
        try:
            age = int(self.age_entry.get())
        except ValueError:
            messagebox.showerror("Error", "Age must be a number")
            return
        
        # Update in database
        success, message = self.db.update_patient(
            self.selected_patient,
            self.name_entry.get(),
            age,
            self.gender_var.get(),
            self.phone_entry.get(),
            self.email_entry.get(),
            self.address_entry.get(),
            self.blood_group_var.get(),
            self.medical_history_text.get("1.0", "end-1c")
        )
        
        if success:
            messagebox.showinfo("Success", message)
            self.clear_form()
            self.load_patients()
        else:
            messagebox.showerror("Error", message)
    
    def delete_patient(self):
        """Delete selected patient"""
        if not self.selected_patient:
            messagebox.showerror("Error", "Please select a patient to delete")
            return
        
        if messagebox.askyesno("Confirm", "Are you sure you want to delete this patient?"):
            success, message = self.db.delete_patient(self.selected_patient)
            
            if success:
                messagebox.showinfo("Success", message)
                self.clear_form()
                self.load_patients()
            else:
                messagebox.showerror("Error", message)
    
    def load_patients(self):
        """Load all patients into table"""
        # Clear table
        for item in self.patient_table.get_children():
            self.patient_table.delete(item)
        
        # Load data
        patients = self.db.get_all_patients()
        for patient in patients:
            self.patient_table.insert("", "end", values=(
                patient[0],  # ID
                patient[1],  # Name
                patient[2],  # Age
                patient[3],  # Gender
                patient[4],  # Phone
                patient[7]   # Blood Group
            ))
    
    def search_patients(self):
        """Search patients by name or phone"""
        search_term = self.search_entry.get()
        if not search_term:
            messagebox.showwarning("Warning", "Please enter search term")
            return
        
        # Clear table
        for item in self.patient_table.get_children():
            self.patient_table.delete(item)
        
        # Search and load data
        patients = self.db.search_patient(search_term)
        if patients:
            for patient in patients:
                self.patient_table.insert("", "end", values=(
                    patient[0],  # ID
                    patient[1],  # Name
                    patient[2],  # Age
                    patient[3],  # Gender
                    patient[4],  # Phone
                    patient[7]   # Blood Group
                ))
        else:
            messagebox.showinfo("Info", "No patients found")
    
    def on_patient_select(self, event):
        """Handle patient selection from table"""
        selection = self.patient_table.selection()
        if selection:
            item = self.patient_table.item(selection[0])
            patient_id = item['values'][0]
            
            # Get full patient details
            patients = self.db.get_all_patients()
            for patient in patients:
                if patient[0] == patient_id:
                    self.selected_patient = patient_id
                    
                    # Fill form
                    self.name_entry.delete(0, "end")
                    self.name_entry.insert(0, patient[1])
                    
                    self.age_entry.delete(0, "end")
                    self.age_entry.insert(0, patient[2])
                    
                    self.gender_var.set(patient[3])
                    
                    self.phone_entry.delete(0, "end")
                    self.phone_entry.insert(0, patient[4])
                    
                    self.email_entry.delete(0, "end")
                    self.email_entry.insert(0, patient[5] if patient[5] else "")
                    
                    self.address_entry.delete(0, "end")
                    self.address_entry.insert(0, patient[6] if patient[6] else "")
                    
                    self.blood_group_var.set(patient[7] if patient[7] else "")
                    
                    self.medical_history_text.delete("1.0", "end")
                    self.medical_history_text.insert("1.0", patient[8] if patient[8]
                                                    else "")
                    break
    
    def clear_form(self):
        """Clear all form fields"""
        self.name_entry.delete(0, "end")
        self.age_entry.delete(0, "end")
        self.gender_var.set("Male")
        self.phone_entry.delete(0, "end")
        self.email_entry.delete(0, "end")
        self.address_entry.delete(0, "end")
        self.blood_group_var.set("")
        self.medical_history_text.delete("1.0", "end")
        self.selected_patient = None
        
        # Clear table selection
        for item in self.patient_table.selection():
            self.patient_table.selection_remove(item)
    
    def upload_patient_image(self):
        """Upload patient profile image - DEPRECATED: Use doctor image upload instead"""
        messagebox.showwarning("Deprecated", "Patient image upload has been moved to Doctor Management.\nPlease upload images in the Doctor section.")
    
    def remove_patient_image(self):
        """Remove patient profile image - DEPRECATED: Use doctor image upload instead"""
        messagebox.showwarning("Deprecated", "Patient image removal has been moved to Doctor Management.\nPlease manage images in the Doctor section.")
    
    def display_patient_image(self, patient_id):
        """Display patient image - DEPRECATED: Images are now for doctors"""
        pass

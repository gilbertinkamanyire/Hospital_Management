import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
from datetime import datetime
import os
import shutil


class PatientRecordsManagement:
    """Patient Documents and Medical Records Management Module"""
    
    def __init__(self, parent, db):
        """Initialize patient records management"""
        self.parent = parent
        self.db = db
        self.selected_patient_id = None
        self.selected_record = None
        self.selected_document = None
        
        # Create main layout
        self.create_layout()
        self.load_patients_combo()
    
    def create_layout(self):
        """Create the patient records management layout"""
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
                        text="Patient Documents & Medical Records",
                        font=("Arial", 18, "bold"),
                        bg="white",
                        fg="#333")
        title.pack(pady=10)
        
        # Patient selection
        selection_frame = tk.Frame(scrollable_frame, bg="white")
        selection_frame.pack(fill="x", padx=20, pady=10)
        
        tk.Label(selection_frame, text="Select Patient:", font=("Arial", 11, "bold"),
                bg="white").pack(side="left", padx=5)
        
        self.patient_combo = ttk.Combobox(selection_frame, font=("Arial", 10),
                                         width=40, state="readonly")
        self.patient_combo.pack(side="left", padx=10)
        self.patient_combo.bind("<<ComboboxSelected>>", self.on_patient_selected)
        
        tk.Button(selection_frame, text="Refresh Patients", font=("Arial", 9),
                 bg="#607D8B", fg="white", command=self.load_patients_combo).pack(side="left", padx=5)
        
        # Notebook for tabs
        self.notebook = ttk.Notebook(scrollable_frame)
        self.notebook.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Medical Records Tab
        self.records_tab = tk.Frame(self.notebook, bg="white")
        self.notebook.add(self.records_tab, text="Medical Records")
        self.create_medical_records_tab()
        
        # Documents Tab
        self.documents_tab = tk.Frame(self.notebook, bg="white")
        self.notebook.add(self.documents_tab, text="Documents")
        self.create_documents_tab()
    
    def create_medical_records_tab(self):
        """Create medical records management interface"""
        # Main container
        container = tk.Frame(self.records_tab, bg="white")
        container.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Left panel - Form
        left_panel = tk.Frame(container, bg="white", relief="groove", borderwidth=2)
        left_panel.pack(side="left", fill="both", padx=(0, 10))
        
        form_title = tk.Label(left_panel,
                             text="Medical Record Details",
                             font=("Arial", 13, "bold"),
                             bg="white",
                             fg="#2196F3")
        form_title.pack(pady=10)
        
        # Create canvas with scrollbars for medical records form
        form_canvas = tk.Canvas(left_panel, bg="white", highlightthickness=0, height=400)
        form_scrollbar_y = tk.Scrollbar(left_panel, orient="vertical", command=form_canvas.yview)
        
        form_container = tk.Frame(form_canvas, bg="white")
        form_container.bind(
            "<Configure>",
            lambda e: form_canvas.configure(scrollregion=form_canvas.bbox("all"))
        )
        
        form_canvas.create_window((0, 0), window=form_container, anchor="nw")
        form_canvas.configure(yscrollcommand=form_scrollbar_y.set)
        
        form_scrollbar_y.pack(side="right", fill="y")
        form_canvas.pack(side="left", fill="both", expand=True, padx=5)
        
        form_frame = tk.Frame(form_container, bg="white")
        form_frame.pack(padx=15, pady=10)
        
        # Record Date
        tk.Label(form_frame, text="Record Date *", font=("Arial", 10),
                bg="white", anchor="w").grid(row=0, column=0, sticky="w", pady=5)
        self.record_date_entry = tk.Entry(form_frame, font=("Arial", 10), width=25)
        self.record_date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.record_date_entry.grid(row=0, column=1, pady=5, padx=5)
        
        # Record Type
        tk.Label(form_frame, text="Record Type *", font=("Arial", 10),
                bg="white", anchor="w").grid(row=1, column=0, sticky="w", pady=5)
        self.record_type_var = tk.StringVar()
        record_types = ["Consultation", "Lab Test", "Diagnosis", "Prescription", 
                       "Surgery", "Vaccination", "Emergency", "Follow-up", "Other"]
        record_type_combo = ttk.Combobox(form_frame, textvariable=self.record_type_var,
                                        values=record_types, width=23, state="readonly")
        record_type_combo.grid(row=1, column=1, pady=5, padx=5)
        
        # Doctor Name
        tk.Label(form_frame, text="Doctor Name", font=("Arial", 10),
                bg="white", anchor="w").grid(row=2, column=0, sticky="w", pady=5)
        self.doctor_name_entry = tk.Entry(form_frame, font=("Arial", 10), width=25)
        self.doctor_name_entry.grid(row=2, column=1, pady=5, padx=5)
        
        # Diagnosis
        tk.Label(form_frame, text="Diagnosis/Findings *", font=("Arial", 10),
                bg="white", anchor="w").grid(row=3, column=0, sticky="nw", pady=5)
        self.diagnosis_text = scrolledtext.ScrolledText(form_frame, font=("Arial", 10),
                                                       width=25, height=4)
        self.diagnosis_text.grid(row=3, column=1, pady=5, padx=5)
        
        # Treatment
        tk.Label(form_frame, text="Treatment/Prescription", font=("Arial", 10),
                bg="white", anchor="w").grid(row=4, column=0, sticky="nw", pady=5)
        self.treatment_text = scrolledtext.ScrolledText(form_frame, font=("Arial", 10),
                                                       width=25, height=4)
        self.treatment_text.grid(row=4, column=1, pady=5, padx=5)
        
        # Test Results
        tk.Label(form_frame, text="Test Results", font=("Arial", 10),
                bg="white", anchor="w").grid(row=5, column=0, sticky="nw", pady=5)
        self.test_results_text = scrolledtext.ScrolledText(form_frame, font=("Arial", 10),
                                                          width=25, height=3)
        self.test_results_text.grid(row=5, column=1, pady=5, padx=5)
        
        # Notes
        tk.Label(form_frame, text="Additional Notes", font=("Arial", 10),
                bg="white", anchor="w").grid(row=6, column=0, sticky="nw", pady=5)
        self.notes_text = scrolledtext.ScrolledText(form_frame, font=("Arial", 10),
                                                    width=25, height=3)
        self.notes_text.grid(row=6, column=1, pady=5, padx=5)
        
        # Buttons
        button_frame = tk.Frame(form_container, bg="white")
        button_frame.pack(pady=15)
        
        tk.Button(button_frame, text="Add Record", font=("Arial", 10, "bold"),
                 bg="#4CAF50", fg="white", padx=12, pady=6,
                 cursor="hand2", command=self.add_medical_record).grid(row=0, column=0, padx=3)
        
        tk.Button(button_frame, text="Update", font=("Arial", 10, "bold"),
                 bg="#2196F3", fg="white", padx=12, pady=6,
                 cursor="hand2", command=self.update_medical_record).grid(row=0, column=1, padx=3)
        
        tk.Button(button_frame, text="Delete", font=("Arial", 10, "bold"),
                 bg="#f44336", fg="white", padx=12, pady=6,
                 cursor="hand2", command=self.delete_medical_record).grid(row=0, column=2, padx=3)
        
        tk.Button(button_frame, text="Clear", font=("Arial", 10, "bold"),
                 bg="#757575", fg="white", padx=12, pady=6,
                 cursor="hand2", command=self.clear_record_form).grid(row=0, column=3, padx=3)
        
        # Right panel - Records Table
        right_panel = tk.Frame(container, bg="white", relief="groove", borderwidth=2)
        right_panel.pack(side="right", fill="both", expand=True)
        
        table_title = tk.Label(right_panel,
                              text="Medical Records History",
                              font=("Arial", 12, "bold"),
                              bg="white")
        table_title.pack(pady=10)
        
        # Table frame
        table_frame = tk.Frame(right_panel, bg="white")
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Scrollbars
        scroll_y = tk.Scrollbar(table_frame, orient="vertical")
        scroll_x = tk.Scrollbar(table_frame, orient="horizontal")
        
        # Treeview
        self.records_table = ttk.Treeview(table_frame,
                                         columns=("ID", "Date", "Type", "Doctor", "Diagnosis"),
                                         show="headings",
                                         yscrollcommand=scroll_y.set,
                                         xscrollcommand=scroll_x.set)
        
        scroll_y.config(command=self.records_table.yview)
        scroll_x.config(command=self.records_table.xview)
        
        scroll_y.pack(side="right", fill="y")
        scroll_x.pack(side="bottom", fill="x")
        self.records_table.pack(fill="both", expand=True)
        
        # Define columns
        self.records_table.heading("ID", text="ID")
        self.records_table.heading("Date", text="Date")
        self.records_table.heading("Type", text="Type")
        self.records_table.heading("Doctor", text="Doctor")
        self.records_table.heading("Diagnosis", text="Diagnosis")
        
        self.records_table.column("ID", width=50, anchor="center")
        self.records_table.column("Date", width=100, anchor="center")
        self.records_table.column("Type", width=120)
        self.records_table.column("Doctor", width=150)
        self.records_table.column("Diagnosis", width=250)
        
        # Bind selection
        self.records_table.bind("<<TreeviewSelect>>", self.on_record_select)
    
    def create_documents_tab(self):
        """Create documents management interface"""
        # Main container
        container = tk.Frame(self.documents_tab, bg="white")
        container.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Left panel - Form
        left_panel = tk.Frame(container, bg="white", relief="groove", borderwidth=2)
        left_panel.pack(side="left", fill="both", padx=(0, 10))
        
        form_title = tk.Label(left_panel,
                             text="Document Upload",
                             font=("Arial", 13, "bold"),
                             bg="white",
                             fg="#2196F3")
        form_title.pack(pady=10)
        
        # Create canvas with scrollbars for documents form
        doc_form_canvas = tk.Canvas(left_panel, bg="white", highlightthickness=0, height=400)
        doc_form_scrollbar_y = tk.Scrollbar(left_panel, orient="vertical", command=doc_form_canvas.yview)
        
        doc_form_container = tk.Frame(doc_form_canvas, bg="white")
        doc_form_container.bind(
            "<Configure>",
            lambda e: doc_form_canvas.configure(scrollregion=doc_form_canvas.bbox("all"))
        )
        
        doc_form_canvas.create_window((0, 0), window=doc_form_container, anchor="nw")
        doc_form_canvas.configure(yscrollcommand=doc_form_scrollbar_y.set)
        
        doc_form_scrollbar_y.pack(side="right", fill="y")
        doc_form_canvas.pack(side="left", fill="both", expand=True, padx=5)
        
        form_frame = tk.Frame(doc_form_container, bg="white")
        form_frame.pack(padx=15, pady=10)
        
        # Document Type
        tk.Label(form_frame, text="Document Type *", font=("Arial", 10),
                bg="white", anchor="w").grid(row=0, column=0, sticky="w", pady=5)
        self.doc_type_var = tk.StringVar()
        doc_types = ["Lab Report", "X-Ray", "MRI Scan", "CT Scan", "Prescription",
                    "Discharge Summary", "Insurance Document", "Consent Form", 
                    "Medical Certificate", "Other"]
        doc_type_combo = ttk.Combobox(form_frame, textvariable=self.doc_type_var,
                                     values=doc_types, width=28, state="readonly")
        doc_type_combo.grid(row=0, column=1, pady=5, padx=5)
        
        # Document Title
        tk.Label(form_frame, text="Document Title *", font=("Arial", 10),
                bg="white", anchor="w").grid(row=1, column=0, sticky="w", pady=5)
        self.doc_title_entry = tk.Entry(form_frame, font=("Arial", 10), width=30)
        self.doc_title_entry.grid(row=1, column=1, pady=5, padx=5)
        
        # Upload Date
        tk.Label(form_frame, text="Upload Date", font=("Arial", 10),
                bg="white", anchor="w").grid(row=2, column=0, sticky="w", pady=5)
        self.upload_date_entry = tk.Entry(form_frame, font=("Arial", 10), width=30)
        self.upload_date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.upload_date_entry.grid(row=2, column=1, pady=5, padx=5)
        
        # File Selection
        tk.Label(form_frame, text="Select File *", font=("Arial", 10),
                bg="white", anchor="w").grid(row=3, column=0, sticky="w", pady=5)
        
        file_frame = tk.Frame(form_frame, bg="white")
        file_frame.grid(row=3, column=1, pady=5, padx=5, sticky="w")
        
        self.file_path_var = tk.StringVar()
        self.file_path_label = tk.Label(file_frame, textvariable=self.file_path_var,
                                       font=("Arial", 9), bg="white", fg="#666",
                                       width=25, anchor="w")
        self.file_path_label.pack(side="left")
        
        tk.Button(file_frame, text="Browse", font=("Arial", 9),
                 bg="#607D8B", fg="white", command=self.browse_file).pack(side="left", padx=5)
        
        # Description
        tk.Label(form_frame, text="Description", font=("Arial", 10),
                bg="white", anchor="w").grid(row=4, column=0, sticky="nw", pady=5)
        self.doc_desc_text = scrolledtext.ScrolledText(form_frame, font=("Arial", 10),
                                                      width=30, height=5)
        self.doc_desc_text.grid(row=4, column=1, pady=5, padx=5)
        
        # Buttons
        button_frame = tk.Frame(doc_form_container, bg="white")
        button_frame.pack(pady=15)
        
        tk.Button(button_frame, text="Upload Document", font=("Arial", 10, "bold"),
                 bg="#4CAF50", fg="white", padx=12, pady=6,
                 cursor="hand2", command=self.upload_document).grid(row=0, column=0, padx=3)
        
        tk.Button(button_frame, text="Delete", font=("Arial", 10, "bold"),
                 bg="#f44336", fg="white", padx=12, pady=6,
                 cursor="hand2", command=self.delete_document).grid(row=0, column=1, padx=3)
        
        tk.Button(button_frame, text="Open File", font=("Arial", 10, "bold"),
                 bg="#FF9800", fg="white", padx=12, pady=6,
                 cursor="hand2", command=self.open_document).grid(row=0, column=2, padx=3)
        
        tk.Button(button_frame, text="Download", font=("Arial", 10, "bold"),
                 bg="#2196F3", fg="white", padx=12, pady=6,
                 cursor="hand2", command=self.download_document).grid(row=0, column=3, padx=3)
        
        # Right panel - Documents Table
        right_panel = tk.Frame(container, bg="white", relief="groove", borderwidth=2)
        right_panel.pack(side="right", fill="both", expand=True)
        
        table_title = tk.Label(right_panel,
                              text="Patient Documents",
                              font=("Arial", 12, "bold"),
                              bg="white")
        table_title.pack(pady=10)
        
        # Table frame
        table_frame = tk.Frame(right_panel, bg="white")
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Scrollbars
        scroll_y = tk.Scrollbar(table_frame, orient="vertical")
        scroll_x = tk.Scrollbar(table_frame, orient="horizontal")
        
        # Treeview
        self.documents_table = ttk.Treeview(table_frame,
                                           columns=("ID", "Type", "Title", "Upload Date", "File Name"),
                                           show="headings",
                                           yscrollcommand=scroll_y.set,
                                           xscrollcommand=scroll_x.set)
        
        scroll_y.config(command=self.documents_table.yview)
        scroll_x.config(command=self.documents_table.xview)
        
        scroll_y.pack(side="right", fill="y")
        scroll_x.pack(side="bottom", fill="x")
        self.documents_table.pack(fill="both", expand=True)
        
        # Define columns
        self.documents_table.heading("ID", text="ID")
        self.documents_table.heading("Type", text="Type")
        self.documents_table.heading("Title", text="Title")
        self.documents_table.heading("Upload Date", text="Upload Date")
        self.documents_table.heading("File Name", text="File Name")
        
        self.documents_table.column("ID", width=50, anchor="center")
        self.documents_table.column("Type", width=120)
        self.documents_table.column("Title", width=200)
        self.documents_table.column("Upload Date", width=100, anchor="center")
        self.documents_table.column("File Name", width=150)
        
        # Bind selection
        self.documents_table.bind("<<TreeviewSelect>>", self.on_document_select)
    
    def load_patients_combo(self):
        """Load patients into combo box"""
        patients = self.db.get_all_patients()
        patient_list = [f"ID: {p[0]} - {p[1]} ({p[4]})" for p in patients]
        self.patient_combo['values'] = patient_list
        if patient_list:
            self.patient_combo.current(0)
            self.on_patient_selected(None)
    
    def on_patient_selected(self, event):
        """Handle patient selection"""
        selected = self.patient_combo.get()
        if selected:
            patient_id = int(selected.split(":")[1].split("-")[0].strip())
            self.selected_patient_id = patient_id
            self.load_medical_records()
            self.load_documents()
    
    def load_medical_records(self):
        """Load medical records for selected patient"""
        if not self.selected_patient_id:
            return
        
        # Clear table
        for item in self.records_table.get_children():
            self.records_table.delete(item)
        
        # Load records
        records = self.db.get_patient_medical_records(self.selected_patient_id)
        for record in records:
            # record: (id, patient_id, date, type, doctor, diagnosis, treatment, test_results, notes, created_date)
            diagnosis_preview = record[5][:50] + "..." if len(record[5]) > 50 else record[5]
            self.records_table.insert("", "end", values=(
                record[0],  # ID
                record[2],  # Date
                record[3],  # Type
                record[4],  # Doctor
                diagnosis_preview  # Diagnosis preview
            ))
    
    def load_documents(self):
        """Load documents for selected patient"""
        if not self.selected_patient_id:
            return
        
        # Clear table
        for item in self.documents_table.get_children():
            self.documents_table.delete(item)
        
        # Load documents
        documents = self.db.get_patient_documents(self.selected_patient_id)
        for doc in documents:
            # doc: (id, patient_id, doc_type, title, file_name, file_path, upload_date, description)
            self.documents_table.insert("", "end", values=(
                doc[0],  # ID
                doc[2],  # Type
                doc[3],  # Title
                doc[6],  # Upload Date
                doc[4]   # File Name
            ))
    
    def add_medical_record(self):
        """Add new medical record"""
        if not self.selected_patient_id:
            messagebox.showerror("Error", "Please select a patient first")
            return
        
        if not self.record_date_entry.get() or not self.record_type_var.get() or not self.diagnosis_text.get("1.0", "end-1c"):
            messagebox.showerror("Error", "Please fill all required fields (marked with *)")
            return
        
        success, message = self.db.add_medical_record(
            self.selected_patient_id,
            self.record_date_entry.get(),
            self.record_type_var.get(),
            self.doctor_name_entry.get(),
            self.diagnosis_text.get("1.0", "end-1c"),
            self.treatment_text.get("1.0", "end-1c"),
            self.test_results_text.get("1.0", "end-1c"),
            self.notes_text.get("1.0", "end-1c")
        )
        
        if success:
            messagebox.showinfo("Success", message)
            self.load_medical_records()
            self.clear_record_form()
        else:
            messagebox.showerror("Error", message)
    
    def update_medical_record(self):
        """Update selected medical record"""
        if not self.selected_record:
            messagebox.showerror("Error", "Please select a record to update")
            return
        
        if not self.record_date_entry.get() or not self.record_type_var.get() or not self.diagnosis_text.get("1.0", "end-1c"):
            messagebox.showerror("Error", "Please fill all required fields")
            return
        
        success, message = self.db.update_medical_record(
            self.selected_record[0],
            self.record_date_entry.get(),
            self.record_type_var.get(),
            self.doctor_name_entry.get(),
            self.diagnosis_text.get("1.0", "end-1c"),
            self.treatment_text.get("1.0", "end-1c"),
            self.test_results_text.get("1.0", "end-1c"),
            self.notes_text.get("1.0", "end-1c")
        )
        
        if success:
            messagebox.showinfo("Success", message)
            self.load_medical_records()
            self.clear_record_form()
        else:
            messagebox.showerror("Error", message)
    
    def delete_medical_record(self):
        """Delete selected medical record"""
        if not self.selected_record:
            messagebox.showerror("Error", "Please select a record to delete")
            return
        
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this medical record?"):
            success, message = self.db.delete_medical_record(self.selected_record[0])
            if success:
                messagebox.showinfo("Success", message)
                self.load_medical_records()
                self.clear_record_form()
            else:
                messagebox.showerror("Error", message)
    
    def on_record_select(self, event):
        """Handle medical record selection"""
        selection = self.records_table.selection()
        if selection:
            item = self.records_table.item(selection[0])
            record_id = item['values'][0]
            
            # Get full record details
            records = self.db.get_patient_medical_records(self.selected_patient_id)
            for record in records:
                if record[0] == record_id:
                    self.selected_record = record
                    # Fill form
                    self.record_date_entry.delete(0, tk.END)
                    self.record_date_entry.insert(0, record[2])
                    self.record_type_var.set(record[3])
                    self.doctor_name_entry.delete(0, tk.END)
                    self.doctor_name_entry.insert(0, record[4])
                    self.diagnosis_text.delete("1.0", tk.END)
                    self.diagnosis_text.insert("1.0", record[5])
                    self.treatment_text.delete("1.0", tk.END)
                    self.treatment_text.insert("1.0", record[6])
                    self.test_results_text.delete("1.0", tk.END)
                    self.test_results_text.insert("1.0", record[7])
                    self.notes_text.delete("1.0", tk.END)
                    self.notes_text.insert("1.0", record[8])
                    break
    
    def clear_record_form(self):
        """Clear medical record form"""
        self.record_date_entry.delete(0, tk.END)
        self.record_date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.record_type_var.set("")
        self.doctor_name_entry.delete(0, tk.END)
        self.diagnosis_text.delete("1.0", tk.END)
        self.treatment_text.delete("1.0", tk.END)
        self.test_results_text.delete("1.0", tk.END)
        self.notes_text.delete("1.0", tk.END)
        self.selected_record = None
    
    def browse_file(self):
        """Browse and select file"""
        filename = filedialog.askopenfilename(
            title="Select Document",
            filetypes=[
                ("PDF files", "*.pdf"),
                ("Image files", "*.jpg *.jpeg *.png *.gif *.bmp"),
                ("Word documents", "*.doc *.docx"),
                ("All files", "*.*")
            ]
        )
        if filename:
            self.file_path_var.set(os.path.basename(filename))
            self.selected_file_path = filename
    
    def upload_document(self):
        """Upload document for patient"""
        if not self.selected_patient_id:
            messagebox.showerror("Error", "Please select a patient first")
            return
        
        if not self.doc_type_var.get() or not self.doc_title_entry.get() or not self.file_path_var.get():
            messagebox.showerror("Error", "Please fill all required fields and select a file")
            return
        
        # Create documents directory if not exists
        docs_dir = "patient_documents"
        if not os.path.exists(docs_dir):
            os.makedirs(docs_dir)
        
        # Create patient-specific directory
        patient_dir = os.path.join(docs_dir, f"patient_{self.selected_patient_id}")
        if not os.path.exists(patient_dir):
            os.makedirs(patient_dir)
        
        # Copy file to patient directory
        try:
            file_name = os.path.basename(self.selected_file_path)
            # Add timestamp to avoid duplicates
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            name, ext = os.path.splitext(file_name)
            new_file_name = f"{name}_{timestamp}{ext}"
            destination = os.path.join(patient_dir, new_file_name)
            shutil.copy2(self.selected_file_path, destination)
            
            # Add to database
            success, message = self.db.add_patient_document(
                self.selected_patient_id,
                self.doc_type_var.get(),
                self.doc_title_entry.get(),
                new_file_name,
                destination,
                self.upload_date_entry.get(),
                self.doc_desc_text.get("1.0", "end-1c")
            )
            
            if success:
                messagebox.showinfo("Success", message)
                self.load_documents()
                self.clear_document_form()
            else:
                messagebox.showerror("Error", message)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to upload document: {str(e)}")
    
    def delete_document(self):
        """Delete selected document"""
        if not self.selected_document:
            messagebox.showerror("Error", "Please select a document to delete")
            return
        
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this document?"):
            # Delete file from disk
            file_path = self.selected_document[5]
            if os.path.exists(file_path):
                try:
                    os.remove(file_path)
                except Exception as e:
                    print(f"Error deleting file: {e}")
            
            # Delete from database
            success, message = self.db.delete_patient_document(self.selected_document[0])
            if success:
                messagebox.showinfo("Success", message)
                self.load_documents()
                self.clear_document_form()
            else:
                messagebox.showerror("Error", message)
    
    def open_document(self):
        """Open selected document"""
        if not self.selected_document:
            messagebox.showerror("Error", "Please select a document to open")
            return
        
        file_path = self.selected_document[5]
        if os.path.exists(file_path):
            try:
                os.startfile(file_path)  # Windows
            except AttributeError:
                try:
                    import subprocess
                    subprocess.call(['open', file_path])  # macOS
                except Exception:
                    try:
                        subprocess.call(['xdg-open', file_path])  # Linux
                    except Exception as e:
                        messagebox.showerror("Error", f"Cannot open file: {str(e)}")
        else:
            messagebox.showerror("Error", "File not found")
    
    def on_document_select(self, event):
        """Handle document selection"""
        selection = self.documents_table.selection()
        if selection:
            item = self.documents_table.item(selection[0])
            doc_id = item['values'][0]
            
            # Get full document details
            documents = self.db.get_patient_documents(self.selected_patient_id)
            for doc in documents:
                if doc[0] == doc_id:
                    self.selected_document = doc
                    break
    
    def clear_document_form(self):
        """Clear document form"""
        self.doc_type_var.set("")
        self.doc_title_entry.delete(0, tk.END)
        self.upload_date_entry.delete(0, tk.END)
        self.upload_date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.file_path_var.set("")
        self.doc_desc_text.delete("1.0", tk.END)
        self.selected_document = None
        if hasattr(self, 'selected_file_path'):
            delattr(self, 'selected_file_path')
    
    def download_document(self):
        """Download selected document"""
        if not self.selected_document:
            messagebox.showerror("Error", "Please select a document to download")
            return
        
        file_path = self.selected_document[5]
        if not os.path.exists(file_path):
            messagebox.showerror("Error", "File not found on server")
            return
        
        # Ask user where to save
        file_name = self.selected_document[4]
        save_path = filedialog.asksaveasfilename(
            defaultextension=os.path.splitext(file_name)[1],
            filetypes=[("All files", "*.*")],
            initialfile=file_name
        )
        
        if save_path:
            try:
                import shutil
                shutil.copy2(file_path, save_path)
                messagebox.showinfo("Success", 
                    f"Document downloaded successfully!\n{save_path}")
            except Exception as e:
                messagebox.showerror("Error", 
                    f"Error downloading document: {str(e)}")

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk
import os


class DoctorManagement:
    """Doctor Management Module"""
    
    def __init__(self, parent, db):
        """Initialize doctor management page"""
        self.parent = parent
        self.db = db
        self.selected_doctor = None
        
        # Create doctor images directory
        self.image_dir = "doctor_images"
        if not os.path.exists(self.image_dir):
            os.makedirs(self.image_dir)
        
        # Create main layout
        self.create_layout()
        self.load_doctors()
    
    def create_layout(self):
        """Create the doctor management layout"""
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
                        text="Doctor Management",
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
        """Create doctor input form"""
        form_title = tk.Label(parent,
                             text="Doctor Information",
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
        
        # Profile Image Section
        image_frame = tk.Frame(form_frame, bg="white", relief="groove",
                              borderwidth=2)
        image_frame.grid(row=0, column=0, columnspan=2, pady=10, sticky="ew",
                        padx=5)
        
        tk.Label(image_frame, text="Profile Picture",
                font=("Arial", 10, "bold"), bg="white").pack(pady=5)
        
        # Image display
        self.image_label = tk.Label(image_frame, bg="white", width=15,
                                   height=6, relief="solid", borderwidth=1)
        self.image_label.pack(pady=5)
        
        # Image upload button
        image_button_frame = tk.Frame(image_frame, bg="white")
        image_button_frame.pack(pady=5)
        
        tk.Button(image_button_frame, text="Upload Photo",
                 font=("Arial", 9), bg="#2196F3", fg="white",
                 command=self.upload_doctor_image).pack(side="left", padx=3)
        
        tk.Button(image_button_frame, text="Remove Photo",
                 font=("Arial", 9), bg="#f44336", fg="white",
                 command=self.remove_doctor_image).pack(side="left", padx=3)
        
        # Name
        tk.Label(form_frame, text="Name *", font=("Arial", 10), bg="white", anchor="w").grid(row=1, column=0, sticky="w", pady=5)
        self.name_entry = tk.Entry(form_frame, font=("Arial", 10), width=25)
        self.name_entry.grid(row=1, column=1, pady=5, padx=5)
        
        # Specialization
        tk.Label(form_frame, text="Specialization *", font=("Arial", 10), bg="white", anchor="w").grid(row=2, column=0, sticky="w", pady=5)
        self.specialization_var = tk.StringVar()
        specializations = ["Cardiology", "Neurology", "Orthopedics", "Pediatrics", "Dermatology", 
                          "Psychiatry", "General Medicine", "Surgery", "ENT", "Gynecology"]
        spec_combo = ttk.Combobox(form_frame, textvariable=self.specialization_var, values=specializations, width=23)
        spec_combo.grid(row=2, column=1, pady=5, padx=5)
        
        # Phone
        tk.Label(form_frame, text="Phone *", font=("Arial", 10), bg="white", anchor="w").grid(row=3, column=0, sticky="w", pady=5)
        self.phone_entry = tk.Entry(form_frame, font=("Arial", 10), width=25)
        self.phone_entry.grid(row=3, column=1, pady=5, padx=5)
        
        # Email
        tk.Label(form_frame, text="Email", font=("Arial", 10), bg="white", anchor="w").grid(row=4, column=0, sticky="w", pady=5)
        self.email_entry = tk.Entry(form_frame, font=("Arial", 10), width=25)
        self.email_entry.grid(row=4, column=1, pady=5, padx=5)
        
        # Qualification
        tk.Label(form_frame, text="Qualification", font=("Arial", 10), bg="white", anchor="w").grid(row=5, column=0, sticky="w", pady=5)
        self.qualification_entry = tk.Entry(form_frame, font=("Arial", 10), width=25)
        self.qualification_entry.grid(row=5, column=1, pady=5, padx=5)
        
        # Experience
        tk.Label(form_frame, text="Experience (years)", font=("Arial", 10), bg="white", anchor="w").grid(row=6, column=0, sticky="w", pady=5)
        self.experience_entry = tk.Entry(form_frame, font=("Arial", 10), width=25)
        self.experience_entry.grid(row=6, column=1, pady=5, padx=5)
        
        # Consultation Fee
        tk.Label(form_frame, text="Consultation Fee *", font=("Arial", 10), bg="white", anchor="w").grid(row=7, column=0, sticky="w", pady=5)
        self.fee_entry = tk.Entry(form_frame, font=("Arial", 10), width=25)
        self.fee_entry.grid(row=7, column=1, pady=5, padx=5)
        
        # Available Days
        tk.Label(form_frame, text="Available Days", font=("Arial", 10), bg="white", anchor="w").grid(row=8, column=0, sticky="w", pady=5)
        self.days_entry = tk.Entry(form_frame, font=("Arial", 10), width=25)
        self.days_entry.grid(row=8, column=1, pady=5, padx=5)
        tk.Label(form_frame, text="e.g., Mon-Fri", font=("Arial", 8), bg="white", fg="gray").grid(row=9, column=1, sticky="w", padx=5)
        
        # Buttons
        button_frame = tk.Frame(form_container, bg="white")
        button_frame.pack(pady=15)
        
        tk.Button(button_frame, text="Add Doctor", font=("Arial", 10, "bold"),
                 bg="#4CAF50", fg="white", padx=15, pady=8,
                 cursor="hand2", command=self.add_doctor).grid(row=0, column=0, padx=5)
        
        tk.Button(button_frame, text="Update", font=("Arial", 10, "bold"),
                 bg="#2196F3", fg="white", padx=15, pady=8,
                 cursor="hand2", command=self.update_doctor).grid(row=0, column=1, padx=5)
        
        tk.Button(button_frame, text="Delete", font=("Arial", 10, "bold"),
                 bg="#f44336", fg="white", padx=15, pady=8,
                 cursor="hand2", command=self.delete_doctor).grid(row=0, column=2, padx=5)
        
        tk.Button(button_frame, text="Clear", font=("Arial", 10, "bold"),
                 bg="#757575", fg="white", padx=15, pady=8,
                 cursor="hand2", command=self.clear_form).grid(row=0, column=3, padx=5)
    
    def create_table(self, parent):
        """Create doctor table"""
        # Search frame
        search_frame = tk.Frame(parent, bg="white")
        search_frame.pack(pady=10, padx=10, fill="x")
        
        tk.Label(search_frame, text="Search:", font=("Arial", 10), bg="white").pack(side="left", padx=5)
        self.search_entry = tk.Entry(search_frame, font=("Arial", 10), width=30)
        self.search_entry.pack(side="left", padx=5)
        tk.Button(search_frame, text="Search", font=("Arial", 9),
                 bg="#2196F3", fg="white", command=self.search_doctors).pack(side="left", padx=5)
        tk.Button(search_frame, text="Show All", font=("Arial", 9),
                 bg="#607D8B", fg="white", command=self.load_doctors).pack(side="left", padx=5)
        
        # Table frame with scrollbar
        table_frame = tk.Frame(parent, bg="white")
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Scrollbars
        scroll_y = tk.Scrollbar(table_frame, orient="vertical")
        scroll_x = tk.Scrollbar(table_frame, orient="horizontal")
        
        # Treeview
        self.doctor_table = ttk.Treeview(table_frame,
                                        columns=("ID", "Name", "Specialization", "Phone", "Experience", "Fee"),
                                        show="headings",
                                        yscrollcommand=scroll_y.set,
                                        xscrollcommand=scroll_x.set)
        
        scroll_y.config(command=self.doctor_table.yview)
        scroll_x.config(command=self.doctor_table.xview)
        
        scroll_y.pack(side="right", fill="y")
        scroll_x.pack(side="bottom", fill="x")
        self.doctor_table.pack(fill="both", expand=True)
        
        # Define columns
        self.doctor_table.heading("ID", text="ID")
        self.doctor_table.heading("Name", text="Name")
        self.doctor_table.heading("Specialization", text="Specialization")
        self.doctor_table.heading("Phone", text="Phone")
        self.doctor_table.heading("Experience", text="Experience (yrs)")
        self.doctor_table.heading("Fee", text="Consultation Fee")
        
        self.doctor_table.column("ID", width=50, anchor="center")
        self.doctor_table.column("Name", width=150)
        self.doctor_table.column("Specialization", width=120)
        self.doctor_table.column("Phone", width=120)
        self.doctor_table.column("Experience", width=120, anchor="center")
        self.doctor_table.column("Fee", width=120, anchor="center")
        
        # Bind selection event
        self.doctor_table.bind("<<TreeviewSelect>>", self.on_doctor_select)
    
    def add_doctor(self):
        """Add new doctor"""
        # Validate inputs
        if not self.name_entry.get() or not self.specialization_var.get() or not self.phone_entry.get() or not self.fee_entry.get():
            messagebox.showerror("Error", "Please fill all required fields (marked with *)")
            return
        
        try:
            fee = float(self.fee_entry.get())
            if fee < 0:
                messagebox.showerror("Error", "Fee must be a positive number")
                return
        except ValueError:
            messagebox.showerror("Error", "Consultation fee must be a number")
            return
        
        try:
            experience = int(self.experience_entry.get()) if self.experience_entry.get() else 0
        except ValueError:
            messagebox.showerror("Error", "Experience must be a number")
            return
        
        # Add to database
        success, message = self.db.add_doctor(
            self.name_entry.get(),
            self.specialization_var.get(),
            self.phone_entry.get(),
            self.email_entry.get(),
            self.qualification_entry.get(),
            experience,
            fee,
            self.days_entry.get()
        )
        
        if success:
            messagebox.showinfo("Success", message)
            self.clear_form()
            self.load_doctors()
        else:
            messagebox.showerror("Error", message)
    
    def update_doctor(self):
        """Update selected doctor"""
        if not self.selected_doctor:
            messagebox.showerror("Error", "Please select a doctor to update")
            return
        
        # Validate inputs
        if not self.name_entry.get() or not self.specialization_var.get() or not self.phone_entry.get() or not self.fee_entry.get():
            messagebox.showerror("Error", "Please fill all required fields")
            return
        
        try:
            fee = float(self.fee_entry.get())
            experience = int(self.experience_entry.get()) if self.experience_entry.get() else 0
        except ValueError:
            messagebox.showerror("Error", "Invalid fee or experience value")
            return
        
        # Update in database
        success, message = self.db.update_doctor(
            self.selected_doctor,
            self.name_entry.get(),
            self.specialization_var.get(),
            self.phone_entry.get(),
            self.email_entry.get(),
            self.qualification_entry.get(),
            experience,
            fee,
            self.days_entry.get()
        )
        
        if success:
            messagebox.showinfo("Success", message)
            self.clear_form()
            self.load_doctors()
        else:
            messagebox.showerror("Error", message)
    
    def delete_doctor(self):
        """Delete selected doctor"""
        if not self.selected_doctor:
            messagebox.showerror("Error", "Please select a doctor to delete")
            return
        
        if messagebox.askyesno("Confirm", "Are you sure you want to delete this doctor?"):
            success, message = self.db.delete_doctor(self.selected_doctor)
            
            if success:
                messagebox.showinfo("Success", message)
                self.clear_form()
                self.load_doctors()
            else:
                messagebox.showerror("Error", message)
    
    def load_doctors(self):
        """Load all doctors into table"""
        # Clear table
        for item in self.doctor_table.get_children():
            self.doctor_table.delete(item)
        
        # Load data
        doctors = self.db.get_all_doctors()
        for doctor in doctors:
            self.doctor_table.insert("", "end", values=(
                doctor[0],  # ID
                doctor[1],  # Name
                doctor[2],  # Specialization
                doctor[3],  # Phone
                doctor[6] if doctor[6] else 0,  # Experience
                f"UGX {doctor[7]:,.0f}"  # Fee
            ))
    
    def search_doctors(self):
        """Search doctors by name or specialization"""
        search_term = self.search_entry.get()
        if not search_term:
            messagebox.showwarning("Warning", "Please enter search term")
            return
        
        # Clear table
        for item in self.doctor_table.get_children():
            self.doctor_table.delete(item)
        
        # Search and load data
        doctors = self.db.search_doctor(search_term)
        if doctors:
            for doctor in doctors:
                self.doctor_table.insert("", "end", values=(
                    doctor[0],  # ID
                    doctor[1],  # Name
                    doctor[2],  # Specialization
                    doctor[3],  # Phone
                    doctor[6] if doctor[6] else 0,  # Experience
                    f"UGX {doctor[7]:,.0f}"  # Fee
                ))
        else:
            messagebox.showinfo("Info", "No doctors found")
    
    def on_doctor_select(self, event):
        """Handle doctor selection from table"""
        selection = self.doctor_table.selection()
        if selection:
            item = self.doctor_table.item(selection[0])
            doctor_id = item['values'][0]
            
            # Get full doctor details
            doctors = self.db.get_all_doctors()
            for doctor in doctors:
                if doctor[0] == doctor_id:
                    self.selected_doctor = doctor_id
                    
                    # Fill form
                    self.name_entry.delete(0, "end")
                    self.name_entry.insert(0, doctor[1])
                    
                    self.specialization_var.set(doctor[2])
                    
                    self.phone_entry.delete(0, "end")
                    self.phone_entry.insert(0, doctor[3])
                    
                    self.email_entry.delete(0, "end")
                    self.email_entry.insert(0, doctor[4] if doctor[4] else "")
                    
                    self.qualification_entry.delete(0, "end")
                    self.qualification_entry.insert(0, doctor[5] if doctor[5] else "")
                    
                    self.experience_entry.delete(0, "end")
                    self.experience_entry.insert(0, doctor[6] if doctor[6] else "")
                    
                    self.fee_entry.delete(0, "end")
                    self.fee_entry.insert(0, doctor[7])
                    
                    self.days_entry.delete(0, "end")
                    self.days_entry.insert(0, doctor[8] if doctor[8] else "")
                    
                    # Display doctor image
                    self.display_doctor_image(doctor_id)
                    break
    
    def clear_form(self):
        """Clear all form fields"""
        self.name_entry.delete(0, "end")
        self.specialization_var.set("")
        self.phone_entry.delete(0, "end")
        self.email_entry.delete(0, "end")
        self.qualification_entry.delete(0, "end")
        self.experience_entry.delete(0, "end")
        self.fee_entry.delete(0, "end")
        self.days_entry.delete(0, "end")
        self.selected_doctor = None
        self.image_label.config(image="", text="No Image")
        
        # Clear table selection
        for item in self.doctor_table.selection():
            self.doctor_table.selection_remove(item)
    
    def upload_doctor_image(self):
        """Upload doctor profile image"""
        if not self.selected_doctor:
            messagebox.showerror("Error", "Please select a doctor first")
            return
        
        # Ask for image file
        file_path = filedialog.askopenfilename(
            title="Select Doctor Image",
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.gif *.bmp"),
                      ("All files", "*.*")]
        )
        
        if file_path:
            try:
                # Create filename
                filename = f"doctor_{self.selected_doctor}.png"
                dest_path = os.path.join(self.image_dir, filename)
                
                # Copy and save image
                img = Image.open(file_path)
                img.thumbnail((200, 200), Image.Resampling.LANCZOS)
                img.save(dest_path)
                
                # Add to database
                success, message = self.db.add_doctor_image(
                    self.selected_doctor, filename, dest_path
                )
                
                if success:
                    messagebox.showinfo("Success", message)
                    self.display_doctor_image(self.selected_doctor)
                else:
                    messagebox.showerror("Error", message)
            
            except Exception as e:
                messagebox.showerror("Error", f"Error uploading image: {str(e)}")
    
    def remove_doctor_image(self):
        """Remove doctor profile image"""
        if not self.selected_doctor:
            messagebox.showerror("Error", "Please select a doctor first")
            return
        
        if messagebox.askyesno("Confirm", "Remove doctor profile picture?"):
            success, message = self.db.delete_doctor_image(self.selected_doctor)
            if success:
                messagebox.showinfo("Success", message)
                self.image_label.config(image="", text="No Image")
            else:
                messagebox.showerror("Error", message)
    
    def display_doctor_image(self, doctor_id):
        """Display doctor image in form"""
        image_data = self.db.get_doctor_image(doctor_id)
        if image_data:
            image_path = image_data[0]
            if os.path.exists(image_path):
                try:
                    img = Image.open(image_path)
                    img.thumbnail((150, 150), Image.Resampling.LANCZOS)
                    photo = ImageTk.PhotoImage(img)
                    self.image_label.config(image=photo, text="")
                    self.image_label.image = photo  # Keep a reference
                except:
                    self.image_label.config(image="", text="Image Error")
            else:
                self.image_label.config(image="", text="No Image")
        else:
            self.image_label.config(image="", text="No Image")

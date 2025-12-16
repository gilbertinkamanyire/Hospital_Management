import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
from datetime import datetime
import os


class BillingManagement:
    """Billing Management Module"""
    
    def __init__(self, parent, db):
        """Initialize billing management page"""
        self.parent = parent
        self.db = db
        self.selected_bill = None
        
        # Create main layout
        self.create_layout()
        self.load_bills()
    
    def create_layout(self):
        """Create the billing management layout"""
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
                        text="Billing Management",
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
        """Create billing input form"""
        form_title = tk.Label(parent,
                             text="Billing Information",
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
        self.doctor_combo.bind("<<ComboboxSelected>>", self.on_doctor_select)
        self.load_doctors()
        
        # Consultation Fee
        tk.Label(form_frame, text="Consultation Fee *", font=("Arial", 10), bg="white", anchor="w").grid(row=2, column=0, sticky="w", pady=5)
        self.consultation_fee_entry = tk.Entry(form_frame, font=("Arial", 10), width=25)
        self.consultation_fee_entry.grid(row=2, column=1, pady=5, padx=5)
        
        # Medicine Cost
        tk.Label(form_frame, text="Medicine Cost", font=("Arial", 10), bg="white", anchor="w").grid(row=3, column=0, sticky="w", pady=5)
        self.medicine_cost_entry = tk.Entry(form_frame, font=("Arial", 10), width=25)
        self.medicine_cost_entry.insert(0, "0")
        self.medicine_cost_entry.grid(row=3, column=1, pady=5, padx=5)
        
        # Test Cost
        tk.Label(form_frame, text="Test Cost", font=("Arial", 10), bg="white", anchor="w").grid(row=4, column=0, sticky="w", pady=5)
        self.test_cost_entry = tk.Entry(form_frame, font=("Arial", 10), width=25)
        self.test_cost_entry.insert(0, "0")
        self.test_cost_entry.grid(row=4, column=1, pady=5, padx=5)
        
        # Other Charges
        tk.Label(form_frame, text="Other Charges", font=("Arial", 10), bg="white", anchor="w").grid(row=5, column=0, sticky="w", pady=5)
        self.other_charges_entry = tk.Entry(form_frame, font=("Arial", 10), width=25)
        self.other_charges_entry.insert(0, "0")
        self.other_charges_entry.grid(row=5, column=1, pady=5, padx=5)
        
        # Calculate Total Button
        calc_btn = tk.Button(form_frame, text="Calculate Total", font=("Arial", 9),
                            bg="#FF9800", fg="white", command=self.calculate_total)
        calc_btn.grid(row=6, column=1, pady=5, sticky="e", padx=5)
        
        # Total Amount (Read-only)
        tk.Label(form_frame, text="Total Amount", font=("Arial", 10, "bold"), bg="white", anchor="w").grid(row=7, column=0, sticky="w", pady=5)
        self.total_amount_var = tk.StringVar(value="UGX 0")
        total_label = tk.Label(form_frame, textvariable=self.total_amount_var, 
                              font=("Arial", 14, "bold"), bg="white", fg="#4CAF50")
        total_label.grid(row=7, column=1, pady=5, sticky="w", padx=5)
        
        # Payment Status
        tk.Label(form_frame, text="Payment Status *", font=("Arial", 10), bg="white", anchor="w").grid(row=8, column=0, sticky="w", pady=5)
        self.payment_status_var = tk.StringVar(value="Pending")
        status_values = ["Pending", "Paid", "Partial", "Cancelled"]
        status_combo = ttk.Combobox(form_frame, textvariable=self.payment_status_var, 
                                   values=status_values, width=23, state="readonly")
        status_combo.grid(row=8, column=1, pady=5, padx=5)
        
        # Payment Method
        tk.Label(form_frame, text="Payment Method", font=("Arial", 10), bg="white", anchor="w").grid(row=9, column=0, sticky="w", pady=5)
        self.payment_method_var = tk.StringVar()
        method_values = ["Cash", "Credit Card", "Debit Card", "Insurance", "Online Transfer"]
        method_combo = ttk.Combobox(form_frame, textvariable=self.payment_method_var, 
                                   values=method_values, width=23)
        method_combo.grid(row=9, column=1, pady=5, padx=5)
        
        # Buttons
        button_frame = tk.Frame(form_container, bg="white")
        button_frame.pack(pady=15)
        
        tk.Button(button_frame, text="Generate Bill", font=("Arial", 10, "bold"),
                 bg="#4CAF50", fg="white", padx=15, pady=8,
                 cursor="hand2", command=self.add_bill).grid(row=0, column=0, padx=5)
        
        tk.Button(button_frame, text="View Invoice", font=("Arial", 10, "bold"),
                 bg="#2196F3", fg="white", padx=15, pady=8,
                 cursor="hand2", command=self.view_invoice).grid(row=0, column=1, padx=5)
        
        tk.Button(button_frame, text="Download Invoice", font=("Arial", 10, "bold"),
                 bg="#FF9800", fg="white", padx=12, pady=8,
                 cursor="hand2", command=self.download_invoice).grid(row=0, column=2, padx=5)
        
        tk.Button(button_frame, text="Print Invoice", font=("Arial", 10, "bold"),
                 bg="#9C27B0", fg="white", padx=15, pady=8,
                 cursor="hand2", command=self.print_invoice).grid(row=0, column=3, padx=5)
    
    def create_table(self, parent):
        """Create billing table"""
        # Table title
        table_title = tk.Label(parent,
                              text="Billing Records",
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
        self.billing_table = ttk.Treeview(table_frame,
                                         columns=("ID", "Patient", "Doctor", "Amount", "Status", "Method", "Date"),
                                         show="headings",
                                         yscrollcommand=scroll_y.set,
                                         xscrollcommand=scroll_x.set)
        
        scroll_y.config(command=self.billing_table.yview)
        scroll_x.config(command=self.billing_table.xview)
        
        scroll_y.pack(side="right", fill="y")
        scroll_x.pack(side="bottom", fill="x")
        self.billing_table.pack(fill="both", expand=True)
        
        # Define columns
        self.billing_table.heading("ID", text="Bill ID")
        self.billing_table.heading("Patient", text="Patient")
        self.billing_table.heading("Doctor", text="Doctor")
        self.billing_table.heading("Amount", text="Total Amount")
        self.billing_table.heading("Status", text="Payment Status")
        self.billing_table.heading("Method", text="Payment Method")
        self.billing_table.heading("Date", text="Date")
        
        self.billing_table.column("ID", width=70, anchor="center")
        self.billing_table.column("Patient", width=120)
        self.billing_table.column("Doctor", width=120)
        self.billing_table.column("Amount", width=100, anchor="center")
        self.billing_table.column("Status", width=100, anchor="center")
        self.billing_table.column("Method", width=100, anchor="center")
        self.billing_table.column("Date", width=120, anchor="center")
        
        # Bind selection event
        self.billing_table.bind("<<TreeviewSelect>>", self.on_bill_select)
        
        # Refresh button
        refresh_btn = tk.Button(parent, text="🔄 Refresh", font=("Arial", 9),
                               bg="#607D8B", fg="white", command=self.load_bills)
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
    
    def on_doctor_select(self, event):
        """Auto-fill consultation fee when doctor is selected"""
        try:
            doctor_id = int(self.doctor_var.get().split(" - ")[0])
            doctors = self.db.get_all_doctors()
            for doctor in doctors:
                if doctor[0] == doctor_id:
                    self.consultation_fee_entry.delete(0, "end")
                    self.consultation_fee_entry.insert(0, str(doctor[7]))
                    self.calculate_total()
                    break
        except:
            pass
    
    def calculate_total(self):
        """Calculate total bill amount"""
        try:
            consultation_fee = float(self.consultation_fee_entry.get() or 0)
            medicine_cost = float(self.medicine_cost_entry.get() or 0)
            test_cost = float(self.test_cost_entry.get() or 0)
            other_charges = float(self.other_charges_entry.get() or 0)
            
            total = consultation_fee + medicine_cost + test_cost + other_charges
            self.total_amount_var.set(f"UGX {total:,.0f}")
        except ValueError:
            messagebox.showerror("Error", "Please enter valid numeric values")
    
    def add_bill(self):
        """Generate new bill"""
        # Validate inputs
        if not self.patient_var.get() or not self.doctor_var.get() or not self.consultation_fee_entry.get():
            messagebox.showerror("Error", "Please fill all required fields")
            return
        
        try:
            patient_id = int(self.patient_var.get().split(" - ")[0])
            doctor_id = int(self.doctor_var.get().split(" - ")[0])
            consultation_fee = float(self.consultation_fee_entry.get())
            medicine_cost = float(self.medicine_cost_entry.get() or 0)
            test_cost = float(self.test_cost_entry.get() or 0)
            other_charges = float(self.other_charges_entry.get() or 0)
        except ValueError:
            messagebox.showerror("Error", "Invalid input values")
            return
        
        # Add to database
        success, message = self.db.add_bill(
            patient_id,
            doctor_id,
            None,  # appointment_id (optional)
            consultation_fee,
            medicine_cost,
            test_cost,
            other_charges,
            self.payment_status_var.get(),
            self.payment_method_var.get()
        )
        
        if success:
            messagebox.showinfo("Success", message)
            self.clear_form()
            self.load_bills()
        else:
            messagebox.showerror("Error", message)
    
    def update_payment_status(self):
        """Update payment status of selected bill"""
        if not self.selected_bill:
            messagebox.showerror("Error", "Please select a bill to update")
            return
        
        success, message = self.db.update_payment_status(
            self.selected_bill,
            self.payment_status_var.get()
        )
        
        if success:
            messagebox.showinfo("Success", message)
            self.load_bills()
        else:
            messagebox.showerror("Error", message)
    
    def view_invoice(self):
        """Display invoice details for selected bill"""
        if not self.selected_bill:
            messagebox.showerror("Error", "Please select a bill to view invoice")
            return
        
        # Get bill details
        bill = self.db.get_bill_details(self.selected_bill)
        if not bill:
            messagebox.showerror("Error", "Bill details not found")
            return
        
        # Create invoice window
        invoice_window = tk.Toplevel(self.parent)
        invoice_window.title(f"Invoice - Bill #{bill[0]}")
        invoice_window.geometry("600x700")
        invoice_window.configure(bg="white")
        
        # Create canvas with scrollbars for invoice
        invoice_canvas = tk.Canvas(invoice_window, bg="white", highlightthickness=0)
        invoice_scrollbar_y = tk.Scrollbar(invoice_window, orient="vertical", command=invoice_canvas.yview)
        invoice_scrollbar_x = tk.Scrollbar(invoice_window, orient="horizontal", command=invoice_canvas.xview)
        
        invoice_scrollable = tk.Frame(invoice_canvas, bg="white")
        invoice_scrollable.bind(
            "<Configure>",
            lambda e: invoice_canvas.configure(scrollregion=invoice_canvas.bbox("all"))
        )
        
        invoice_canvas.create_window((0, 0), window=invoice_scrollable, anchor="nw")
        invoice_canvas.configure(yscrollcommand=invoice_scrollbar_y.set, xscrollcommand=invoice_scrollbar_x.set)
        
        invoice_scrollbar_y.pack(side="right", fill="y")
        invoice_scrollbar_x.pack(side="bottom", fill="x")
        invoice_canvas.pack(side="left", fill="both", expand=True)
        
        # Invoice content
        invoice_frame = tk.Frame(invoice_scrollable, bg="white", padx=20, pady=20)
        invoice_frame.pack(fill="both", expand=True)
        
        # Header
        tk.Label(invoice_frame, text="🏥 HOSPITAL INVOICE", 
                font=("Arial", 20, "bold"), bg="white", fg="#2196F3").pack(pady=10)
        
        tk.Label(invoice_frame, text="Hospital Management System", 
                font=("Arial", 12), bg="white").pack()
        
        # Separator
        ttk.Separator(invoice_frame, orient="horizontal").pack(fill="x", pady=15)
        
        # Bill details
        details_frame = tk.Frame(invoice_frame, bg="white")
        details_frame.pack(fill="x", pady=10)
        
        # Left side
        left_frame = tk.Frame(details_frame, bg="white")
        left_frame.pack(side="left", anchor="nw")
        
        tk.Label(left_frame, text=f"Bill ID: {bill[0]}", 
                font=("Arial", 10, "bold"), bg="white").pack(anchor="w", pady=2)
        tk.Label(left_frame, text=f"Date: {bill[11]}", 
                font=("Arial", 10), bg="white").pack(anchor="w", pady=2)
        
        # Right side
        right_frame = tk.Frame(details_frame, bg="white")
        right_frame.pack(side="right", anchor="ne")
        
        status_color = "#4CAF50" if bill[9] == "Paid" else "#FF9800"
        tk.Label(right_frame, text=f"Status: {bill[9]}", 
                font=("Arial", 10, "bold"), bg="white", fg=status_color).pack(anchor="e", pady=2)
        
        # Separator
        ttk.Separator(invoice_frame, orient="horizontal").pack(fill="x", pady=15)
        
        # Patient and Doctor Info
        info_frame = tk.Frame(invoice_frame, bg="white")
        info_frame.pack(fill="x", pady=10)
        
        # Patient info
        patient_frame = tk.Frame(info_frame, bg="white")
        patient_frame.pack(side="left", anchor="nw", expand=True, fill="x")
        
        tk.Label(patient_frame, text="PATIENT INFORMATION", 
                font=("Arial", 10, "bold"), bg="white", fg="#333").pack(anchor="w", pady=5)
        tk.Label(patient_frame, text=f"Name: {bill[12]}", 
                font=("Arial", 10), bg="white").pack(anchor="w", pady=2)
        tk.Label(patient_frame, text=f"Phone: {bill[13]}", 
                font=("Arial", 10), bg="white").pack(anchor="w", pady=2)
        
        # Doctor info
        doctor_frame = tk.Frame(info_frame, bg="white")
        doctor_frame.pack(side="right", anchor="ne", expand=True, fill="x")
        
        tk.Label(doctor_frame, text="DOCTOR INFORMATION", 
                font=("Arial", 10, "bold"), bg="white", fg="#333").pack(anchor="w", pady=5)
        tk.Label(doctor_frame, text=f"Name: Dr. {bill[14]}", 
                font=("Arial", 10), bg="white").pack(anchor="w", pady=2)
        tk.Label(doctor_frame, text=f"Specialization: {bill[15]}", 
                font=("Arial", 10), bg="white").pack(anchor="w", pady=2)
        
        # Separator
        ttk.Separator(invoice_frame, orient="horizontal").pack(fill="x", pady=15)
        
        # Charges breakdown
        tk.Label(invoice_frame, text="CHARGES BREAKDOWN", 
                font=("Arial", 12, "bold"), bg="white", fg="#333").pack(anchor="w", pady=10)
        
        charges_frame = tk.Frame(invoice_frame, bg="white")
        charges_frame.pack(fill="x", pady=10)
        
        charges = [
            ("Consultation Fee", bill[4]),
            ("Medicine Cost", bill[5]),
            ("Test Cost", bill[6]),
            ("Other Charges", bill[7])
        ]
        
        for label, amount in charges:
            row = tk.Frame(charges_frame, bg="white")
            row.pack(fill="x", pady=5)
            tk.Label(row, text=label, font=("Arial", 11), bg="white").pack(side="left")
            tk.Label(row, text=f"UGX {amount:,.0f}", font=("Arial", 11), bg="white").pack(side="right")
        
        # Separator
        ttk.Separator(invoice_frame, orient="horizontal").pack(fill="x", pady=15)
        
        # Total
        total_frame = tk.Frame(invoice_frame, bg="#f5f5f5", relief="solid", borderwidth=1)
        total_frame.pack(fill="x", pady=10, padx=5)
        
        total_row = tk.Frame(total_frame, bg="#f5f5f5")
        total_row.pack(fill="x", padx=10, pady=10)
        tk.Label(total_row, text="TOTAL AMOUNT", 
                font=("Arial", 14, "bold"), bg="#f5f5f5", fg="#333").pack(side="left")
        tk.Label(total_row, text=f"UGX {bill[8]:,.0f}", 
                font=("Arial", 16, "bold"), bg="#f5f5f5", fg="#4CAF50").pack(side="right")
        
        # Payment method
        if bill[10]:
            tk.Label(invoice_frame, text=f"Payment Method: {bill[10]}", 
                    font=("Arial", 10), bg="white", fg="gray").pack(pady=10)
        
        # Footer
        ttk.Separator(invoice_frame, orient="horizontal").pack(fill="x", pady=15)
        tk.Label(invoice_frame, text="Thank you for choosing our hospital!", 
                font=("Arial", 10, "italic"), bg="white", fg="gray").pack(pady=5)
        
        # Close button
        tk.Button(invoice_frame, text="Close", font=("Arial", 10, "bold"),
                 bg="#607D8B", fg="white", padx=30, pady=8,
                 command=invoice_window.destroy).pack(pady=15)
    
    def load_bills(self):
        """Load all bills into table"""
        # Clear table
        for item in self.billing_table.get_children():
            self.billing_table.delete(item)
        
        # Load data
        bills = self.db.get_all_bills()
        for bill in bills:
            self.billing_table.insert("", "end", values=(
                bill[0],  # ID
                bill[1],  # Patient name
                bill[2],  # Doctor name
                f"UGX {bill[3]:,.0f}",  # Total amount
                bill[4],  # Payment status
                bill[5] if bill[5] else "N/A",  # Payment method
                bill[6]   # Date
            ))
    
    def on_bill_select(self, event):
        """Handle bill selection from table"""
        selection = self.billing_table.selection()
        if selection:
            item = self.billing_table.item(selection[0])
            self.selected_bill = item['values'][0]
            
            # Update payment status combobox
            self.payment_status_var.set(item['values'][4])
    
    def clear_form(self):
        """Clear all form fields"""
        self.patient_var.set("")
        self.doctor_var.set("")
        self.consultation_fee_entry.delete(0, "end")
        self.medicine_cost_entry.delete(0, "end")
        self.medicine_cost_entry.insert(0, "0")
        self.test_cost_entry.delete(0, "end")
        self.test_cost_entry.insert(0, "0")
        self.other_charges_entry.delete(0, "end")
        self.other_charges_entry.insert(0, "0")
        self.total_amount_var.set("UGX 0")
        self.payment_status_var.set("Pending")
        self.payment_method_var.set("")
        self.selected_bill = None
        
        # Clear table selection
        for item in self.billing_table.selection():
            self.billing_table.selection_remove(item)
    
    def download_invoice(self):
        """Download invoice as PDF"""
        if not self.selected_bill:
            messagebox.showerror("Error", "Please select a bill to download")
            return

        try:
            from utils.invoice_generator import InvoiceGenerator
            import shutil
            import os

            # Generate PDF invoice
            invoice_gen = InvoiceGenerator(self.db, export_dir="exports")
            success, result = invoice_gen.generate_invoice_pdf(self.selected_bill)
            
            if not success:
                messagebox.showerror("Error", f"Failed to generate invoice: {result}")
                return
            
            # Check if generated file exists
            if not os.path.exists(result):
                messagebox.showerror("Error", f"Generated invoice file not found: {result}")
                return
            
            # Ask user for save location
            filename = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
                initialfile=f"Invoice_{self.selected_bill}.pdf",
                title="Save Invoice As"
            )
            
            if filename:
                try:
                    shutil.copy2(result, filename)
                    messagebox.showinfo("Success",
                        f"Invoice downloaded successfully!\n{filename}")
                except Exception as copy_error:
                    messagebox.showerror("Error", f"Failed to save file: {str(copy_error)}")

        except ImportError:
            messagebox.showerror("Error",
                "Missing required packages.\n"
                "Please install: pip install reportlab pillow")
        except Exception as e:
            messagebox.showerror("Error", f"Error downloading invoice: {str(e)}")

    def print_invoice(self):
        """Print invoice"""
        if not self.selected_bill:
            messagebox.showerror("Error", "Please select a bill to print")
            return

        try:
            from utils.invoice_generator import InvoiceGenerator

            invoice_gen = InvoiceGenerator(self.db, export_dir="exports")

            # Generate HTML invoice for printing
            success, filepath = invoice_gen.generate_invoice_html(
                self.selected_bill)
            if success:
                # Open in default browser for printing
                import webbrowser
                webbrowser.open('file://' + os.path.realpath(filepath))
                messagebox.showinfo("Success",
                    "Invoice opened in your browser.\n"
                    "Use Ctrl+P or File > Print to print.")
            else:
                messagebox.showerror("Error", filepath)

        except Exception as e:
            messagebox.showerror("Error", f"Error printing invoice: {str(e)}")

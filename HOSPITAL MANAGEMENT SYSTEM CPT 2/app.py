import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os

# Add root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.database import Database
from modules.patient_management import PatientManagement
from modules.doctor_management import DoctorManagement
from modules.appointment_management import AppointmentManagement
from modules.billing_management import BillingManagement
from modules.user_authentication import UserAuthentication, LoginPage, RegistrationPage


class HospitalManagementSystem:
    """Main application class for Hospital Management System"""
    
    def __init__(self, root):
        """Initialize the main application"""
        self.root = root
        self.root.title("Hospital Management System")
        
        # Get screen dimensions and set responsive size
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        # Use 90% of screen size, with minimum dimensions
        window_width = max(int(screen_width * 0.9), 1000)
        window_height = max(int(screen_height * 0.9), 700)
        
        self.root.geometry(f"{window_width}x{window_height}")
        
        # Center the window
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        self.root.geometry(f"+{x}+{y}")
        
        # Allow window resizing
        self.root.resizable(True, True)
        self.root.configure(bg="#f0f0f0")
        
        # Initialize database
        self.db = Database()
        
        # Initialize authentication
        self.auth = UserAuthentication(self.db)
        
        # Configure style
        self.setup_styles()
        
        # Create main container
        self.main_container = tk.Frame(self.root, bg="#f0f0f0")
        self.main_container.pack(fill="both", expand=True)
        
        # Show login page first
        self.show_login_page()
    
    def setup_styles(self):
        """Setup ttk styles"""
        style = ttk.Style()
        style.theme_use('clam')

        # Configure button styles
        style.configure('Menu.TButton',
                        font=('Arial', 11),
                        padding=15,
                        background="#2196F3",
                        foreground="white")
        style.map('Menu.TButton',
                  background=[('active', '#1976D2')])

        # Configure treeview style
        style.configure('Treeview',
                        font=('Arial', 10),
                        rowheight=25)
        style.configure('Treeview.Heading',
                        font=('Arial', 11, 'bold'),
                        background="#2196F3",
                        foreground="white")
    
    def show_login_page(self):
        """Show login page"""
        for widget in self.main_container.winfo_children():
            widget.destroy()

        LoginPage(self.main_container, self.auth, self.on_login_success,
                  self.show_register_page)
    
    def show_register_page(self):
        """Show registration page"""
        for widget in self.main_container.winfo_children():
            widget.destroy()

        RegistrationPage(self.main_container, self.auth,
                         self.on_registration_success, self.show_login_page)
    
    def on_login_success(self):
        """Handle successful login"""
        self.setup_main_application()
    
    def on_registration_success(self):
        """Handle successful registration"""
        self.show_login_page()
    
    def setup_main_application(self):
        """Setup main application after login"""
        # Clear main container
        for widget in self.main_container.winfo_children():
            widget.destroy()

        # Create header
        self.create_header()

        # Create navigation menu
        self.create_navigation()

        # Create content area
        self.content_frame = tk.Frame(self.main_container, bg="white",
                                      relief="solid", borderwidth=1)
        self.content_frame.pack(side="right", fill="both", expand=True,
                                padx=10, pady=10)

        # Show dashboard by default
        self.show_dashboard()
    
    def create_header(self):
        """Create application header"""
        header = tk.Frame(self.main_container, bg="#2196F3", height=80)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)

        # Title
        title_label = tk.Label(header,
                               text="🏥 Hospital Management System",
                               font=("Arial", 24, "bold"),
                               bg="#2196F3",
                               fg="white")
        title_label.pack(side="left", padx=20, pady=20)

        # User info and logout
        user_frame = tk.Frame(header, bg="#2196F3")
        user_frame.pack(side="right", padx=20)

        if self.auth.is_logged_in():
            user = self.auth.get_current_user()
            user_label = tk.Label(user_frame,
                                  text=f"👤 {user['full_name']}",
                                  font=("Arial", 12),
                                  bg="#2196F3",
                                  fg="white")
            user_label.pack(pady=5)

            logout_btn = tk.Button(user_frame,
                                   text="Logout",
                                   font=("Arial", 10),
                                   bg="#f44336",
                                   fg="white",
                                   activebackground="#d32f2f",
                                   activeforeground="white",
                                   cursor="hand2",
                                   bd=0,
                                   padx=15,
                                   pady=5,
                                   command=self.logout)
            logout_btn.pack()
    
    def create_navigation(self):
        """Create navigation menu"""
        nav_frame = tk.Frame(self.main_container, bg="#37474F")
        nav_frame.pack(side="left", fill="y", padx=10, pady=10)
        
        # Menu title
        menu_title = tk.Label(nav_frame,
                             text="MENU",
                             font=("Arial", 12, "bold"),
                             bg="#37474F",
                             fg="white",
                             pady=15,
                             wraplength=150)
        menu_title.pack(fill="x")
        
        # Navigation buttons with responsive sizing
        buttons = [
            ("🏠 Dashboard", self.show_dashboard),
            ("👥 Patients", self.show_patients),
            ("👨‍⚕️ Doctors", self.show_doctors),
            ("📅 Appointments", self.show_appointments),
            ("💳 Billing", self.show_billing),
            ("📋 Records", self.show_patient_records),
            ("🚪 Exit", self.exit_application)
        ]
        
        for text, command in buttons:
            btn = tk.Button(nav_frame,
                          text=text,
                          font=("Arial", 10),
                          bg="#546E7A",
                          fg="white",
                          activebackground="#455A64",
                          activeforeground="white",
                          bd=0,
                          pady=10,
                          cursor="hand2",
                          command=command,
                          wraplength=140)
            btn.pack(fill="x", padx=5, pady=2)
    
    def clear_content(self):
        """Clear the content frame"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
    
    def show_dashboard(self):
        """Display dashboard with statistics"""
        self.clear_content()
        
        # Create canvas with scrollbars for dashboard
        dashboard_canvas = tk.Canvas(self.content_frame, bg="white", highlightthickness=0)
        dashboard_scrollbar_y = tk.Scrollbar(self.content_frame, orient="vertical", command=dashboard_canvas.yview)
        dashboard_scrollbar_x = tk.Scrollbar(self.content_frame, orient="horizontal", command=dashboard_canvas.xview)
        
        dashboard_scrollable = tk.Frame(dashboard_canvas, bg="white")
        dashboard_scrollable.bind(
            "<Configure>",
            lambda e: dashboard_canvas.configure(scrollregion=dashboard_canvas.bbox("all"))
        )
        
        dashboard_canvas.create_window((0, 0), window=dashboard_scrollable, anchor="nw")
        dashboard_canvas.configure(yscrollcommand=dashboard_scrollbar_y.set, xscrollcommand=dashboard_scrollbar_x.set)
        
        dashboard_scrollbar_y.pack(side="right", fill="y")
        dashboard_scrollbar_x.pack(side="bottom", fill="x")
        dashboard_canvas.pack(side="left", fill="both", expand=True)
        
        # Enable mousewheel scrolling
        def _on_mousewheel(event):
            dashboard_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        dashboard_canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        # Dashboard title
        title = tk.Label(dashboard_scrollable,
                        text="Dashboard",
                        font=("Arial", 20, "bold"),
                        bg="white",
                        fg="#333")
        title.pack(pady=20)
        
        # Statistics frame
        stats_frame = tk.Frame(dashboard_scrollable, bg="white")
        stats_frame.pack(pady=20, fill="both", expand=True)
        
        # Get statistics
        total_patients = len(self.db.get_all_patients())
        total_doctors = len(self.db.get_all_doctors())
        total_appointments = len(self.db.get_all_appointments())
        total_bills = len(self.db.get_all_bills())
        
        # Create stat cards
        stats = [
            ("Total Patients", total_patients, "#4CAF50"),
            ("Total Doctors", total_doctors, "#2196F3"),
            ("Appointments", total_appointments, "#FF9800"),
            ("Total Bills", total_bills, "#9C27B0")
        ]
        
        for i, (label, value, color) in enumerate(stats):
            card = tk.Frame(stats_frame, bg=color, relief="raised", borderwidth=2)
            card.grid(row=i//2, column=i%2, padx=30, pady=30, sticky="nsew", ipadx=40, ipady=40)
            
            value_label = tk.Label(card,
                                  text=str(value),
                                  font=("Arial", 36, "bold"),
                                  bg=color,
                                  fg="white")
            value_label.pack(pady=10)
            
            text_label = tk.Label(card,
                                 text=label,
                                 font=("Arial", 14),
                                 bg=color,
                                 fg="white")
            text_label.pack()
        
        # Configure grid weights
        stats_frame.grid_columnconfigure(0, weight=1)
        stats_frame.grid_columnconfigure(1, weight=1)
        stats_frame.grid_rowconfigure(0, weight=1)
        stats_frame.grid_rowconfigure(1, weight=1)
        
        # Welcome message
        welcome = tk.Label(dashboard_scrollable,
                          text="Welcome to Hospital Management System",
                          font=("Arial", 14),
                          bg="white",
                          fg="#666")
        welcome.pack(pady=20)
    
    def show_patients(self):
        """Display patient management page"""
        self.clear_content()
        PatientManagement(self.content_frame, self.db)
    
    def show_doctors(self):
        """Display doctor management page"""
        self.clear_content()
        DoctorManagement(self.content_frame, self.db)
    
    def show_appointments(self):
        """Display appointment management page"""
        self.clear_content()
        AppointmentManagement(self.content_frame, self.db)
    
    def show_billing(self):
        """Display billing management page"""
        self.clear_content()
        BillingManagement(self.content_frame, self.db)
    
    def show_patient_records(self):
        """Display patient records and documents management page"""
        self.clear_content()
        from modules.patient_records import PatientRecordsManagement
        PatientRecordsManagement(self.content_frame, self.db)
    
    def logout(self):
        """Logout user"""
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.auth.logout_user()
            self.show_login_page()
    
    def exit_application(self):
        """Exit the application"""
        if messagebox.askyesno("Exit", "Are you sure you want to exit?"):
            self.db.close()
            self.root.quit()


def main():
    """Main function to run the application"""
    root = tk.Tk()
    app = HospitalManagementSystem(root)
    root.protocol("WM_DELETE_WINDOW", app.exit_application)
    root.mainloop()


if __name__ == "__main__":
    main()

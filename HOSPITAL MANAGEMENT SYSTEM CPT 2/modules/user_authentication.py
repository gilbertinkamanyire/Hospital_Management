import tkinter as tk
from tkinter import ttk, messagebox
import hashlib
import re


class UserAuthentication:
    """User authentication system with login and registration"""
    
    def __init__(self, db):
        """Initialize authentication system"""
        self.db = db
        self.current_user = None
    
    @staticmethod
    def hash_password(password):
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    @staticmethod
    def validate_email(email):
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    @staticmethod
    def validate_password(password):
        """Validate password strength"""
        if len(password) < 6:
            return False, "Password must be at least 6 characters long"
        if not any(c.isupper() for c in password):
            return False, "Password must contain at least one uppercase letter"
        if not any(c.islower() for c in password):
            return False, "Password must contain at least one lowercase letter"
        if not any(c.isdigit() for c in password):
            return False, "Password must contain at least one digit"
        return True, "Password is valid"
    
    def register_user(self, username, password, email, full_name, role="user"):
        """Register a new user"""
        # Validate inputs
        if not username or not password or not email or not full_name:
            return False, "All fields are required"
        
        if len(username) < 3:
            return False, "Username must be at least 3 characters long"
        
        if not self.validate_email(email):
            return False, "Invalid email format"
        
        is_valid, message = self.validate_password(password)
        if not is_valid:
            return False, message
        
        # Check if username already exists
        if self.db.check_user_exists(username):
            return False, "Username already exists"
        
        # Check if email already exists
        if self.db.check_email_exists(email):
            return False, "Email already registered"
        
        # Hash password and add user
        hashed_password = self.hash_password(password)
        success = self.db.add_user(username, hashed_password, email, full_name, role)
        
        if success:
            return True, "Registration successful! You can now login."
        else:
            return False, "Registration failed. Please try again."
    
    def login_user(self, username, password):
        """Authenticate user login"""
        if not username or not password:
            return False, "Username and password are required"
        
        hashed_password = self.hash_password(password)
        user = self.db.verify_user(username, hashed_password)
        
        if user:
            self.current_user = user
            return True, f"Welcome, {user['full_name']}!"
        else:
            return False, "Invalid username or password"
    
    def logout_user(self):
        """Logout current user"""
        self.current_user = None
    
    def is_logged_in(self):
        """Check if user is logged in"""
        return self.current_user is not None
    
    def get_current_user(self):
        """Get current logged in user"""
        return self.current_user


class LoginPage:
    """Login page UI"""
    
    def __init__(self, parent, auth, on_success, show_register):
        """Initialize login page"""
        self.parent = parent
        self.auth = auth
        self.on_success = on_success
        self.show_register = show_register
        
        self.create_ui()
    
    def create_ui(self):
        """Create login UI"""
        # Clear parent
        for widget in self.parent.winfo_children():
            widget.destroy()
        
        # Main container
        main_frame = tk.Frame(self.parent, bg="#f0f0f0")
        main_frame.pack(fill="both", expand=True)
        
        # Center frame
        center_frame = tk.Frame(main_frame, bg="white", relief="raised", borderwidth=2)
        center_frame.place(relx=0.5, rely=0.5, anchor="center")
        
        # Header
        header_frame = tk.Frame(center_frame, bg="#2196F3", height=80)
        header_frame.pack(fill="x")
        
        title_label = tk.Label(header_frame,
                              text="🏥 Hospital Management System",
                              font=("Arial", 20, "bold"),
                              bg="#2196F3",
                              fg="white")
        title_label.pack(pady=20)
        
        subtitle_label = tk.Label(header_frame,
                                 text="Login to Continue",
                                 font=("Arial", 14),
                                 bg="#2196F3",
                                 fg="white")
        subtitle_label.pack(pady=(0, 15))
        
        # Form frame
        form_frame = tk.Frame(center_frame, bg="white", padx=40, pady=30)
        form_frame.pack(fill="both", expand=True)
        
        # Username
        username_label = tk.Label(form_frame,
                                  text="Username:",
                                  font=("Arial", 12),
                                  bg="white",
                                  fg="#333")
        username_label.grid(row=0, column=0, sticky="w", pady=(0, 5))
        
        self.username_entry = tk.Entry(form_frame,
                                       font=("Arial", 12),
                                       width=30,
                                       relief="solid",
                                       borderwidth=1)
        self.username_entry.grid(row=1, column=0, pady=(0, 20))
        self.username_entry.focus()
        
        # Password
        password_label = tk.Label(form_frame,
                                 text="Password:",
                                 font=("Arial", 12),
                                 bg="white",
                                 fg="#333")
        password_label.grid(row=2, column=0, sticky="w", pady=(0, 5))
        
        self.password_entry = tk.Entry(form_frame,
                                       font=("Arial", 12),
                                       width=30,
                                       show="*",
                                       relief="solid",
                                       borderwidth=1)
        self.password_entry.grid(row=3, column=0, pady=(0, 20))
        
        # Bind Enter key to login
        self.username_entry.bind('<Return>', lambda e: self.login())
        self.password_entry.bind('<Return>', lambda e: self.login())
        
        # Show password checkbox
        self.show_password_var = tk.BooleanVar()
        show_password_check = tk.Checkbutton(form_frame,
                                            text="Show Password",
                                            font=("Arial", 10),
                                            bg="white",
                                            variable=self.show_password_var,
                                            command=self.toggle_password)
        show_password_check.grid(row=4, column=0, sticky="w", pady=(0, 20))
        
        # Login button
        login_btn = tk.Button(form_frame,
                             text="Login",
                             font=("Arial", 12, "bold"),
                             bg="#2196F3",
                             fg="white",
                             activebackground="#1976D2",
                             activeforeground="white",
                             cursor="hand2",
                             width=28,
                             pady=10,
                             bd=0,
                             command=self.login)
        login_btn.grid(row=5, column=0, pady=(0, 15))
        
        # Register link
        register_frame = tk.Frame(form_frame, bg="white")
        register_frame.grid(row=6, column=0)
        
        register_label = tk.Label(register_frame,
                                 text="Don't have an account?",
                                 font=("Arial", 10),
                                 bg="white",
                                 fg="#666")
        register_label.pack(side="left")
        
        register_link = tk.Label(register_frame,
                                text="Register here",
                                font=("Arial", 10, "underline"),
                                bg="white",
                                fg="#2196F3",
                                cursor="hand2")
        register_link.pack(side="left", padx=(5, 0))
        register_link.bind("<Button-1>", lambda e: self.show_register())
    
    def toggle_password(self):
        """Toggle password visibility"""
        if self.show_password_var.get():
            self.password_entry.config(show="")
        else:
            self.password_entry.config(show="*")
    
    def login(self):
        """Handle login"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        
        success, message = self.auth.login_user(username, password)
        
        if success:
            messagebox.showinfo("Success", message)
            self.on_success()
        else:
            messagebox.showerror("Error", message)
            self.password_entry.delete(0, tk.END)


class RegistrationPage:
    """Registration page UI"""
    
    def __init__(self, parent, auth, on_success, show_login):
        """Initialize registration page"""
        self.parent = parent
        self.auth = auth
        self.on_success = on_success
        self.show_login = show_login
        
        self.create_ui()
    
    def create_ui(self):
        """Create registration UI"""
        # Clear parent
        for widget in self.parent.winfo_children():
            widget.destroy()
        
        # Main container with scrollbar
        main_frame = tk.Frame(self.parent, bg="#f0f0f0")
        main_frame.pack(fill="both", expand=True)
        
        # Center frame
        center_frame = tk.Frame(main_frame, bg="white", relief="raised", borderwidth=2)
        center_frame.place(relx=0.5, rely=0.5, anchor="center")
        
        # Header
        header_frame = tk.Frame(center_frame, bg="#4CAF50", height=80)
        header_frame.pack(fill="x")
        
        title_label = tk.Label(header_frame,
                              text="🏥 Hospital Management System",
                              font=("Arial", 20, "bold"),
                              bg="#4CAF50",
                              fg="white")
        title_label.pack(pady=20)
        
        subtitle_label = tk.Label(header_frame,
                                 text="Create New Account",
                                 font=("Arial", 14),
                                 bg="#4CAF50",
                                 fg="white")
        subtitle_label.pack(pady=(0, 15))
        
        # Form frame
        form_frame = tk.Frame(center_frame, bg="white", padx=40, pady=30)
        form_frame.pack(fill="both", expand=True)
        
        # Full Name
        fullname_label = tk.Label(form_frame,
                                 text="Full Name:",
                                 font=("Arial", 12),
                                 bg="white",
                                 fg="#333")
        fullname_label.grid(row=0, column=0, sticky="w", pady=(0, 5))
        
        self.fullname_entry = tk.Entry(form_frame,
                                       font=("Arial", 12),
                                       width=30,
                                       relief="solid",
                                       borderwidth=1)
        self.fullname_entry.grid(row=1, column=0, pady=(0, 15))
        self.fullname_entry.focus()
        
        # Username
        username_label = tk.Label(form_frame,
                                 text="Username:",
                                 font=("Arial", 12),
                                 bg="white",
                                 fg="#333")
        username_label.grid(row=2, column=0, sticky="w", pady=(0, 5))
        
        self.username_entry = tk.Entry(form_frame,
                                       font=("Arial", 12),
                                       width=30,
                                       relief="solid",
                                       borderwidth=1)
        self.username_entry.grid(row=3, column=0, pady=(0, 15))
        
        # Email
        email_label = tk.Label(form_frame,
                              text="Email:",
                              font=("Arial", 12),
                              bg="white",
                              fg="#333")
        email_label.grid(row=4, column=0, sticky="w", pady=(0, 5))
        
        self.email_entry = tk.Entry(form_frame,
                                    font=("Arial", 12),
                                    width=30,
                                    relief="solid",
                                    borderwidth=1)
        self.email_entry.grid(row=5, column=0, pady=(0, 15))
        
        # Password
        password_label = tk.Label(form_frame,
                                 text="Password:",
                                 font=("Arial", 12),
                                 bg="white",
                                 fg="#333")
        password_label.grid(row=6, column=0, sticky="w", pady=(0, 5))
        
        self.password_entry = tk.Entry(form_frame,
                                       font=("Arial", 12),
                                       width=30,
                                       show="*",
                                       relief="solid",
                                       borderwidth=1)
        self.password_entry.grid(row=7, column=0, pady=(0, 15))
        
        # Confirm Password
        confirm_password_label = tk.Label(form_frame,
                                         text="Confirm Password:",
                                         font=("Arial", 12),
                                         bg="white",
                                         fg="#333")
        confirm_password_label.grid(row=8, column=0, sticky="w", pady=(0, 5))
        
        self.confirm_password_entry = tk.Entry(form_frame,
                                               font=("Arial", 12),
                                               width=30,
                                               show="*",
                                               relief="solid",
                                               borderwidth=1)
        self.confirm_password_entry.grid(row=9, column=0, pady=(0, 15))
        
        # Show password checkbox
        self.show_password_var = tk.BooleanVar()
        show_password_check = tk.Checkbutton(form_frame,
                                            text="Show Passwords",
                                            font=("Arial", 10),
                                            bg="white",
                                            variable=self.show_password_var,
                                            command=self.toggle_password)
        show_password_check.grid(row=10, column=0, sticky="w", pady=(0, 15))
        
        # Password requirements
        requirements_label = tk.Label(form_frame,
                                     text="Password must contain:\n• At least 6 characters\n• One uppercase letter\n• One lowercase letter\n• One digit",
                                     font=("Arial", 9),
                                     bg="white",
                                     fg="#666",
                                     justify="left")
        requirements_label.grid(row=11, column=0, sticky="w", pady=(0, 15))
        
        # Register button
        register_btn = tk.Button(form_frame,
                                text="Register",
                                font=("Arial", 12, "bold"),
                                bg="#4CAF50",
                                fg="white",
                                activebackground="#388E3C",
                                activeforeground="white",
                                cursor="hand2",
                                width=28,
                                pady=10,
                                bd=0,
                                command=self.register)
        register_btn.grid(row=12, column=0, pady=(0, 15))
        
        # Login link
        login_frame = tk.Frame(form_frame, bg="white")
        login_frame.grid(row=13, column=0)
        
        login_label = tk.Label(login_frame,
                              text="Already have an account?",
                              font=("Arial", 10),
                              bg="white",
                              fg="#666")
        login_label.pack(side="left")
        
        login_link = tk.Label(login_frame,
                             text="Login here",
                             font=("Arial", 10, "underline"),
                             bg="white",
                             fg="#2196F3",
                             cursor="hand2")
        login_link.pack(side="left", padx=(5, 0))
        login_link.bind("<Button-1>", lambda e: self.show_login())
    
    def toggle_password(self):
        """Toggle password visibility"""
        if self.show_password_var.get():
            self.password_entry.config(show="")
            self.confirm_password_entry.config(show="")
        else:
            self.password_entry.config(show="*")
            self.confirm_password_entry.config(show="*")
    
    def register(self):
        """Handle registration"""
        full_name = self.fullname_entry.get().strip()
        username = self.username_entry.get().strip()
        email = self.email_entry.get().strip()
        password = self.password_entry.get()
        confirm_password = self.confirm_password_entry.get()
        
        # Check if passwords match
        if password != confirm_password:
            messagebox.showerror("Error", "Passwords do not match")
            return
        
        success, message = self.auth.register_user(username, password, email, full_name)
        
        if success:
            messagebox.showinfo("Success", message)
            self.show_login()
        else:
            messagebox.showerror("Error", message)

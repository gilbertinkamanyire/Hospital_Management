"""Database module for Hospital Management System"""

import sqlite3
from datetime import datetime
import os


class Database:
    """Database class for Hospital Management System"""

    def __init__(self, db_dir="data", db_name="hospital.db"):
        """Initialize database connection and create tables"""
        if not os.path.exists(db_dir):
            os.makedirs(db_dir)

        self.db_path = os.path.join(db_dir, db_name)
        self.db_name = db_name
        self.conn = None
        self.cursor = None
        self.connect()
        self.create_tables()

    def connect(self):
        """Establish database connection"""
        try:
            self.conn = sqlite3.connect(self.db_path)
            self.cursor = self.conn.cursor()
            print(f"Connected to database: {self.db_path}")
        except sqlite3.Error as e:
            print(f"Database connection error: {e}")

    def create_tables(self):
        """Create all required tables"""
        try:
            # Patients table
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS patients (
                    patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    age INTEGER NOT NULL,
                    gender TEXT NOT NULL,
                    phone TEXT NOT NULL,
                    email TEXT,
                    address TEXT,
                    blood_group TEXT,
                    medical_history TEXT,
                    registration_date TEXT NOT NULL
                )
            ''')

            # Doctors table
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS doctors (
                    doctor_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    specialization TEXT NOT NULL,
                    phone TEXT NOT NULL,
                    email TEXT,
                    qualification TEXT,
                    experience INTEGER,
                    consultation_fee REAL NOT NULL,
                    available_days TEXT,
                    join_date TEXT NOT NULL
                )
            ''')

            # Appointments table
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS appointments (
                    appointment_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    patient_id INTEGER NOT NULL,
                    doctor_id INTEGER NOT NULL,
                    appointment_date TEXT NOT NULL,
                    appointment_time TEXT NOT NULL,
                    status TEXT NOT NULL,
                    reason TEXT,
                    notes TEXT,
                    created_date TEXT NOT NULL,
                    FOREIGN KEY (patient_id) REFERENCES patients(patient_id),
                    FOREIGN KEY (doctor_id) REFERENCES doctors(doctor_id)
                )
            ''')

            # Billing table
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS billing (
                    bill_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    patient_id INTEGER NOT NULL,
                    doctor_id INTEGER NOT NULL,
                    appointment_id INTEGER,
                    consultation_fee REAL NOT NULL,
                    medicine_cost REAL DEFAULT 0,
                    test_cost REAL DEFAULT 0,
                    other_charges REAL DEFAULT 0,
                    total_amount REAL NOT NULL,
                    payment_status TEXT NOT NULL,
                    payment_method TEXT,
                    bill_date TEXT NOT NULL,
                    FOREIGN KEY (patient_id) REFERENCES patients(patient_id),
                    FOREIGN KEY (doctor_id) REFERENCES doctors(doctor_id),
                    FOREIGN KEY (appointment_id) REFERENCES appointments(appointment_id)
                )
            ''')

            # Users table for authentication
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    full_name TEXT NOT NULL,
                    role TEXT DEFAULT 'user',
                    created_date TEXT NOT NULL,
                    last_login TEXT
                )
            ''')

            # Medical Records table
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS medical_records (
                    record_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    patient_id INTEGER NOT NULL,
                    record_date TEXT NOT NULL,
                    record_type TEXT NOT NULL,
                    doctor_name TEXT,
                    diagnosis TEXT NOT NULL,
                    treatment TEXT,
                    test_results TEXT,
                    notes TEXT,
                    created_date TEXT NOT NULL,
                    FOREIGN KEY (patient_id) REFERENCES patients(patient_id)
                )
            ''')

            # Patient Documents table
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS patient_documents (
                    document_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    patient_id INTEGER NOT NULL,
                    document_type TEXT NOT NULL,
                    title TEXT NOT NULL,
                    file_name TEXT NOT NULL,
                    file_path TEXT NOT NULL,
                    upload_date TEXT NOT NULL,
                    description TEXT,
                    created_date TEXT NOT NULL,
                    FOREIGN KEY (patient_id) REFERENCES patients(patient_id)
                )
            ''')

            # Patient Profile Images table
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS patient_images (
                    image_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    patient_id INTEGER NOT NULL UNIQUE,
                    image_file_name TEXT NOT NULL,
                    image_file_path TEXT NOT NULL,
                    upload_date TEXT NOT NULL,
                    created_date TEXT NOT NULL,
                    FOREIGN KEY (patient_id) REFERENCES patients(patient_id)
                )
            ''')

            # Doctor Profile Images table
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS doctor_images (
                    image_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    doctor_id INTEGER NOT NULL UNIQUE,
                    image_file_name TEXT NOT NULL,
                    image_file_path TEXT NOT NULL,
                    upload_date TEXT NOT NULL,
                    created_date TEXT NOT NULL,
                    FOREIGN KEY (doctor_id) REFERENCES doctors(doctor_id)
                )
            ''')

            self.conn.commit()
            print("Tables created successfully")
        except sqlite3.Error as e:
            print(f"Error creating tables: {e}")

    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
            print("Database connection closed")

    # Patient operations
    def add_patient(self, name, age, gender, phone, email, address, blood_group,
                    medical_history):
        """Add new patient to database"""
        try:
            registration_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self.cursor.execute('''
                INSERT INTO patients (name, age, gender, phone, email, address,
                                     blood_group, medical_history, registration_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (name, age, gender, phone, email, address, blood_group,
                  medical_history, registration_date))
            self.conn.commit()
            return True, "Patient added successfully"
        except sqlite3.Error as e:
            return False, f"Error adding patient: {e}"

    def get_all_patients(self):
        """Get all patients from database"""
        try:
            self.cursor.execute("SELECT * FROM patients ORDER BY patient_id DESC")
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Error fetching patients: {e}")
            return []

    def search_patient(self, search_term):
        """Search patients by name or phone"""
        try:
            self.cursor.execute('''
                SELECT * FROM patients
                WHERE name LIKE ? OR phone LIKE ?
            ''', (f'%{search_term}%', f'%{search_term}%'))
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Error searching patients: {e}")
            return []

    def update_patient(self, patient_id, name, age, gender, phone, email, address,
                       blood_group, medical_history):
        """Update patient information"""
        try:
            self.cursor.execute('''
                UPDATE patients
                SET name=?, age=?, gender=?, phone=?, email=?, address=?,
                    blood_group=?, medical_history=?
                WHERE patient_id=?
            ''', (name, age, gender, phone, email, address, blood_group,
                  medical_history, patient_id))
            self.conn.commit()
            return True, "Patient updated successfully"
        except sqlite3.Error as e:
            return False, f"Error updating patient: {e}"

    def delete_patient(self, patient_id):
        """Delete patient from database"""
        try:
            self.cursor.execute("DELETE FROM patients WHERE patient_id=?",
                              (patient_id,))
            self.conn.commit()
            return True, "Patient deleted successfully"
        except sqlite3.Error as e:
            return False, f"Error deleting patient: {e}"

    # Doctor operations
    def add_doctor(self, name, specialization, phone, email, qualification,
                   experience, consultation_fee, available_days):
        """Add new doctor to database"""
        try:
            join_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self.cursor.execute('''
                INSERT INTO doctors (name, specialization, phone, email,
                                   qualification, experience, consultation_fee,
                                   available_days, join_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (name, specialization, phone, email, qualification, experience,
                  consultation_fee, available_days, join_date))
            self.conn.commit()
            return True, "Doctor added successfully"
        except sqlite3.Error as e:
            return False, f"Error adding doctor: {e}"

    def get_all_doctors(self):
        """Get all doctors from database"""
        try:
            self.cursor.execute("SELECT * FROM doctors ORDER BY doctor_id DESC")
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Error fetching doctors: {e}")
            return []

    def search_doctor(self, search_term):
        """Search doctors by name or specialization"""
        try:
            self.cursor.execute('''
                SELECT * FROM doctors
                WHERE name LIKE ? OR specialization LIKE ?
            ''', (f'%{search_term}%', f'%{search_term}%'))
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Error searching doctors: {e}")
            return []

    def update_doctor(self, doctor_id, name, specialization, phone, email,
                      qualification, experience, consultation_fee, available_days):
        """Update doctor information"""
        try:
            self.cursor.execute('''
                UPDATE doctors
                SET name=?, specialization=?, phone=?, email=?, qualification=?,
                    experience=?, consultation_fee=?, available_days=?
                WHERE doctor_id=?
            ''', (name, specialization, phone, email, qualification, experience,
                  consultation_fee, available_days, doctor_id))
            self.conn.commit()
            return True, "Doctor updated successfully"
        except sqlite3.Error as e:
            return False, f"Error updating doctor: {e}"

    def delete_doctor(self, doctor_id):
        """Delete doctor from database"""
        try:
            self.cursor.execute("DELETE FROM doctors WHERE doctor_id=?",
                              (doctor_id,))
            self.conn.commit()
            return True, "Doctor deleted successfully"
        except sqlite3.Error as e:
            return False, f"Error deleting doctor: {e}"

    # Appointment operations
    def add_appointment(self, patient_id, doctor_id, appointment_date,
                       appointment_time, status, reason, notes):
        """Add new appointment"""
        try:
            created_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self.cursor.execute('''
                INSERT INTO appointments (patient_id, doctor_id, appointment_date,
                                        appointment_time, status, reason, notes,
                                        created_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (patient_id, doctor_id, appointment_date, appointment_time,
                  status, reason, notes, created_date))
            self.conn.commit()
            return True, "Appointment created successfully"
        except sqlite3.Error as e:
            return False, f"Error creating appointment: {e}"

    def get_all_appointments(self):
        """Get all appointments with patient and doctor details"""
        try:
            self.cursor.execute('''
                SELECT a.appointment_id, p.name as patient_name,
                       d.name as doctor_name, a.appointment_date,
                       a.appointment_time, a.status, a.reason, a.notes
                FROM appointments a
                JOIN patients p ON a.patient_id = p.patient_id
                JOIN doctors d ON a.doctor_id = d.doctor_id
                ORDER BY a.appointment_date DESC, a.appointment_time DESC
            ''')
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Error fetching appointments: {e}")
            return []

    def update_appointment_status(self, appointment_id, status):
        """Update appointment status"""
        try:
            self.cursor.execute('''
                UPDATE appointments SET status=? WHERE appointment_id=?
            ''', (status, appointment_id))
            self.conn.commit()
            return True, "Appointment status updated"
        except sqlite3.Error as e:
            return False, f"Error updating appointment: {e}"

    def delete_appointment(self, appointment_id):
        """Delete appointment"""
        try:
            self.cursor.execute("DELETE FROM appointments WHERE appointment_id=?",
                              (appointment_id,))
            self.conn.commit()
            return True, "Appointment deleted successfully"
        except sqlite3.Error as e:
            return False, f"Error deleting appointment: {e}"

    # Billing operations
    def add_bill(self, patient_id, doctor_id, appointment_id, consultation_fee,
                 medicine_cost, test_cost, other_charges, payment_status,
                 payment_method):
        """Add new bill"""
        try:
            total_amount = (consultation_fee + medicine_cost + test_cost +
                          other_charges)
            bill_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self.cursor.execute('''
                INSERT INTO billing (patient_id, doctor_id, appointment_id,
                                   consultation_fee, medicine_cost, test_cost,
                                   other_charges, total_amount, payment_status,
                                   payment_method, bill_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (patient_id, doctor_id, appointment_id, consultation_fee,
                  medicine_cost, test_cost, other_charges, total_amount,
                  payment_status, payment_method, bill_date))
            self.conn.commit()
            return True, "Bill created successfully"
        except sqlite3.Error as e:
            return False, f"Error creating bill: {e}"

    def get_all_bills(self):
        """Get all bills with patient and doctor details"""
        try:
            self.cursor.execute('''
                SELECT b.bill_id, p.name as patient_name, d.name as doctor_name,
                       b.total_amount, b.payment_status, b.payment_method, b.bill_date
                FROM billing b
                JOIN patients p ON b.patient_id = p.patient_id
                JOIN doctors d ON b.doctor_id = d.doctor_id
                ORDER BY b.bill_date DESC
            ''')
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Error fetching bills: {e}")
            return []

    def get_bill_details(self, bill_id):
        """Get detailed bill information"""
        try:
            self.cursor.execute('''
                SELECT b.*, p.name as patient_name, p.phone as patient_phone,
                       d.name as doctor_name, d.specialization
                FROM billing b
                JOIN patients p ON b.patient_id = p.patient_id
                JOIN doctors d ON b.doctor_id = d.doctor_id
                WHERE b.bill_id = ?
            ''', (bill_id,))
            return self.cursor.fetchone()
        except sqlite3.Error as e:
            print(f"Error fetching bill details: {e}")
            return None

    def update_payment_status(self, bill_id, payment_status):
        """Update bill payment status"""
        try:
            self.cursor.execute('''
                UPDATE billing SET payment_status=? WHERE bill_id=?
            ''', (payment_status, bill_id))
            self.conn.commit()
            return True, "Payment status updated"
        except sqlite3.Error as e:
            return False, f"Error updating payment status: {e}"

    # User Authentication Methods

    def add_user(self, username, password, email, full_name, role="user"):
        """Add a new user to the database"""
        try:
            created_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self.cursor.execute('''
                INSERT INTO users (username, password, email, full_name, role,
                                 created_date)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (username, password, email, full_name, role, created_date))
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Error adding user: {e}")
            return False

    def check_user_exists(self, username):
        """Check if username already exists"""
        try:
            self.cursor.execute('SELECT user_id FROM users WHERE username=?',
                              (username,))
            return self.cursor.fetchone() is not None
        except sqlite3.Error as e:
            print(f"Error checking user: {e}")
            return False

    def check_email_exists(self, email):
        """Check if email already exists"""
        try:
            self.cursor.execute('SELECT user_id FROM users WHERE email=?',
                              (email,))
            return self.cursor.fetchone() is not None
        except sqlite3.Error as e:
            print(f"Error checking email: {e}")
            return False

    def verify_user(self, username, password):
        """Verify user credentials"""
        try:
            self.cursor.execute('''
                SELECT user_id, username, email, full_name, role
                FROM users WHERE username=? AND password=?
            ''', (username, password))
            result = self.cursor.fetchone()

            if result:
                # Update last login
                self.cursor.execute('''
                    UPDATE users SET last_login=? WHERE user_id=?
                ''', (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), result[0]))
                self.conn.commit()

                return {
                    'user_id': result[0],
                    'username': result[1],
                    'email': result[2],
                    'full_name': result[3],
                    'role': result[4]
                }
            return None
        except sqlite3.Error as e:
            print(f"Error verifying user: {e}")
            return None

    def get_user_by_id(self, user_id):
        """Get user information by ID"""
        try:
            self.cursor.execute('''
                SELECT user_id, username, email, full_name, role, created_date,
                       last_login
                FROM users WHERE user_id=?
            ''', (user_id,))
            result = self.cursor.fetchone()

            if result:
                return {
                    'user_id': result[0],
                    'username': result[1],
                    'email': result[2],
                    'full_name': result[3],
                    'role': result[4],
                    'created_date': result[5],
                    'last_login': result[6]
                }
            return None
        except sqlite3.Error as e:
            print(f"Error getting user: {e}")
            return None

    # Medical Records operations
    def add_medical_record(self, patient_id, record_date, record_type,
                          doctor_name, diagnosis, treatment, test_results,
                          notes):
        """Add new medical record for patient"""
        try:
            created_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self.cursor.execute('''
                INSERT INTO medical_records
                (patient_id, record_date, record_type, doctor_name, diagnosis,
                 treatment, test_results, notes, created_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (patient_id, record_date, record_type, doctor_name, diagnosis,
                  treatment, test_results, notes, created_date))
            self.conn.commit()
            return True, "Medical record added successfully"
        except sqlite3.Error as e:
            return False, f"Error adding medical record: {e}"

    def get_patient_medical_records(self, patient_id):
        """Get all medical records for a patient"""
        try:
            self.cursor.execute('''
                SELECT * FROM medical_records
                WHERE patient_id=?
                ORDER BY record_date DESC, created_date DESC
            ''', (patient_id,))
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Error fetching medical records: {e}")
            return []

    def update_medical_record(self, record_id, record_date, record_type,
                             doctor_name, diagnosis, treatment, test_results,
                             notes):
        """Update medical record"""
        try:
            self.cursor.execute('''
                UPDATE medical_records
                SET record_date=?, record_type=?, doctor_name=?, diagnosis=?,
                    treatment=?, test_results=?, notes=?
                WHERE record_id=?
            ''', (record_date, record_type, doctor_name, diagnosis, treatment,
                  test_results, notes, record_id))
            self.conn.commit()
            return True, "Medical record updated successfully"
        except sqlite3.Error as e:
            return False, f"Error updating medical record: {e}"

    def delete_medical_record(self, record_id):
        """Delete medical record"""
        try:
            self.cursor.execute("DELETE FROM medical_records WHERE record_id=?",
                              (record_id,))
            self.conn.commit()
            return True, "Medical record deleted successfully"
        except sqlite3.Error as e:
            return False, f"Error deleting medical record: {e}"

    # Patient Documents operations
    def add_patient_document(self, patient_id, document_type, title, file_name,
                            file_path, upload_date, description):
        """Add new patient document"""
        try:
            created_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self.cursor.execute('''
                INSERT INTO patient_documents
                (patient_id, document_type, title, file_name, file_path,
                 upload_date, description, created_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (patient_id, document_type, title, file_name, file_path,
                  upload_date, description, created_date))
            self.conn.commit()
            return True, "Document uploaded successfully"
        except sqlite3.Error as e:
            return False, f"Error uploading document: {e}"

    def get_patient_documents(self, patient_id):
        """Get all documents for a patient"""
        try:
            self.cursor.execute('''
                SELECT * FROM patient_documents
                WHERE patient_id=?
                ORDER BY upload_date DESC, created_date DESC
            ''', (patient_id,))
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Error fetching documents: {e}")
            return []

    def delete_patient_document(self, document_id):
        """Delete patient document"""
        try:
            self.cursor.execute("DELETE FROM patient_documents WHERE document_id=?",
                              (document_id,))
            self.conn.commit()
            return True, "Document deleted successfully"
        except sqlite3.Error as e:
            return False, f"Error deleting document: {e}"

    def search_medical_records(self, patient_id, search_term):
        """Search medical records for a patient"""
        try:
            self.cursor.execute('''
                SELECT * FROM medical_records
                WHERE patient_id=? AND (
                    record_type LIKE ? OR
                    doctor_name LIKE ? OR
                    diagnosis LIKE ? OR
                    treatment LIKE ?
                )
                ORDER BY record_date DESC
            ''', (patient_id, f'%{search_term}%', f'%{search_term}%',
                  f'%{search_term}%', f'%{search_term}%'))
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Error searching medical records: {e}")
            return []

    # Patient Profile Image operations
    def add_patient_image(self, patient_id, image_file_name, image_file_path):
        """Add or update patient profile image"""
        try:
            upload_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            # Check if image already exists for this patient
            self.cursor.execute('SELECT image_id FROM patient_images WHERE patient_id=?',
                              (patient_id,))
            existing = self.cursor.fetchone()

            if existing:
                # Update existing image
                self.cursor.execute('''
                    UPDATE patient_images
                    SET image_file_name=?, image_file_path=?, upload_date=?
                    WHERE patient_id=?
                ''', (image_file_name, image_file_path, upload_date, patient_id))
            else:
                # Insert new image
                created_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                self.cursor.execute('''
                    INSERT INTO patient_images
                    (patient_id, image_file_name, image_file_path, upload_date,
                     created_date)
                    VALUES (?, ?, ?, ?, ?)
                ''', (patient_id, image_file_name, image_file_path, upload_date,
                      created_date))

            self.conn.commit()
            return True, "Patient image uploaded successfully"
        except sqlite3.Error as e:
            return False, f"Error uploading patient image: {e}"

    def get_patient_image(self, patient_id):
        """Get patient profile image path"""
        try:
            self.cursor.execute('''
                SELECT image_file_path, image_file_name FROM patient_images
                WHERE patient_id=?
            ''', (patient_id,))
            result = self.cursor.fetchone()
            return result
        except sqlite3.Error as e:
            print(f"Error fetching patient image: {e}")
            return None

    def delete_patient_image(self, patient_id):
        """Delete patient profile image"""
        try:
            self.cursor.execute("DELETE FROM patient_images WHERE patient_id=?",
                              (patient_id,))
            self.conn.commit()
            return True, "Patient image deleted successfully"
        except sqlite3.Error as e:
            return False, f"Error deleting patient image: {e}"

    # Doctor image operations
    def add_doctor_image(self, doctor_id, image_file_name, image_file_path):
        """Add or update doctor profile image"""
        try:
            upload_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            created_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # Check if image already exists
            self.cursor.execute('SELECT image_id FROM doctor_images WHERE doctor_id=?',
                              (doctor_id,))
            existing = self.cursor.fetchone()
            
            if existing:
                # Update existing image
                self.cursor.execute('''
                    UPDATE doctor_images
                    SET image_file_name=?, image_file_path=?, upload_date=?
                    WHERE doctor_id=?
                ''', (image_file_name, image_file_path, upload_date, doctor_id))
            else:
                # Insert new image
                self.cursor.execute('''
                    INSERT INTO doctor_images (doctor_id, image_file_name,
                                            image_file_path, upload_date, created_date)
                    VALUES (?, ?, ?, ?, ?)
                ''', (doctor_id, image_file_name, image_file_path, upload_date, created_date))
            
            self.conn.commit()
            return True, "Doctor image uploaded successfully"
        except sqlite3.Error as e:
            return False, f"Error uploading doctor image: {e}"

    def get_doctor_image(self, doctor_id):
        """Get doctor profile image path"""
        try:
            self.cursor.execute('''
                SELECT image_file_path, image_file_name FROM doctor_images
                WHERE doctor_id=?
            ''', (doctor_id,))
            result = self.cursor.fetchone()
            return result
        except sqlite3.Error as e:
            print(f"Error fetching doctor image: {e}")
            return None

    def delete_doctor_image(self, doctor_id):
        """Delete doctor profile image"""
        try:
            self.cursor.execute("DELETE FROM doctor_images WHERE doctor_id=?",
                              (doctor_id,))
            self.conn.commit()
            return True, "Doctor image deleted successfully"
        except sqlite3.Error as e:
            return False, f"Error deleting doctor image: {e}"

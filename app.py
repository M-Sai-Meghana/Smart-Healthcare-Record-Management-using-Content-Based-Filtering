from flask import Flask, render_template, request, redirect, url_for, session, flash, make_response
from werkzeug.utils import secure_filename
import pandas as pd
import functools
import os
import random
import smtplib
from flask_session import Session
from flask_mysqldb import MySQL
from datetime import datetime
from flask import send_from_directory,abort
from flask import send_file
from content_filter import recommend_doctors
from email.mime.text import MIMEText
app = Flask(__name__)
app.secret_key = "medical@123"
UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'pdf'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
# MySQL Database Configuration
app.config['SESSION_TYPE'] = 'filesystem'
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'admin'
app.config['MYSQL_DB'] = 'medical'
Session(app)
mysql = MySQL(app)
# Ensure the cleaned dataset exists before reading
CSV_FILE = "zocdoc_cleaned.csv"
ORIGINAL_CSV = "zocdoc.csv"
if not os.path.exists(CSV_FILE) and os.path.exists(ORIGINAL_CSV):
    df = pd.read_csv(ORIGINAL_CSV)
    df.to_csv(CSV_FILE, index=False)
# Function to prevent browser caching
def no_cache(view):
    @functools.wraps(view)
    def wrapped_view(*args, **kwargs):
        response = make_response(view(*args, **kwargs))
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
        return response
    return wrapped_view
# Load doctors from CSV
def load_doctors():
    return pd.read_csv(CSV_FILE)
# To upload file 
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS
# Save doctors to CSV
def save_doctors(df):
    df.to_csv(CSV_FILE, index=False, encoding="utf-8", lineterminator="\n")
# Function to update doctor profile in CSV
def update_doctor_profile(doctor_id, updated_data):
    doctors_df = load_doctors()
    if doctor_id in doctors_df["ID"].values:
        for key, value in updated_data.items():
            doctors_df.loc[doctors_df["ID"] == doctor_id, key] = value
        doctors_df.to_csv(CSV_FILE, index=False, encoding="utf-8", lineterminator="\n")
        return True
    return False
# Home Route
@app.route('/')
def home():
    return render_template('main.html')
# Doctor Login Route
@app.route("/doctor/login", methods=["GET", "POST"])
def doctor_login():
    doctor_data = load_doctors()
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"].strip()
        doctor_data["Email"] = doctor_data["Email"].str.strip().str.lower()
        doctor_data["Password"] = doctor_data["Password"].str.strip()
        doctor = doctor_data[(doctor_data["Email"] == email) & (doctor_data["Password"] == password)]
        if not doctor.empty:
            session["doctor_id"] = int(doctor["ID"].values[0]) 
            session["doctor_name"] = doctor.iloc[0]["Doctor's Name"]  
            session.modified = True  
            print("Session after login:", session) 
            flash("Login successful!", "success")
            return redirect(url_for("doctor_dashboard"))
        else:
            flash("Invalid email or password. Please try again.", "danger")
    return render_template("dlogin.html")
# Doctor Dashboard Route
@app.route("/doctor/dashboard")
@no_cache
def doctor_dashboard():
    print("Session in dashboard:", session)  
    if "doctor_id" not in session:
        flash("Session expired. Please log in again.", "warning")
        return redirect(url_for("doctor_login"))
    doctor_id = session["doctor_id"]
    with mysql.connection.cursor() as cur:
        cur.execute(""" SELECT a.appointment_id, p.name, a.date, a.time, a.status FROM appointments a
            JOIN patients p ON a.patient_id = p.patient_id WHERE a.doctor_id = %s
            ORDER BY a.date, a.time """, (doctor_id,))
        appointments = cur.fetchall()
        cur.execute("""
SELECT p.patient_id, p.name, p.age, p.gender, p.phone_number, p.email, p.address, m.prescription
FROM patients p 
JOIN appointments a ON p.patient_id = a.patient_id
LEFT JOIN medical_records m ON p.patient_id = m.patient_id
WHERE a.doctor_id = %s
""", (doctor_id,))
        patients = cur.fetchall()
    return render_template("ddashboard.html",doctor_name=session.get("doctor_name", ""),appointments=appointments,patients=patients)
# Update Doctor Profile Route
@app.route("/doctor/profile", methods=["GET", "POST"])
@no_cache
def doctor_profile():
    if "doctor_id" not in session:
        flash("Please log in first!", "warning")
        return redirect(url_for("doctor_login"))
    doctor_id = session["doctor_id"]
    doctors_df = load_doctors()
    doctor = doctors_df[doctors_df["ID"] == doctor_id].to_dict(orient="records")
    if not doctor:
        flash("Doctor not found!", "danger")
        return redirect(url_for("doctor_dashboard"))
    doctor = doctor[0]  
    if request.method == "POST":
        try:
            updated_data = {
                "Doctor's Name": request.form["name"],
                "Speciality": request.form["speciality"],
                "Age": int(float(request.form["age"])),
                "Experience": int(float(request.form["experience"])),
                "Ph no": request.form["phone"],
                "Address": request.form["address"],
                "Email": request.form["email"],
            }
            new_password = request.form["password"].strip()
            if new_password:
                updated_data["Password"] = new_password
            if update_doctor_profile(doctor_id, updated_data):
                flash("Profile updated successfully!", "success")
                return redirect(url_for("doctor_dashboard"))
            else:
                flash("Error updating profile!", "danger")
        except ValueError as e:
            flash(f"Invalid input: {e}. Please enter valid numbers for Age and Experience.", "danger")
    return render_template("dprofile.html", doctor=doctor)
# Update Appointment Route
@app.route("/doctor/update_appointment/<int:appointment_id>/<action>")
def update_appointment(appointment_id, action):
    if "doctor_id" not in session:
        flash("Please log in first!", "warning")
        return redirect(url_for("doctor_login"))
    if action not in ["accept", "complete"]:
        flash("Invalid action!", "danger")
        return redirect(url_for("doctor_dashboard"))
    try:
        cur = mysql.connection.cursor()       
        if action == "accept":
            cur.execute("UPDATE appointments SET status='Accepted' WHERE appointment_id = %s", (appointment_id,))
        elif action == "complete":
            cur.execute("UPDATE appointments SET status='Completed' WHERE appointment_id = %s", (appointment_id,))     
        mysql.connection.commit()
        cur.execute("INSERT INTO recent_activities (action, status) VALUES (%s, %s)",
                    ("Doctor Accepted Appointment ID: " + str(appointment_id), "Approved"))
        mysql.connection.commit()
        cur.close()
        flash(f"Appointment {action}ed successfully!", "success")
    except Exception as e:
        flash(f"Error updating appointment: {e}", "danger")
    return redirect(url_for("doctor_dashboard"))
# Upload Medical Record Route
@app.route('/upload', methods=['GET', 'POST'])
def upload_file():
    patient_id = request.args.get("patient_id")  
    cur = mysql.connection.cursor()   
    patient = None
    if patient_id:
        query = "SELECT patient_id, name, gender FROM Patients WHERE patient_id = %s"
        cur.execute(query, (patient_id,))
        patient = cur.fetchone() 
    if request.method == 'POST':
        patient_id = request.form.get("patient_id")
        if 'file' not in request.files:
            flash("No file part", "error")
            return redirect(request.url)
        file = request.files['file']
        if file.filename == '':
            flash("No selected file", "error")
            return redirect(request.url)
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            query = """ INSERT INTO Medical_Records (patient_id, file_name, file_path, uploaded_date) 
            VALUES (%s, %s, %s, %s) """
            values = (patient_id, filename, filepath, datetime.now())
            cur.execute(query, values)
            mysql.connection.commit()
            cur.execute("INSERT INTO recent_activities (action, status) VALUES (%s, %s)",
                    ("Doctor Uploaded File for Patient ID: " + str(patient_id), "Completed"))
            mysql.connection.commit()
            cur.close()
            flash("File uploaded successfully!", "success")
            return redirect(url_for('upload_file', patient_id=patient_id))
    cur.close()
    return render_template('upload_medical_record.html', patient=patient)
# Upload Prescription Route
@app.route('/upload_prescription/<patient_id>', methods=['POST'])
def upload_prescription(patient_id):
    if 'doctor_id' not in session:
        flash('Please log in first!', 'warning')
        return redirect(url_for('doctor_login'))
    if 'prescription_file' not in request.files:
        flash('No file part', 'danger')
        return redirect(url_for('doctor_dashboard'))
    file = request.files['prescription_file']
    if file.filename == '':
        flash('No selected file', 'danger')
        return redirect(url_for('doctor_dashboard'))
    if file:
        filename = patient_id + "_" + file.filename
        upload_path = os.path.join('static/uploads', filename)
        file.save(upload_path)
        cur = mysql.connection.cursor()
        # Update prescription in medical_records table
        cur.execute("UPDATE medical_records SET prescription=%s WHERE patient_id=%s", (filename, patient_id))
        # Update appointment status
        cur.execute("UPDATE appointments SET status='Completed' WHERE patient_id=%s AND status='Accepted'", (patient_id,))
        # Log activity
        cur.execute("INSERT INTO recent_activities (action, status) VALUES (%s, %s)",
                    ("Prescription Uploaded for Patient ID: " + str(patient_id), "Completed"))
        mysql.connection.commit()
        cur.close()
        flash('Prescription uploaded successfully!', 'success')
        return redirect(url_for('doctor_dashboard'))
# View Prescription Route
@app.route('/view_prescription/<filename>')
def view_prescription(filename):
    upload_folder = os.path.join(app.root_path, 'static', 'uploads')
    if os.path.exists(os.path.join(upload_folder, filename)):
        return send_from_directory(upload_folder, filename)
    else:
        flash('Prescription not found!', 'danger')
        return redirect(url_for('doctor_dashboard'))
# Doctor Logout Route
@app.route("/logout")
@no_cache
def logout():
    session.clear()
    flash("Logged out successfully!", "info")
    return redirect(url_for("doctor_login"))
#Admin Login Route
@app.route("/admin/alogin", methods=["GET", "POST"])
def admin_alogin():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]
        try:
            conn = mysql.connection.cursor()
            cursor = conn
            cursor.execute("SELECT * FROM admin WHERE email = %s", (email,))
            admin = cursor.fetchone()
            cursor.close()
            if admin:
                stored_password = admin[3] 
                if password == stored_password:  
                    session["admin_id"] = admin[0]
                    session["admin_email"] = admin[2]
                    flash("Login successful!", "success")
                    return redirect(url_for("admin_adashboard"))
                else:
                    flash("Invalid email or password!", "danger")
            else:
                flash("Invalid email or password!", "danger")               
        except Exception as e:
            print("ERROR during login:", e)  
            flash("An unexpected error occurred. Try again!", "danger")
    return render_template("adminlogin.html")
# Admin Dashboard Route
@app.route("/admin/adashboard")
@no_cache
def admin_adashboard():
    if "admin_id" not in session:
        flash("Please log in first!", "warning")
        return redirect(url_for("admin_alogin"))
    admin_email = session.get("admin_email", "Unknown Admin") 
    cur = mysql.connection.cursor()
    cur.execute(""" SELECT activity_id, action, created_at, status FROM recent_activities 
    ORDER BY created_at DESC LIMIT 10 """)
    activities = cur.fetchall()
    cur.close()
    return render_template("adashboard.html", admin_email=admin_email, activities=activities)
# Admin Logout Route
@app.route("/admin/logout")
@no_cache
def admin_logout():
    session.clear()
    flash("Logged out successfully!", "info")
    return redirect(url_for("admin_alogin"))
# Manage Patients Route
@app.route("/managepatients")
@no_cache
def manage_patients():
    try:
        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM patients")
        patients = cur.fetchall()
        cur.close()
        return render_template("manage_patients.html", patients=patients)  
    except Exception as e:
        flash(f"Error fetching patients: {e}", "danger")
        return redirect(url_for("admin_adashboard"))
# Delete Patient Route
@app.route("/delete_patient/<int:patient_id>")
@no_cache
def delete_patient(patient_id):
    try:
        cur = mysql.connection.cursor()
        cur.execute("DELETE FROM patients WHERE patient_id = %s", (patient_id,))
        mysql.connection.commit()
        cur.close()
        flash("Patient deleted successfully!", "success")
    except Exception as e:
        flash(f"Error deleting patient: {e}", "danger")
    return redirect(url_for("manage_patients"))
# Edit Patient Route
@app.route("/edit_patient/<int:patient_id>", methods=["GET", "POST"])
@no_cache
def edit_patient(patient_id):
    cur = mysql.connection.cursor()
    if request.method == "POST":
        name = request.form["name"]
        age = request.form["age"]
        gender = request.form["gender"]
        phone = request.form["phone"]
        email = request.form["email"]
        address = request.form["address"]
        try:
            cur.execute(""" UPDATE patients SET name=%s, age=%s, gender=%s, phone=%s, email=%s, address=%s 
                WHERE patient_id=%s """, (name, age, gender, phone, email, address, patient_id))         
            mysql.connection.commit()
            flash("Patient details updated successfully!", "success")
            return redirect(url_for("manage_patients"))
        except Exception as e:
            flash(f"Error updating patient: {e}", "danger")
    cur.execute("SELECT * FROM patients WHERE patient_id = %s", (patient_id,))
    patient = cur.fetchone()
    cur.close()
    return render_template("edit_patients.html", patient=patient)
# Manage Doctors to add and Display Doctors Route
@app.route("/manage_doctors", methods=["GET", "POST"])
@no_cache
def manage_doctors():
    doctors = load_doctors()
    if request.method == "POST":
        new_doctor = {
            "ID": doctors["ID"].max() + 1 if not doctors.empty else 1,
            "Doctor's Name": request.form["name"],
            "Speciality": request.form["speciality"],
            "Age": int(request.form["age"]),
            "Experience": int(request.form["experience"]),
            "Ph no": request.form["phone"],
            "Email": request.form["email"],
            "Address": request.form["address"],
            "Password": "default123" }
        doctors = pd.concat([doctors, pd.DataFrame([new_doctor])], ignore_index=True)
        save_doctors(doctors)
        flash("Doctor added successfully!", "success")
        return redirect(url_for("manage_doctors"))
    return render_template("manage_doctors.html", doctors=doctors.to_dict(orient="records"))
# Edit Doctor Route
@app.route("/admin/edit_doctor/<int:doctor_id>", methods=["GET", "POST"])
@no_cache
def edit_doctor(doctor_id):
    if "admin_id" not in session:
        flash("Please log in first!", "warning")
        return redirect(url_for("admin_alogin"))
    doctors_df = load_doctors()
    doctor = doctors_df[doctors_df["ID"] == doctor_id].to_dict(orient="records")
    if not doctor:
        flash("Doctor not found!", "danger")
        return redirect(url_for("manage_doctors"))
    doctor = doctor[0]  
    if request.method == "POST":
        try:
            updated_data = {
                "Doctor's Name": request.form["name"],
                "Speciality": request.form["speciality"],
                "Age": int(float(request.form["age"])),
                "Experience": int(float(request.form["experience"])),
                "Ph no": request.form["phone"],
                "Address": request.form["address"],
                "Email": request.form["email"],
            }
            new_password = request.form["password"].strip()
            if new_password:
                updated_data["Password"] = new_password 
            if update_doctor_profile(doctor_id, updated_data):
                flash("Doctor's profile updated successfully!", "success")
                return redirect(url_for("manage_doctors"))  
            else:
                flash("Error updating doctor's profile!", "danger")
        except ValueError as e:
            flash(f"Invalid input: {e}. Please enter valid numbers for Age and Experience.", "danger")
    return render_template("edit_profile.html", doctor=doctor)
# Doctor Delete Route
@app.route("/delete_doctor/<int:doctor_id>")
@no_cache
def delete_doctor(doctor_id):
    doctors = load_doctors()
    if doctor_id in doctors["ID"].values:
        doctors = doctors[doctors["ID"] != doctor_id]
        save_doctors(doctors)
        flash("Doctor deleted successfully!", "success")
    else:
        flash("Doctor not found!", "danger")
    return redirect(url_for("manage_doctors"))
# Patient Registration Route
@app.route("/patient/register", methods=["GET", "POST"])
def patient_register():
    if request.method == "POST":
        name = request.form["name"].strip()
        age = request.form["age"].strip()
        gender = request.form["gender"].strip()
        address = request.form["address"].strip()
        city = request.form["city"].strip()
        phone = request.form["phone_number"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"].strip()
        if not age.isdigit() or not (1 <= int(age) <= 120):
            flash("Invalid age. Please enter a number between 1 and 120.", "danger")
            return redirect(url_for("patient_register"))
        if not phone.isdigit() or len(phone) != 10:
            flash("Invalid phone number. Please enter a 10-digit number.", "danger")
            return redirect(url_for("patient_register"))
        try:
            cur = mysql.connection.cursor()
            cur.execute("SELECT EXISTS(SELECT 1 FROM patients WHERE email = %s)", (email,))
            email_exists = cur.fetchone()[0]
            if email_exists:
                flash("Email already registered. Please log in.", "warning")
                return redirect(url_for("patient_login"))
            cur.execute("""
                INSERT INTO patients (name, age, gender, address, city, phone_number, email, password)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s) """, (name, int(age), gender, address, city, phone, email, password))
            mysql.connection.commit()
            cur.execute("INSERT INTO recent_activities (action, status) VALUES (%s, %s)",
                    ("New Patient Registered: " + request.form['email'], "Active"))
            mysql.connection.commit()
            cur.close()
            flash("Registration Successful! Please login.", "success")
            return redirect(url_for("patient_login"))
        except Exception as e:
            mysql.connection.rollback()
            flash(f"Error: {e}", "danger")
    return render_template("pregistration.html")
# Patient Login Route
@app.route("/patient/login", methods=["GET", "POST"])
def patient_login():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"].strip()
        cur = mysql.connection.cursor()
        cur.execute("SELECT patient_id, name, password FROM patients WHERE email = %s", (email,))
        patient = cur.fetchone()
        cur.close()
        if patient:
            patient_id, name, stored_password = patient
            if password == stored_password:
                session["patient_id"] = patient_id
                session["patient_name"] = name
                session["email"] = email
                flash("Login successful!", "success")
                return redirect(url_for("patient_dashboard", patient_id=session["patient_id"]))
            else:
                flash("Invalid password. Try again.", "danger")
        else:
            flash("Email not found. Please register first.", "danger")        
    return render_template("plogin.html")
# Patient Dashboard Route
@app.route("/patient/dashboard/<int:patient_id>")
@no_cache
def patient_dashboard(patient_id):  
    if "patient_id" not in session or session["patient_id"] != patient_id:
        flash("Please log in first.", "warning")
        return redirect(url_for("patient_login"))
    return render_template("pdashboard.html", patient_name=session.get("patient_name", ""))
# Book Appointment Route
@app.route("/patient/book_appointment", methods=["GET", "POST"])
def book_appointment():
    if "patient_id" not in session:
        flash("Please login first!", "warning")
        return redirect(url_for("patient_login"))
    if request.method == "POST":
        patient_id = session["patient_id"]
        doctor_id = request.form["doctor_id"]
        date = request.form["date"]
        time = request.form["time"]
        try:
            cur = mysql.connection.cursor()
            cur.execute("""
                INSERT INTO appointments (patient_id, doctor_id, date, time, status) VALUES (%s, %s, %s, %s, 'Pending') """, 
                (patient_id, doctor_id, date, time))
            mysql.connection.commit()
            cur.execute("INSERT INTO recent_activities (action, status) VALUES (%s, %s)",
                    ("Appointment Booked by Patient ID: " + str(session['patient_id']), "Pending"))
            mysql.connection.commit()
            cur.close()
            flash("Appointment booked successfully!", "success")
            return redirect(url_for("view_appointments"))
        except Exception as e:
            flash(f"Error booking appointment: {e}", "danger")
    return render_template("pbookappointment.html")
#View Appointment Route
@app.route("/patient/view_appointments")
def view_appointments():
    if "patient_id" not in session:
        flash("Please login first!", "warning")
        return redirect(url_for("patient_login"))
    patient_id = session["patient_id"]
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT appointment_id, patient_id, doctor_id, date, time, status FROM appointments WHERE patient_id = %s """, (patient_id,))
    appointments = cur.fetchall()
    cur.close()
    return render_template("pviewappointment.html", appointments=appointments)
# Patient Logout Route
@app.route("/patient/logout")
@no_cache
def patient_logout():
    session.clear()
    flash("Logged out successfully!", "info")
    return redirect(url_for("patient_login")) 
# Download Records Route
@app.route('/download', methods=['GET'])
def download_records():
    if "patient_id" not in session:
        flash("Session expired. Please log in again.", "warning")
        return redirect(url_for("patient_login"))  
    patient_id = session["patient_id"]
    cur = mysql.connection.cursor()
    cur.execute("SELECT patient_id, name, gender FROM Patients WHERE patient_id = %s", (patient_id,))
    patient_tuple = cur.fetchone()
    if patient_tuple:
        patient = {
            "patient_id": patient_tuple[0],
            "name": patient_tuple[1],
            "gender": patient_tuple[2]
        }
    else:
        flash("Patient not found!", "danger")
        return redirect(url_for("patient_login"))
    cur.execute("SELECT file_name FROM Medical_Records WHERE patient_id = %s", (patient_id,))
    records = cur.fetchall()
    cur.execute("SELECT prescription FROM Medical_Records WHERE patient_id = %s", (patient_id,))
    prescriptions = cur.fetchall()
    cur.close()
    return render_template('download_medical_record.html', patient=patient, records=records, prescriptions=prescriptions)
# Patient View Prescription Route
@app.route('/view_prescription_patient/<filename>')
def view_prescription_patient(filename):
    upload_folder = os.path.join(app.root_path, 'static', 'uploads')
    if os.path.exists(os.path.join(upload_folder, filename)):
        return send_from_directory(upload_folder, filename)
    else:
        flash('Prescription not found!', 'danger')
        return redirect(url_for('download_records'))
# Download File Route
@app.route('/download_file/<filename>')
def download_file(filename):
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    if not os.path.exists(file_path):
        flash("File not found!", "danger")
        return redirect(url_for('download_records'))
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename, as_attachment=True)
#Update Patient Profile Route
@app.route('/update_patient/<int:patient_id>', methods=['GET', 'POST'])
def update_patient(patient_id):
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM patients WHERE patient_id = %s", (patient_id,))
    patient = cur.fetchone()
    if patient:
        column_names = [desc[0] for desc in cur.description]
        patient = dict(zip(column_names, patient))
    if request.method == 'POST':
        try:
            name = request.form['name']
            age = request.form['age']
            gender = request.form['gender']
            address = request.form['address']
            city = request.form['city']
            phone_number = request.form['phone_number']
            password = request.form['password']
            if password:
                cur.execute("""
                    UPDATE patients SET name=%s, age=%s, gender=%s, address=%s, city=%s, phone_number=%s, 
                    password=%s WHERE patient_id=%s """, (name, age, gender, address, city, phone_number, password, patient_id))
            else:
                cur.execute("""
                    UPDATE patients SET name=%s, age=%s, gender=%s, address=%s, city=%s, phone_number=%s WHERE patient_id=%s""", 
                    (name, age, gender, address, city, phone_number, patient_id))
            mysql.connection.commit()
            flash("Profile updated successfully!", "success")
            return redirect(url_for('patient_dashboard', patient_id=patient_id))
        except Exception as e:
            mysql.connection.rollback()
            flash(f"Error updating profile: {str(e)}", "danger")
    cur.close() 
    return render_template('patient_profile.html', patient=patient)
# Search Route
@app.route('/search', methods=['GET'])
def search_doctors():
    search_query = request.args.get("query", "").strip().lower()
    df = pd.read_csv("zocdoc_cleaned.csv")
    df.rename(columns={
        "Doctor's Name": "name",
        "Speciality": "speciality",
        "Ph no": "phone",
        "Address": "address",
        "Email": "email",
        "Experience": "experience",
        "Age": "age",
        "ID": "id"
    }, inplace=True)
    required_columns = {"id","name", "speciality", "age", "experience", "phone", "address", "email"}
    if not required_columns.issubset(df.columns):
        return "Error: Required columns not found in dataset", 400  
    recommendations = recommend_doctors([search_query])
    recommended_specialties = {spec[0] for spec in recommendations}
    filtered_doctors = df[df["speciality"].isin(recommended_specialties)]
    return render_template('search.html', doctors=filtered_doctors.to_dict(orient="records"))
# Run Flask
if __name__ == "__main__":
    app.run(debug=True)
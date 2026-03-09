from flask import Flask, render_template, request, redirect, url_for, send_from_directory
import mysql.connector
import os
from ecg_plot import generate_ecg_graph

app = Flask(__name__)

# === Upload folder setup ===
UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# === MySQL Connection ===
def get_db_connection():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",           # Change to your MySQL user
        password="Chandrika@2005",  # Change to your MySQL password
        database="ecgdbf"
    )
    return conn

# === Serve uploaded files ===
@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

# === Home Page ===
@app.route('/')
def index():
    return render_template('index.html')

# === Doctor Dashboard ===
@app.route('/doctor_login', methods=['GET','POST'])
def doctor_login():
    return render_template('doctor_dashboard.html')

@app.route('/view_ecg', methods=['POST'])
def view_ecg():
    patient_id = request.form['patient_id']
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT file_path FROM ecgrecords WHERE patient_id=%s", (patient_id,))
    record = cursor.fetchone()
    conn.close()

    graph_filename = None
    if record:
        try:
            print("Generating ECG graph for file:", record['file_path'])
            graph_filename = generate_ecg_graph(record['file_path'], app.config['UPLOAD_FOLDER'])
            print("Graph generated:", graph_filename)
        except Exception as e:
            return f"Error generating ECG graph: {e}"

    if not graph_filename:
        return "No ECG data found for this patient."

    return render_template('doctor_dashboard.html', graph=graph_filename)

# === Lab Technician Dashboard ===
@app.route('/lab_login', methods=['GET'])
def lab_login():
    return render_template('add_patient.html')

@app.route('/add_patient', methods=['POST'])
def add_patient():
    name = request.form['name']
    file = request.files['ecg_file']

    if not file:
        return "No file uploaded"

    # Save uploaded file
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(file_path)
    print("Uploaded file saved at:", file_path)

    # Insert into database
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO patients (name) VALUES (%s)", (name,))
    patient_id = cursor.lastrowid
    cursor.execute(
        "INSERT INTO ecgrecords (patient_id, file_path) VALUES (%s, %s)",
        (patient_id, file_path)
    )
    conn.commit()
    conn.close()
    print(f"Patient '{name}' added with ID {patient_id}")

    return redirect('/patient_list')

# === Patient List for Lab Technician ===
@app.route('/patient_list')
def patient_list():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM patients")
    patients = cursor.fetchall()
    conn.close()
    return render_template('patient_list.html', patients=patients)

if __name__ == '__main__':
    app.run(debug=True)

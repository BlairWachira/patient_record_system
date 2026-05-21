from flask import Flask,request,jsonify,render_template, session, redirect, url_for
import mysql.connector
from flask import send_file
from sqlalchemy import values
import bcrypt
import os

app=Flask(__name__)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

db=mysql.connector.connect(host="localhost",
                   user="root",
                   password="blair900",
                   database="hospital_records")

cursor = db.cursor()

app.secret_key = "funsapp_secret_key234432"

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'GET':
        return render_template('admin_login.html')

    data = request.json
    username = data.get('worker_username')
    password = data.get('worker_password')

    if not username or not password:
        return jsonify({"message": "Username and password are required"}), 400

    sql = "SELECT id, full_name, worker_password, role FROM workers WHERE worker_username = %s"
    cursor.execute(sql, (username,))
    user = cursor.fetchone()

    if not user:
        return jsonify({"message": "Invalid username or password"}), 401

    user_id, full_name, password_hash, role = user

    if role != 'admin':
        return jsonify({"message": "Access denied. Admins only"}), 403

    password_match = bcrypt.checkpw(
        password.encode('utf-8'),
        password_hash.encode('utf-8')
    )

    if not password_match:
        return jsonify({"message": "Invalid username or password"}), 401

    # Save admin session
    session['admin_id'] = user_id
    session['admin_name'] = full_name

    return jsonify({
        "message": "Login successful",
        "full_name": full_name
    }), 200

@app.route('/admin/dashboard')
def admin_dashboard():
    if 'admin_id' not in session:
        return redirect(url_for('admin_login'))
    return render_template('admin_dashboard.html')

@app.route('/admin/workers', methods=['GET'])
def get_all_workers():
    if 'admin_id' not in session:
        return jsonify({"message": "Unauthorized"}), 401
    
    cursor.execute("SELECT id, full_name, worker_username, role, created_at FROM workers")
    workers = cursor.fetchall()
    
    result = []
    for w in workers:
        result.append({
            "id": w[0],
            "full_name": w[1],
            "worker_username": w[2],
            "role": w[3],
            "created_at": str(w[4])
        })
    
    return jsonify({"workers": result}), 200


@app.route('/admin/create_worker', methods=['POST'])
def create_worker():
    if 'admin_id' not in session:
        return jsonify({"message": "Unauthorized"}), 401

    data = request.json
    full_name = data.get('full_name')
    username  = data.get('worker_username')
    password  = data.get('worker_password')
    role      = data.get('role', 'worker')

    if not full_name or not username or not password:
        return jsonify({"message": "All fields are required"}), 400

    # Check if username already exists
    cursor.execute("SELECT id FROM workers WHERE worker_username = %s", (username,))
    if cursor.fetchone():
        return jsonify({"message": "Username already exists"}), 409

    hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

    sql = """
        INSERT INTO workers (full_name, worker_username, worker_password, role)
        VALUES (%s, %s, %s, %s)
    """
    cursor.execute(sql, (full_name, username, hashed.decode('utf-8'), role))
    db.commit()

    return jsonify({"message": "Worker created successfully"}), 201


@app.route('/admin/delete_worker/<int:worker_id>', methods=['DELETE'])
def delete_worker(worker_id):
    if 'admin_id' not in session:
        return jsonify({"message": "Unauthorized"}), 401

    cursor.execute("SELECT id FROM workers WHERE id = %s", (worker_id,))
    if not cursor.fetchone():
        return jsonify({"message": "Worker not found"}), 404

    cursor.execute("DELETE FROM workers WHERE id = %s", (worker_id,))
    db.commit()

    return jsonify({"message": "Worker deleted successfully"}), 200


@app.route('/admin/patients', methods=['GET'])
def get_all_patients():
    if 'admin_id' not in session:
        return jsonify({"message": "Unauthorized"}), 401

    cursor.execute("SELECT id, patient_name, patient_number, gender, file_name, created_at FROM patient")
    patients = cursor.fetchall()

    result = []
    for p in patients:
        result.append({
            "id": p[0],
            "patient_name": p[1],
            "patient_number": p[2],
            "gender": p[3],
            "file_name": p[4],
            "created_at": str(p[5])
        })

    return jsonify({"patients": result}), 200


@app.route('/admin/logout')
def admin_logout():
    session.clear()
    return redirect(url_for('admin_login'))

@app.route('/login',methods=['POST'])
def login():
  data=request.json

  username=data.get('worker_username')
  password=data.get('worker_password')

  if not username or not password:
     return jsonify({"message":"username and password are required"}),400
  
  sql="SELECT id , full_name,worker_password , role FROM workers WHERE worker_username = %s"
  cursor.execute(sql, (username,))
  user = cursor.fetchone()

  if not user:
    return jsonify({"message": "Invalid username or password"}), 401
  
  user_id, full_name, password_hash, role = user

  password_match = bcrypt.checkpw(
        password.encode('utf-8'),
        password_hash.encode('utf-8')
    )
  if not password_match:
    return jsonify({"message": "Invalid username or password"}), 401
  
  return jsonify({
        "message": "Login successful",
        "user_id": user_id,
        "full_name": full_name,
        "role": role
    }), 200

@app.route('/search_patient',methods=['GET'])
def search_patient():
  patient_number = request.args.get('patient_number')

  if not patient_number:
    return jsonify({"message": "Patient number is required"}), 400
  
  sql = """
        SELECT id, patient_name, patient_number, gender, file_name, created_at 
        FROM patient 
        WHERE patient_number = %s
  """
  cursor.execute(sql, (patient_number,))
  result = cursor.fetchone()

  if not result:
    return jsonify({"message": "Patient not found"}), 404
  patient = {
    "id": result[0],
    "patient_name": result[1],
    "patient_number": result[2],
    "gender": result[3],
    "file_name": result[4],
    "created_at": str(result[5])
  }

  return jsonify({"patient": patient}), 200

@app.route('/get_document', methods=['GET'])
def get_document():
    patient_number = request.args.get('patient_number')

    if not patient_number:
        return jsonify({"message": "Patient number is required"}), 400

    sql = "SELECT file_path, file_name FROM patient WHERE patient_number = %s"
    cursor.execute(sql, (patient_number,))
    result = cursor.fetchone()

    if not result:
        return jsonify({"message": "Patient not found"}), 404

    file_path, file_name = result

    if not file_path or not os.path.exists(file_path):
        return jsonify({"message": "File not found on server"}), 404

    return send_file(file_path, download_name=file_name, as_attachment=False)

@app.route('/add_patient',methods=['POST'])
def add_patient():
    patient_name = request.form.get('patient_name')
    patient_number = request.form.get('patient_number')
    gender = request.form.get('gender')

    if not patient_name or not patient_number:
        return jsonify({"message": "Patient name and number are required"}), 400

    file = request.files.get('document')

    if not file:
        return jsonify({"message": "Document file is required"}), 400

    file_name = file.filename
    file_path = os.path.abspath(os.path.join(UPLOAD_FOLDER, file_name))
    file.save(file_path)

    sql = """
        INSERT INTO patient(patient_name, patient_number, gender, file_name, file_path)
        VALUES(%s, %s, %s, %s, %s)
    """
    values = (patient_name, patient_number, gender, file_name, file_path)

    cursor.execute(sql, values)
    db.commit()

    return jsonify({"message": "Patient added successfully"}), 201


if __name__ == "__main__":
    app.run(debug=True)


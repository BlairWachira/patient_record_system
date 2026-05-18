from flask import Flask,request,jsonify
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


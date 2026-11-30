from flask import Flask, request, jsonify,render_template
from werkzeug.security import generate_password_hash,check_password_hash
import mysql.connector
import jwt
import datetime

from functools import wraps


app= Flask(__name__)
app.config["SECRET_KEY"] = "abcd"

def connector():
    db=mysql.connector.connect(host ="localhost",user="root",password="Harry1@@7",database="student_management")
    cursor = db.cursor(dictionary=True)
    return db,cursor
 
@app.route("/signup",methods=["POST"])
def signup():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Please provide data"})

    fields =["fname","email","dob"]
    for i in fields:
        if i not in data:
            return jsonify({"error": f"key {i} is missing"})

    fname = data["fname"]
    lname = data["lname"]
    email = data["email"]
    dob = data["dob"]
    passwd = data["passwd"]
    hashed_password = generate_password_hash(passwd)

    required_fields =["fname","email","passwd"]
    for i in required_fields:
        if not data[i]:
            return jsonify({"error": f"{i} is required"})

    db,cursor = connector()
    cursor.execute("select * from user where email = %s",(email,))
    existing_user = cursor.fetchone()
    cursor.close()
    db.close()

    if existing_user:
        return jsonify({"message": "User already exists"})


    db,cursor = connector()
    cursor.execute("insert into user ( fname, lname, email, dob,password) values (%s,%s,%s,%s,%s)",(fname,lname,email,dob,hashed_password))
    db.commit()
    cursor.close()
    db.close()
    return jsonify({"message": "signup successful"})


@app.route("/users",methods=["GET"])
def get_users():
    db,cursor = connector()
    cursor.execute("select u.id, u.fname, u.lname, u.email, u.dob, c.contact from user as u left join contact as c on u.id = c.userid")
    data = cursor.fetchall()
    
    final_data = {}
    for i in data:
        if i["id"] not in final_data:
            final_data[i["id"]] = {
                 "fname": i["fname"],
                 "lname": i["lname"],
                 "email": i["email"],
                 "dob": i["dob"],
                 "contacts": []
                }
    
        if i["contact"] is not None:
            final_data[i["id"]]["contacts"].append(i["contact"])

        all_users = list(final_data.values())

    cursor.close()
    db.close()
    return jsonify(all_users)





@app.route("/login",methods=["POST"])
def login():
    data = request.get_json()
    email = data.get("email")
    password = data.get("passwd")
    
    db,cursor =connector()
    cursor.execute("select * from user where email = %s",(email,))
    user = cursor.fetchone()
    cursor.close()
    db.close()
    if user and check_password_hash(user["password"],password):
        return jsonify({"message": "Login successful"})
    return jsonify({"message": "Invalid credentials"})

@app.route("/contact",methods=["POST"])
def add_contact():
    data = request.get_json()
    userid = data.get("userid")
    contact = data.get("contact")

    db,cursor = connector()
    cursor.execute("select * from user where id=%s",(userid,))
    user = cursor.fetchone()
    cursor.close()
    db.close()
    if not user:
        return jsonify({"error":"user does not exist"})

    db,cursor = connector()
    cursor.execute("insert into contact (userid, contact) values (%s,%s)",(userid,contact))
    db.commit()
    cursor.close()
    db.close()
    return jsonify({"message": "Contact added successfully"})


@app.route("/department",methods=["POST"])
def add_department():
    data = request.get_json()
    title = data.get("title")
    description = data.get("description")

    if not title:
        return jsonify({"error": "title is required"})
    
    required_fields = ["title"]
    for i in required_fields:
        if not data[i]:
            return jsonify({"error": f"{i} is required"})

    db,cursor = connector()
    cursor.execute("insert into department (title,description ) values (%s,%s)",(title,description))
    db.commit()
    cursor.close()
    db.close()
    return jsonify({"message": "department details added successfully"})
    
@app.route("/user_department",methods=["POST"])
def add_user_department():
    data = request.get_json()
    user_id = data.get("user_id")
    user_department = data.get("user_dept")

    db,cursor = connector()
    cursor.execute("select * from user where id=%s",(user_id,))
    user = cursor.fetchone()
    cursor.close()
    db.close()
    
    if not user:
        return jsonify({"error": "User not found"})
    
    db,cursor = connector()
    cursor.execute("select * from department where id=%s",(user_department,))
    department = cursor.fetchone()
    cursor.close()
    db.close()
    if not department:
        return jsonify({"error": "department not found"}) 

    db,cursor = connector()
    cursor.execute("insert into user_department (user_id,department_id) values (%s,%s)",(user_id,user_department))
    db.commit()
    cursor.close()
    db.close()
    return jsonify({"message":"successfully added"})





if __name__ == "__main__":
    app.run(debug=True)



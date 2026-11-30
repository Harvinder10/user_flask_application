from flask import Flask 
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from dotenv import load_dotenv
import os
load_dotenv()

app = Flask(__name__)

username = os.getenv("DB_USERNAME")
password = os.getenv("DB_PASSWORD")
host = os.getenv("DB_HOST")
port = os.getenv("DB_PORT")
database = os.getenv("DB_NAME")



app.config["SQLALCHEMY_DATABASE_URI"] = f"mysql+pymysql://{username}:{password}@{host}:{port}/{database}"
db = SQLAlchemy(app)
migrate = Migrate(app,db)


class User(db.Model):
    __tablename__ = "user"
    id = db.Column(db.Integer,primary_key=True,autoincrement=True)
    Fname = db.Column(db.String(50),nullable=False)
    Lname = db.Column(db.String(50),nullable=True)
    Email = db.Column(db.String(50),nullable=False,unique=True)
    dob = db.Column(db.Date,nullable=False)
    created_at = db.Column(db.DateTime,server_default=db.func.now())
    password = db.Column(db.String(255),nullable=False)

    departments = db.relationship("Department",secondary="user_department",back_populates="users")

class Contact(db.Model):
    __tablename__ = "contact"
    id = db.Column(db.Integer,primary_key=True,autoincrement=True)
    userid = db.Column(db.Integer,db.ForeignKey("user.id"),nullable=False)
    contact= db.Column(db.String(15),nullable=False)

class Department(db.Model):
    __tablename__ = "department"
    id = db.Column(db.Integer,primary_key=True,autoincrement=True)
    title = db.Column(db.String(50),nullable=False)
    description = db.Column(db.String(255),nullable=True)
    users = db.relationship("User",secondary="user_department",back_populates="departments")

user_department = db.Table("user_department",
    db.Column("user_id", db.Integer,
              db.ForeignKey("user.id"), primary_key=True),

    db.Column("department_id", db.Integer,
              db.ForeignKey("department.id"), primary_key=True)
)

if __name__ == "__main__":
    app.run(debug=True, port=5001)
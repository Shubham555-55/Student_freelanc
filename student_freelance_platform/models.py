from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    bio = db.Column(db.Text, default="")
    skills = db.Column(db.String(200), default="")
    profile_pic = db.Column(db.String(200), default="default.png")
    resume = db.Column(db.String(200), default="")
    rating = db.Column(db.Float, default=0)
    experience = db.Column(db.String(50), default="Beginner")
class Job(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    budget = db.Column(db.String(50), nullable=False)
    client_id = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(20), default="Open")  
    payment_status = db.Column(db.String(20), default="Pending")
    client_id = db.Column(db.Integer)
# Pending / Paid / Released
# Open / In Progress / Completed
class Application(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer)
    job_id = db.Column(db.Integer)

    status = db.Column(db.String(20), default="Pending")  
    # Pending / Accepted / Rejected

class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, nullable=False)
    receiver_id = db.Column(db.Integer, nullable=False)
    text = db.Column(db.Text, nullable=False)
class Portfolio(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100))
    link = db.Column(db.String(200))
    user_id = db.Column(db.Integer)
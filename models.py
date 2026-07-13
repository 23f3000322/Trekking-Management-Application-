from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Admin(db.Model):
    
    __tablename__ = 'admin'
    
    admin_id = db.Column(db.Integer , primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    admin_email = db.Column(db.String(100),unique=True , nullable=False)
    admin_password = db.Column(db.String(100), nullable=False)
    admin_name = db.Column(db.String(100), nullable=False)
    admin_phone = db.Column(db.String(100), unique=True , nullable=False)
    status = db.Column(db.String(100), nullable=False , default='active')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Staff(db.Model):
    
    __tablename__ = 'trek_staff'
    
    staff_id = db.Column(db.Integer , primary_key=True)
    staff_name = db.Column(db.String(100) , nullable=False)
    staff_email = db.Column(db.String(100), unique=True , nullable=False)
    staff_password = db.Column(db.String(100), nullable=False)
    staff_phone = db.Column(db.String(100), unique=True,  nullable=False)
    gender = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(100), nullable=False , default='pending')
    is_approved = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime , default=datetime.utcnow)
    
class User(db.Model):
    
    __tablename__ = 'users'
    
    user_id = db.Column(db.Integer , primary_key=True)
    user_name = db.Column(db.String(100) , nullable=False)
    user_email = db.Column(db.String(100) , unique=True , nullable=False)
    user_password = db.Column(db.String(100) , nullable=False)
    user_phone = db.Column(db.String(100) , unique=True , nullable=False)
    age = db.Column(db.Integer, nullable=False)
    gender = db.Column(db.String(50), nullable=False)
    created_at = db.Column(db.DateTime , default=datetime.utcnow)
    status = db.Column(db.String(100), nullable=False , default='active')
    
class Trek(db.Model):
    
    __tablename__ = 'trek_details'
    
    trek_id = db.Column(db.Integer, primary_key=True)
    trek_name = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(100),nullable=False)
    difficulty = db.Column(db.String(100), nullable=False)
    duration = db.Column(db.Integer, nullable=False)
    available_slots = db.Column(db.Integer, nullable=False)
    trek_description = db.Column(db.String(150), nullable=False)
    start_date = db.Column(db.DateTime , nullable=False)
    end_date = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(100), nullable=False , default='active')
    staff_id = db.Column(db.Integer, db.ForeignKey("trek_staff.staff_id"))
    staff = db.relationship('Staff', backref='treks')
    created_at = db.Column(db.DateTime , default=datetime.utcnow)
    
class Booking(db.Model):
    
    __tablename__ = 'booking'
    
    booking_id = db.Column(db.Integer , primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.user_id"))
    trek_id = db.Column(db.Integer, db.ForeignKey("trek_details.trek_id"))
    booking_date = db.Column(db.DateTime , nullable=False , default=datetime.utcnow)
    booking_status = db.Column(db.String(50), nullable=False)
    
    user = db.relationship('User', backref='bookings')
    trek = db.relationship('Trek', backref='bookings')
    

    
    
    
    
    
    
    
    
    
    
    

    
    
    
    
    
    
    
    
    
    
    
    
    
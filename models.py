from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = 'user'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), default='teacher')  # 'admin' or 'teacher'
    full_name = db.Column(db.String(100))
    employee_id = db.Column(db.String(50), unique=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    students = db.relationship('Student', backref='teacher', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<User {self.username}>'

class Student(db.Model):
    __tablename__ = 'student'
    
    id = db.Column(db.Integer, primary_key=True)
    teacher_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # Student Info
    name = db.Column(db.String(100), nullable=False)
    gender = db.Column(db.String(10), nullable=False)
    student_class = db.Column(db.String(50), nullable=False)
    term = db.Column(db.String(20), nullable=False)
    academic_year = db.Column(db.String(20), nullable=False)
    vacation_date = db.Column(db.String(20), nullable=False)
    next_term_date = db.Column(db.String(20), nullable=False)
    
    # Attendance & Behavior
    attendance_present = db.Column(db.Integer, default=0)
    attendance_total = db.Column(db.Integer, default=0)
    attitude = db.Column(db.Text, default='')
    weakness = db.Column(db.Text, default='')
    
    # Teacher's Remarks
    overall_remark = db.Column(db.String(100), default='')
    teacher_name = db.Column(db.String(100), default='')
    teacher_contact = db.Column(db.String(20), default='')
    signature = db.Column(db.String(100), default='(sign after print)')
    
    # Fees
    current_fees = db.Column(db.Float, default=0.0)
    next_term_fees = db.Column(db.Float, default=0.0)
    graduation_levy = db.Column(db.Float, default=0.0)
    total_fees = db.Column(db.Float, default=0.0)
    feeding_fees = db.Column(db.Float, default=0.0)
    islamic_fees = db.Column(db.Float, default=0.0)
    
    # Results
    average_score = db.Column(db.Float, default=0.0)
    overall_position = db.Column(db.String(10), default='1ST')
    
    # Meta
    school_logo = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    subjects = db.relationship('Subject', backref='student', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Student {self.name}>'

class Subject(db.Model):
    __tablename__ = 'subject'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    
    name = db.Column(db.String(100), nullable=False)
    class_score = db.Column(db.Float, default=0.0)
    mid_sem = db.Column(db.Float, default=0.0)
    exam_score = db.Column(db.Float, default=0.0)
    exam_total = db.Column(db.Float, default=0.0)
    total_score = db.Column(db.Float, default=0.0)
    position = db.Column(db.String(10), default='1st')
    remarks = db.Column(db.String(20), default='Excellent')
    
    def __repr__(self):
        return f'<Subject {self.name}>'
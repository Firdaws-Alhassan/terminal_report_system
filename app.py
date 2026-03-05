from flask import Flask, render_template, redirect, url_for, request, flash, session, send_file
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from functools import wraps
import os
from datetime import datetime

from config import Config
from models import db, User, Student, Subject
from utils import calculate_exam_total, calculate_remarks, generate_pdf_report

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# Ensure upload folders exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def teacher_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            return redirect(url_for('login'))
        if current_user.role not in ['teacher', 'admin']:
            flash('Access denied. Teachers only.', 'danger')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('Admin access only.', 'danger')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

def check_report_owner(student_id):
    student = Student.query.get_or_404(student_id)
    if current_user.role != 'admin' and student.teacher_id != current_user.id:
        flash('You do not have permission to access this report.', 'danger')
        return None
    return student

@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    if current_user.role == 'admin':
        students = Student.query.order_by(Student.created_at.desc()).limit(10).all()
        total_students = Student.query.count()
        total_teachers = User.query.filter_by(role='teacher').count()
    else:
        students = Student.query.filter_by(teacher_id=current_user.id)\
                               .order_by(Student.created_at.desc()).limit(10).all()
        total_students = Student.query.filter_by(teacher_id=current_user.id).count()
        total_teachers = 0
    
    return render_template('dashboard.html', 
                         students=students, 
                         total_students=total_students,
                         total_teachers=total_teachers)

@app.route('/create_report', methods=['GET', 'POST'])
@login_required
@teacher_required
def create_report():
    if request.method == 'POST':
        # Handle logo upload
        logo_filename = None
        if 'school_logo' in request.files:
            file = request.files['school_logo']
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                # Save in teacher-specific folder
                teacher_folder = os.path.join(app.config['UPLOAD_FOLDER'], str(current_user.id))
                os.makedirs(teacher_folder, exist_ok=True)
                file.save(os.path.join(teacher_folder, filename))
                logo_filename = f'uploads/{current_user.id}/{filename}'
        
        # Calculate total fees
        current_fees = float(request.form.get('current_fees', 0))
        next_term_fees = float(request.form.get('next_term_fees', 0))
        graduation_levy = float(request.form.get('graduation_levy', 0))
        total_fees = current_fees + next_term_fees + graduation_levy
        
        # Create student record
        student = Student(
            teacher_id=current_user.id,
            name=request.form.get('student_name'),
            gender=request.form.get('gender'),
            student_class=request.form.get('class'),
            term=request.form.get('term'),
            academic_year=request.form.get('academic_year'),
            vacation_date=request.form.get('vacation_date'),
            next_term_date=request.form.get('next_term_date'),
            attendance_present=int(request.form.get('attendance_present', 0)),
            attendance_total=int(request.form.get('attendance_total', 0)),
            attitude=request.form.get('attitude'),
            weakness=request.form.get('weakness'),
            overall_remark=request.form.get('overall_remark'),
            teacher_name=request.form.get('teacher_name'),
            teacher_contact=request.form.get('teacher_contact'),
            signature=request.form.get('signature', '(sign after print)'),
            current_fees=current_fees,
            next_term_fees=next_term_fees,
            graduation_levy=graduation_levy,
            total_fees=total_fees,
            feeding_fees=float(request.form.get('feeding_fees', 0)),
            islamic_fees=float(request.form.get('islamic_fees', 0)),
            school_logo=logo_filename
        )
        
        db.session.add(student)
        db.session.flush()
        
        # Process subjects
        subject_names = request.form.getlist('subject_name[]')
        class_scores = request.form.getlist('class_score[]')
        mid_sems = request.form.getlist('mid_sem[]')
        exam_scores = request.form.getlist('exam_score[]')
        positions = request.form.getlist('position[]')
        
        total_scores_sum = 0
        subject_count = 0
        
        for i in range(len(subject_names)):
            if subject_names[i] and subject_names[i].strip():
                class_score = float(class_scores[i]) if class_scores[i] else 0
                mid_sem = float(mid_sems[i]) if mid_sems[i] else 0
                exam_score = float(exam_scores[i]) if exam_scores[i] else 0
                
                exam_total = calculate_exam_total(mid_sem, exam_score)
                total_score = class_score + exam_total
                remarks = calculate_remarks(total_score)
                
                subject = Subject(
                    student_id=student.id,
                    name=subject_names[i],
                    class_score=class_score,
                    mid_sem=mid_sem,
                    exam_score=exam_score,
                    exam_total=exam_total,
                    total_score=total_score,
                    position=positions[i] if i < len(positions) else '1st',
                    remarks=remarks
                )
                db.session.add(subject)
                
                total_scores_sum += total_score
                subject_count += 1
        
        # Calculate average score
        if subject_count > 0:
            student.average_score = round(total_scores_sum / subject_count, 2)
        
        db.session.commit()
        flash('Report created successfully!', 'success')
        return redirect(url_for('view_report', student_id=student.id))
    
    return render_template('create_report.html')

@app.route('/view_report/<int:student_id>')
@login_required
def view_report(student_id):
    student = check_report_owner(student_id)
    if not student:
        return redirect(url_for('dashboard'))
    
    subjects = Subject.query.filter_by(student_id=student_id).all()
    return render_template('view_report.html', student=student, subjects=subjects)

@app.route('/reports_list')
@login_required
def reports_list():
    if current_user.role == 'admin':
        students = Student.query.order_by(Student.created_at.desc()).all()
    else:
        students = Student.query.filter_by(teacher_id=current_user.id)\
                               .order_by(Student.created_at.desc()).all()
    return render_template('reports_list.html', students=students)

@app.route('/download_pdf/<int:student_id>')
@login_required
def download_pdf(student_id):
    student = check_report_owner(student_id)
    if not student:
        return redirect(url_for('dashboard'))
    
    subjects = Subject.query.filter_by(student_id=student_id).all()
    
    pdf_buffer = generate_pdf_report(student, subjects)
    
    filename = f"report_{student.name.replace(' ', '_')}_{student.id}.pdf"
    
    return send_file(
        pdf_buffer,
        as_attachment=True,
        download_name=filename,
        mimetype='application/pdf'
    )

@app.route('/edit_report/<int:student_id>', methods=['GET', 'POST'])
@login_required
def edit_report(student_id):
    student = check_report_owner(student_id)
    if not student:
        return redirect(url_for('dashboard'))
    
    subjects = Subject.query.filter_by(student_id=student_id).all()
    
    if request.method == 'POST':
        # Update student info
        student.name = request.form.get('student_name')
        student.gender = request.form.get('gender')
        student.student_class = request.form.get('class')
        student.term = request.form.get('term')
        student.academic_year = request.form.get('academic_year')
        student.vacation_date = request.form.get('vacation_date')
        student.next_term_date = request.form.get('next_term_date')
        student.attendance_present = int(request.form.get('attendance_present', 0))
        student.attendance_total = int(request.form.get('attendance_total', 0))
        student.attitude = request.form.get('attitude')
        student.weakness = request.form.get('weakness')
        student.overall_remark = request.form.get('overall_remark')
        student.teacher_name = request.form.get('teacher_name')
        student.teacher_contact = request.form.get('teacher_contact')
        
        # Update fees
        student.current_fees = float(request.form.get('current_fees', 0))
        student.next_term_fees = float(request.form.get('next_term_fees', 0))
        student.graduation_levy = float(request.form.get('graduation_levy', 0))
        student.total_fees = student.current_fees + student.next_term_fees + student.graduation_levy
        student.feeding_fees = float(request.form.get('feeding_fees', 0))
        student.islamic_fees = float(request.form.get('islamic_fees', 0))
        
        # Handle logo upload
        if 'school_logo' in request.files:
            file = request.files['school_logo']
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                teacher_folder = os.path.join(app.config['UPLOAD_FOLDER'], str(current_user.id))
                os.makedirs(teacher_folder, exist_ok=True)
                file.save(os.path.join(teacher_folder, filename))
                student.school_logo = f'uploads/{current_user.id}/{filename}'
        
        # Delete existing subjects
        Subject.query.filter_by(student_id=student_id).delete()
        
        # Process new subjects
        subject_names = request.form.getlist('subject_name[]')
        class_scores = request.form.getlist('class_score[]')
        mid_sems = request.form.getlist('mid_sem[]')
        exam_scores = request.form.getlist('exam_score[]')
        positions = request.form.getlist('position[]')
        
        total_scores_sum = 0
        subject_count = 0
        
        for i in range(len(subject_names)):
            if subject_names[i] and subject_names[i].strip():
                class_score = float(class_scores[i]) if class_scores[i] else 0
                mid_sem = float(mid_sems[i]) if mid_sems[i] else 0
                exam_score = float(exam_scores[i]) if exam_scores[i] else 0
                
                exam_total = calculate_exam_total(mid_sem, exam_score)
                total_score = class_score + exam_total
                remarks = calculate_remarks(total_score)
                
                subject = Subject(
                    student_id=student_id,
                    name=subject_names[i],
                    class_score=class_score,
                    mid_sem=mid_sem,
                    exam_score=exam_score,
                    exam_total=exam_total,
                    total_score=total_score,
                    position=positions[i] if i < len(positions) else '1st',
                    remarks=remarks
                )
                db.session.add(subject)
                
                total_scores_sum += total_score
                subject_count += 1
        
        if subject_count > 0:
            student.average_score = round(total_scores_sum / subject_count, 2)
        
        db.session.commit()
        flash('Report updated successfully!', 'success')
        return redirect(url_for('view_report', student_id=student_id))
    
    return render_template('edit_report.html', student=student, subjects=subjects)

@app.route('/delete_report/<int:student_id>')
@login_required
def delete_report(student_id):
    student = check_report_owner(student_id)
    if not student:
        return redirect(url_for('dashboard'))
    
    Subject.query.filter_by(student_id=student_id).delete()
    db.session.delete(student)
    db.session.commit()
    flash('Report deleted successfully!', 'success')
    return redirect(url_for('reports_list'))

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        current_user.full_name = request.form.get('full_name')
        current_user.employee_id = request.form.get('employee_id')
        db.session.commit()
        flash('Profile updated successfully!', 'success')
    return render_template('profile.html', user=current_user)

@app.route('/change_password', methods=['POST'])
@login_required
def change_password():
    old_password = request.form.get('old_password')
    new_password = request.form.get('new_password')
    
    if check_password_hash(current_user.password_hash, old_password):
        current_user.password_hash = generate_password_hash(new_password)
        db.session.commit()
        flash('Password changed successfully!', 'success')
    else:
        flash('Current password is incorrect', 'danger')
    
    return redirect(url_for('profile'))

# Admin routes
@app.route('/admin/teachers')
@login_required
@admin_required
def list_teachers():
    teachers = User.query.filter_by(role='teacher').all()
    for teacher in teachers:
        teacher.student_count = Student.query.filter_by(teacher_id=teacher.id).count()
    return render_template('admin/teachers.html', teachers=teachers)

@app.route('/admin/create_teacher', methods=['GET', 'POST'])
@login_required
@admin_required
def create_teacher():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        full_name = request.form.get('full_name')
        employee_id = request.form.get('employee_id')
        
        # Check if exists
        existing = User.query.filter(
            (User.username == username) | (User.employee_id == employee_id)
        ).first()
        
        if existing:
            flash('Username or Employee ID already exists', 'danger')
        else:
            teacher = User(
                username=username,
                password_hash=generate_password_hash(password),
                role='teacher',
                full_name=full_name,
                employee_id=employee_id
            )
            db.session.add(teacher)
            db.session.commit()
            
            # Create teacher's upload folder
            os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], str(teacher.id)), exist_ok=True)
            
            flash('Teacher account created successfully!', 'success')
    
    teachers = User.query.filter_by(role='teacher').all()
    return render_template('admin/create_teacher.html', teachers=teachers)

@app.route('/admin/delete_teacher/<int:teacher_id>')
@login_required
@admin_required
def delete_teacher(teacher_id):
    teacher = User.query.get_or_404(teacher_id)
    if teacher.role == 'teacher':
        db.session.delete(teacher)
        db.session.commit()
        flash('Teacher deleted successfully!', 'success')
    return redirect(url_for('list_teachers'))

@app.route('/admin/all_reports')
@login_required
@admin_required
def all_reports():
    students = Student.query.order_by(Student.created_at.desc()).all()
    return render_template('admin/all_reports.html', students=students)

@app.route('/admin/settings')
@login_required
@admin_required
def settings():
    return render_template('admin/settings.html')

@app.route('/create_admin')
def create_admin():
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(
            username='admin',
            password_hash=generate_password_hash('admin123'),
            role='admin',
            full_name='System Administrator',
            employee_id='ADMIN001'
        )
        db.session.add(admin)
        db.session.commit()
        
        # Create admin upload folder
        os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], str(admin.id)), exist_ok=True)
        
        return "Admin user created! Username: admin, Password: admin123"
    return "Admin user already exists"

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
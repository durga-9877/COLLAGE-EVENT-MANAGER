from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.secret_key = 'your_secret_key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///events.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class Event(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    date = db.Column(db.String(50), nullable=False)
    location = db.Column(db.String(100), nullable=False)

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    course = db.Column(db.String(100), nullable=False)
    year = db.Column(db.String(20), nullable=False)
    password = db.Column(db.String(100), nullable=False)

@app.route('/')
def student_portal():
    events = Event.query.all()
    students = Student.query.all()
    return render_template('student.html', events=events, students=students)

@app.route('/student-registration', methods=['POST'])
def student_registration():
    full_name = request.form.get('full_name')
    email = request.form.get('email')
    password = request.form.get('password')
    course = request.form.get('course')
    year = request.form.get('year')
    student = Student(full_name=full_name, email=email, password=password, course=course, year=year)
    db.session.add(student)
    db.session.commit()
    # Debug print
    print('Total students in DB:', Student.query.count())
    flash('Registered successfully!')
    return redirect(url_for('student_portal'))

@app.route('/admin-login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        if email == 'admin@example.com' and password == 'admin123':
            session['admin_logged_in'] = True
            flash('Admin login successful!')
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid admin credentials')
            return redirect(url_for('admin_login'))
    return '''
    <form method="POST" style="max-width:400px;margin:40px auto;padding:30px;background:#fff;border-radius:8px;box-shadow:0 0 10px #ccc;">
        <h2 style="color:#800000;text-align:center;">Admin Login</h2>
        <div class="mb-3">
            <label for="email" class="form-label">Email</label>
            <input type="email" class="form-control" id="email" name="email" required>
        </div>
        <div class="mb-3">
            <label for="password" class="form-label">Password</label>
            <input type="password" class="form-control" id="password" name="password" required>
        </div>
        <button type="submit" class="btn" style="background-color:#800000;color:#fff;width:100%;">Login</button>
    </form>
    '''

@app.route('/admin-dashboard', methods=['GET', 'POST'])
def admin_dashboard():
    if not session.get('admin_logged_in'):
        flash('Please log in as admin to access the admin dashboard.')
        return redirect(url_for('admin_login'))
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        date = request.form.get('date')
        location = request.form.get('location')
        event = Event(title=title, description=description, date=date, location=location)
        db.session.add(event)
        db.session.commit()
        flash('Event created successfully!')
    events = Event.query.all()
    return render_template('admin_dashboard.html', events=events)

@app.route('/admin-logout')
def admin_logout():
    session.pop('admin_logged_in', None)
    flash('Logged out successfully!')
    return redirect(url_for('admin_login'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5001) 
from flask import Flask, render_template, request, redirect, session, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from models import db, User, Job, Application, Message, Portfolio
from config import Config
import os
import razorpay

# ---------------- APP INIT ----------------
app = Flask(__name__)
app.config.from_object(Config)

UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

db.init_app(app)

# ---------------- RAZORPAY ----------------
RAZORPAY_KEY_ID = "rzp_test_SXlOZKPuH6zdIS"
RAZORPAY_SECRET = "bGflWSKsUcO2MHmsqlmgg5ZY"

client = razorpay.Client(auth=(RAZORPAY_KEY_ID, RAZORPAY_SECRET))

# ---------------- CREATE DB ----------------
with app.app_context():
    db.create_all()

# ---------------- HOME ----------------
@app.route('/')
def home():
    jobs = Job.query.all()
    return render_template('index.html', jobs=jobs)

# ---------------- REGISTER ----------------
@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':

        existing_user = User.query.filter_by(email=request.form['email']).first()
        if existing_user:
            return "⚠️ Email already exists!"

        hashed_password = generate_password_hash(request.form['password'])

        user = User(
            username=request.form['username'],
            email=request.form['email'],
            password=hashed_password,
            role=request.form['role']
        )

        db.session.add(user)
        db.session.commit()

        return redirect('/login')

    return render_template('register.html')

# ---------------- LOGIN ----------------
@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':

        user = User.query.filter_by(email=request.form['email']).first()

        if user and check_password_hash(user.password, request.form['password']):
            session['user_id'] = user.id
            session['role'] = user.role

            if user.role == 'client':
                return redirect('/dashboard_client')
            else:
                return redirect('/dashboard_student')

        return "❌ Invalid credentials"

    return render_template('login.html')

# ---------------- LOGOUT ----------------
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

# ---------------- STUDENT DASHBOARD ----------------
@app.route('/dashboard_student')
def dashboard_student():
    if 'user_id' not in session:
        return redirect('/login')

    jobs = Job.query.all()
    my_apps = Application.query.filter_by(user_id=session['user_id']).all()

    return render_template('dashboard_student.html', jobs=jobs, my_apps=my_apps)

# ---------------- CLIENT DASHBOARD ----------------
@app.route('/dashboard_client')
def dashboard_client():
    if 'user_id' not in session:
        return redirect('/login')

    user = User.query.get(session['user_id'])
    jobs = Job.query.filter_by(client_id=session['user_id']).all()

    return render_template('dashboard_client.html', user=user, jobs=jobs)

# ---------------- POST JOB ----------------
@app.route('/post_job', methods=['GET','POST'])
def post_job():
    if 'user_id' not in session:
        return redirect('/login')

    if request.method == 'POST':
        job = Job(
            title=request.form['title'],
            description=request.form['description'],
            budget=request.form['budget'],
            client_id=session['user_id']
        )
        db.session.add(job)
        db.session.commit()
        return redirect('/dashboard_client')

    return render_template('post_job.html')

# ---------------- APPLY ----------------
@app.route('/apply/<int:job_id>')
def apply(job_id):
    if 'user_id' not in session:
        return redirect('/login')

    existing = Application.query.filter_by(user_id=session['user_id'], job_id=job_id).first()
    if existing:
        return "⚠️ Already applied!"

    app_entry = Application(user_id=session['user_id'], job_id=job_id)
    db.session.add(app_entry)
    db.session.commit()

    return redirect('/dashboard_student')

# ---------------- ACCEPT / REJECT ----------------
@app.route('/accept/<int:app_id>')
def accept(app_id):
    app_entry = Application.query.get(app_id)
    app_entry.status = "Accepted"

    job = Job.query.get(app_entry.job_id)
    job.status = "In Progress"

    db.session.commit()
    return redirect(f"/applications/{app_entry.job_id}")

@app.route('/reject/<int:app_id>')
def reject(app_id):
    app_entry = Application.query.get(app_id)
    app_entry.status = "Rejected"

    db.session.commit()
    return redirect(f"/applications/{app_entry.job_id}")

# ---------------- PROFILE ----------------
@app.route('/profile', methods=['GET','POST'])
def profile():
    if 'user_id' not in session:
        return redirect('/login')

    user = User.query.get(session['user_id'])

    if request.method == 'POST':
        user.bio = request.form['bio']
        user.skills = request.form['skills']

        file = request.files.get('profile_pic')
        if file:
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            user.profile_pic = filename

        db.session.commit()

    portfolios = Portfolio.query.filter_by(user_id=user.id).all()

    return render_template('profile.html', user=user, portfolios=portfolios)

# ---------------- CHAT ----------------
@app.route('/chat/<int:user_id>', methods=['GET','POST'])
def chat(user_id):
    if 'user_id' not in session:
        return redirect('/login')

    if request.method == 'POST':
        msg = Message(
            sender_id=session['user_id'],
            receiver_id=user_id,
            text=request.form['message']
        )
        db.session.add(msg)
        db.session.commit()

    messages = Message.query.filter(
        ((Message.sender_id == session['user_id']) & (Message.receiver_id == user_id)) |
        ((Message.sender_id == user_id) & (Message.receiver_id == session['user_id']))
    ).all()

    return render_template('chat.html', messages=messages, user_id=user_id)

# ---------------- PAYMENT ----------------
@app.route('/pay/<int:job_id>')
def pay(job_id):
    job = Job.query.get(job_id)

    amount = int(job.budget) * 100

    order = client.order.create({
        "amount": amount,
        "currency": "INR",
        "payment_capture": 1
    })

    return render_template("payment.html", order=order, key=RAZORPAY_KEY_ID, job=job)

@app.route('/payment_success/<int:job_id>')
def payment_success(job_id):
    job = Job.query.get(job_id)
    job.payment_status = "Paid"

    db.session.commit()

    return redirect('/dashboard_client')

# ---------------- COMPLETE ----------------
@app.route('/complete/<int:job_id>')
def complete(job_id):
    job = Job.query.get(job_id)

    job.status = "Completed"
    job.payment_status = "Released"

    db.session.commit()

    return redirect('/dashboard_client')

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)
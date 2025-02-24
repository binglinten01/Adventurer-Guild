from Website import app, bcrypt
from flask import render_template, redirect, url_for, flash, jsonify, request
from flask_login import LoginManager, login_user, current_user, logout_user, login_required
from .database.database_creater import session, User, LoginForm, RegisterForm
from .database.JobDB_Creater import JobRequest, DATABASE_URL, Session

# from Website.models import

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login_page'

@login_manager.user_loader
def load_user(user_id):
    return session.query(User).get(int(user_id))

@app.route('/home')
@login_required
def home_page():
    return render_template('index.html')

@app.route('/about')
def about_page():
    return render_template('about.html')

@app.route('/')
@app.route('/welcome')
def welcome_page():
    return render_template('welcome.html')

@app.route('/login', methods=['GET', 'POST'])
def login_page():
    form = LoginForm()
    if form.validate_on_submit():
        user = session.query(User).filter_by(username=form.username.data).first()
        if user and bcrypt.check_password_hash(user.password, form.password.data):
            login_user(user)
            return redirect(url_for('home_page'))
        else:
            flash("Incorrect Username or Password")
    return render_template('login.html', form=form)

@app.route('/register', methods=['GET', 'POST'])
def register_page():
    form = RegisterForm()

    if form.validate_on_submit():
        existing_user = session.query(User).filter_by(username=form.username.data).first()
        if existing_user:
            flash("Username already exists")
            return redirect(url_for('register_page'))

        existing_email = session.query(User).filter_by(email=form.email.data).first()
        if existing_email:
            flash("Email already exists")
            return redirect(url_for('register_page'))

        hashed_password = bcrypt.generate_password_hash(form.password.data)
        new_user = User(username=form.username.data, password=hashed_password, email=form.email.data)
        session.add(new_user)
        session.commit()
        return redirect(url_for('login_page'))

    return render_template('register.html', form=form)

@app.route('/logout')
def logout_page():
    return render_template('logout.html')

@app.route('/questgiver.html', methods=['POST'])
def submit_job():
    data = request.json
    session = Session()

    job = JobRequest(
        latitude=data['lat'],
        longitude=data['lon'],
        description=data['description'],
        completed="No"
    )

    session.add(job)
    session.commit()
    session.close()

    return jsonify({"message": "Job added successfully!"}), 200

@app.route('/get_jobs', methods=['GET'])
def get_jobs():
    session = Session()
    jobs = session.query(JobRequest).filter_by(completed="No").all()
    session.close()

    job_list = [{"id": job.id, "lat": job.latitude, "lon": job.longitude, "description": job.description} for job in jobs]

    return jsonify(job_list)

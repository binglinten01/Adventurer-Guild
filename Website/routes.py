from Website import app, bcrypt
from flask import render_template, redirect, url_for, flash, jsonify, request
from flask_login import LoginManager, login_user, current_user, logout_user, login_required
from .database.database_creater import session, User, LoginForm, RegisterForm, Quest, QuestProvideForm, session_quest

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
            flash("Incorrect Username or Password", "danger")
    return render_template('login.html', form=form)

@app.route('/register', methods=['GET', 'POST'])
def register_page():
    form = RegisterForm()
    
    if form.validate_on_submit():
        existing_user = session.query(User).filter_by(username=form.username.data).first()
        if existing_user:
            flash("Username already exists", "warning")
            return redirect(url_for('register_page'))

        existing_email = session.query(User).filter_by(email=form.email.data).first()
        if existing_email:
            flash("Email already exists", "warning")
            return redirect(url_for('register_page'))

        hashed_password = bcrypt.generate_password_hash(form.password.data).decode('utf-8')
        new_user = User(username=form.username.data, password=hashed_password, email=form.email.data)
        session.add(new_user)
        session.commit()
        flash("Account created successfully! Please log in.", "success")
        return redirect(url_for('login_page'))

    return render_template('register.html', form=form)

@app.route('/logout')
@login_required
def logout_page():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for('login_page'))

@app.route('/quest_giver', methods=['GET', 'POST'])
@login_required
def quest_give_page():
    form = QuestProvideForm()
    if form.validate_on_submit():
        new_quest = Quest(
            latitude=form.latitude.data,
            longitude=form.longitude.data,
            description=form.description.data
        )
        session_quest.add(new_quest)
        session_quest.commit()
        flash("Quest successfully added!", "success")
        return redirect(url_for('home_page'))
    return render_template('quest_giver.html', form=form)

@app.route('/get_quests')
@login_required
def get_quests():
    quests = session_quest.query(Quest).all()
    quest_list = [
        {"latitude": q.latitude, "longitude": q.longitude, "description": q.description}
        for q in quests
    ]
    return jsonify(quest_list)

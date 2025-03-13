from Website import app, bcrypt, api_key
from flask import render_template, redirect, url_for, flash, jsonify, request, session as flask_session
from flask_login import LoginManager, login_user, current_user, logout_user, login_required
from .database.database_creater import session, User, LoginForm, RegisterForm, Quest, QuestProvideForm, session_quest,SessionQuest
from itsdangerous import URLSafeTimedSerializer
import os
from Website.utils import send_verification_email, verify_email, generate_verification_token
from flask_mail import Mail
from dotenv import load_dotenv
import json
from authlib.integrations.flask_client import OAuth
from Website.api_key import GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET


load_dotenv()  # Ensure this is called to load environment variables


# Oath
oauth = OAuth(app)

google = oauth.register(
    name='google',
    client_id=GOOGLE_CLIENT_ID,
    client_secret=GOOGLE_CLIENT_SECRET,
    server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
    client_kwargs={'scope': 'openid email profile'}
)


app.config["MAIL_SERVER"] = "smtp.gmail.com"
app.config["MAIL_PORT"] = 587
app.config["MAIL_USE_TLS"] = True
app.config["MAIL_USERNAME"] = os.getenv("MAIL_USERNAME")  # Load from environment
app.config["MAIL_PASSWORD"] = os.getenv("MAIL_PASSWORD")
app.config["MAIL_DEFAULT_SENDER"] = os.getenv("MAIL_DEFAULT_SENDER", "default@example.com")

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login_page'
mail = Mail(app)

@login_manager.user_loader
def load_user(user_id):
    return session.query(User).get(int(user_id))

@app.route('/home')
@login_required
def home_page():
    session = SessionQuest()  # Create a new session because if don't may cause error
    try:
        quests = session.query(Quest).all()  # Query all quests
    finally:
        session.close()  # Ensure the session is closed after use
    return render_template('index.html', quests=quests)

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
            flash("Incorrect Username or Password", "error")
    return render_template('login.html', form=form)

@app.route('/register', methods=['GET', 'POST'])
def register_page():
    form = RegisterForm()
    if form.validate_on_submit():
        existing_user = session.query(User).filter_by(username=form.username.data).first()
        if existing_user:
            flash("Username already exists", "error")
            return redirect(url_for('register_page'))

        existing_email = session.query(User).filter_by(email=form.email.data).first()
        if existing_email:
            flash("Email already exists", "error")
            return redirect(url_for('register_page'))

        hashed_password = bcrypt.generate_password_hash(form.password.data).decode('utf-8')
        new_user = User(username=form.username.data, password=hashed_password, email=form.email.data)
        session.add(new_user)
        session.commit()
        token = generate_verification_token(new_user.email) 
        verification_url = url_for('verify_email', token=token, _external=True)
        send_verification_email(new_user.email, verification_url)
        flash("A verification email has been sent.")
        return redirect(url_for('login_page'))

    return render_template('register.html', form=form)

@app.route('/verify_email/<token>')
def verify_email(token):
    email = verify_email(token)
    if email:
        user = session.query(User).filter_by(email=email).first()
        if user:
            user.verified = True
            session.commit()
            flash("Email Verified!  You can now login.")
            return redirect(url_for('login_page'))
        
@app.route('/logout')
@login_required
def logout_page():
    logout_user()
    return redirect(url_for('login_page'))

# Google login route
@app.route('/login/google')
def google_login():
    try:
        redirect_uri = url_for('authorize_google', _external=True)
        return google.authorize_redirect(redirect_uri)
    except Exception as e:
        app.logger.error(f"Error during login: {str(e)}")
        return "Error during login", 500

# Google authorization callback
@app.route('/authorize/google')
def authorize_google():
    try:
        # Get OAuth token
        token = google.authorize_access_token()
        
        # Fetch user info from Google's API
        userinfo_endpoint = google.server_metadata.get("userinfo_endpoint", "https://www.googleapis.com/oauth2/v1/userinfo")
        resp = google.get(userinfo_endpoint)
        user_info = resp.json()

        # Extract user details
        username = user_info.get("name")
        email = user_info.get("email")
        profile_pic = user_info.get("picture")

        # Find user in the database
        user = session.query(User).filter_by(email=email).first()
        if not user:
            flash("User not found, please register first.", "error")
            return redirect(url_for('login_page'))

        # Log the user in
        login_user(user)

        # Store user session
        flask_session['user_info'] = {
            "username": username,
            "email": email,
            "profile_pic": profile_pic
        }
        flask_session['oauth_token'] = token

        return redirect(url_for('home_page'))
    
    except Exception as e:
        app.logger.error(f"Error during authorization: {str(e)}")
        return "Error during authorization", 500


@app.route('/quest_giver', methods=['GET', 'POST'])
@login_required
def quest_giver_page():
    form = QuestProvideForm()  # Create an instance of the form
    if form.validate_on_submit():
        new_quest = Quest(
            latitude=form.latitude.data,
            longitude=form.longitude.data,
            description=form.description.data,
            job_name = form.job_name.data,
            salary = form.salary.data
        )
        session_quest.add(new_quest)
        session_quest.commit()
    return render_template('quest_giver.html', form=form)  # Pass the form to the template

#miss spell longitude
@app.route('/get_quests')
@login_required
def get_quests():
    quests = session_quest.query(Quest).all()
    quest_data = [{
        'latitude': quest.latitude,
        'longitude': quest.longitude,
        'job_name': quest.job_name,
        'description': quest.description,
        'salary': quest.salary
    } for quest in quests]

    # Convert list of quests to a JSON string
    quest_json = json.dumps(quest_data)

    # Pass quest_json to the template
    return render_template('index.html', quests=quest_json)


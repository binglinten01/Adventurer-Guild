from Website import app, bcrypt, serializer
from flask import render_template, redirect, url_for, flash, request
from flask_login import LoginManager, login_user, current_user, logout_user, login_required
from Website.database.database_creater import session, User, LoginForm, RegisterForm, Quest, QuestProvideForm, session_quest, ForgotPasswordForm, ResetPasswordForm, ResetPasswordForm, SessionQuest
from itsdangerous import URLSafeTimedSerializer
import os
from Website.utils import send_verification_email, verify_email, generate_token, send_reset_email, verify_reset_email
from flask_mail import Mail
from dotenv import load_dotenv
from itsdangerous import BadSignature, SignatureExpired

load_dotenv()  # Ensure this is called to load environment variables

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

# # CSP (CONTENT SECURITY POLICY)
# @app.after_request
# def set_scp_header(response: Response):
#     csp = ("default-src 'self'; script-src 'self'; style-src 'self' https://unpkg.com https://fonts.googleapis.com; font-src 'self' https://unpkg.com https://fonts.gstatic.com; img-src 'self' data:; connect-src 'self' data:")
#     response.headers["Content-Security-Policy"] = csp
#     response.headers["X-Frame-Options"] = "DENY"
#     return response

@login_manager.user_loader
def load_user(user_id):
    return session.query(User).get(int(user_id))

@app.route('/favicon.ico')
def favicon():
    return redirect(url_for('static', filename='images/webicon.png'))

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
def decision_page():
    if current_user.is_authenticated:
        return redirect(url_for('home_page'))
    else:
        return redirect(url_for('welcome_page'))

@app.route('/welcome')
def welcome_page():
    if current_user.is_authenticated:
        return redirect(url_for('home_page'))
    else:
        return render_template('welcome.html')

@app.route('/login', methods=['GET', 'POST'])
def login_page():
    form = LoginForm()
    if form.validate_on_submit():
        user = session.query(User).filter_by(username=form.username.data).first()
        if user:
            if not user.is_verified:
                flash("Please verify your email before logging in.", "warning")
                return redirect(url_for('login_page'))
            if bcrypt.check_password_hash(user.password, form.password.data):
                login_user(user, remember=form.remember_password.data)
                return redirect(url_for('home_page'))
        flash("Incorrect Username or Password", "error")
    return render_template('login.html', form=form)

@app.route('/forgot_password', methods=['GET', 'POST'])
def forgot_password():
    form = ForgotPasswordForm()
    if form.validate_on_submit():
        email = form.email.data
        user = session.query(User).filter_by(email=email).first()
        if user:
            send_reset_email(user.email)
            flash("A password reset email has been sent.", "info")
        else:
            flash("Email not found.", "error")
    return render_template('forgot_password.html', form=form)

@app.route('/reset_password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    email = verify_reset_email(token)
    if not email:
        flash("Invalid or expired token!", "danger")
        return redirect(url_for("forgot_password"))

    form = ResetPasswordForm()
    if form.validate_on_submit():
        user = session.query(User).filter_by(email=email).first()
        if user and bcrypt.check_password_hash(user.password, form.old_password.data):
            user.password = bcrypt.generate_password_hash(form.new_password.data).decode('utf-8')
            session.commit()
            flash("Your password has been reset successfully!", "success")
            return redirect(url_for("login_page"))
        else:
            flash("Incorrect old password.", "error")
            return redirect(url_for("reset_password", token=token))

    return render_template('reset_password.html', form=form, token=token)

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

        token = generate_token(new_user.email)
        verification_url = url_for('verify_the_email', token=token, _external=True)
        send_verification_email(new_user.email, verification_url)
        flash("A verification email has been sent.")
        return redirect(url_for('login_page'))

    return render_template('register.html', form=form)

@app.route('/verify_the_email/<token>')
def verify_the_email(token):
    email = verify_email(token)

    if email:
        user = session.query(User).filter_by(email=email).first()
        if user:
            user.is_verified = True
            session.commit()
            flash("Email verified successfully!", "success")
            flash("You can now login.", "info")
            return redirect(url_for("login_page"))

    flash("Invalid or expired token!", "danger")
    return redirect(url_for("register_page"))


@app.route('/logout')
@login_required
def logout_page():
    logout_user()
    return redirect(url_for('login_page'))
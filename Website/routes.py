from Website import app, bcrypt, serializer
from flask import render_template, redirect, url_for, flash, request, Response
from flask_login import LoginManager, login_user, current_user, logout_user, login_required
from .database.database_creater import session, User, LoginForm, RegisterForm, ResetPasswordForm, ForgotPasswordForm
import os
from Website.utils import send_verification_email, verify_email, generate_token, send_reset_email, verify_reset_email
from flask_mail import Mail
from dotenv import load_dotenv
from itsdangerous import BadSignature, SignatureExpired
from datetime import datetime
from Website import socketio
from Website.database.database_creater import ChatMessage
from Website.iot import IoTManager, iot_manager
from flask import jsonify

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login_page'
mail = Mail(app)

@app.after_request
def set_scp_header(response: Response):
    csp = ("default-src 'self'; script-src 'self'; style-src 'self' https://unpkg.com https://fonts.googleapis.com; font-src 'self' https://unpkg.com https://fonts.gstatic.com; img-src 'self' data:; connect-src 'self' data:")
    response.headers["Content-Security-Policy"] = csp
    response.headers["X-Frame-Options"] = "DENY"
    return response

@login_manager.user_loader
def load_user(user_id):
    return session.query(User).get(int(user_id))

@app.route('/favicon.ico')
def favicon():
    return redirect(url_for('static', filename='images/webicon.png'))

@app.route('/home')
@login_required
def home_page():
    return render_template('base.html')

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
        if user:
            user.password = bcrypt.generate_password_hash(form.password.data)
            session.commit()
            flash("Your password has been reset successfully!", "success")
            return redirect(url_for("login_page"))
        else:
            flash("User not found.", "error")
            return redirect(url_for("forgot_password"))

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

        hashed_password = bcrypt.generate_password_hash(form.password.data)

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
            flash("Email verified successfully! You can now log in.", "success")
            return redirect(url_for("login_page"))

    flash("Invalid or expired token!", "danger")
    return redirect(url_for("register_page"))


@app.route('/logout')
@login_required
def logout_page():
    logout_user()
    return redirect(url_for('login_page'))

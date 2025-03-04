from Website import app, bcrypt, serializer
from flask import render_template, redirect, url_for, flash, request, Response
from flask_login import LoginManager, login_user, current_user, logout_user, login_required
from .database.database_creater import session, User, LoginForm, RegisterForm
import os
from Website.utils import send_verification_email, verify_email, generate_verification_token
from flask_mail import Mail
from dotenv import load_dotenv
from itsdangerous import BadSignature, SignatureExpired

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login_page'
mail = Mail(app)

@app.after_request
def set_scp_header(response: Response):
    response.headers["Content-Security-Policy"] = ("default-src 'self'; script-src 'self' 'strict-dynamic'; style-src 'self' https://unpkg.com https://fonts.googleapis.com; font-src 'self' https://fonts.gstatic.com; img-src 'self' data:; connect-src 'self' data:")
    return response

@login_manager.user_loader
def load_user(user_id):
    return session.query(User).get(int(user_id))

@app.route('/home')
@login_required
def home_page():
    return render_template('base.html')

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

        hashed_password = bcrypt.generate_password_hash(form.password.data)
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
    token_from_request = request.args.get('token')
    print(f"Generated token: {token}") # for debugging
    print(f"Received token: {token_from_request}") # This is None smh, leave it for debugging
    if SignatureExpired:
        flash("The token is expired. Please register again.")
        return redirect(url_for('register_page'))
    elif BadSignature:
        flash("Invalid token. Please register again.")
        return redirect(url_for('register_page'))
    else:
        user = session.query(User).filter_by(email=email).first()
        email = serializer.loads(token, max_age=10800)

        if email and user:
                user.verified = True
                session.commit()
                flash("Email Verified!  You can now login.")
                return redirect(url_for('login_page'))

@app.route('/logout')
@login_required
def logout_page():
    logout_user()
    return redirect(url_for('login_page'))

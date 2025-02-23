from Website import app, bcrypt
from flask import render_template, redirect, url_for
from flask_wtf import LoginForm, RegisterForm
from database import session, User
# from Website.models import

@app.route('/')
def home_page():
    return render_template('index.html')

@app.route('/about')
def about_page():
    return render_template('about.html')

@app.route('/welcome')
def welcome_page():
    return render_template('welcome.html')

@app.route('/login', methods=['GET', 'POST'])
def login_page():
    form = LoginForm()
    return render_template('login.html', form=form)

@app.route('/register', methods=['GET', 'POST'])
def register_page():
    form = RegisterForm()

    if form.validate_on_submit():
        hashed_password = bcrypt.generate_password_hash(form.password.data)
        new_user = User(username=form.username.data, password=hashed_password)
        session.add(new_user)
        session.commit()
        return redirect(url_for('login'))

    return render_template('register.html', form=form)

@app.route('/logout')
def logout_page():
    return render_template('logout.html')

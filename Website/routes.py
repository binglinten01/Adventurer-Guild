from Website import app
from flask import render_template
from flask_wtf import LoginForm, RegisterForm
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
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register_page():
    form = RegisterForm()
    return render_template('register.html')

@app.route('/logout')
def logout_page():
    return render_template('logout.html')

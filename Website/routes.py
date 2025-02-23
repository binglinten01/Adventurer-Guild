from Website import app
from flask import render_template
# from Website.models import

@app.route('/home')
def home_page():
    return render_template('index.html')

@app.route('/about')
def about_page():
    return render_template('about.html')

@app.route('/')
@app.route('/welcome')
def welcome_page():
    return render_template('welcome.html')

@app.route('/log-in')
def login_page():
    return render_template('log-in.html')

@app.route('/register')
def register_page():
    return render_template('register.html')

@app.route('/logout')
def logout_page():
    return render_template('logout.html')

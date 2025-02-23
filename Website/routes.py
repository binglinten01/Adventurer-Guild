from Website import app, bcrypt
from flask import render_template, redirect, url_for
from flask_login import login_manager, login_user, current_user, logout_user, require_login
from .database.database_creater import session, User, LoginForm, RegisterForm
# from Website.models import

login_manager = login_manager()
login_manager.init_app(app)
login_manager.login_view = 'login'

login_manager = login_manager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@app.route('/home')
@require_login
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
        user_object = session.query(User).filter_by(name=form.name.data).first()
        login_user(user_object)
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

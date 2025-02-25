from Website import app, bcrypt, socketio, request
from flask import render_template, redirect, url_for, flash
from flask_login import LoginManager, login_user, current_user, logout_user, login_required
from .database.database_creater import session, User, LoginForm, RegisterForm
from flask_socketio import emit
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
        return redirect(url_for('login_page'))

    return render_template('register.html', form=form)

@app.route('/logout')
def logout_page():
    logout_user()
    return render_template('login.html')

# In-memory storage for messages (TEMPORARY!  We'll add a database later)
messages = []

@app.route('/tavern')
def home():
    return render_template('home.html')

# --- SocketIO Event Handlers (The Heart of the Chat) ---

@socketio.on('connect')  # <-- When a client connects
def handle_connect():
    print('Client connected:', request.sid)  # Print the client's session ID
    emit('history', messages)  # Send the chat history to the client

@socketio.on('disconnect')  # <-- When a client disconnects
def handle_disconnect():
    print('Client disconnected:', request.sid)

@socketio.on('message')  # <-- When a client sends a message
def handle_message(data):
    print('Received message:', data)
    # --- Validate the message ---
    if 'username' in data and 'text' in data:
        new_message = {
            'username': data['username'],
            'text': data['text'],
            'timestamp': "Just now"  # A simple timestamp (improve later!)
        }
        messages.append(new_message)  # Add to our in-memory list
        emit('message', new_message, broadcast=True)  # Send to ALL clients
    else:
        print("Invalid Message")

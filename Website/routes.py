from Website import app, bcrypt, db, serializer, socketio
from flask import render_template, redirect, url_for, flash, jsonify, request, Response
from flask_login import LoginManager, login_user, current_user, logout_user, login_required
from .database.database_creater import session, User, LoginForm, RegisterForm, Quest, QuestProvideForm, session_quest
from itsdangerous import URLSafeTimedSerializer
import os
from Website.utils import send_verification_email, verify_email, generate_verification_token
from flask_mail import Mail
from dotenv import load_dotenv
from itsdangerous import BadSignature, SignatureExpired
from datetime import datetime
from Website.database.database_creater import ChatMessage
from Website.iot import IoTManager, iot_manager

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login_page'
mail = Mail(app)

@app.after_request
def set_scp_header(response: Response):
    csp = ("default-src 'self'; script-src 'self'; style-src 'self' https://unpkg.com https://cdnjs.cloudflare.com https://fonts.googleapis.com; font-src 'self' https://unpkg.com https://cdnjs.cloudf https://fonts.gstatic.com; img-src 'self' data:; connect-src 'self' data:")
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
@app.route('/welcome')
def welcome_page():
    return render_template('welcome.html')

@app.route('/login', methods=['GET', 'POST'])
def login_page():
    form = LoginForm()
    if form.validate_on_submit():
        user = db.session.query(User).filter_by(username=form.username.data).first()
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
        existing_user = db.session.query(User).filter_by(username=form.username.data).first()
        if existing_user:
            flash("Username already exists", "error")
            return redirect(url_for('register_page'))

        existing_email = session.session.query(User).filter_by(email=form.email.data).first()
        if existing_email:
            flash("Email already exists", "error")
            return redirect(url_for('register_page'))

        hashed_password = bcrypt.generate_password_hash(form.password.data).decode('utf-8')

        new_user = User(username=form.username.data, password=hashed_password, email=form.email.data)

        session.add(new_user)
        db.session.commit()

        token = generate_verification_token(new_user.email)
        verification_url = url_for('verify_the_email', token=token, _external=True)
        send_verification_email(new_user.email, verification_url)
        flash("A verification email has been sent.")
        return redirect(url_for('login_page'))

    return render_template('register.html', form=form)

@app.route('/verify_email/<token>')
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

@app.route('/chat')
def chat_page():
    # Get the most recent 50 messages
    messages = session.query(ChatMessage).order_by(ChatMessage.created_at.asc()).limit(50).all()
    return render_template('chat.html', messages=messages)

# Add this to make messages available on all pages with the floating chat
@app.context_processor
def inject_messages():
    """Make chat messages available to all templates."""
    if current_user.is_authenticated:
        messages = session.query(ChatMessage).order_by(ChatMessage.created_at.asc()).limit(20).all()
        return {'messages': messages}
    return {'messages': []}
# IoT Dashboard
@app.route('/dashboard')
@login_required
def dashboard_page():
    devices = iot_manager.get_all_devices()
    return render_template('dashboard.html', devices=devices)

# API routes for IoT devices
@app.route('/api/devices', methods=['GET'])
@login_required
def get_devices():
    return jsonify(iot_manager.get_all_devices())

@app.route('/api/devices/<device_id>', methods=['GET'])
@login_required
def get_device(device_id):
    device = iot_manager.get_device(device_id)
    if device:
        return jsonify(device.to_dict())
    return jsonify({"error": "Device not found"}), 404

@app.route('/api/devices/<device_id>/status', methods=['POST'])
@login_required
def update_device_status(device_id):
    data = request.json
    if not data or 'status' not in data:
        return jsonify({"error": "Missing status parameter"}), 400

    status = data['status']
    if status not in ['online', 'offline']:
        return jsonify({"error": "Status must be 'online' or 'offline'"}), 400

    success = iot_manager.update_device_status(device_id, status)
    if success:
        # Emit a socket event to notify clients
        socketio.emit('iot_status_change', {
            'device_id': device_id,
            'status': status
        })
        return jsonify({"success": True})
    return jsonify({"error": "Device not found"}), 404

# Socket.IO event handlers
@socketio.on('connect')
def handle_connect():
    print('Client connected')

    # Start the IoT simulation if it's not already running
    if not iot_manager.simulation_running:
        iot_manager.start_simulation(socketio)

@socketio.on('disconnect')
def handle_disconnect():
    print('Client disconnected')

@socketio.on('send_message')
def handle_send_message(data):
    if not current_user.is_authenticated:
        return

    timestamp = datetime.now().strftime('%H:%M:%S')

    # Create and save the message
    message = ChatMessage(
        user_id=current_user.id,
        username=data['username'],
        message=data['message'],
        timestamp=timestamp,
        created_at=datetime.utcnow()
    )
    session.add(message)
    session.commit()

    # Emit the message to all connected clients
    socketio.emit('receive_message', {
        'username': data['username'],
        'message': data['message'],
        'timestamp': timestamp
    })

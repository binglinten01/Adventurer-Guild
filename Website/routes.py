from Website import app, bcrypt, api_key, csrf
from flask import render_template, redirect, url_for, flash, jsonify, request, session as flask_session
from flask_login import LoginManager, login_user, current_user, logout_user, login_required
from Website.database.database_creater import session, User, LoginForm, RegisterForm, Quest, QuestProvideForm, session_quest, ForgotPasswordForm, ResetPasswordForm, ResetPasswordForm, SessionQuest, TwoFAForm,AvatarUploadForm, ProfileForm, SecurityForm 
from itsdangerous import URLSafeTimedSerializer
import os
from Website.utils import send_verification_email, verify_email, generate_token, send_reset_email, verify_reset_email, send_2fa_email
from flask_mail import Mail
from dotenv import load_dotenv
from itsdangerous import BadSignature, SignatureExpired
from datetime import datetime
from Website import socketio
from Website.database.database_creater import ChatMessage
from Website.iot import IoTManager, iot_manager
from flask import jsonify
import json
from authlib.integrations.flask_client import OAuth
from Website.api_key import GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET
from random import randint
from time import time

load_dotenv()  # Ensure this is called to load environment variables


# Oath
oauth = OAuth(app)

google = oauth.register(
    name='google',
    client_id=GOOGLE_CLIENT_ID,
    client_secret=GOOGLE_CLIENT_SECRET,
    access_token_url='https://oauth2.googleapis.com/token',
    authorize_url='https://accounts.google.com/o/oauth2/auth',
    server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
    client_kwargs={'scope': 'openid email profile'}
)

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

@app.route('/dashboard')
@login_required
def dashboard_page():
    local_session = SessionQuest()  # Create a new session to avoid conflicts   
    try:
        # Fetch all quests
        quests = local_session.query(Quest).all()
        quest_data = [{
            'id': quest.id,
            'latitude': quest.latitude,
            'longitude': quest.longitude,
            'job_name': quest.job_name,
            'description': quest.description,
            'salary': quest.salary,
            'created_by': quest.created_by,
        } for quest in quests]
        
        # Convert list of quests to a JSON string
        quest_json = json.dumps(quest_data)
    finally:
        local_session.close()  # Ensure the session is closed after use
    
    balance = current_user.balance
    earned = current_user.earned
    quests_completed = current_user.quests_completed
    quests_created = current_user.quests_created
    user = current_user.username
    quests_accepted = current_user.quests_accepted
    return render_template('dashboard.html', quests_accepted=quests_accepted, quests=quest_json, balance=balance, earned=earned, quests_completed=quests_completed, quests_created=quests_created, user=user)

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
        if user:
            if not user.is_verified:
                flash("Please verify your email before logging in.", "warning")
                return redirect(url_for('login_page'))
            if bcrypt.check_password_hash(user.password, form.password.data):
                if user.two_fa_auth:
                    login_user(user, remember=form.remember_password.data)
                    return redirect(url_for('two_fa_auth_page'))
                login_user(user, remember=form.remember_password.data)
                return redirect(url_for('dashboard_page'))
        flash("Incorrect Username or Password", "danger")
    return render_template('login.html', form=form)

@app.route('/2fa_auth', methods=['GET', 'POST'])
def two_fa_auth_page():
    form = TwoFAForm()
    
    if request.method == 'GET':
        code = str(randint(100000, 999999))
        flask_session['2fa_code'] = code
        flask_session['2fa_code_time'] = time()
        send_2fa_email(current_user.email, code)
        flash("A 2FA code has been sent to your email.", "info")
        
    if form.validate_on_submit():
        entered_code = form.otp.data
        stored_code = flask_session.get('2fa_code')
        code_time = flask_session.get('2fa_code_time')
        
        if time() - code_time > 300:  # 5 minutes expiration
            flash("2FA code expired. Please request a new one.", "info")
            return redirect(url_for('two_fa_auth_page'))
        
        if entered_code == flask_session.get('2fa_code'):
            flask_session.pop('2fa_code', None)  # Remove the code afer use
            return redirect(url_for('dashboard_page'))
        else:
            flash("Invalid 2FA code. Please try again.", "danger")
    return render_template('2fa_auth.html', form=form)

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
            flash("Email not found.", "danger")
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
            flash("User not found.", "danger")
            return redirect(url_for("forgot_password"))

    return render_template('reset_password.html', form=form, token=token)

@app.route('/register', methods=['GET', 'POST'])
def register_page():
    form = RegisterForm()
    if form.validate_on_submit():
        existing_user = session.query(User).filter_by(username=form.username.data).first()
        if existing_user:
            flash("Username already exists", "warning")
            return redirect(url_for('register_page'))

        existing_email = session.query(User).filter_by(email=form.email.data).first()
        if existing_email:
            flash("Email already exists", "danger")
            return redirect(url_for('register_page'))

        hashed_password = bcrypt.generate_password_hash(form.password.data).decode('utf-8')
        new_user = User(username=form.username.data, password=hashed_password, email=form.email.data)

        session.add(new_user)

        token = generate_token(new_user.email)
        verification_url = url_for('verify_the_email', token=token, _external=True)
        send_verification_email(new_user.email, verification_url)
        flash("A verification email has been sent.", "info")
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
    # Clear the session
    flask_session.clear()
    logout_user()
    
    # Redirect to login page with cache-control headers to prevent back button access
    response = redirect(url_for('login_page'))
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    
    flash("Logged out successfully!", "success")
    
    return response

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
            flash("User not found, please register first.", "warning")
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

@app.route('/contact')
def contact_page():
    return render_template('contact.html')

@app.route('/quest_giver', methods=['GET', 'POST'])
@login_required
def quest_giver_page():
    form = QuestProvideForm()  # Create an instance of the form
    
    if form.validate_on_submit():
        # Create a new quest associated with the current user
        new_quest = Quest(
            latitude=form.latitude.data,
            longitude=form.longitude.data,
            description=form.description.data,
            job_name=form.job_name.data,
            salary=form.salary.data,
            created_by=current_user.username  # Use the logged-in user's username
        )
        session_quest.add(new_quest)  # Add the quest to the session
        session_quest.commit()       # Commit the transaction to save the quest

        current_user.quests_created += 1  # Increment the user's quest count
        
        flash("Quest created successfully!", "success")

        return redirect('/quest_giver')  # Redirect after POST (important best practice)

    # Fetch all quests (both for GET and POST after saving)
    quests = session_quest.query(Quest).all()
    
    return render_template('quest_giver.html', form=form, quests=quests)

@csrf.exempt
@app.route('/accept_quest/<int:quest_id>', methods=['POST'])
@login_required
def accept_quest_page(quest_id):
    quest = session_quest.query(Quest).filter_by(id=quest_id).first()
    if quest:
        if quest.created_by == current_user.username:
            flash("You cannot accept your own quest.", "warning")
            return redirect(url_for('dashboard_page'))
        
        if quest.assigned_to != "0":
            flash("Quest already accepted by another adventurer.", "warning")
            return redirect(url_for('dashboard_page'))
        
        # Update the quest with the adventurer's username
        quest.assigned_to = current_user.username
        session_quest.commit()
        
        current_user.current_quest_id = quest_id
        current_user.quests_accepted += 1
        session.commit()
        
        flash("Quest accepted successfully!", "success")
    else:
        flash("Quest not found.", "warning")
    return redirect(url_for('dashboard_page'))

@app.route('/update_quest/<int:quest_id>', methods=['GET', 'POST'])
@login_required
def update_quest_page(quest_id):
    form = QuestProvideForm()
    quest = session_quest.query(Quest).filter_by(id=quest_id).first()
    if form.validate_on_submit():
        quest.latitude = form.latitude.data
        quest.longitude = form.longitude.data
        quest.description = form.description.data
        quest.job_name = form.job_name.data
        quest.salary = form.salary.data
        session_quest.commit()
        flash("Quest updated successfully!", "success")
        return redirect(url_for('quest_giver_page'))
    return render_template('quest_update.html', form=form, quest=quest)

@app.route('/quest_completed/<int:quest_id>', methods=['POST'])
@login_required
def quest_completed_page(quest_id):
    quest = session_quest.query(Quest).filter_by(id=quest_id).first()
    if quest:
        adventurer_username = quest.assigned_to
        adventurer = session.query(User).filter_by(username=adventurer_username).first()
        
        if adventurer:
            adventurer.balance += quest.salary
            adventurer.earned += quest.salary
            adventurer.quests_completed += 1
            session.commit()
            flash(f"Quest completed! {quest.salary} has been added to your balance.", "success")
            
            session_quest.delete(quest)
            session_quest.commit()
    else:
        flash("Quest not found.", "warning")
    return redirect(url_for('quest_giver_page'))

@app.route('/delete_quest/<int:quest_id>', methods=['POST'])
@login_required
def delete_quest_page(quest_id):
    quest = session_quest.query(Quest).filter_by(id=quest_id).first()
    if quest:
        session_quest.delete(quest)
        session_quest.commit()
        flash("Quest deleted successfully!", "success")
    else:
        flash("Quest not found.", "warning")
    return redirect(url_for('quest_giver_page'))

@app.route('/chat')
@login_required
def chat_page():
    # Get all chat messages from the database
    messages = session.query(ChatMessage).order_by(ChatMessage.created_at).all()
    
    # Get a list of users for the chat sidebar
    users = session.query(User).filter(User.id != current_user.id).all()
    
    return render_template('chat.html', messages=messages, users=users)

# Add this to the existing socketio event handler or create one if it doesn't exist
@socketio.on('send_message')
def handle_message(data):
    username = data['username']
    message_text = data['message']
    timestamp = datetime.now().strftime('%H:%M')
    
    # Get the user ID
    user = session.query(User).filter_by(username=username).first()
    if user:
        # Create a new chat message
        new_message = ChatMessage(
            user_id=user.id,
            username=username,
            message=message_text,
            timestamp=timestamp
        )
        session.add(new_message)
        session.commit()
        
        # Emit the message to all connected clients
        data['timestamp'] = timestamp
        socketio.emit('receive_message', data)

@socketio.on('pin_message')
def handle_pin_message(data):
    username = data['username']
    message_id = data['messageId']
    
    socketio.emit('message_pinned', {
        'username': username,
        'messageId': message_id
    }, to=None)

@socketio.on('thread_reply')
def handle_thread_reply(data):
    username = data['username']
    message_id = data['messageId']
    reply = data['reply']
    
    # Get current timestamp
    now = datetime.now()
    timestamp = now.strftime("%H:%M")
    
    socketio.emit('thread_reply_received', {
        'username': username,
        'messageId': message_id,
        'reply': reply,
        'timestamp': timestamp
    }, to=None)

# Fix for the typing event handler
@socketio.on('typing')
def handle_typing(data):
    username = data['username']
    socketio.emit('user_typing', {
        'username': username
    }, to=None)  # Changed from broadcast=True to to=None

# Fix for the stop typing event handler
@socketio.on('stop_typing')
def handle_stop_typing(data):
    username = data['username']
    socketio.emit('user_stop_typing', {
        'username': username
    }, to=None)  # Changed to to=None instead of broadcast=True

# Fix for the read receipt event handler
@socketio.on('read_receipt')
def handle_read_receipt(data):
    username = data['username']
    to_user = data['to']
    message_id = data.get('messageId')
    
    socketio.emit('message_read', {
        'username': username,
        'to': to_user,
        'messageId': message_id
    }, to=None)  # Changed to to=None instead of broadcast=True

# Fix for the message reaction event handler
@socketio.on('message_reaction')
def handle_message_reaction(data):
    username = data['username']
    message_id = data['messageId']
    emoji = data['emoji']
    
    socketio.emit('message_reacted', {
        'username': username,
        'messageId': message_id,
        'emoji': emoji
    }, to=None)


# Add this after the other socketio event handlers
@socketio.on('edit_message')
def handle_edit_message(data):
    username = data['username']
    message_id = data['messageId']
    new_text = data['newText']
    
    # Update the message in the database
    message = session.query(ChatMessage).filter_by(id=message_id).first()
    if message and message.username == username:
        message.message = new_text
        message.edited = True
        session.commit()
    
    # Broadcast the edited message to all clients
    socketio.emit('message_edited', {
        'username': username,
        'messageId': message_id,
        'newText': new_text
    }, to=None)


# Add these imports if they're not already present
import os
from werkzeug.utils import secure_filename
from flask import current_app

# Add this route to handle avatar uploads
@app.route('/upload_avatar', methods=['GET', 'POST'])
@login_required
def upload_avatar():
    form = AvatarUploadForm()
    
    if form.validate_on_submit():
        if form.avatar.data:
            # Create uploads directory if it doesn't exist
            uploads_dir = os.path.join(app.static_folder, 'uploads')
            if not os.path.exists(uploads_dir):
                os.makedirs(uploads_dir)
            
            # Save the file with a secure filename
            filename = secure_filename(f"avatar_{current_user.id}_{form.avatar.data.filename}")
            filepath = os.path.join(uploads_dir, filename)
            form.avatar.data.save(filepath)
            
            # Update the user's avatar in the database
            relative_path = f"/static/uploads/{filename}"
            user = session.query(User).filter_by(id=current_user.id).first()
            user.avatar = relative_path
            session.commit()
            
            flash("Avatar updated successfully!", "success")
            return redirect(url_for('profile'))
        else:
            flash("No file selected for upload.", "warning")
            return redirect(url_for('profile'))
    
    # Add this return statement for GET requests or when form validation fails
    return render_template('upload_avatar.html', form=form)

# Add a profile route
@app.route('/profile', methods=['GET'])
@login_required
def profile():
    return render_template('profile.html')



# Settings:
@app.route('/settings', methods=['GET'])
@login_required
def settings_page():
    profile_form = ProfileForm()
    security_form = SecurityForm()
    avatar_form = AvatarUploadForm()
    return render_template('settings.html', profile_form=profile_form, security_form=security_form, avatar_form=avatar_form)

@app.route('/update_profile', methods=['POST'])
@login_required
def update_profile():
    form = ProfileForm()
    if form.validate_on_submit():
        current_user.username = form.fullname.data
        current_user.email = form.email.data
        session.commit()
        flash("Profile updated!", "success")
    else:
        flash("There was an error updating your profile.", "warning")
    return redirect(url_for('settings_page'))

@app.route('/update_security', methods=['POST'])
@login_required
def update_security():
    form = SecurityForm()
    if form.validate_on_submit():
        if bcrypt.check_password_hash(current_user.password, form.current_password.data):
            current_user.password = bcrypt.generate_password_hash(form.new_password.data).decode('utf-8')
            session.commit()
            flash("Password updated!", "success")
        else:
            flash("Incorrect current password.", "danger")
    return redirect(url_for('settings_page'))

@app.route('/toggle_2fa', methods=['POST'])
@login_required
def toggle_2fa():
    current_user.two_fa_auth = not current_user.two_fa_auth
    session.commit()
    flash("Two-Factor Authentication updated.", "success")
    return redirect(url_for('settings_page'))

from itsdangerous import URLSafeTimedSerializer
from flask import current_app
from flask_mail import Message, Mail

mail = Mail()

def generate_verification_token(email):
    serializer = URLSafeTimedSerializer(current_app.config["SECRET_KEY"])
    return serializer.dumps(email, salt="email-confirmation-salt")

def verify_email(token, expiration=3600):  # 1-hour expiration
    serializer = URLSafeTimedSerializer(current_app.config["SECRET_KEY"])
    try:
        email = serializer.loads(token, salt="email-confirmation-salt", max_age=expiration)
        return email
    except:
        return None

def send_verification_email(email, verification_url):
    msg = Message('Verify your Email', recipients=[email], sender=current_app.config["MAIL_DEFAULT_SENDER"])
    msg.body = f"Click the link to verify your email: {verification_url}"
    mail.send(msg)
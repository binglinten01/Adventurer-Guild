from itsdangerous import URLSafeTimedSerializer
from flask import current_app, url_for
from flask_mail import Message, Mail
import time

mail = Mail()

def generate_token(email, expiration = 900):
    serializer = URLSafeTimedSerializer(current_app.config["SECRET_KEY"])
    data = {"email": email, "timestamp":(time.time())}
    return serializer.dumps(email, salt="email-confirmation-salt")

def verify_email(token, expiration= 900):
    serializer = URLSafeTimedSerializer(current_app.config["SECRET_KEY"])
    try:
        email = serializer.loads(token, salt="email-confirmation-salt", max_age=expiration)
        return email
    except:
        return None

def verify_reset_email(token, expiration=900):
    serializer = URLSafeTimedSerializer(current_app.config["SECRET_KEY"])
    try:
        email = serializer.loads(token, salt="email-confirmation-salt", max_age=expiration)
        return email
    except:
        return None

def send_verification_email(email, verification_url):
    token = generate_token(email)
    verification_url = url_for("verify_the_email", token=token, _external=True)
    msg = Message('Verify your Email', recipients=[email], sender=current_app.config["MAIL_DEFAULT_SENDER"])
    msg.body = f"Click the link to verify your email: {verification_url}"
    mail.send(msg)
    return verification_url

def send_reset_email(email):
    token = generate_token(email)
    reset_url = url_for("reset_password", token=token, _external=True)

    msg = Message('Reset your Password', recipients=[email], sender=current_app.config["MAIL_DEFAULT_SENDER"])
    msg.body = f"Click the link to reset your password: {reset_url}"
    mail.send(msg)
    
def send_2fa_email(email, code):
    msg = Message('Your 2FA Code', recipients=[email], sender=current_app.config["MAIL_DEFAULT_SENDER"])
    msg.body = f"Your 2FA code is: {code}"
    mail.send(msg)

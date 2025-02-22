from Website import app
from flask import render_template
# from Website.models import

@app.route('/')
def home_page():
    return render_template('index.html')    
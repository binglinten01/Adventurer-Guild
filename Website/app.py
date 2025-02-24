from flask import Flask, render_template
app = Flask(__name__)

@app.route('/')
def home_page():
    return render_template('index.html')

@app.route("/welcome")
def welcome():
    return render_template('welcome.html')

if __name__ == "__main__":
    app.run(debug=True) # launches the server

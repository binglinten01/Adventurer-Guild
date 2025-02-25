from flask import Flask, render_template, request, redirect, url_for
from flask_socketio import SocketIO, emit  # <--- Import these!

app = Flask(__name__)
app.config['SECRET_KEY'] = '57d566fb51610412cf21519d4a4500a5'  # <-- CHANGE THIS!  See below.
socketio = SocketIO(app)  # <-- Create the SocketIO instance

# In-memory storage for messages (TEMPORARY!  We'll add a database later)
messages = []

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/about')
def about():
    return render_template('about.html')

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

if __name__ == '__main__':
    socketio.run(app, debug=True, allow_unsafe_werkzeug=True)  # <-- Use socketio.runfrom flask import Flask, redn
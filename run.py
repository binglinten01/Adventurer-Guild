import sys
import os
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from Website import app, socketio

if __name__ == '__main__':
    socketio.run(app, debug=True, host="0.0.0.0", port=5000)

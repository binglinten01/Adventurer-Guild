import sys
import os
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from Website import app, socketio

if __name__ == '__main__':
    port = 5000
    host = '0.0.0.0'
    print(f"\n* Flask application running on http://127.0.0.1:{port}")
    print(f"* You can also access it at http://localhost:{port}")
    print("* Press CTRL+C to quit\n")
    socketio.run(app, debug=True, host=host, port=port)

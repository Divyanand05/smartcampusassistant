import sys
import json
import mcp_handler
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from services import CampusService
import threading

app = Flask(__name__)
CORS(app)

# Global Session Store (Now storing both email and name!)
SESSIONS = {}

@app.route('/')
def index(): return send_from_directory('.', 'index.html')
@app.route('/style.css')
def styles(): return send_from_directory('.', 'style.css')
@app.route('/app.js')
def scripts(): return send_from_directory('.', 'app.js')

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    sid = data.get("student_id")
    email = data.get("email")
    name = data.get("name", "Student") # Capture the name from UI
    
    SESSIONS[sid] = {"email": email, "name": name}
    print(f"[SESSION] {name} ({sid}) logged in with email: {email}")
    return jsonify({"status": "success"})

@app.route('/api/query', methods=['POST'])
def web_query():
    data = request.json
    sid = data.get("student_id")
    
    session = SESSIONS.get(sid, {"email": "no-email@campus.edu", "name": "Student"})
    
    # Sync the personalized info with the service
    CampusService.set_active_session(session["email"], session["name"])
    
    response = CampusService.resolve_query(data.get("query"), sid)
    return jsonify({"answer": response})

def run_web_server():
    import logging
    logging.getLogger('werkzeug').setLevel(logging.ERROR)
    print("\n🚀 SYSTEM ONLINE: http://localhost:5000\n")
    app.run(port=5000, host='0.0.0.0', debug=False, use_reloader=False)

def main():
    web_thread = threading.Thread(target=run_web_server, daemon=True)
    web_thread.start()
    while True:
        line = sys.stdin.readline()
        if not line: break
        try:
            req = json.loads(line)
            if "id" in req:
                result = mcp_handler.handle_request(req)
                res = {"jsonrpc": "2.0", "id": req["id"], "result": result}
                sys.stdout.write(json.dumps(res) + "\n")
                sys.stdout.flush()
        except: continue

if __name__ == "__main__":
    main()

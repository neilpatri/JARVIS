from flask import Flask, jsonify
import subprocess
import sys
from flask_cors import CORS

app = Flask(__name__)

jarvis_process = None

CORS(app, resources={r"/*": {"origins": "http://127.0.0.1:5501"}})

@app.route("/")
def home():
    return "JARVIS Backend is Running!"


@app.route("/start", methods=["POST"])
def start():
    global jarvis_process

    if jarvis_process and jarvis_process.poll() is None:
        return jsonify({
            "status": "already_running"
        })

    jarvis_process = subprocess.Popen(
        [sys.executable, "agent.py", "console"]
    )

    return jsonify({
        "status": "started",
        "pid": jarvis_process.pid
    })


@app.route("/stop", methods=["POST"])
def stop():
    global jarvis_process

    if jarvis_process is None:
        return jsonify({
            "status": "not_running"
        })

    if jarvis_process.poll() is None:
        jarvis_process.terminate()
        jarvis_process.wait()

    jarvis_process = None

    return jsonify({
        "status": "stopped"
    })


@app.route("/status", methods=["GET"])
def status():
    global jarvis_process

    if jarvis_process and jarvis_process.poll() is None:
        return jsonify({
            "status": "online"
        })

    return jsonify({
        "status": "offline"
    })    

if __name__ == "__main__":
    app.run(debug=True)
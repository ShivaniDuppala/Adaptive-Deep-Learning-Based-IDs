from flask import Flask, render_template, request, redirect, jsonify, session
import tensorflow as tf
import pandas as pd
import numpy as np
import sqlite3
import joblib
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = "secret123"

# ---------------- INIT ----------------
if not os.path.exists("logs"):
    os.makedirs("logs")

def init_db():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT
    )
    """)
    conn.commit()
    conn.close()

init_db()

# ---------------- LOAD MODELS ----------------
autoencoder = tf.keras.models.load_model("models/autoencoder_model.h5", compile=False)
dnn_model = tf.keras.models.load_model("models/dnn_model.h5", compile=False)

scaler = joblib.load("models/scaler.pkl")
classes = np.load("models/classes.npy", allow_pickle=True)
threshold = np.load("models/threshold.npy")

# ---------------- ATTACK MAP ----------------
attack_map = {
    0: "Normal",
    1: "DoS",
    2: "Probe",
    3: "R2L",
    4: "U2R",
    5: "PortScan",
    6: "Brute Force",
    7: "SQL Injection",
    8: "XSS Attack",
    9: "DDoS",
    10: "Botnet",
    11: "Backdoor",
    12: "Phishing",
    13: "Worm",
    14: "Trojan",
    15: "Keylogger",
    16: "Rootkit",
    17: "Exploit",
    18: "MITM",
    19: "Spoofing",
    20: "Flooding",
    21: "Unknown Attack"
}

# ---------------- DATA ----------------
data = pd.read_csv("data/KDDTrain+.txt", header=None)
data = data.sample(frac=1).reset_index(drop=True)

X = data.iloc[:, :-1]
y = data.iloc[:, -1].astype(int)

X = X.apply(pd.to_numeric, errors='coerce').fillna(0)
X_scaled = scaler.transform(X)
X_scaled = X_scaled[:, :39]

index_pointer = 0
blocked_ips = set()

# ---------------- LOG ----------------
def log_attack(attack, ip):
    with open("logs/detection_logs.txt", "a") as f:
        f.write(f"{datetime.now()} | {attack} | {ip}\n")

# ---------------- DETECTION ----------------
def detect_intrusion():
    global index_pointer

    sample = X_scaled[index_pointer].reshape(1, -1)
    index_pointer = (index_pointer + 1) % len(X_scaled)

    ip = f"192.168.0.{index_pointer % 255}"

    # AUTOENCODER
    recon = autoencoder.predict(sample, verbose=0)
    error = np.mean(np.square(sample - recon))

    if error < threshold:
        return "Normal Traffic", "Normal", ip

    # DNN CLASSIFICATION
    pred = dnn_model.predict(sample, verbose=0)
    cls = np.argmax(pred)
    confidence = np.max(pred)

    attack = attack_map.get(cls, "Unknown")

    if confidence < 0.6:
        return "Normal Traffic", "Uncertain", ip

    blocked_ips.add(ip)
    log_attack(attack, ip)

    return "Intrusion Detected", attack, ip

# ---------------- ROUTES ----------------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        return redirect("/dashboard")
    return render_template("login.html")

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        return redirect("/")
    return render_template("signup.html")

@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")

@app.route("/api/detect")
def api_detect():
    status, attack, ip = detect_intrusion()
    return jsonify({
        "result": status,
        "attack_type": attack,
        "ip": ip
    })

@app.route("/api/logs")
def get_logs():
    logs = []
    try:
        with open("logs/detection_logs.txt", "r") as f:
            lines = f.readlines()
        for line in reversed(lines[-20:]):
            logs.append(line.strip())
    except:
        pass
    return jsonify({"logs": logs})

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)
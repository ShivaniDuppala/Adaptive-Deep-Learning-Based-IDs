from flask import Flask, render_template, request, redirect, url_for, jsonify, session
import tensorflow as tf
import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler
import sqlite3
from scapy.all import sniff, IP, TCP, UDP
import threading

app = Flask(__name__)
app.secret_key = "secret123"

# ---------------- DATABASE ----------------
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

# ---------------- LOAD MODEL ----------------
model = tf.keras.models.load_model("models/autoencoder_model.h5", compile=False)

# ---------------- LOAD DATA ----------------
print("Loading dataset...")

data = pd.read_csv("data/KDDTrain+.txt", header=None)

# ONLY FEATURES (NO LABELS FOR AUTOENCODER)
X = data.iloc[:, :-1]

# Convert to numeric
X = X.apply(pd.to_numeric, errors='coerce').fillna(0)

# Normalize
scaler = MinMaxScaler()
X_scaled = scaler.fit_transform(X)

# Match model input size
EXPECTED_FEATURES = model.input_shape[1]
X_scaled = X_scaled[:, :EXPECTED_FEATURES]

print("Dataset shape:", X_scaled.shape)
print("System ready!")

# ---------------- POINTER ----------------
index_pointer = 0

# ---------------- BLOCKED IPS ----------------
blocked_ips = set()

# ---------------- LIVE PACKET FEATURE EXTRACTION ----------------
def extract_features(packet):
    features = []

    # Packet size
    features.append(len(packet))

    # TTL
    if packet.haslayer(IP):
        features.append(packet[IP].ttl)
    else:
        features.append(0)

    # Protocol
    if packet.haslayer(TCP):
        features.append(1)
    elif packet.haslayer(UDP):
        features.append(2)
    else:
        features.append(0)

    # Fill remaining features
    while len(features) < EXPECTED_FEATURES:
        features.append(0)

    return np.array(features[:EXPECTED_FEATURES]).reshape(1, -1)

# ---------------- LIVE PACKET PROCESS ----------------
def process_packet(packet):
    try:
        sample = extract_features(packet)

        reconstruction = model.predict(sample, verbose=0)
        error = np.mean(np.square(sample - reconstruction))

        threshold = 0.05

        if error > threshold:
            print("🚨 LIVE ATTACK DETECTED")
        else:
            print("Normal Packet")

    except Exception as e:
        print("Error:", e)

# ---------------- START SNIFFING ----------------
def start_sniffing():
    print("🚀 Live packet capture started...")
    sniff(prn=process_packet, store=False)

# ---------------- DATASET DETECTION ----------------
def detect_intrusion():
    global index_pointer

    sample = X_scaled[index_pointer].reshape(1, -1).astype(np.float32)
    index_pointer = (index_pointer + 1) % len(X_scaled)

    reconstruction = model.predict(sample, verbose=0)

    error = np.mean(np.square(sample - reconstruction))

    threshold = 0.05

    fake_ip = f"192.168.0.{index_pointer % 255}"

    if error > threshold:
        blocked_ips.add(fake_ip)
        status = "Intrusion Detected"
    else:
        status = "Normal Traffic"

    return status, "Anomaly", fake_ip

# ---------------- ROUTES ----------------

# LOGIN
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        conn = sqlite3.connect("database.db")
        c = conn.cursor()

        c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = c.fetchone()

        conn.close()

        if user:
            session["user"] = username
            return redirect(url_for("dashboard"))
        else:
            return "Invalid Login"

    return render_template("login.html")

# SIGNUP
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        conn = sqlite3.connect("database.db")
        c = conn.cursor()

        c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))

        conn.commit()
        conn.close()

        return redirect(url_for("login"))

    return render_template("signup.html")

# DASHBOARD
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/")

    return render_template("dashboard.html")

# API (USED BY JS)
@app.route("/api/detect")
def api_detect():
    status, attack, ip = detect_intrusion()

    return jsonify({
        "result": status,
        "attack_type": attack,
        "ip": ip,
        "blocked_ips": list(blocked_ips)
    })

# ---------------- RUN ----------------
if __name__ == "__main__":
    # background sniffing
    thread = threading.Thread(target=start_sniffing)
    thread.daemon = True
    thread.start()

    app.run(debug=True)
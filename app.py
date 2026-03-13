from flask import Flask, render_template, request, redirect
import pandas as pd
import numpy as np
import tensorflow as tf
import os

from sentence_transformers import SentenceTransformer
import faiss

app = Flask(__name__)

# -----------------------------------
# LOAD IDS MODEL
# -----------------------------------

model = tf.keras.models.load_model(
    "models/autoencoder_model.h5",
    compile=False
)

# -----------------------------------
# SIMPLE USER LOGIN
# -----------------------------------

users = {
    "admin": "admin123"
}

# -----------------------------------
# LOAD RAG KNOWLEDGE BASE
# -----------------------------------

embed_model = SentenceTransformer("all-MiniLM-L6-v2")

with open("rag/attack_knowledge.txt", "r") as f:
    docs = [line.strip() for line in f.readlines() if line.strip()]

embeddings = embed_model.encode(docs)

embeddings = np.array(embeddings)

dimension = embeddings.shape[1]

index = faiss.IndexFlatL2(dimension)

index.add(embeddings)

# -----------------------------------
# RAG EXPLANATION FUNCTION
# -----------------------------------

def explain_attack(query):

    query_embedding = embed_model.encode([query])

    D, I = index.search(np.array(query_embedding), 1)

    return docs[I[0][0]]

# -----------------------------------
# LOGIN PAGE
# -----------------------------------

@app.route("/", methods=["GET","POST"])
def login():

    if request.method == "POST":

        username = request.form.get("username")
        password = request.form.get("password")

        if username == "admin" and password == "admin123":
            return redirect("/dashboard")

        return "Invalid login"

    return render_template("login.html")

# -----------------------------------
# DASHBOARD
# -----------------------------------

@app.route("/dashboard")
def dashboard():

    return render_template("dashboard.html")

# -----------------------------------
# RUN IDS DETECTION
# -----------------------------------

@app.route("/detect", methods=["POST"])
def detect():

    data = pd.read_csv("data/KDDTest+.txt", header=None)

    # pick one record
    sample = data.sample(1)

    # remove label column
    sample = sample.iloc[:, :-1]

    # keep only numeric columns (same as training)
    sample_numeric = sample.select_dtypes(include=[np.number])

    # convert to float32
    sample_numeric = sample_numeric.astype("float32")

    # ensure correct shape (1,39)
    sample_numeric = sample_numeric.values.reshape(1, -1)

    prediction = model.predict(sample_numeric)

    result = "Normal Traffic"

    if prediction.mean() > 0.5:
        result = "Intrusion Detected"

    explanation = explain_attack(result)

    with open("logs/detection_logs.txt", "a") as f:
        f.write(result + "\n")

    return render_template(
        "result.html",
        result=result,
        explanation=explanation
    )
# -----------------------------------
# VIEW LOGS
# -----------------------------------

@app.route("/logs")
def logs():

    if not os.path.exists("logs/detection_logs.txt"):
        return "No logs available"

    with open("logs/detection_logs.txt") as f:
        lines = f.readlines()

    return "<br>".join(lines)

# -----------------------------------
# START SERVER
# -----------------------------------

if __name__ == "__main__":
    app.run(debug=True)
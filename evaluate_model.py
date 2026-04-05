import tensorflow as tf
import pandas as pd
import numpy as np
import joblib
import matplotlib.pyplot as plt
from sklearn.metrics import confusion_matrix, ConfusionMatrixDisplay, accuracy_score

print("Loading dataset...")

data = pd.read_csv("data/KDDTest+.txt", header=None)

X = data.iloc[:, :-1]
y_true = data.iloc[:, -1].astype(int)

X = X.apply(pd.to_numeric, errors='coerce').fillna(0)

# LOAD SCALER
scaler = joblib.load("models/scaler.pkl")
X_scaled = scaler.transform(X)
X_scaled = X_scaled[:, :39]

# LOAD MODELS
autoencoder = tf.keras.models.load_model("models/autoencoder_model.h5", compile=False)
dnn_model = tf.keras.models.load_model("models/dnn_model.h5", compile=False)

classes = np.load("models/classes.npy", allow_pickle=True)
threshold = np.load("models/threshold.npy")

print("Running evaluation...")

# 🔥 AUTOENCODER (BATCH)
recon = autoencoder.predict(X_scaled, batch_size=256, verbose=0)
errors = np.mean(np.square(X_scaled - recon), axis=1)

# 🔥 NORMAL / ANOMALY MASK
normal_mask = errors < threshold

# 🔥 DNN ONLY FOR ANOMALIES
X_anomaly = X_scaled[~normal_mask]

dnn_preds = dnn_model.predict(X_anomaly, batch_size=256, verbose=0)
dnn_classes = np.argmax(dnn_preds, axis=1)

# 🔥 BUILD FINAL PREDICTION
y_pred = np.zeros(len(X_scaled), dtype=int)

y_pred[~normal_mask] = dnn_classes

# ---------------- ACCURACY ----------------
accuracy = accuracy_score(y_true, y_pred)
print("Accuracy:", accuracy)

# ---------------- CONFUSION MATRIX ----------------
cm = confusion_matrix(y_true, y_pred)

disp = ConfusionMatrixDisplay(confusion_matrix=cm)
disp.plot(cmap="Blues")
plt.title("Confusion Matrix")
plt.savefig("confusion_matrix.png")

# ---------------- ACCURACY GRAPH ----------------
plt.figure()
plt.bar(["Accuracy"], [accuracy])
plt.title("Model Accuracy")
plt.savefig("accuracy_graph.png")

print("✅ Evaluation complete. Images saved.")
import tensorflow as tf
import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler

print("Loading dataset...")

data = pd.read_csv("data/KDDTrain+.txt", header=None)

# ---------------- LABEL FIX ----------------
attack_map = {
    'normal': 0,

    'neptune': 1, 'smurf': 1, 'back': 1, 'teardrop': 1, 'pod': 1,

    'satan': 2, 'ipsweep': 2, 'nmap': 2, 'portsweep': 2,

    'guess_passwd': 3, 'ftp_write': 3, 'imap': 3, 'phf': 3,
    'multihop': 3, 'warezmaster': 3, 'warezclient': 3,

    'buffer_overflow': 4, 'rootkit': 4, 'loadmodule': 4, 'perl': 4
}

y_raw = data.iloc[:, -1]
y = y_raw.map(attack_map)

mask = y.notnull()
X = data.iloc[:, :-1][mask]
y = y[mask].astype(int)

# ---------------- FEATURES ----------------
X = X.apply(pd.to_numeric, errors='coerce').fillna(0)

scaler = MinMaxScaler()
X_scaled = scaler.fit_transform(X)

X_scaled = X_scaled[:, :39]

print("Training model...")

model = tf.keras.Sequential([
    tf.keras.layers.Input(shape=(39,)),
    tf.keras.layers.Dense(64, activation='relu'),
    tf.keras.layers.Dense(32, activation='relu'),
    tf.keras.layers.Dense(16, activation='relu'),
    tf.keras.layers.Dense(5, activation='softmax')
])

model.compile(
    optimizer='adam',
    loss='sparse_categorical_crossentropy',
    metrics=['accuracy']
)

model.fit(X_scaled, y, epochs=5, batch_size=256)

model.save("models/dnn_model.h5")

print("✅ MODEL CREATED SUCCESSFULLY")
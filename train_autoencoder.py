import tensorflow as tf
import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler
import joblib

print("Loading dataset...")

data = pd.read_csv("data/KDDTrain+.txt", header=None)

X = data.iloc[:, :-1]
y = data.iloc[:, -1].astype(int)

X = X.apply(pd.to_numeric, errors='coerce').fillna(0)

scaler = MinMaxScaler()
X_scaled = scaler.fit_transform(X)

X_scaled = X_scaled[:, :39]

# 🔥 NORMAL = 0
X_normal = X_scaled[y == 0]

print("Normal samples:", len(X_normal))

# AUTOENCODER
model = tf.keras.Sequential([
    tf.keras.layers.Dense(32, activation='relu', input_shape=(39,)),
    tf.keras.layers.Dense(16, activation='relu'),
    tf.keras.layers.Dense(32, activation='relu'),
    tf.keras.layers.Dense(39)
])

model.compile(optimizer='adam', loss='mse')

model.fit(X_normal, X_normal, epochs=10, batch_size=256)

# THRESHOLD
recon = model.predict(X_normal)
mse = np.mean(np.square(X_normal - recon), axis=1)
threshold = np.percentile(mse, 95)

print("Threshold:", threshold)

model.save("models/autoencoder_model.h5")
np.save("models/threshold.npy", threshold)
joblib.dump(scaler, "models/scaler.pkl")

print("✅ Autoencoder trained")
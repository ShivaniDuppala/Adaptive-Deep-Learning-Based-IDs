import pandas as pd
import numpy as np
import tensorflow as tf
from sklearn.preprocessing import MinMaxScaler

# Load dataset
data = pd.read_csv("data/KDDTrain+.txt", header=None)

# Keep only numeric columns
data = data.select_dtypes(include=[np.number])

# Normalize data
scaler = MinMaxScaler()
data_scaled = scaler.fit_transform(data)

# Build Autoencoder model
input_dim = data_scaled.shape[1]

input_layer = tf.keras.layers.Input(shape=(input_dim,))

encoded = tf.keras.layers.Dense(16, activation="relu")(input_layer)
encoded = tf.keras.layers.Dense(8, activation="relu")(encoded)

decoded = tf.keras.layers.Dense(16, activation="relu")(encoded)
decoded = tf.keras.layers.Dense(input_dim, activation="sigmoid")(decoded)

autoencoder = tf.keras.Model(input_layer, decoded)

autoencoder.compile(
    optimizer="adam",
    loss="mse"
)

# Train model
autoencoder.fit(
    data_scaled,
    data_scaled,
    epochs=5,
    batch_size=256
)

# Save model
autoencoder.save("models/autoencoder_model.h5")

print("Model saved successfully")
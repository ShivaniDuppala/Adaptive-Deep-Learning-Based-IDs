import tensorflow as tf
import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler

print("Loading dataset...")

data = pd.read_csv("data/KDDTrain+.txt", header=None)

X = data.iloc[:, :-1]
y = data.iloc[:, -1].astype(int)

X = X.apply(pd.to_numeric, errors='coerce').fillna(0)

scaler = MinMaxScaler()
X_scaled = scaler.fit_transform(X)

X_scaled = X_scaled[:, :39]

model = tf.keras.Sequential([
    tf.keras.layers.Dense(64, activation='relu', input_shape=(39,)),
    tf.keras.layers.Dense(32, activation='relu'),
    tf.keras.layers.Dense(16, activation='relu'),
    tf.keras.layers.Dense(len(np.unique(y)), activation='softmax')
])

model.compile(optimizer='adam',
              loss='sparse_categorical_crossentropy',
              metrics=['accuracy'])

model.fit(X_scaled, y, epochs=5, batch_size=256)

model.save("models/dnn_model.h5")
np.save("models/classes.npy", np.unique(y))

print("✅ DNN trained")
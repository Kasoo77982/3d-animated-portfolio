import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout

class CryptoModel:
    def __init__(self, seq_len=60):
        self.seq_len = seq_len
        self.scaler = MinMaxScaler(feature_range=(0, 1))
        self.model = self._build_model()

    def _build_model(self):
        """
        Builds the LSTM Neural Network architecture.
        """
        model = Sequential()
        # Input shape: (seq_len, 1) because we are predicting based on close price only in this basic version
        model.add(LSTM(units=50, return_sequences=True, input_shape=(self.seq_len, 1)))
        model.add(Dropout(0.2))

        model.add(LSTM(units=50, return_sequences=False))
        model.add(Dropout(0.2))

        model.add(Dense(units=25))
        model.add(Dense(units=1)) # Predict next close price

        model.compile(optimizer='adam', loss='mean_squared_error')
        return model

    def prepare_data(self, df):
        """
        Scales the data and creates sequences for the LSTM.
        Uses only 'close' price for simplicity in this example.
        """
        data = df.filter(['close']).values
        scaled_data = self.scaler.fit_transform(data)

        X = []
        y = []

        # We need at least seq_len + 1 data points
        if len(scaled_data) <= self.seq_len:
            return None, None

        for i in range(self.seq_len, len(scaled_data)):
            X.append(scaled_data[i-self.seq_len:i, 0])
            y.append(scaled_data[i, 0])

        X, y = np.array(X), np.array(y)
        X = np.reshape(X, (X.shape[0], X.shape[1], 1))

        return X, y

    def train(self, X, y, epochs=5, batch_size=32):
        """
        Trains the neural network.
        """
        print("Training model...")
        self.model.fit(X, y, batch_size=batch_size, epochs=epochs, verbose=1)
        print("Model training complete.")

    def predict_next_price(self, df):
        """
        Takes the most recent data to predict the NEXT candle's close price.
        """
        if len(df) < self.seq_len:
            return None

        recent_data = df.filter(['close']).values[-self.seq_len:]
        scaled_recent_data = self.scaler.transform(recent_data)

        X_test = []
        X_test.append(scaled_recent_data)
        X_test = np.array(X_test)
        X_test = np.reshape(X_test, (X_test.shape[0], X_test.shape[1], 1))

        predicted_scaled_price = self.model.predict(X_test, verbose=0)
        predicted_price = self.scaler.inverse_transform(predicted_scaled_price)

        return predicted_price[0][0]

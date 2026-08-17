import time
import pandas as pd
from config import Config
from data_fetcher import fetch_historical_data
from model import CryptoModel
from trader import Trader

def run_bot():
    print("--- Initializing Crypto Trading Bot ---")

    # Initialize components
    trader = Trader()
    crypto_model = CryptoModel(seq_len=Config.SEQ_LEN)

    # 1. Fetch initial large dataset to train the model
    print(f"\nFetching initial training data for {Config.SYMBOL}...")
    df_train = fetch_historical_data(
        exchange_id=Config.EXCHANGE_ID,
        symbol=Config.SYMBOL,
        timeframe=Config.TIMEFRAME,
        limit=1000 # Large limit for training
    )

    if df_train.empty:
        print("Failed to fetch training data. Exiting.")
        return

    # 2. Prepare data and Train the model
    X_train, y_train = crypto_model.prepare_data(df_train)

    if X_train is None:
        print("Not enough data to train the model.")
        return

    print(f"\nTraining model on {len(X_train)} sequences...")
    crypto_model.train(X_train, y_train, epochs=Config.EPOCHS, batch_size=Config.BATCH_SIZE)

    # 3. Main Trading Loop
    print("\n--- Starting Live Trading Loop ---")

    try:
        # For this example, we'll run a few iterations to demonstrate
        # In a real bot, this would be a while True: loop with time.sleep()
        iterations = 3
        for i in range(iterations):
            print(f"\n[Iteration {i+1}/{iterations}] Fetching recent data...")

            # Fetch recent data to make a prediction
            df_recent = fetch_historical_data(
                exchange_id=Config.EXCHANGE_ID,
                symbol=Config.SYMBOL,
                timeframe=Config.TIMEFRAME,
                limit=100 # Smaller limit for just getting recent context
            )

            if df_recent.empty:
                print("Failed to fetch recent data. Skipping iteration.")
                time.sleep(10)
                continue

            current_price = df_recent['close'].iloc[-1]

            # 4. Make Prediction
            predicted_price = crypto_model.predict_next_price(df_recent)

            if predicted_price is None:
                print("Could not make prediction (insufficient data).")
                continue

            # 5. Evaluate and Trade
            trader.evaluate_and_trade(current_price, predicted_price)

            # Sleep until next candle (Simulated short sleep for testing)
            if i < iterations - 1:
                print("Waiting for next cycle...")
                time.sleep(5)

    except KeyboardInterrupt:
        print("\nBot stopped by user.")
    except Exception as e:
        print(f"\nUnexpected error in trading loop: {e}")

if __name__ == "__main__":
    run_bot()

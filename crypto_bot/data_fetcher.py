import ccxt
import pandas as pd
import time

def fetch_historical_data(exchange_id, symbol, timeframe, limit=1000):
    """
    Fetches historical OHLCV data from the specified exchange.
    OHLCV: Open, High, Low, Close, Volume
    """
    try:
        exchange_class = getattr(ccxt, exchange_id)
        exchange = exchange_class({'enableRateLimit': True})

        print(f"Fetching {limit} candles for {symbol} on {timeframe} timeframe from {exchange_id}...")
        ohlcv = exchange.fetch_ohlcv(symbol, timeframe, limit=limit)

        df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
        df.set_index('timestamp', inplace=True)

        return df

    except Exception as e:
        print(f"Error fetching data: {e}")
        return pd.DataFrame()

if __name__ == "__main__":
    # Test fetcher
    df = fetch_historical_data('binance', 'BTC/USDT', '1h', limit=5)
    print(df.head())

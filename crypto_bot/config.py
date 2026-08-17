import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Exchange Settings
    EXCHANGE_ID = os.getenv('EXCHANGE_ID', 'binance')
    API_KEY = os.getenv('API_KEY', '')
    API_SECRET = os.getenv('API_SECRET', '')

    # Trading Parameters
    SYMBOL = os.getenv('SYMBOL', 'BTC/USDT')
    TIMEFRAME = os.getenv('TIMEFRAME', '1h')
    DRY_RUN = os.getenv('DRY_RUN', 'True').lower() in ('true', '1', 't')

    # Model Parameters
    SEQ_LEN = int(os.getenv('SEQ_LEN', 60)) # Number of past candles to look at
    EPOCHS = int(os.getenv('EPOCHS', 10))
    BATCH_SIZE = int(os.getenv('BATCH_SIZE', 32))

    # Capital Management
    TRADE_SIZE_USD = float(os.getenv('TRADE_SIZE_USD', 100.0))

print(f"Config loaded. DRY_RUN is set to: {Config.DRY_RUN}")

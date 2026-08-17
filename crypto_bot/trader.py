import ccxt
from config import Config

class Trader:
    def __init__(self):
        self.exchange_id = Config.EXCHANGE_ID
        self.symbol = Config.SYMBOL
        self.dry_run = Config.DRY_RUN
        self.trade_size_usd = Config.TRADE_SIZE_USD

        # Initialize Exchange
        exchange_class = getattr(ccxt, self.exchange_id)

        # Use credentials only if not in dry run or if required by exchange even for public data
        auth = {'enableRateLimit': True}
        if not self.dry_run and Config.API_KEY and Config.API_SECRET:
            auth['apiKey'] = Config.API_KEY
            auth['secret'] = Config.API_SECRET

        self.exchange = exchange_class(auth)

        if self.dry_run:
            print("Trader initialized in DRY RUN mode. No real trades will be executed.")
        else:
            print("Trader initialized in LIVE mode. WARNING: Real trades will be executed.")

    def evaluate_and_trade(self, current_price, predicted_price):
        """
        Evaluates the prediction against the current price and decides to buy or sell.
        This is a very basic logic: Buy if predicted price is higher, Sell if lower.
        """
        print(f"Current Price: ${current_price:.2f} | Predicted Next Price: ${predicted_price:.2f}")

        # Basic Strategy Thresholds (1% difference required to trade to overcome fees)
        threshold = 0.01
        price_diff_percent = (predicted_price - current_price) / current_price

        action = "HOLD"
        if price_diff_percent > threshold:
            action = "BUY"
            self.execute_trade('buy', current_price)
        elif price_diff_percent < -threshold:
            action = "SELL"
            self.execute_trade('sell', current_price)
        else:
            print(f"Difference ({price_diff_percent*100:.2f}%) is below threshold ({threshold*100}%). Holding.")

        return action

    def execute_trade(self, side, current_price):
        """
        Executes a market order.
        """
        # Calculate amount to buy/sell based on TRADE_SIZE_USD
        amount = self.trade_size_usd / current_price

        print(f"\n--- EXECUTING {side.upper()} ORDER ---")
        print(f"Symbol: {self.symbol}")
        print(f"Amount: {amount:.6f} (Approx ${self.trade_size_usd})")

        if self.dry_run:
            print("[DRY RUN] Order simulated successfully.\n")
            return

        try:
            # WARNING: This will place a real market order if dry_run=False
            order = self.exchange.create_market_order(self.symbol, side, amount)
            print("[LIVE] Order executed successfully:")
            print(order)
        except Exception as e:
            print(f"[ERROR] Failed to execute {side} order: {e}")

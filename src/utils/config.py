import os
from dotenv import load_dotenv

class Config:
    def __init__(self):
        load_dotenv()
        
        # Alpaca API
        self.alpaca_api_key = os.getenv('ALPACA_API_KEY')
        self.alpaca_secret_key = os.getenv('ALPACA_SECRET_KEY')
        self.alpaca_base_url = os.getenv('ALPACA_BASE_URL', 'https://paper-api.alpaca.markets')
        
        # News API
        self.news_api_key = os.getenv('NEWS_API_KEY', '')
        
        # Trading
        symbols_env = os.getenv('SYMBOLS', 'AAPL,GOOGL,MSFT,TSLA,AMZN')
        self.symbols = [s.strip() for s in symbols_env.split(',')]
        self.position_size = float(os.getenv('POSITION_SIZE', 1000))
        self.stop_loss_percent = float(os.getenv('STOP_LOSS_PERCENT', 2.0))
        
        # Indicators
        self.rsi_oversold = 30
        self.rsi_overbought = 70
        self.rsi_period = 14
        self.macd_fast = 12
        self.macd_slow = 26
        self.macd_signal = 9
        
        if not self.alpaca_api_key or not self.alpaca_secret_key:
            raise ValueError("Alpaca API credentials required")

config = Config()

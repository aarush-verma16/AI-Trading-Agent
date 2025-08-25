"""
Configuration management for the AI Trading Agent.

This handles all the settings and API keys for our trading agent.
Everything is loaded from environment variables (stored in your .env file)
so you can easily change settings without touching the code.
"""

import os
from dotenv import load_dotenv

class Config:
    """
    Configuration settings for the trading agent.
    
    Loads all settings from environment variables, with sensible defaults
    for things like RSI thresholds and position sizes.
    """
    def __init__(self):
        # Load settings from .env file
        load_dotenv()
        
        # Alpaca API credentials - these are required
        self.alpaca_api_key = os.getenv('ALPACA_API_KEY')
        self.alpaca_secret_key = os.getenv('ALPACA_SECRET_KEY')
        self.alpaca_base_url = os.getenv('ALPACA_BASE_URL', 'https://paper-api.alpaca.markets')
        
        # News API key - optional, but helpful for sentiment analysis
        self.news_api_key = os.getenv('NEWS_API_KEY', '')
        
        # Trading settings
        symbols_env = os.getenv('SYMBOLS', 'AAPL,GOOGL,MSFT,TSLA,AMZN')
        self.symbols = [s.strip() for s in symbols_env.split(',')]  # Clean up any extra spaces
        self.position_size = float(os.getenv('POSITION_SIZE', 1000))  # How much to invest per trade
        self.stop_loss_percent = float(os.getenv('STOP_LOSS_PERCENT', 2.0))  # When to cut losses
        
        # Technical indicator settings - these work well for most stocks
        self.rsi_oversold = 30    # Below this = oversold (buy signal)
        self.rsi_overbought = 70  # Above this = overbought (sell signal)
        self.rsi_period = 14      # How many periods to calculate RSI over
        self.macd_fast = 12       # MACD fast moving average
        self.macd_slow = 26       # MACD slow moving average
        self.macd_signal = 9      # MACD signal line
        
        # MACD parameters as a dictionary (for compatibility)
        self.macd_params = {
            'fast_period': self.macd_fast,
            'slow_period': self.macd_slow,
            'signal_period': self.macd_signal
        }
        
        # Make sure we have the essential API keys
        if not self.alpaca_api_key or not self.alpaca_secret_key:
            raise ValueError("Alpaca API credentials required")

config = Config()

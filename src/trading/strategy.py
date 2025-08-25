"""
Trading strategy implementation for the AI Trading Agent.

This module handles the core trading logic, analyzing market data and generating
buy/sell signals based on technical indicators. The strategy is straightforward:
we buy when RSI drops below 30 (oversold) and sell when it rises above 70 (overbought).

The strategy also includes stop-loss protection to limit downside risk.
"""

import pandas as pd
from typing import Dict
from enum import Enum

from ..data.alpaca_client import AlpacaClient
from ..analysis.technical_indicators import TechnicalIndicators
from ..utils.config import config


class SignalType(Enum):
    BUY = "buy"
    SELL = "sell"
    HOLD = "hold"


class TradingStrategy:
    """
    Trading strategy implementation for the AI Trading Agent.

    This module handles the core trading logic, analyzing market data and generating
    buy/sell signals based on technical indicators. The strategy is straightforward:
    we buy when RSI drops below 30 (oversold) and sell when it rises above 70 (overbought).

    The strategy also includes stop-loss protection to limit downside risk.
    """
    def __init__(self, alpaca_client: AlpacaClient):
        self.alpaca_client = alpaca_client
        self.indicators = TechnicalIndicators()
        self.position_size = config.position_size
        self.stop_loss_percent = config.stop_loss_percent
    
    def analyze_symbol(self, symbol: str) -> Dict:
        """Analyze a symbol and generate trading signals.
        
        This method does the heavy lifting - it grabs recent price data,
        calculates technical indicators, and decides whether we should buy, sell, or hold.
        """
        try:
            # Grab the last 50 bars of price data to work with
            historical_data = self.alpaca_client.get_historical_data(symbol, limit=50)
            if historical_data.empty:
                return {'symbol': symbol, 'signal': SignalType.HOLD, 'price': 0.0}
            
            # Crunch the numbers - calculate all our technical indicators
            data_with_indicators = self.indicators.calculate_all_indicators(historical_data)
            current_indicators = self.indicators.get_current_indicators(data_with_indicators)
            
            # Get the latest price to work with
            current_price = self.alpaca_client.get_current_price(symbol)
            if current_price == 0:
                return {'symbol': symbol, 'signal': SignalType.HOLD, 'price': 0.0}
            
            # Make the call - buy, sell, or hold?
            signal = self._generate_signal(current_indicators)
            
            return {
                'symbol': symbol,
                'signal': signal,
                'price': current_price,
                'rsi': current_indicators.get('rsi', 50)
            }
            
        except Exception as e:
            print(f"Error analyzing {symbol}: {e}")
            return {'symbol': symbol, 'signal': SignalType.HOLD, 'price': 0.0}
    
    def _generate_signal(self, indicators: Dict) -> SignalType:
        """Generate trading signals based on technical indicators.
        
        We keep it simple here - RSI below 30 means the stock is oversold (time to buy),
        RSI above 70 means it's overbought (time to sell). Everything else, we just wait.
        """
        try:
            rsi = indicators.get('rsi', 50)
            
            # Our simple but effective trading rules
            if rsi < 30:
                return SignalType.BUY  # Stock looks oversold, might be a good buy
            elif rsi > 70:
                return SignalType.SELL  # Stock looks overbought, time to take profits
            else:
                return SignalType.HOLD  # Nothing exciting happening, let's wait
                
        except Exception as e:
            print(f"Error generating signal: {e}")
            return SignalType.HOLD
    
    def check_stop_loss(self, symbol: str) -> bool:
        """Check if we need to cut our losses on a position.
        
        Nobody likes losing money, but sometimes you have to cut your losses
        before they get worse. This checks if we're down more than our comfort level.
        """
        try:
            positions = self.alpaca_client.get_positions()
            if symbol not in positions:
                return False  # Can't lose money on a position we don't have
            
            position = positions[symbol]
            current_price = self.alpaca_client.get_current_price(symbol)
            avg_price = position['avg_entry_price']
            
            # Figure out how much we're down (if at all)
            loss_percent = ((avg_price - current_price) / avg_price) * 100
            
            # Time to bail if we're down more than our threshold
            return loss_percent >= self.stop_loss_percent
            
        except Exception as e:
            print(f"Error checking stop loss for {symbol}: {e}")
            return False

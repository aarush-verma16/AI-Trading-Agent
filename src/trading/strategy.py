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
    def __init__(self, alpaca_client: AlpacaClient):
        self.alpaca_client = alpaca_client
        self.indicators = TechnicalIndicators()
        self.position_size = config.position_size
        self.stop_loss_percent = config.stop_loss_percent
    
    def analyze_symbol(self, symbol: str) -> Dict:
        try:
            # Get historical data
            historical_data = self.alpaca_client.get_historical_data(symbol, limit=50)
            if historical_data.empty:
                return {'symbol': symbol, 'signal': SignalType.HOLD, 'price': 0.0}
            
            # Calculate indicators
            data_with_indicators = self.indicators.calculate_all_indicators(historical_data)
            current_indicators = self.indicators.get_current_indicators(data_with_indicators)
            
            # Get current price
            current_price = self.alpaca_client.get_current_price(symbol)
            if current_price == 0:
                return {'symbol': symbol, 'signal': SignalType.HOLD, 'price': 0.0}
            
            # Generate signal based on RSI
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
        try:
            rsi = indicators.get('rsi', 50)
            
            # Simple RSI-based signals: RSI < 30 → buy, RSI > 70 → sell
            if rsi < 30:
                return SignalType.BUY
            elif rsi > 70:
                return SignalType.SELL
            else:
                return SignalType.HOLD
                
        except Exception as e:
            print(f"Error generating signal: {e}")
            return SignalType.HOLD
    
    def check_stop_loss(self, symbol: str) -> bool:
        try:
            positions = self.alpaca_client.get_positions()
            if symbol not in positions:
                return False
            
            position = positions[symbol]
            current_price = self.alpaca_client.get_current_price(symbol)
            avg_price = position['avg_entry_price']
            
            # Calculate loss percentage
            loss_percent = ((avg_price - current_price) / avg_price) * 100
            
            return loss_percent >= self.stop_loss_percent
            
        except Exception as e:
            print(f"Error checking stop loss for {symbol}: {e}")
            return False

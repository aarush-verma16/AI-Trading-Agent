from typing import Dict, List
from ..data.alpaca_client import AlpacaClient
from ..trading.strategy import TradingStrategy, SignalType
from ..utils.config import config


class TradeExecutor:
    def __init__(self, alpaca_client: AlpacaClient, strategy: TradingStrategy):
        self.alpaca_client = alpaca_client
        self.strategy = strategy
        self.position_size = config.position_size
    
    def execute_trading_cycle(self, symbols: List[str]) -> Dict:
        results = {'orders_placed': 0, 'errors': []}
        
        try:
            for symbol in symbols:
                # Analyze symbol
                analysis = self.strategy.analyze_symbol(symbol)
                signal = analysis['signal']
                
                # Execute trade if signal is not HOLD
                if signal != SignalType.HOLD:
                    order_result = self.execute_trade(symbol, signal, analysis['price'])
                    if order_result['success']:
                        results['orders_placed'] += 1
                    else:
                        results['errors'].append(f"{symbol}: {order_result.get('error', 'Unknown error')}")
                
                # Check stop loss for existing positions
                if self.strategy.check_stop_loss(symbol):
                    self.close_position(symbol)
            
            return results
            
        except Exception as e:
            results['errors'].append(f"Trading cycle error: {e}")
            return results
    
    def execute_trade(self, symbol: str, signal: SignalType, price: float) -> Dict:
        try:
            # Calculate quantity based on position size
            qty = int(self.position_size / price)
            if qty < 1:
                qty = 1
            
            # Determine order side
            side = signal.value  # "buy" or "sell"
            
            # Place order
            order_result = self.alpaca_client.place_order(symbol, qty, side)
            
            if order_result['success']:
                print(f"Order placed: {side} {qty} shares of {symbol} at ${price:.2f}")
                return {'success': True, 'order_id': order_result['order_id']}
            else:
                return {'success': False, 'error': order_result['error']}
                
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def close_position(self, symbol: str) -> Dict:
        try:
            positions = self.alpaca_client.get_positions()
            if symbol not in positions:
                return {'success': False, 'error': 'No position found'}
            
            position = positions[symbol]
            qty = abs(position['qty'])
            side = 'sell' if position['qty'] > 0 else 'buy'
            
            order_result = self.alpaca_client.place_order(symbol, qty, side)
            
            if order_result['success']:
                print(f"Stop-loss executed: {side} {qty} shares of {symbol}")
                return {'success': True}
            else:
                return {'success': False, 'error': order_result['error']}
                
        except Exception as e:
            return {'success': False, 'error': str(e)}

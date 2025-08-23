import sys
import os
import time

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.data.alpaca_client import AlpacaClient
from src.trading.strategy import TradingStrategy
from src.trading.executor import TradeExecutor
from src.monitoring.logger import logger
from src.utils.config import config


class TradingAgent:
    def __init__(self):
        self.alpaca_client = AlpacaClient()
        self.strategy = TradingStrategy(self.alpaca_client)
        self.executor = TradeExecutor(self.alpaca_client, self.strategy)
        self.running = False
    
    def run(self):
        logger.info("Starting AI Trading Agent")
        print("🤖 AI Trading Agent Started")
        print(f"Monitoring symbols: {', '.join(config.symbols)}")
        
        self.running = True
        cycle = 0
        
        try:
            while self.running:
                cycle += 1
                print(f"\n--- Trading Cycle #{cycle} ---")
                
                # Check if market is open
                if not self.alpaca_client.is_market_open():
                    print("Market is closed. Waiting...")
                    time.sleep(300)  # Wait 5 minutes
                    continue
                
                # Execute trading cycle
                try:
                    results = self.executor.execute_trading_cycle(config.symbols)
                    
                    print(f"Cycle complete: {results['orders_placed']} orders placed")
                    if results['errors']:
                        print(f"Errors: {'; '.join(results['errors'])}")
                    
                except Exception as e:
                    logger.error(f"Trading cycle error: {e}")
                    print(f"Error in trading cycle: {e}")
                
                # Wait before next cycle
                print("Waiting 60 seconds until next cycle...")
                time.sleep(60)
                
        except KeyboardInterrupt:
            print("\n⏹️ Stopping trading agent...")
            self.running = False
        except Exception as e:
            logger.error(f"Trading agent error: {e}")
            print(f"Trading agent error: {e}")


def main():
    try:
        agent = TradingAgent()
        agent.run()
    except Exception as e:
        logger.error(f"Failed to start trading agent: {e}")
        print(f"Failed to start trading agent: {e}")


if __name__ == "__main__":
    main()

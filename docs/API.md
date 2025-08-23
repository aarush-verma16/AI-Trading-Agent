# API Documentation

## Trading Agent Core API

### Configuration
The trading agent uses environment variables for configuration:

```python
from src.utils.config import config

# Access configuration
symbols = config.symbols
position_size = config.position_size
stop_loss_percent = config.stop_loss_percent
```

### Alpaca Client
```python
from src.data.alpaca_client import AlpacaClient

client = AlpacaClient()

# Get historical data
data = client.get_historical_data("AAPL", limit=100)

# Get current price
price = client.get_current_price("AAPL")

# Place order
result = client.place_order("AAPL", 10, "buy")

# Get positions
positions = client.get_positions()

# Get account info
account = client.get_account()
```

### Trading Strategy
```python
from src.trading.strategy import TradingStrategy, SignalType

strategy = TradingStrategy(alpaca_client)

# Analyze symbol
analysis = strategy.analyze_symbol("AAPL")
# Returns: {'symbol': 'AAPL', 'signal': SignalType.BUY, 'price': 150.0, 'rsi': 25.0}

# Check stop loss
should_close = strategy.check_stop_loss("AAPL")
```

### Trade Executor
```python
from src.trading.executor import TradeExecutor

executor = TradeExecutor(alpaca_client, strategy)

# Execute trading cycle
results = executor.execute_trading_cycle(["AAPL", "GOOGL"])
# Returns: {'orders_placed': 2, 'errors': []}

# Execute single trade
result = executor.execute_trade("AAPL", SignalType.BUY, 150.0)

# Close position
result = executor.close_position("AAPL")
```

### Logging
```python
from src.monitoring.logger import logger

logger.info("Trading cycle started")
logger.error("Order failed")
logger.warning("Stop loss triggered")
```

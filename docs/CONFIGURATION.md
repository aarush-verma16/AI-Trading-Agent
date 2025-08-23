# Configuration Guide

## Environment Variables

Create a `.env` file in the project root with the following variables:

### Required Variables
```bash
# Alpaca API Configuration
ALPACA_API_KEY=your_alpaca_api_key_here
ALPACA_SECRET_KEY=your_alpaca_secret_key_here
ALPACA_BASE_URL=https://paper-api.alpaca.markets

# Trading Configuration
SYMBOLS=AAPL,GOOGL,MSFT,TSLA,AMZN
POSITION_SIZE=1000
STOP_LOSS_PERCENT=2.0
```

### Optional Variables
```bash
# News API (for sentiment analysis)
NEWS_API_KEY=your_newsapi_key_here
```

## Configuration Details

### Alpaca API Setup
1. Sign up at [Alpaca Markets](https://alpaca.markets/)
2. Generate API keys from your dashboard
3. For paper trading: Use `https://paper-api.alpaca.markets`
4. For live trading: Use `https://api.alpaca.markets`

### Trading Parameters
- **SYMBOLS**: Comma-separated list of stock symbols to trade
- **POSITION_SIZE**: Dollar amount to invest per trade (default: $1000)
- **STOP_LOSS_PERCENT**: Stop loss percentage (default: 2.0%)

### NewsAPI Setup (Optional)
1. Sign up at [NewsAPI](https://newsapi.org/)
2. Get your free API key
3. Add to `.env` for news sentiment features

## Configuration Access

The configuration is automatically loaded from environment variables:

```python
from src.utils.config import config

print(f"Trading symbols: {config.symbols}")
print(f"Position size: ${config.position_size}")
print(f"Stop loss: {config.stop_loss_percent}%")
```

## Security Notes
- Never commit `.env` files to version control
- Use `.env.example` as a template
- Rotate API keys regularly
- Use paper trading for testing

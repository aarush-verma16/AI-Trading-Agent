# 🤖 AI Trading Agent

A simplified, production-ready AI trading agent built with Python for real-time automated trading with Alpaca API integration. Streamlined for minimal complexity while maintaining core functionality.

## 🌟 Features

- **Real-time Data Collection**: Live market data via Alpaca API
- **Technical Analysis**: RSI-based trading signals using TA-Lib
- **Rule-based Trading**: Simple buy/sell signals (RSI < 30 → buy, RSI > 70 → sell)
- **Risk Management**: 2% stop-loss protection
- **Essential Logging**: Basic logging for trades and errors
- **Paper & Live Trading**: Support for both paper and live trading modes
- **Clean Architecture**: Minimal, maintainable codebase

## 📁 Project Structure

```
ai_trading_agent/
├── src/                         # Source code
│   ├── data/                    # Data collection modules
│   │   ├── __init__.py
│   │   ├── alpaca_client.py     # Alpaca API integration
│   │   └── news_client.py       # News API (optional)
│   ├── analysis/                # Technical analysis
│   │   ├── __init__.py
│   │   └── technical_indicators.py  # RSI and MACD indicators
│   ├── trading/                 # Trading logic
│   │   ├── __init__.py
│   │   ├── strategy.py          # Simple RSI strategy
│   │   └── executor.py          # Trade execution
│   ├── monitoring/              # Logging and monitoring
│   │   ├── __init__.py
│   │   └── logger.py            # Simple logging
│   └── utils/                   # Utilities
│       ├── __init__.py
│       └── config.py            # Environment-based config
├── scripts/                     # Utility scripts
│   ├── run_agent.py             # Main agent runner
│   └── setup.py                 # Setup script
├── tests/                       # Unit tests
│   ├── __init__.py
│   └── test_trading.py          # Trading tests
├── docs/                        # Documentation
│   ├── API.md                   # API documentation
│   ├── CONFIGURATION.md         # Configuration guide
│   └── DEPLOYMENT.md            # Deployment guide
├── data/                        # Data storage (created at runtime)
├── logs/                        # Log files (created at runtime)
├── .env.example                 # Environment template
├── .gitignore                   # Git ignore rules
├── .dockerignore                # Docker ignore rules
├── Dockerfile                   # Docker configuration
├── docker-compose.yml           # Docker Compose setup
├── requirements.txt             # Python dependencies
└── main.py                      # Entry point
```

## 🚀 Quick Start

### Option 1: Docker Deployment (Recommended)

```bash
# 1. Clone the project
cd ai_trading_agent

# 2. Copy and configure environment
cp .env.example .env
# Edit .env with your API keys

# 3. Run with Docker Compose
docker-compose up -d

# 4. View logs
docker-compose logs -f ai-trading-agent
```

### Option 2: Local Installation

```bash
# 1. Clone the project
cd ai_trading_agent

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
cp .env.example .env
# Edit .env with your API keys

# 4. Run the agent
python main.py
```

## ⚙️ Configuration

### 1. Environment Setup
Copy the example environment file:
```bash
cp .env.example .env
```

### 2. API Keys Configuration
Edit `.env` with your credentials:
```bash
# Alpaca API (Required)
ALPACA_API_KEY=your_alpaca_key_here
ALPACA_SECRET_KEY=your_alpaca_secret_here
ALPACA_BASE_URL=https://paper-api.alpaca.markets

# Trading Parameters
SYMBOLS=AAPL,GOOGL,MSFT,TSLA,AMZN
POSITION_SIZE=1000
STOP_LOSS_PERCENT=2.0

# News API (Optional)
NEWS_API_KEY=your_newsapi_key_here
```

### 3. API Setup Guide

**Alpaca API (Required):**
1. Sign up at [Alpaca Markets](https://alpaca.markets/)
2. Generate API keys from your dashboard
3. Use paper trading URL for testing: `https://paper-api.alpaca.markets`
4. For live trading: `https://api.alpaca.markets`

**NewsAPI (Optional):**
1. Sign up at [NewsAPI](https://newsapi.org/)
2. Get your free API key for news sentiment analysis

## 🐳 Docker Deployment

### Quick Start
```bash
docker-compose up -d
```

### Manual Docker Commands
```bash
# Build image
docker build -t ai-trading-agent .

# Run container
docker run -d \
  --name ai-trading-agent \
  --env-file .env \
  -v $(pwd)/logs:/app/logs \
  -v $(pwd)/data:/app/data \
  ai-trading-agent
```

### Docker Features
- Persistent logging via volume mounts
- Health checks for monitoring
- Automatic restart on failure
- Optimized image with TA-Lib pre-installed

## 🎯 Trading Strategy

### Core Logic
- **Buy Signal**: RSI < 30 (oversold condition)
- **Sell Signal**: RSI > 70 (overbought condition)  
- **Stop Loss**: Automatic 2% loss protection
- **Position Size**: Fixed dollar amount per trade ($1000 default)

### Risk Management
- Stop-loss triggers at 2% unrealized loss
- Market hours validation
- Position size limits based on account balance

## 📝 Logging

Simple logging system with:
- **Console Output**: Real-time trading activity
- **File Logging**: Persistent logs in `logs/trading.log`
- **Trade Tracking**: All orders and executions logged
- **Error Handling**: Comprehensive error logging

## 📚 Documentation

- **[API Documentation](docs/API.md)**: Core API usage and examples
- **[Configuration Guide](docs/CONFIGURATION.md)**: Environment setup and parameters
- **[Deployment Guide](docs/DEPLOYMENT.md)**: Docker deployment instructions

## 🧪 Testing

Test the installation:
```bash
# Test configuration
python -c "from src.utils.config import config; print('Config OK')"

# Test Alpaca connection
python -c "from src.data.alpaca_client import AlpacaClient; print('Alpaca OK')"

# Test indicators
python -c "from src.analysis.technical_indicators import TechnicalIndicators; print('TA-Lib OK')"
```

## 🔍 Troubleshooting

### Common Issues

**TA-Lib Installation:**
```bash
pip install TA-Lib
# On Windows: pip install --find-links=https://download.lfd.uci.edu/pythonlibs/archived/ TA-Lib
```

**API Connection:**
- Verify API keys in `.env` file
- Check network connectivity
- Ensure correct base URL for paper/live trading

**Permissions:**
- Ensure write permissions for `logs/` directory
- Check Docker volume permissions

## 🛡️ Risk Management

**Built-in Protections:**
- 2% automatic stop-loss protection
- Market hours validation
- Position size limits
- Account balance checks

**Important Disclaimers:**
- Start with paper trading to test strategies
- All trading involves risk of loss
- Ensure compliance with local regulations
- Consult professionals for tax implications

## 🤝 Development

**Code Style:**
- Follow PEP 8 guidelines
- Use type hints where appropriate
- Add docstrings to functions
- Include unit tests for new features

**Architecture:**
- Clean, minimal codebase
- Environment-based configuration
- Modular design for easy extension
- Ready for React frontend integration

---

**⚠️ Risk Warning**: Trading involves substantial risk of loss. This software is provided for educational purposes. Always test with paper trading first and never risk more than you can afford to lose.

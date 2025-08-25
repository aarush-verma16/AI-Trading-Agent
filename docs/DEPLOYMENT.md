# Deployment Guide

## Local Deployment

### Prerequisites
- Python 3.8 or higher
- pip package manager
- API keys configured in `.env` file

### Installation Steps
```bash
# 1. Clone or download the project
cd ai_trading_agent

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
cp .env.example .env
# Edit .env with your API keys

# 4. Run the setup script
python scripts/setup.py

# 5. Start the trading agent
python main.py
```

### Environment Variables
Ensure your `.env` file contains:
```bash
ALPACA_API_KEY=your_key_here
ALPACA_SECRET_KEY=your_secret_here
ALPACA_BASE_URL=https://paper-api.alpaca.markets
SYMBOLS=AAPL,GOOGL,MSFT,TSLA
POSITION_SIZE=1000
STOP_LOSS_PERCENT=2.0
```

### Running as a Service

#### Windows (using Task Scheduler)
1. Open Task Scheduler
2. Create Basic Task
3. Set trigger (e.g., at startup)
4. Set action to start your Python script

#### Linux/Mac (using systemd or cron)
```bash
# Add to crontab for startup
@reboot cd /path/to/ai_trading_agent && python main.py

# Or create a systemd service
sudo systemctl enable your-trading-agent.service
```

### Monitoring
- Logs are stored in `logs/trading.log`
- Console output shows real-time activity
- Check `logs/` directory for detailed trading history

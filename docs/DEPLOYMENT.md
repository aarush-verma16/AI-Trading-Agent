# Deployment Guide

## Docker Deployment

### Prerequisites
- Docker and Docker Compose installed
- API keys configured in `.env` file

### Quick Start
```bash
# Build and run with Docker Compose
docker-compose up -d

# View logs
docker-compose logs -f ai-trading-agent

# Stop the service
docker-compose down
```

### Manual Docker Build
```bash
# Build the image
docker build -t ai-trading-agent .

# Run the container
docker run -d \
  --name ai-trading-agent \
  --env-file .env \
  -v $(pwd)/logs:/app/logs \
  -v $(pwd)/data:/app/data \
  -p 8000:8000 \
  ai-trading-agent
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

### Health Checks
The container includes health checks to monitor the application status.

### Volumes
- `./logs:/app/logs` - Persistent logging
- `./data:/app/data` - Data storage

### Ports
- `8000` - Reserved for future API endpoints

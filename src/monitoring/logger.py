"""
Logging utilities for the AI Trading Agent.

This keeps track of what our trading agent is doing - trades, errors, 
important events. Think of it as the agent's diary, helping us understand
what happened and when things go wrong.
"""

import logging
from pathlib import Path
from datetime import datetime


class TradingLogger:
    """
    Simple logging setup for our trading activities.
    
    Logs both to the console (so you can see what's happening in real-time)
    and to a file (so you can review what happened later).
    """
    def __init__(self):
        # Make sure we have a place to store our logs
        logs_dir = Path("logs")
        logs_dir.mkdir(exist_ok=True)
        
        # Set up logging to both console and file
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.StreamHandler(),  # Shows up in your terminal
                logging.FileHandler('logs/trading.log')  # Saved to file
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def info(self, message: str):
        """Log general information - trades, signals, etc."""
        self.logger.info(message)
    
    def error(self, message: str):
        """Log errors - API failures, calculation problems, etc."""
        self.logger.error(message)
    
    def warning(self, message: str):
        """Log warnings - things that aren't broken but worth noting."""
        self.logger.warning(message)
    
    def log_system_event(self, event_type: str, message: str, details: dict = None):
        """Log system events with optional details."""
        if details:
            self.logger.info(f"{event_type}: {message} - {details}")
        else:
            self.logger.info(f"{event_type}: {message}")


# Global logger instance
logger = TradingLogger()

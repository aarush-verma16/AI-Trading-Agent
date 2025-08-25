"""
Main entry point for the AI Trading Agent.

This is the simplest way to start the trading agent - just run this file
and it'll kick off the main trading loop.
"""

import sys
from pathlib import Path

# Make sure Python can find our source code
sys.path.append(str(Path(__file__).parent / "src"))

from scripts.run_agent import main as run_agent_main


if __name__ == "__main__":
    # Fire up the trading agent
    run_agent_main()

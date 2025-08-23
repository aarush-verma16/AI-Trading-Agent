import sys
from pathlib import Path

# Add src directory to Python path
sys.path.append(str(Path(__file__).parent / "src"))

from scripts.run_agent import main as run_agent_main


if __name__ == "__main__":
    run_agent_main()

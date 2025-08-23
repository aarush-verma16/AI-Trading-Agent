"""
Setup script for AI Trading Agent installation and configuration.

This script handles the initial setup of the trading agent including
dependency installation, directory creation, configuration validation,
and environment setup.
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path
import yaml


def create_directories():
    """Create necessary directories for the trading agent."""
    directories = [
        "logs",
        "data",
        "backups",
        "reports"
    ]
    
    print("📁 Creating directories...")
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"  ✅ Created: {directory}/")


def install_dependencies():
    """Install Python dependencies from requirements.txt."""
    print("📦 Installing dependencies...")
    
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
        ])
        print("  ✅ Dependencies installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"  ❌ Failed to install dependencies: {e}")
        return False
    
    return True


def setup_environment():
    """Setup environment configuration."""
    print("⚙️ Setting up environment...")
    
    # Check if .env exists
    if not Path(".env").exists():
        if Path(".env.example").exists():
            shutil.copy(".env.example", ".env")
            print("  ✅ Created .env file from .env.example")
            print("  ⚠️  Please edit .env file with your API keys")
        else:
            print("  ❌ .env.example not found")
            return False
    else:
        print("  ✅ .env file already exists")
    
    return True


def validate_configuration():
    """Validate configuration files."""
    print("🔍 Validating configuration...")
    
    # Check config.yaml
    config_path = Path("config/config.yaml")
    if config_path.exists():
        try:
            with open(config_path, 'r') as file:
                yaml.safe_load(file)
            print("  ✅ config.yaml is valid")
        except yaml.YAMLError as e:
            print(f"  ❌ config.yaml is invalid: {e}")
            return False
    else:
        print("  ❌ config/config.yaml not found")
        return False
    
    # Check logging.yaml
    logging_path = Path("config/logging.yaml")
    if logging_path.exists():
        try:
            with open(logging_path, 'r') as file:
                yaml.safe_load(file)
            print("  ✅ logging.yaml is valid")
        except yaml.YAMLError as e:
            print(f"  ❌ logging.yaml is invalid: {e}")
            return False
    else:
        print("  ❌ config/logging.yaml not found")
        return False
    
    return True


def check_api_keys():
    """Check if API keys are configured."""
    print("🔑 Checking API configuration...")
    
    env_path = Path(".env")
    if not env_path.exists():
        print("  ❌ .env file not found")
        return False
    
    required_keys = ["ALPACA_API_KEY", "ALPACA_SECRET_KEY"]
    optional_keys = ["NEWS_API_KEY"]
    
    with open(env_path, 'r') as file:
        env_content = file.read()
    
    missing_required = []
    for key in required_keys:
        if f"{key}=YOUR_" in env_content or key not in env_content:
            missing_required.append(key)
    
    if missing_required:
        print(f"  ❌ Missing required API keys: {', '.join(missing_required)}")
        return False
    else:
        print("  ✅ Required API keys configured")
    
    missing_optional = []
    for key in optional_keys:
        if f"{key}=YOUR_" in env_content or key not in env_content:
            missing_optional.append(key)
    
    if missing_optional:
        print(f"  ⚠️  Optional API keys not configured: {', '.join(missing_optional)}")
    
    return True


def run_tests():
    """Run basic system tests."""
    print("🧪 Running basic tests...")
    
    try:
        # Test imports
        sys.path.append(str(Path.cwd()))
        
        from src.utils.config import config
        print("  ✅ Configuration module imported")
        
        from src.monitoring.logger import logger
        print("  ✅ Logging module imported")
        
        from src.analysis.technical_indicators import TechnicalIndicators
        print("  ✅ Technical indicators module imported")
        
        # Test TA-Lib
        import talib
        print("  ✅ TA-Lib imported successfully")
        
        return True
        
    except ImportError as e:
        print(f"  ❌ Import test failed: {e}")
        return False
    except Exception as e:
        print(f"  ❌ Test failed: {e}")
        return False


def main():
    """Main setup function."""
    print("🤖 AI Trading Agent Setup")
    print("=" * 40)
    
    success = True
    
    # Create directories
    create_directories()
    
    # Install dependencies
    if not install_dependencies():
        success = False
    
    # Setup environment
    if not setup_environment():
        success = False
    
    # Validate configuration
    if not validate_configuration():
        success = False
    
    # Check API keys
    if not check_api_keys():
        success = False
    
    # Run tests
    if not run_tests():
        success = False
    
    print("=" * 40)
    
    if success:
        print("✅ Setup completed successfully!")
        print("\nNext steps:")
        print("1. Edit .env file with your API keys")
        print("2. Review config/config.yaml settings")
        print("3. Run: python scripts/run_agent.py --mode manual")
        print("4. Or run dashboard: streamlit run dashboard/streamlit_app.py")
    else:
        print("❌ Setup completed with errors!")
        print("Please fix the issues above before running the agent.")
    
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())

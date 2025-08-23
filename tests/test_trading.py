"""
Unit tests for the AI Trading Agent components.

This module contains comprehensive tests for the trading system including
technical indicators, strategy logic, data collection, and trade execution.
"""

import unittest
import asyncio
import pandas as pd
import numpy as np
from unittest.mock import Mock, patch, AsyncMock
from datetime import datetime, timedelta
import sys
import os

# Add src directory to path for testing
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.analysis.technical_indicators import TechnicalIndicators
from src.trading.strategy import TradingStrategy, SignalType
from src.utils.config import Config
from src.monitoring.logger import TradingLogger


class TestTechnicalIndicators(unittest.TestCase):
    """Test cases for technical indicators module."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.indicators = TechnicalIndicators()
        
        # Create sample OHLCV data
        dates = pd.date_range(start='2023-01-01', periods=100, freq='D')
        np.random.seed(42)  # For reproducible tests
        
        self.sample_data = pd.DataFrame({
            'open': 100 + np.random.randn(100).cumsum(),
            'high': 102 + np.random.randn(100).cumsum(),
            'low': 98 + np.random.randn(100).cumsum(),
            'close': 100 + np.random.randn(100).cumsum(),
            'volume': np.random.randint(1000, 10000, 100)
        }, index=dates)
        
        # Ensure high >= close >= low
        self.sample_data['high'] = np.maximum(
            self.sample_data[['open', 'close']].max(axis=1),
            self.sample_data['high']
        )
        self.sample_data['low'] = np.minimum(
            self.sample_data[['open', 'close']].min(axis=1),
            self.sample_data['low']
        )
    
    def test_rsi_calculation(self):
        """Test RSI calculation."""
        rsi = self.indicators.calculate_rsi(self.sample_data['close'])
        
        # RSI should be between 0 and 100
        self.assertTrue((rsi >= 0).all())
        self.assertTrue((rsi <= 100).all())
        
        # RSI should have some valid values (not all NaN)
        self.assertTrue(rsi.notna().sum() > 0)
    
    def test_macd_calculation(self):
        """Test MACD calculation."""
        macd_data = self.indicators.calculate_macd(self.sample_data['close'])
        
        # Should return dictionary with required keys
        self.assertIn('macd', macd_data)
        self.assertIn('signal', macd_data)
        self.assertIn('histogram', macd_data)
        
        # All series should have same length
        self.assertEqual(len(macd_data['macd']), len(self.sample_data))
        self.assertEqual(len(macd_data['signal']), len(self.sample_data))
        self.assertEqual(len(macd_data['histogram']), len(self.sample_data))
    
    def test_moving_averages(self):
        """Test moving average calculations."""
        sma_20 = self.indicators.calculate_sma(self.sample_data['close'], 20)
        ema_20 = self.indicators.calculate_ema(self.sample_data['close'], 20)
        
        # Should have same length as input
        self.assertEqual(len(sma_20), len(self.sample_data))
        self.assertEqual(len(ema_20), len(self.sample_data))
        
        # EMA should react faster than SMA (more recent values)
        # This is a simplified test - in practice would need more sophisticated comparison
        self.assertTrue(sma_20.notna().sum() > 0)
        self.assertTrue(ema_20.notna().sum() > 0)
    
    def test_bollinger_bands(self):
        """Test Bollinger Bands calculation."""
        bb_data = self.indicators.calculate_bollinger_bands(self.sample_data['close'])
        
        # Should return dictionary with required keys
        self.assertIn('upper', bb_data)
        self.assertIn('middle', bb_data)
        self.assertIn('lower', bb_data)
        
        # Upper band should be above middle, middle above lower
        valid_data = bb_data['upper'].notna() & bb_data['middle'].notna() & bb_data['lower'].notna()
        if valid_data.any():
            self.assertTrue((bb_data['upper'][valid_data] >= bb_data['middle'][valid_data]).all())
            self.assertTrue((bb_data['middle'][valid_data] >= bb_data['lower'][valid_data]).all())
    
    def test_all_indicators(self):
        """Test calculation of all indicators together."""
        result = self.indicators.calculate_all_indicators(self.sample_data)
        
        # Should contain original columns plus indicators
        expected_columns = ['open', 'high', 'low', 'close', 'volume', 'rsi', 'macd', 'macd_signal']
        for col in expected_columns:
            self.assertIn(col, result.columns)
        
        # Should have same number of rows
        self.assertEqual(len(result), len(self.sample_data))
    
    def test_signal_generation(self):
        """Test trading signal generation."""
        # Test RSI signals
        rsi_values = pd.Series([25, 35, 75, 85, 50])  # oversold, normal, overbought, overbought, normal
        rsi_signals = self.indicators.generate_rsi_signals(rsi_values)
        
        # Should generate buy signal for oversold (25)
        self.assertEqual(rsi_signals.iloc[0], 1)
        
        # Should generate sell signal for overbought (75, 85)
        self.assertEqual(rsi_signals.iloc[2], -1)
        self.assertEqual(rsi_signals.iloc[3], -1)
    
    def test_current_indicators(self):
        """Test getting current indicator values."""
        data_with_indicators = self.indicators.calculate_all_indicators(self.sample_data)
        current = self.indicators.get_current_indicators(data_with_indicators)
        
        # Should return dictionary
        self.assertIsInstance(current, dict)
        
        # Should contain key indicators
        if 'rsi' in data_with_indicators.columns:
            self.assertIn('rsi', current)
        if 'macd' in data_with_indicators.columns:
            self.assertIn('macd', current)


class TestTradingStrategy(unittest.TestCase):
    """Test cases for trading strategy module."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Mock clients
        self.mock_alpaca_client = Mock()
        self.mock_news_client = Mock()
        
        # Create strategy instance
        self.strategy = TradingStrategy(self.mock_alpaca_client, self.mock_news_client)
    
    def test_technical_signal_generation(self):
        """Test technical signal generation logic."""
        # Test oversold condition (RSI < 30)
        indicators = {'rsi': 25, 'macd': 0.5, 'macd_signal': 0.3}
        signal = self.strategy._generate_technical_signal(indicators)
        self.assertEqual(signal, SignalType.STRONG_BUY)  # RSI oversold + MACD bullish
        
        # Test overbought condition (RSI > 70)
        indicators = {'rsi': 75, 'macd': -0.5, 'macd_signal': -0.3}
        signal = self.strategy._generate_technical_signal(indicators)
        self.assertEqual(signal, SignalType.STRONG_SELL)  # RSI overbought + MACD bearish
        
        # Test neutral condition
        indicators = {'rsi': 50, 'macd': 0.1, 'macd_signal': 0.1}
        signal = self.strategy._generate_technical_signal(indicators)
        self.assertEqual(signal, SignalType.HOLD)
    
    def test_signal_combination(self):
        """Test combination of technical and sentiment signals."""
        # Test technical signal with positive sentiment
        technical_signal = SignalType.BUY
        news_sentiment = {
            'available': True,
            'sentiment_score': 0.5,
            'sentiment_category': 'positive'
        }
        
        combined = self.strategy._combine_signals(technical_signal, news_sentiment)
        self.assertEqual(combined, SignalType.STRONG_BUY)
        
        # Test conflicting signals
        technical_signal = SignalType.BUY
        news_sentiment = {
            'available': True,
            'sentiment_score': -0.5,
            'sentiment_category': 'negative'
        }
        
        combined = self.strategy._combine_signals(technical_signal, news_sentiment)
        self.assertEqual(combined, SignalType.HOLD)
    
    def test_confidence_calculation(self):
        """Test confidence score calculation."""
        # High confidence scenario
        indicators = {'rsi': 20, 'macd_histogram': 0.5}  # Extreme RSI + strong MACD
        news_sentiment = {
            'available': True,
            'sentiment_score': 0.8,
            'article_count': 10
        }
        
        confidence = self.strategy._calculate_confidence(indicators, news_sentiment)
        self.assertGreater(confidence, 0.5)  # Should be high confidence
        
        # Low confidence scenario
        indicators = {'rsi': 50, 'macd_histogram': 0.1}  # Neutral indicators
        news_sentiment = {'available': False}
        
        confidence = self.strategy._calculate_confidence(indicators, news_sentiment)
        self.assertLessEqual(confidence, 0.7)  # Should be lower confidence
    
    def test_can_trade_logic(self):
        """Test trading permission logic."""
        # Mock market open
        self.mock_alpaca_client.is_market_open.return_value = True
        
        # Test normal conditions
        self.strategy.daily_pnl = 0
        self.strategy.positions = {}
        
        can_trade = self.strategy._can_trade('AAPL', SignalType.BUY)
        self.assertTrue(can_trade)
        
        # Test daily loss limit
        self.strategy.daily_pnl = -600  # Exceeds max daily loss
        can_trade = self.strategy._can_trade('AAPL', SignalType.BUY)
        self.assertFalse(can_trade)
        
        # Test market closed
        self.mock_alpaca_client.is_market_open.return_value = False
        self.strategy.daily_pnl = 0
        
        can_trade = self.strategy._can_trade('AAPL', SignalType.BUY)
        self.assertFalse(can_trade)


class TestConfiguration(unittest.TestCase):
    """Test cases for configuration management."""
    
    def test_config_loading(self):
        """Test configuration loading and validation."""
        # This would test with a mock config file
        # For now, test that config can be imported
        from src.utils.config import config
        
        # Test that required attributes exist
        self.assertTrue(hasattr(config, 'symbols'))
        self.assertTrue(hasattr(config, 'position_size'))
        self.assertTrue(hasattr(config, 'stop_loss_percent'))
    
    def test_config_validation(self):
        """Test configuration validation."""
        # Test that position size is positive
        from src.utils.config import config
        
        if hasattr(config, 'position_size'):
            self.assertGreater(config.position_size, 0)
        
        if hasattr(config, 'stop_loss_percent'):
            self.assertGreater(config.stop_loss_percent, 0)
            self.assertLess(config.stop_loss_percent, 100)


class TestLogging(unittest.TestCase):
    """Test cases for logging system."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.logger = TradingLogger()
    
    def test_trade_signal_logging(self):
        """Test trade signal logging."""
        # This is more of an integration test
        # In practice, would mock the logging handlers
        try:
            self.logger.log_trade_signal(
                symbol='AAPL',
                signal='BUY',
                price=150.0,
                indicators={'rsi': 25, 'macd': 0.5},
                confidence=0.8
            )
            # If no exception, logging works
            self.assertTrue(True)
        except Exception as e:
            self.fail(f"Trade signal logging failed: {e}")
    
    def test_error_logging(self):
        """Test error logging."""
        try:
            test_error = Exception("Test error")
            self.logger.log_error(
                component='TEST',
                error=test_error,
                context={'test': True}
            )
            # If no exception, logging works
            self.assertTrue(True)
        except Exception as e:
            self.fail(f"Error logging failed: {e}")


class AsyncTestCase(unittest.TestCase):
    """Base class for async test cases."""
    
    def setUp(self):
        """Set up async test environment."""
        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)
    
    def tearDown(self):
        """Clean up async test environment."""
        self.loop.close()
    
    def async_test(self, coro):
        """Helper to run async tests."""
        return self.loop.run_until_complete(coro)


class TestAsyncComponents(AsyncTestCase):
    """Test cases for async components."""
    
    def test_async_analysis(self):
        """Test async analysis methods."""
        # This would test async methods with mocked clients
        # For now, just test that async framework works
        
        async def dummy_async():
            await asyncio.sleep(0.01)
            return True
        
        result = self.async_test(dummy_async())
        self.assertTrue(result)


def run_tests():
    """Run all tests."""
    # Create test suite
    test_suite = unittest.TestSuite()
    
    # Add test cases
    test_classes = [
        TestTechnicalIndicators,
        TestTradingStrategy,
        TestConfiguration,
        TestLogging,
        TestAsyncComponents
    ]
    
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        test_suite.addTests(tests)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    return result.wasSuccessful()


if __name__ == '__main__':
    # Run tests when script is executed directly
    success = run_tests()
    sys.exit(0 if success else 1)

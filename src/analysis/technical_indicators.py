"""
Technical indicators module using TA-Lib for market analysis.

This is where we do the math on stock prices to figure out what's happening.
We calculate things like RSI (is a stock oversold or overbought?) and MACD
(is momentum shifting?). Think of these as the gauges on your car dashboard,
but for trading.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional, Any

# Try to import talib, fall back to manual calculation if not available
try:
    import talib
    HAS_TALIB = True
except ImportError:
    HAS_TALIB = False
    print("TA-Lib not available, using manual calculations")

from ..monitoring.logger import logger
from ..utils.config import config


class TechnicalIndicators:
    """
    Your technical analysis toolkit.
    
    This class handles all the number crunching for technical indicators.
    Feed it price data, and it'll tell you what the indicators are saying
    about whether to buy, sell, or just wait and see.
    """
    
    def __init__(self):
        """Initialize technical indicators calculator."""
        self.rsi_period = config.rsi_period
        self.macd_params = config.macd_params
        self.rsi_oversold = config.rsi_oversold
        self.rsi_overbought = config.rsi_overbought
        
        logger.log_system_event(
            "INDICATORS_INIT",
            "Technical indicators module initialized",
            {
                "rsi_period": self.rsi_period,
                "rsi_oversold": self.rsi_oversold,
                "rsi_overbought": self.rsi_overbought,
                "macd_params": self.macd_params
            }
        )
    
    def calculate_rsi(self, prices: pd.Series, period: int = None) -> pd.Series:
        """
        Calculate Relative Strength Index (RSI).
        
        Args:
            prices: Series of closing prices
            period: RSI calculation period (default from config)
            
        Returns:
            Series of RSI values
        """
        try:
            if period is None:
                period = self.rsi_period
            
            if HAS_TALIB:
                # Use TA-Lib if available
                price_array = prices.values.astype(float)
                rsi_values = talib.RSI(price_array, timeperiod=period)
                return pd.Series(rsi_values, index=prices.index, name='RSI')
            else:
                # Manual RSI calculation
                return self._calculate_rsi_manual(prices, period)
            
        except Exception as e:
            print(f"Error calculating RSI: {e}")
            return pd.Series([np.nan] * len(prices), index=prices.index, name='RSI')
    
    def _calculate_rsi_manual(self, prices: pd.Series, period: int) -> pd.Series:
        """
        Manual RSI calculation when TA-Lib is not available.
        
        RSI = 100 - (100 / (1 + RS))
        RS = Average Gain / Average Loss
        """
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        return pd.Series(rsi, index=prices.index, name='RSI')
    
    def calculate_macd(self, prices: pd.Series, fast_period: int = None,
                      slow_period: int = None, signal_period: int = None) -> Dict[str, pd.Series]:
        """
        Calculate MACD (Moving Average Convergence Divergence).
        
        Args:
            prices: Series of closing prices
            fast_period: Fast EMA period
            slow_period: Slow EMA period
            signal_period: Signal line EMA period
            
        Returns:
            Dictionary containing MACD line, signal line, and histogram
        """
        try:
            # Use config defaults if not provided
            if fast_period is None:
                fast_period = self.macd_params['fast_period']
            if slow_period is None:
                slow_period = self.macd_params['slow_period']
            if signal_period is None:
                signal_period = self.macd_params['signal_period']
            
            # Convert to numpy array for TA-Lib
            price_array = prices.values.astype(float)
            
            # Calculate MACD using TA-Lib
            macd_line, macd_signal, macd_histogram = talib.MACD(
                price_array,
                fastperiod=fast_period,
                slowperiod=slow_period,
                signalperiod=signal_period
            )
            
            # Convert to pandas Series
            result = {
                'macd': pd.Series(macd_line, index=prices.index, name='MACD'),
                'signal': pd.Series(macd_signal, index=prices.index, name='MACD_Signal'),
                'histogram': pd.Series(macd_histogram, index=prices.index, name='MACD_Histogram')
            }
            
            return result
            
        except Exception as e:
            logger.log_error("MACD_CALCULATION", e, {
                "fast_period": fast_period,
                "slow_period": slow_period,
                "signal_period": signal_period
            })
            return {
                'macd': pd.Series(dtype=float),
                'signal': pd.Series(dtype=float),
                'histogram': pd.Series(dtype=float)
            }
    
    def calculate_sma(self, prices: pd.Series, period: int) -> pd.Series:
        """
        Calculate Simple Moving Average (SMA).
        
        Args:
            prices: Series of closing prices
            period: Moving average period
            
        Returns:
            Series of SMA values
        """
        try:
            price_array = prices.values.astype(float)
            sma_values = talib.SMA(price_array, timeperiod=period)
            
            return pd.Series(sma_values, index=prices.index, name=f'SMA_{period}')
            
        except Exception as e:
            logger.log_error("SMA_CALCULATION", e, {"period": period})
            return pd.Series(dtype=float)
    
    def calculate_ema(self, prices: pd.Series, period: int) -> pd.Series:
        """
        Calculate Exponential Moving Average (EMA).
        
        Args:
            prices: Series of closing prices
            period: Moving average period
            
        Returns:
            Series of EMA values
        """
        try:
            price_array = prices.values.astype(float)
            ema_values = talib.EMA(price_array, timeperiod=period)
            
            return pd.Series(ema_values, index=prices.index, name=f'EMA_{period}')
            
        except Exception as e:
            logger.log_error("EMA_CALCULATION", e, {"period": period})
            return pd.Series(dtype=float)
    
    def calculate_bollinger_bands(self, prices: pd.Series, period: int = 20,
                                 std_dev: float = 2.0) -> Dict[str, pd.Series]:
        """
        Calculate Bollinger Bands.
        
        Args:
            prices: Series of closing prices
            period: Moving average period
            std_dev: Standard deviation multiplier
            
        Returns:
            Dictionary containing upper, middle, and lower bands
        """
        try:
            price_array = prices.values.astype(float)
            
            upper, middle, lower = talib.BBANDS(
                price_array,
                timeperiod=period,
                nbdevup=std_dev,
                nbdevdn=std_dev,
                matype=0
            )
            
            return {
                'upper': pd.Series(upper, index=prices.index, name='BB_Upper'),
                'middle': pd.Series(middle, index=prices.index, name='BB_Middle'),
                'lower': pd.Series(lower, index=prices.index, name='BB_Lower')
            }
            
        except Exception as e:
            logger.log_error("BOLLINGER_CALCULATION", e, {"period": period})
            return {
                'upper': pd.Series(dtype=float),
                'middle': pd.Series(dtype=float),
                'lower': pd.Series(dtype=float)
            }
    
    def calculate_stochastic(self, high: pd.Series, low: pd.Series, close: pd.Series,
                           k_period: int = 14, d_period: int = 3) -> Dict[str, pd.Series]:
        """
        Calculate Stochastic Oscillator.
        
        Args:
            high: Series of high prices
            low: Series of low prices
            close: Series of closing prices
            k_period: %K period
            d_period: %D period
            
        Returns:
            Dictionary containing %K and %D values
        """
        try:
            high_array = high.values.astype(float)
            low_array = low.values.astype(float)
            close_array = close.values.astype(float)
            
            slowk, slowd = talib.STOCH(
                high_array, low_array, close_array,
                fastk_period=k_period,
                slowk_period=3,
                slowk_matype=0,
                slowd_period=d_period,
                slowd_matype=0
            )
            
            return {
                'k': pd.Series(slowk, index=close.index, name='Stoch_K'),
                'd': pd.Series(slowd, index=close.index, name='Stoch_D')
            }
            
        except Exception as e:
            logger.log_error("STOCHASTIC_CALCULATION", e, {
                "k_period": k_period,
                "d_period": d_period
            })
            return {
                'k': pd.Series(dtype=float),
                'd': pd.Series(dtype=float)
            }
    
    def calculate_all_indicators(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate all technical indicators for OHLCV data.
        
        Args:
            data: DataFrame with OHLCV columns
            
        Returns:
            DataFrame with all indicators added
        """
        try:
            result_df = data.copy()
            
            # Ensure we have the required columns
            required_columns = ['open', 'high', 'low', 'close', 'volume']
            if not all(col in data.columns for col in required_columns):
                raise ValueError(f"Data must contain columns: {required_columns}")
            
            # Calculate RSI
            result_df['rsi'] = self.calculate_rsi(data['close'])
            
            # Calculate MACD
            macd_data = self.calculate_macd(data['close'])
            result_df['macd'] = macd_data['macd']
            result_df['macd_signal'] = macd_data['signal']
            result_df['macd_histogram'] = macd_data['histogram']
            
            # Calculate moving averages
            result_df['sma_20'] = self.calculate_sma(data['close'], 20)
            result_df['sma_50'] = self.calculate_sma(data['close'], 50)
            result_df['ema_12'] = self.calculate_ema(data['close'], 12)
            result_df['ema_26'] = self.calculate_ema(data['close'], 26)
            
            # Calculate Bollinger Bands
            bb_data = self.calculate_bollinger_bands(data['close'])
            result_df['bb_upper'] = bb_data['upper']
            result_df['bb_middle'] = bb_data['middle']
            result_df['bb_lower'] = bb_data['lower']
            
            # Calculate Stochastic
            stoch_data = self.calculate_stochastic(data['high'], data['low'], data['close'])
            result_df['stoch_k'] = stoch_data['k']
            result_df['stoch_d'] = stoch_data['d']
            
            # Calculate additional indicators
            result_df['volume_sma'] = self.calculate_sma(data['volume'], 20)
            
            return result_df
            
        except Exception as e:
            logger.log_error("ALL_INDICATORS_CALCULATION", e)
            return data.copy()
    
    def generate_rsi_signals(self, rsi: pd.Series) -> pd.Series:
        """
        Generate trading signals based on RSI values.
        
        Args:
            rsi: Series of RSI values
            
        Returns:
            Series of trading signals (1=BUY, -1=SELL, 0=HOLD)
        """
        try:
            signals = pd.Series(0, index=rsi.index, name='rsi_signal')
            
            # Buy signal when RSI crosses above oversold level
            signals[rsi < self.rsi_oversold] = 1
            
            # Sell signal when RSI crosses above overbought level
            signals[rsi > self.rsi_overbought] = -1
            
            return signals
            
        except Exception as e:
            logger.log_error("RSI_SIGNALS", e)
            return pd.Series(0, index=rsi.index)
    
    def generate_macd_signals(self, macd_data: Dict[str, pd.Series]) -> pd.Series:
        """
        Generate trading signals based on MACD crossovers.
        
        Args:
            macd_data: Dictionary containing MACD line and signal line
            
        Returns:
            Series of trading signals (1=BUY, -1=SELL, 0=HOLD)
        """
        try:
            macd_line = macd_data['macd']
            signal_line = macd_data['signal']
            
            signals = pd.Series(0, index=macd_line.index, name='macd_signal')
            
            # Buy signal when MACD crosses above signal line
            macd_above_signal = macd_line > signal_line
            macd_above_signal_prev = macd_above_signal.shift(1)
            
            # Bullish crossover (MACD crosses above signal)
            bullish_crossover = macd_above_signal & ~macd_above_signal_prev
            signals[bullish_crossover] = 1
            
            # Bearish crossover (MACD crosses below signal)
            bearish_crossover = ~macd_above_signal & macd_above_signal_prev
            signals[bearish_crossover] = -1
            
            return signals
            
        except Exception as e:
            logger.log_error("MACD_SIGNALS", e)
            return pd.Series(0, index=macd_data['macd'].index)
    
    def generate_combined_signals(self, indicators_df: pd.DataFrame) -> pd.Series:
        """
        Generate combined trading signals from multiple indicators.
        
        Args:
            indicators_df: DataFrame with all calculated indicators
            
        Returns:
            Series of combined trading signals
        """
        try:
            # Generate individual signals
            rsi_signals = self.generate_rsi_signals(indicators_df['rsi'])
            
            macd_data = {
                'macd': indicators_df['macd'],
                'signal': indicators_df['macd_signal']
            }
            macd_signals = self.generate_macd_signals(macd_data)
            
            # Combine signals with weighted approach
            combined_signals = pd.Series(0, index=indicators_df.index, name='combined_signal')
            
            # Strong buy: Both RSI and MACD are bullish
            strong_buy = (rsi_signals == 1) & (macd_signals == 1)
            combined_signals[strong_buy] = 2
            
            # Buy: Either RSI or MACD is bullish
            buy = ((rsi_signals == 1) | (macd_signals == 1)) & ~strong_buy
            combined_signals[buy] = 1
            
            # Strong sell: Both RSI and MACD are bearish
            strong_sell = (rsi_signals == -1) & (macd_signals == -1)
            combined_signals[strong_sell] = -2
            
            # Sell: Either RSI or MACD is bearish
            sell = ((rsi_signals == -1) | (macd_signals == -1)) & ~strong_sell
            combined_signals[sell] = -1
            
            return combined_signals
            
        except Exception as e:
            logger.log_error("COMBINED_SIGNALS", e)
            return pd.Series(0, index=indicators_df.index)
    
    def get_current_indicators(self, data: pd.DataFrame) -> Dict[str, float]:
        """
        Get current (latest) values of all indicators.
        
        Args:
            data: DataFrame with OHLCV data and indicators
            
        Returns:
            Dictionary of current indicator values
        """
        try:
            if data.empty:
                return {}
            
            # Get the latest row
            latest = data.iloc[-1]
            
            indicators = {
                'rsi': latest.get('rsi', np.nan),
                'macd': latest.get('macd', np.nan),
                'macd_signal': latest.get('macd_signal', np.nan),
                'macd_histogram': latest.get('macd_histogram', np.nan),
                'sma_20': latest.get('sma_20', np.nan),
                'sma_50': latest.get('sma_50', np.nan),
                'ema_12': latest.get('ema_12', np.nan),
                'ema_26': latest.get('ema_26', np.nan),
                'bb_upper': latest.get('bb_upper', np.nan),
                'bb_middle': latest.get('bb_middle', np.nan),
                'bb_lower': latest.get('bb_lower', np.nan),
                'stoch_k': latest.get('stoch_k', np.nan),
                'stoch_d': latest.get('stoch_d', np.nan),
                'price': latest.get('close', np.nan)
            }
            
            # Remove NaN values
            indicators = {k: v for k, v in indicators.items() if not pd.isna(v)}
            
            return indicators
            
        except Exception as e:
            logger.log_error("CURRENT_INDICATORS", e)
            return {}
    
    def is_oversold(self, rsi_value: float) -> bool:
        """Check if RSI indicates oversold condition."""
        return rsi_value < self.rsi_oversold
    
    def is_overbought(self, rsi_value: float) -> bool:
        """Check if RSI indicates overbought condition."""
        return rsi_value > self.rsi_overbought
    
    def is_bullish_macd(self, macd_value: float, signal_value: float) -> bool:
        """Check if MACD indicates bullish condition."""
        return macd_value > signal_value

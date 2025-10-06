"""
stock.py - Stock class module

This module contains everything related to individual stocks.
It's separated from portfolio.py because a Stock is a distinct concept
with its own responsibilities and behavior.

Module Organization:
- Imports at the top
- Constants (if any)
- Classes
- Helper functions (if any)
- Module-level code (usually avoided)
"""

# ============================================================================
# IMPORTS
# ============================================================================
# Standard library imports first
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Optional, Dict
from datetime import datetime

# Third-party imports (if you had any)
# import requests
# import pandas as pd

# Local imports (from your own package)
# from .exceptions import InvalidStockError


# ============================================================================
# CONSTANTS (Optional)
# ============================================================================
MIN_PRICE = Decimal('0.01')  # Minimum valid stock price
MAX_TICKER_LENGTH = 10       # Maximum ticker symbol length


# ============================================================================
# MAIN CLASS
# ============================================================================
@dataclass
class Stock:
    """
    Represents a single stock with its identifying information and price.
    
    This class is responsible for:
    - Storing stock metadata (ticker, name, price)
    - Validating stock data
    - Providing access to current price
    - (Future) Price history, dividend info, etc.
    
    Attributes:
        ticker: Stock ticker symbol (e.g., 'AAPL', 'META')
        current_price: Current market price of the stock
        name: Optional full company name
        sector: Optional sector classification
        last_updated: When the price was last updated
    
    Example:
        >>> stock = Stock(ticker="AAPL", current_price=Decimal("175.50"))
        >>> print(stock.get_current_price())
        175.50
        >>> print(stock.ticker)
        AAPL
    """
    
    # Required fields
    ticker: str
    current_price: Decimal
    
    # Optional fields with defaults
    name: Optional[str] = None
    sector: Optional[str] = None
    last_updated: datetime = field(default_factory=datetime.now)
    
    # Private field (convention: starts with _)
    _price_history: Dict[datetime, Decimal] = field(default_factory=dict, repr=False)
    
    def __post_init__(self):
        """
        Validates the stock data after initialization.
        
        This is called automatically by @dataclass after __init__.
        It's the perfect place for validation logic.
        
        Raises:
            ValueError: If ticker or price is invalid
        """
        self._validate_ticker()
        self._validate_price()
        
        # Normalize ticker to uppercase
        self.ticker = self.ticker.upper().strip()
        
        # Store initial price in history
        self._price_history[self.last_updated] = self.current_price
    
    def _validate_ticker(self) -> None:
        """
        Validate the ticker symbol.
        
        Private method (starts with _) - only used internally.
        
        Raises:
            ValueError: If ticker is invalid
        """
        if not self.ticker:
            raise ValueError("Ticker symbol cannot be empty")
        
        if not isinstance(self.ticker, str):
            raise ValueError(f"Ticker must be a string, got {type(self.ticker)}")
        
        if len(self.ticker) > MAX_TICKER_LENGTH:
            raise ValueError(
                f"Ticker '{self.ticker}' exceeds maximum length of {MAX_TICKER_LENGTH}"
            )
        
        # Check for invalid characters
        if not self.ticker.replace('.', '').replace('-', '').isalnum():
            raise ValueError(
                f"Ticker '{self.ticker}' contains invalid characters"
            )
    
    def _validate_price(self) -> None:
        """
        Validate the stock price.
        
        Raises:
            ValueError: If price is invalid
        """
        if not isinstance(self.current_price, Decimal):
            raise ValueError(
                f"Price must be a Decimal, got {type(self.current_price)}"
            )
        
        if self.current_price < MIN_PRICE:
            raise ValueError(
                f"Price for {self.ticker} must be at least {MIN_PRICE}, "
                f"got {self.current_price}"
            )
    
    # ========================================================================
    # PUBLIC METHODS (The API users will call)
    # ========================================================================
    
    def get_current_price(self) -> Decimal:
        """
        Return the last available price for this stock.
        
        This method provides the interface specified in the requirements.
        Even though we could access current_price directly, using a method
        allows for future enhancements (e.g., fetching live prices from API).
        
        Returns:
            The current market price as a Decimal
        """
        return self.current_price
    
    def update_price(self, new_price: Decimal) -> None:
        """
        Update the stock price and record it in history.
        
        Args:
            new_price: The new price to set
            
        Raises:
            ValueError: If new_price is invalid
        """
        if new_price < MIN_PRICE:
            raise ValueError(f"Price must be at least {MIN_PRICE}")
        
        # Store old price in history before updating
        timestamp = datetime.now()
        self._price_history[timestamp] = new_price
        
        self.current_price = new_price
        self.last_updated = timestamp
    
    def get_price_history(self) -> Dict[datetime, Decimal]:
        """
        Return the price history for this stock.
        
        Returns:
            Dictionary mapping timestamps to prices
        """
        return self._price_history.copy()  # Return copy to prevent modification
    
    def calculate_return(self, original_price: Decimal) -> Decimal:
        """
        Calculate percentage return from an original price.
        
        Args:
            original_price: The original purchase price
            
        Returns:
            Percentage return as a Decimal (e.g., 15.5 for 15.5% gain)
            
        Example:
            >>> stock = Stock(ticker="AAPL", current_price=Decimal("150"))
            >>> stock.calculate_return(Decimal("100"))
            Decimal('50.0')  # 50% gain
        """
        if original_price <= 0:
            raise ValueError("Original price must be positive")
        
        return ((self.current_price - original_price) / original_price * 100).quantize(
            Decimal('0.01')
        )
    
    # ========================================================================
    # SPECIAL METHODS (Dunder methods for Python magic)
    # ========================================================================
    
    def __str__(self) -> str:
        """
        Return a human-readable string representation.
        
        Used when you call: print(stock) or str(stock)
        """
        name_str = f" ({self.name})" if self.name else ""
        return f"{self.ticker}{name_str}: ${self.current_price:.2f}"
    
    def __repr__(self) -> str:
        """
        Return a developer-friendly representation.
        
        Used in debugger, REPL, and when you call: repr(stock)
        Should ideally be a valid Python expression to recreate the object.
        """
        return (
            f"Stock(ticker='{self.ticker}', "
            f"current_price=Decimal('{self.current_price}'))"
        )
    
    def __eq__(self, other: object) -> bool:
        """
        Check equality with another Stock.
        
        Two stocks are equal if they have the same ticker.
        Used when you call: stock1 == stock2
        """
        if not isinstance(other, Stock):
            return NotImplemented
        return self.ticker == other.ticker
    
    def __hash__(self) -> int:
        """
        Make Stock hashable so it can be used in sets and as dict keys.
        
        Required when implementing __eq__.
        """
        return hash(self.ticker)
    
    def __lt__(self, other: 'Stock') -> bool:
        """
        Less-than comparison for sorting.
        
        Stocks are ordered alphabetically by ticker.
        Used when you call: sorted([stock1, stock2, stock3])
        """
        if not isinstance(other, Stock):
            return NotImplemented
        return self.ticker < other.ticker


# ============================================================================
# HELPER FUNCTIONS (Module-level functions)
# ============================================================================

def create_stock_from_dict(data: Dict) -> Stock:
    """
    Factory function to create a Stock from a dictionary.
    
    Useful when loading from JSON, API responses, or databases.
    
    Args:
        data: Dictionary with stock data
        
    Returns:
        A new Stock instance
        
    Example:
        >>> data = {"ticker": "AAPL", "current_price": "175.50"}
        >>> stock = create_stock_from_dict(data)
    """
    return Stock(
        ticker=data['ticker'],
        current_price=Decimal(str(data['current_price'])),
        name=data.get('name'),
        sector=data.get('sector')
    )


def validate_ticker_format(ticker: str) -> bool:
    """
    Check if a ticker symbol has valid format.
    
    This is a utility function that can be used before creating a Stock.
    
    Args:
        ticker: The ticker symbol to validate
        
    Returns:
        True if valid, False otherwise
        
    Example:
        >>> validate_ticker_format("AAPL")
        True
        >>> validate_ticker_format("123@#$")
        False
    """
    if not ticker or len(ticker) > MAX_TICKER_LENGTH:
        return False
    
    return ticker.replace('.', '').replace('-', '').isalnum()

"""
portfolio.py - Portfolio management module

This module contains everything related to managing a collection of stocks.
It's separated from stock.py because Portfolio has different responsibilities:
- Stock.py: Represents INDIVIDUAL stocks
- Portfolio.py: Manages COLLECTIONS of stocks and their allocations

Key Concepts:
- Holding: Represents ownership of a stock (stock + quantity)
- Portfolio: Manages multiple holdings and target allocations
- RebalanceAction: Describes what trades to make
"""

# ============================================================================
# IMPORTS
# ============================================================================
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
from typing import Dict, List, Optional
from enum import Enum
from .stock import Stock

# ============================================================================
# ENUMS
# ============================================================================
class ActionType(Enum):
    """Enumeration of possible rebalancing actions."""
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"


# ============================================================================
# DATA CLASSES
# ============================================================================

@dataclass
class Holding:
    """
    Represents ownership of a specific stock.
    
    A Holding combines:
    - WHAT you own (the Stock)
    - HOW MUCH you own (the quantity)
    
    This is separate from Stock because:
    - Stock: Universal info (ticker, price) - same for everyone
    - Holding: Personal info (how many shares YOU own) - unique to you
    
    Think of it like:
    - Stock = "Apple stock costs $175"
    - Holding = "I own 10 shares of Apple stock"
    
    Attributes:
        stock: The Stock object (what you own)
        quantity: Number of shares owned
    
    Example:
        >>> apple_stock = Stock(ticker="AAPL", current_price=Decimal("175"))
        >>> my_holding = Holding(stock=apple_stock, quantity=Decimal("10"))
        >>> print(my_holding.market_value)  # 1750
    """
    
    stock: Stock
    quantity: Decimal
    
    def __post_init__(self) -> None:
        """Validate the holding after creation."""
        if self.quantity < 0:
            raise ValueError(
                f"Quantity for {self.stock.ticker} cannot be negative, "
                f"got {self.quantity}"
            )
    
    @property
    def market_value(self) -> Decimal:
        """
        Calculate total value of this holding.
        
        Formula: quantity × price per share
        
        Using @property makes this look like an attribute but calculated on-the-fly.
        This ensures it's always current even if the stock price changes.
        
        Returns:
            Total market value of all shares
        """
        return self.stock.get_current_price() * self.quantity
    
    @property
    def ticker(self) -> str:
        """Convenience property to access the ticker directly."""
        return self.stock.ticker
    
    def __str__(self) -> str:
        """Human-readable representation."""
        return (
            f"{self.quantity:.4f} shares of {self.stock.ticker} "
            f"@ ${self.stock.get_current_price():.2f} "
            f"= ${self.market_value:.2f}"
        )


@dataclass
class RebalanceAction:
    """
    Represents a single action needed to rebalance the portfolio.
    
    This is the OUTPUT of the rebalancing algorithm.
    It tells you exactly what to do: buy/sell which stock and how much.
    
    Attributes:
        ticker: Which stock to trade
        action: What to do (BUY or SELL)
        quantity: How many shares to trade
        value: Dollar amount of the trade
        current_allocation: Current percentage (for reference)
        target_allocation: Target percentage (for reference)
    
    Example:
        >>> action = RebalanceAction(
        ...     ticker="AAPL",
        ...     action=ActionType.BUY,
        ...     quantity=Decimal("5.5"),
        ...     value=Decimal("962.50"),
        ...     current_allocation=Decimal("35"),
        ...     target_allocation=Decimal("40")
        ... )
        >>> print(action)
        BUY 5.5000 shares of AAPL ($962.50) - Current: 35.00%, Target: 40.00%
    """
    
    ticker: str
    action: ActionType
    quantity: Decimal
    value: Decimal
    current_allocation: Decimal = Decimal('0')
    target_allocation: Decimal = Decimal('0')
    
    def __str__(self) -> str:
        """User-friendly string representation."""
        return (
            f"{self.action.value} {self.quantity:.4f} shares of {self.ticker} "
            f"(${abs(self.value):.2f}) - "
            f"Current: {self.current_allocation:.2f}%, "
            f"Target: {self.target_allocation:.2f}%"
        )


# ============================================================================
# MAIN PORTFOLIO CLASS
# ============================================================================

class Portfolio:
    """
    Manages a collection of stock holdings and their target allocations.
    
    The Portfolio class is the "brain" of the system. It:
    1. Stores your current holdings (what you own)
    2. Stores your target allocations (what you want to own)
    3. Calculates what trades to make to reach your targets
    
    Architecture:
    - Holdings are stored in a dictionary: {ticker: Holding}
    - Allocations are stored in a dictionary: {ticker: percentage}
    
    Why use dictionaries?
    - Fast lookup: O(1) to find a holding by ticker
    - Prevent duplicates: Can't have two holdings for same ticker
    - Easy to update: holdings["AAPL"] = new_holding
    
    Example:
        >>> portfolio = Portfolio()
        >>> 
        >>> # Add what you currently own
        >>> apple = Stock(ticker="AAPL", current_price=Decimal("175"))
        >>> portfolio.add_holding(apple, Decimal("10"))
        >>> 
        >>> # Set what you want to own
        >>> portfolio.set_target_allocation("AAPL", Decimal("60"))
        >>> portfolio.set_target_allocation("META", Decimal("40"))
        >>> 
        >>> # Get rebalancing instructions
        >>> actions = portfolio.rebalance()
    """
    
    def __init__(self, name: Optional[str] = None) -> None:
        """
        Initialize a new portfolio.
        
        Args:
            name: Optional name for the portfolio (e.g., "Retirement", "Growth")
        """
        self.name = name or "Unnamed Portfolio"
        self._holdings: Dict[str, Holding] = {}
        self._target_allocations: Dict[str, Decimal] = {}
    
    # ========================================================================
    # ADDING AND MANAGING HOLDINGS
    # ========================================================================
    
    def add_holding(self, stock: Stock, quantity: Decimal) -> None:
        """
        Add or update a stock holding in the portfolio.
        
        If the stock already exists, this REPLACES the quantity.
        To add to existing quantity, use increase_holding() instead.
        
        Args:
            stock: The Stock object to add
            quantity: Number of shares to hold
            
        Raises:
            ValueError: If quantity is negative
            
        Example:
            >>> apple = Stock(ticker="AAPL", current_price=Decimal("175"))
            >>> portfolio.add_holding(apple, Decimal("10"))
        """
        if quantity < 0:
            raise ValueError(
                f"Cannot add negative quantity for {stock.ticker}: {quantity}"
            )
        
        holding = Holding(stock=stock, quantity=quantity)
        self._holdings[stock.ticker] = holding
    
    def increase_holding(self, ticker: str, quantity: Decimal) -> None:
        """
        Increase the quantity of an existing holding.
        
        This ADDS to the existing quantity (unlike add_holding which replaces).
        
        Args:
            ticker: Stock ticker symbol
            quantity: Number of shares to add
            
        Raises:
            ValueError: If stock not in portfolio or quantity negative
        """
        if ticker not in self._holdings:
            raise ValueError(f"{ticker} not found in portfolio")
        
        if quantity < 0:
            raise ValueError(f"Cannot add negative quantity: {quantity}")
        
        self._holdings[ticker].quantity += quantity
    
    def remove_holding(self, ticker: str) -> None:
        """
        Completely remove a stock from the portfolio.
        
        Args:
            ticker: Stock ticker symbol to remove
            
        Raises:
            ValueError: If stock not in portfolio
        """
        if ticker not in self._holdings:
            raise ValueError(f"{ticker} not found in portfolio")
        
        del self._holdings[ticker]
    
    def get_holding(self, ticker: str) -> Optional[Holding]:
        """
        Get a specific holding by ticker.
        
        Args:
            ticker: Stock ticker symbol
            
        Returns:
            The Holding object or None if not found
        """
        return self._holdings.get(ticker)
    
    def get_all_holdings(self) -> Dict[str, Holding]:
        """
        Get all holdings in the portfolio.
        
        Returns a copy to prevent external modification.
        
        Returns:
            Dictionary mapping tickers to Holdings
        """
        return self._holdings.copy()
    
    # ========================================================================
    # TARGET ALLOCATIONS
    # ========================================================================
    
    def set_target_allocation(self, ticker: str, percentage: Decimal) -> None:
        """
        Set the target allocation percentage for a stock.
        
        This defines what percentage of your portfolio you WANT this stock to be.
        
        Args:
            ticker: Stock ticker symbol
            percentage: Target allocation (0-100)
            
        Raises:
            ValueError: If percentage not between 0 and 100
            
        Example:
            >>> portfolio.set_target_allocation("AAPL", Decimal("60"))
            >>> # This means you want AAPL to be 60% of your portfolio
        """
        if not 0 <= percentage <= 100:
            raise ValueError(
                f"Allocation for {ticker} must be between 0 and 100, "
                f"got {percentage}"
            )
        
        self._target_allocations[ticker] = percentage
    
    def set_target_allocations(self, allocations: Dict[str, Decimal]) -> None:
        """
        Set multiple target allocations at once.
        
        The allocations MUST sum to 100% (with small tolerance for rounding).
        
        Args:
            allocations: Dictionary mapping tickers to percentages
            
        Raises:
            ValueError: If allocations don't sum to 100 or are invalid
            
        Example:
            >>> portfolio.set_target_allocations({
            ...     "AAPL": Decimal("60"),
            ...     "META": Decimal("40")
            ... })
        """
        
        total = sum(allocations.values())
        
        if abs(total - 100) > Decimal('0.01'):
            raise ValueError(
                f"Allocations must sum to 100%, got {total}%. "
                f"Breakdown: {allocations}"
            )
        
        for ticker, percentage in allocations.items():
            self.set_target_allocation(ticker, percentage)
    
    def get_target_allocation(self, ticker: str) -> Optional[Decimal]:
        """Get the target allocation for a specific stock."""
        return self._target_allocations.get(ticker)
    
    def get_all_target_allocations(self) -> Dict[str, Decimal]:
        """Get all target allocations."""
        return self._target_allocations.copy()
    
    # ========================================================================
    # PORTFOLIO METRICS
    # ========================================================================
    
    def get_total_value(self) -> Decimal:
        """
        Calculate the total market value of the entire portfolio.
        
        Formula: Sum of (quantity × price) for all holdings
        
        Returns:
            Total portfolio value in dollars
            
        Example:
            >>> # Portfolio has 10 AAPL @ $175 and 5 META @ $350
            >>> portfolio.get_total_value()
            Decimal('3500.00')  # $1,750 + $1,750 = $3,500
        """
        return sum(
            (holding.market_value for holding in self._holdings.values()),
            start=Decimal('0')
        )
    
    def get_current_allocations(self) -> Dict[str, Decimal]:
        """
        Calculate current allocation percentages for all holdings.
        
        This shows what percentage each stock CURRENTLY represents.
        Compare this to target_allocations to see if rebalancing is needed.
        
        Returns:
            Dictionary mapping tickers to current allocation percentages
            
        Example:
            >>> portfolio.get_current_allocations()
            {'AAPL': Decimal('50.00'), 'META': Decimal('50.00')}
        """
        total_value = self.get_total_value()
        
        if total_value == 0:
            return {ticker: Decimal('0') for ticker in self._holdings.keys()}
        
        allocations = {}
        for ticker, holding in self._holdings.items():
            percentage = (holding.market_value / total_value * 100).quantize(
                Decimal('0.01'), rounding=ROUND_HALF_UP
            )
            allocations[ticker] = percentage
        
        return allocations
    
    def get_allocation_drift(self) -> Dict[str, Decimal]:
        """
        Calculate how far each holding is from its target allocation.
        
        Positive drift = overweight (need to sell)
        Negative drift = underweight (need to buy)
        
        Returns:
            Dictionary mapping tickers to drift percentages
            
        Example:
            >>> portfolio.get_allocation_drift()
            {'AAPL': Decimal('-5.00'), 'META': Decimal('5.00')}
            # AAPL is 5% below target, META is 5% above target
        """
        current = self.get_current_allocations()
        drift = {}
        
        for ticker in self._target_allocations.keys():
            target = self._target_allocations[ticker]
            current_alloc = current.get(ticker)
            if current_alloc is None:
                current_alloc = Decimal('0')
            drift[ticker] = current_alloc - target
        
        return drift
    
    # ========================================================================
    # REBALANCING
    # ========================================================================
    
    def rebalance(self, tolerance: Decimal = Decimal('0.01')) -> List[RebalanceAction]:
        """
        Calculate rebalancing actions needed to match target allocations.
        
        This is the CORE algorithm. It determines:
        1. Which stocks are overweight (sell some)
        2. Which stocks are underweight (buy some)
        3. Exactly how many shares to trade
        
        Algorithm:
        1. Calculate total portfolio value
        2. For each stock:
           a. Calculate target value (total × target%)
           b. Calculate current value (shares × price)
           c. Calculate difference (target - current)
           d. If difference significant, create BUY or SELL action
        
        Args:
            tolerance: Minimum dollar difference to trigger action (default $0.01)
            
        Returns:
            List of RebalanceAction objects describing what to trade
            
        Raises:
            ValueError: If target allocations not set or portfolio empty
            
        Example:
            >>> actions = portfolio.rebalance()
            >>> for action in actions:
            ...     print(action)
            SELL 2.5 shares of META ($875.00)
            BUY 5.0 shares of AAPL ($875.00)
        """
        if not self._target_allocations:
            raise ValueError(
                "Target allocations must be set before rebalancing. "
                "Use set_target_allocations() first."
            )
        
        total_value = self.get_total_value()
        if total_value == 0:
            raise ValueError("Cannot rebalance an empty portfolio")
        
        actions: List[RebalanceAction] = []
        current_allocations = self.get_current_allocations()
        
        for ticker, target_pct in self._target_allocations.items():
            target_value = total_value * (target_pct / 100)
            
            current_holding = self._holdings.get(ticker)
            current_value = current_holding.market_value if current_holding else Decimal('0')
            
            value_diff = target_value - current_value
            
            if abs(value_diff) < tolerance:
                continue
            
            current_pct_maybe = current_allocations.get(ticker)
            current_pct = current_pct_maybe if current_pct_maybe is not None else Decimal('0')
            
            if value_diff > 0:
                self._create_buy_action(
                    ticker, value_diff, current_holding, 
                    current_pct, target_pct, actions
                )
            else:
                if current_holding is None:
                    raise ValueError(
                        f"Cannot sell {ticker}: not in portfolio but target allocation is set"
                    )
                self._create_sell_action(
                    ticker, value_diff, current_holding,
                    current_pct, target_pct, actions
                )
        
        return actions
    
    def _create_buy_action(
        self,
        ticker: str,
        value_diff: Decimal,
        current_holding: Optional[Holding],
        current_pct: Decimal,
        target_pct: Decimal,
        actions: List[RebalanceAction]
    ) -> None:
        """
        Helper method to create a BUY action.
        
        Private method (starts with _) - only used internally by rebalance().
        """
        if current_holding:
            stock = current_holding.stock
        else:
            raise ValueError(
                f"Cannot buy {ticker}: stock not in portfolio and price unknown. "
                f"Add at least 1 share first or provide stock price."
            )
        
        price = stock.get_current_price()
        shares_to_buy = (value_diff / price).quantize(
            Decimal('0.0001'), rounding=ROUND_HALF_UP
        )
        
        actions.append(RebalanceAction(
            ticker=ticker,
            action=ActionType.BUY,
            quantity=shares_to_buy,
            value=value_diff,
            current_allocation=current_pct,
            target_allocation=target_pct
        ))
    
    def _create_sell_action(
        self,
        ticker: str,
        value_diff: Decimal,
        current_holding: Holding,  
        current_pct: Decimal,
        target_pct: Decimal,
        actions: List[RebalanceAction]
    ) -> None:
        """
        Helper method to create a SELL action.
        
        Private method (starts with _) - only used internally by rebalance().
        
        Note: current_holding is guaranteed to be non-None because we check
        before calling this method.
        """
        price = current_holding.stock.get_current_price()
        
        shares_to_sell = (abs(value_diff) / price).quantize(
            Decimal('0.0001'), rounding=ROUND_HALF_UP
        )
        
        shares_to_sell = min(shares_to_sell, current_holding.quantity)
        
        actions.append(RebalanceAction(
            ticker=ticker,
            action=ActionType.SELL,
            quantity=shares_to_sell,
            value=abs(value_diff),
            current_allocation=current_pct,
            target_allocation=target_pct
        ))
    
    # ========================================================================
    # UTILITY METHODS
    # ========================================================================
    
    def is_balanced(self, tolerance_pct: Decimal = Decimal('1.0')) -> bool:
        """
        Check if portfolio is within tolerance of target allocations.
        
        Args:
            tolerance_pct: Maximum allowed drift percentage (default 1%)
            
        Returns:
            True if all holdings are within tolerance of targets
        """
        drift = self.get_allocation_drift()
        return all(abs(d) <= tolerance_pct for d in drift.values())
    
    def __str__(self) -> str:
        """Human-readable representation of the portfolio."""
        if not self._holdings:
            return f"{self.name}: Empty Portfolio"
        
        lines = [f"\n{self.name}"]
        lines.append("=" * 70)
        
        total = self.get_total_value()
        current_allocs = self.get_current_allocations()
        
        for ticker, holding in sorted(self._holdings.items()):
            target = self._target_allocations.get(ticker, Decimal('0'))
            current = current_allocs[ticker]
            drift = current - target
            drift_str = f"({drift:+.2f}%)" if target > 0 else ""
            
            lines.append(
                f"  {ticker:6} {holding.quantity:>10.4f} shares @ "
                f"${holding.stock.get_current_price():>8.2f} = "
                f"${holding.market_value:>12.2f} | "
                f"Current: {current:>5.2f}% Target: {target:>5.2f}% {drift_str}"
            )
        
        lines.append("=" * 70)
        lines.append(f"Total Value: ${total:,.2f}")
        
        return "\n".join(lines)
"""
Example usage of the Portfolio rebalancing system.

This demonstrates the solution to the problem:
- Stock class with get_current_price() method
- Portfolio class with collection of stocks
- Target allocations (40% META, 60% AAPL example)
- Rebalance method that shows what to buy/sell
"""

from decimal import Decimal
from portfolio import Stock, Portfolio

def main():
    meta = Stock(ticker="META", current_price=Decimal("350.00"))
    aapl = Stock(ticker="AAPL", current_price=Decimal("175.00"))
    
    portfolio = Portfolio(name="My Portfolio")
    
    portfolio.add_holding(meta, Decimal("10"))  # 10 shares of META
    portfolio.add_holding(aapl, Decimal("20"))  # 20 shares of AAPL
    
    portfolio.set_target_allocations({
        "META": Decimal("40"),  
        "AAPL": Decimal("60")   
    })
    
    print(portfolio)
    print("\n" + "="*70 + "\n")
    
    print("Rebalancing Actions:")
    actions = portfolio.rebalance()
    
    if not actions:
        print("✓ Portfolio is already balanced!")
    else:
        for action in actions:
            print(f"  {action}")
        
        total_buy = sum(a.value for a in actions if a.action.value == 'BUY')
        total_sell = sum(a.value for a in actions if a.action.value == 'SELL')
        print(f"\nTotal to Buy: ${total_buy:.2f}")
        print(f"Total to Sell: ${total_sell:.2f}")

if __name__ == "__main__":
    main()
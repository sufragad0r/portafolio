# Portfolio Rebalancer

A Python library for managing stock portfolios and calculating rebalancing actions.

## Features

- Track stock holdings with current prices
- Set target allocation percentages
- Calculate buy/sell actions to rebalance portfolio
- Accurate financial calculations using Decimal

## Installation

\```bash
pip install -e .
\```

## Development Setup

\```bash
# Clone repository
git clone https://github.com/yourusername/portfolio-rebalancer.git
cd portfolio-rebalancer

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install development dependencies
pip install -e ".[dev]"
\```

## Usage

\```python
from portfolio import Portfolio, Stock
from decimal import Decimal

# Create stocks
meta = Stock(ticker="META", current_price=Decimal("350.00"))
aapl = Stock(ticker="AAPL", current_price=Decimal("175.00"))

# Create and configure portfolio
portfolio = Portfolio()
portfolio.add_holding(meta, Decimal("10"))
portfolio.add_holding(aapl, Decimal("20"))
portfolio.set_target_allocations({
    "META": Decimal("40"),
    "AAPL": Decimal("60")
})

# Get rebalancing actions
actions = portfolio.rebalance()
for action in actions:
    print(action)
\```

## Testing

\```bash
pytest
\```

## License

MIT License
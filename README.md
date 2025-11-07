# Portfolio Optimization Script

A command-line Python script for portfolio optimization using Modern Portfolio Theory with Sharpe ratio maximization.

## Quick Start

1. **Copy the script**: Download `portfolio_household.py` to your computer

2. **Install dependencies**:
```bash
pip install numpy pandas yfinance scipy requests python-dotenv
```

3. **Get a FRED API key** (free): https://fred.stlouisfed.org/docs/api/api_key.html

4. **Create a `.env` file** in the same directory as the script:
```
FRED_API_KEY=your_api_key_here
```

5. **Edit the script** to set your desired sector (line 173):
```python
tickers = get_sector_tickers("Consumer Discretionary")  # Change sector here
```

Available sectors: Energy, Materials, Industrials, Consumer Discretionary, Consumer Staples, Health Care, Financials, Information Technology, Communication Services, Utilities, Real Estate, All

6. **Run it**:
```bash
python portfolio_household.py
```

## What It Does

- Downloads historical stock prices (2020-present)
- Calculates expected returns and covariance matrix
- Fetches current 10-Year Treasury rate as risk-free rate
- Optimizes portfolio to maximize Sharpe ratio
- Prints optimal weights for each stock

## Output Example

```
== Max-Sharpe (tangency) ==
Return: 15.43% | Vol: 22.18% | Sharpe: 0.651
Weights (largest first):
  AMZN     Amazon                  12.45%
  HD       Home Depot              10.23%
  MCD      McDonald's               9.87%
  ...
Sum of weights: 100.0 %
```

## Customization

**Change sector** (line 173):
```python
tickers = get_sector_tickers("Health Care")
```

**Change max position weight** (line 268):
```python
bounds = [(0.0, 0.08)]  # 8% max per stock
```

**Change date range** (lines 174-175):
```python
start = "2020-01-01"
end = None  # or "2024-12-31"
```

## Coverage

~290 tickers across 11 GICS sectors

## Note

This is for educational purposes only. Historical performance does not guarantee future results.

# FinSight Pro — Portfolio Intelligence

<p align="center"><strong>Measure portfolio performance. Understand risk. Compare against a benchmark.</strong></p>

<p align="center"><img src="assets/screenshots/dashboard-preview.svg" alt="FinSight Pro dashboard preview" width="95%"></p>

## About the project

FinSight Pro is a portfolio analytics and risk-measurement application built with Python. It extends a basic portfolio tracker into an analytical workspace by calculating historical performance, risk-adjusted returns, downside risk and benchmark sensitivity.

Users can explore a synthetic demonstration portfolio or upload a time series of portfolio and benchmark values. The application calculates metrics and visualises portfolio growth, drawdowns and rolling volatility.

**Current milestone: V3 — Portfolio Risk Intelligence.** The V4 multi-asset extension is available in [v4-allocation-risk-lab](v4-allocation-risk-lab/README.md).

## Features

- Portfolio and benchmark time-series analysis.
- Total and annualised return.
- Annualised volatility.
- Sharpe and Sortino ratios.
- Maximum peak-to-trough drawdown.
- Historical Value at Risk (VaR) and Conditional VaR (CVaR).
- Benchmark beta and return correlation.
- Configurable rolling volatility window.
- CSV upload and daily-return export.
- Input validation and automated unit tests.
- Synthetic demo data; no market-data API key required.

## Technology stack

| Component | Technology |
|---|---|
| Language | Python |
| Dashboard | Streamlit |
| Data analysis | Pandas, NumPy |
| Charts | Plotly |
| Testing | Pytest |

## Run locally

~~~bash
git clone https://github.com/VeerPol/finsight-pro-portfolio-intelligence.git
cd finsight-pro-portfolio-intelligence
python -m venv .venv
~~~

Activate the environment:

~~~powershell
.venv\Scripts\Activate.ps1
~~~

~~~bash
source .venv/bin/activate
~~~

Install dependencies and launch:

~~~bash
pip install -r requirements.txt
streamlit run app.py
~~~

Run tests:

~~~bash
pytest -q
~~~

## Input CSV format

The uploaded CSV must contain:

| Column | Required | Description |
|---|---|---|
| date | Yes | Unique observation date |
| portfolio_value | Yes | Positive portfolio value |
| benchmark_value | No | Positive benchmark value |

A sample file is included as sample_portfolio_history.csv.

## Methodology

- **Daily return:** percentage change between consecutive portfolio values.
- **Annualised return:** compounded growth rate scaled to 252 trading days.
- **Annualised volatility:** sample standard deviation of daily returns multiplied by the square root of 252.
- **Sharpe ratio:** annualised mean excess daily return divided by daily-return standard deviation, annualised.
- **Sortino ratio:** annualised mean excess return divided by annualised downside deviation.
- **Maximum drawdown:** minimum portfolio decline relative to its previous running peak.
- **Historical VaR:** negative of the selected lower-tail daily-return quantile.
- **Historical CVaR:** negative average return among observations at or below the VaR threshold.
- **Beta:** covariance of portfolio and benchmark daily returns divided by benchmark return variance.

These are historical estimates, not forecasts. Results depend on the sample period and input quality. Historical VaR is not a guaranteed maximum loss.

## Project structure

~~~text
finsight-pro-portfolio-intelligence/
├── app.py
├── risk_engine.py
├── requirements.txt
├── sample_portfolio_history.csv
├── v4-allocation-risk-lab/
│   ├── app.py
│   ├── risk_engine.py
│   ├── requirements.txt
│   ├── sample_prices.csv
│   ├── README.md
│   ├── assets/dashboard-preview.svg
│   └── tests/test_risk_engine.py
├── tests/
│   └── test_risk_engine.py
├── assets/
│   └── screenshots/
│       └── dashboard-preview.svg
└── README.md
~~~

## Roadmap

| Version | Capability | Status |
|---|---|---|
| V1 | Holdings, valuation and allocation | Foundation in companion FinSight project |
| V2 | Transaction ledger and realised P/L | Foundation in companion FinSight project |
| V3 | Sharpe, Sortino, VaR, CVaR, beta and drawdown | Implemented |
| V4 | Multi-asset allocation, correlation and risk attribution | Implemented in subfolder |
| V5 | Stress testing, scenario analysis and risk-report export | Next |
| V6 | Optional market-data integration and scheduled refresh | Planned |

## Limitations

The included demo series is synthetic. The V3 engine expects a portfolio value time series, not individual transaction cash flows. It does not model deposits, withdrawals, fees, taxes, dividends, currency conversion or corporate actions. Risk estimates are not forecasts.

## Disclaimer

FinSight Pro is an educational software project. It does not provide investment advice or recommendations to buy or sell securities.

## License

MIT License.

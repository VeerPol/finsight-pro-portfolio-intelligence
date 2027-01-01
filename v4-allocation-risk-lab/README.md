# FinSight Allocation Lab

**V4 — Multi-Asset Allocation & Risk Attribution**

## About

FinSight Allocation Lab is a Python-based portfolio analytics application that evaluates how a multi-asset allocation behaves as a combined portfolio. It moves beyond single-portfolio performance metrics by measuring asset correlations, covariance-driven portfolio volatility, and each holding's contribution to total portfolio risk.

The dashboard lets users upload historical asset prices, adjust target weights, inspect diversification and concentration, and export an asset-level risk attribution report. It is designed as an educational project demonstrating quantitative portfolio construction concepts used in investment research and risk analysis.

## Screenshots

![Dashboard preview](assets/dashboard-preview.svg)

*Illustrative dashboard concept with sample metrics and charts. It is not a screenshot captured from a running application.*

## Features

- Multi-asset price history upload (CSV).
- Editable portfolio weights with 100% allocation validation.
- Annualised portfolio volatility from the covariance matrix.
- Marginal and component volatility contribution by asset.
- Risk contribution percentages that reconcile to total portfolio volatility.
- Asset return correlation heatmap.
- Portfolio growth and drawdown charts.
- Diversification ratio and Herfindahl-Hirschman concentration index (HHI).
- Downloadable asset-level risk attribution.
- Unit tests for core validation and risk calculations.

## Tech stack

Python, Pandas, NumPy, Streamlit, Plotly, Pytest.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

Run tests from this directory:

```bash
pytest -q
```

## CSV format

Use one row per date, a `date` column, and one positive price column per asset. Example:

```csv
date,US_Equity,Gov_Bonds,Gold,REITs
2024-01-02,100.00,100.00,100.00,100.00
2024-01-03,101.20,100.10,100.55,101.10
```

The uploaded file must contain at least two assets and at least three valid price observations. All assets must have complete, positive price observations for the selected dates.

## Core methodology

Let **w** be the vector of asset weights and **Σ** the annualised covariance matrix of asset returns.

- Portfolio variance: **wᵀΣw**
- Portfolio volatility: **σp = √(wᵀΣw)**
- Marginal contribution to volatility: **(Σw)i / σp**
- Component contribution: **wi × (Σw)i / σp**
- Percentage risk contribution: component contribution divided by portfolio volatility
- Diversification ratio: weighted average standalone volatility divided by portfolio volatility
- HHI concentration: sum of squared asset weights

Risk contributions are based on Euler decomposition and should sum to 100%, subject to floating-point rounding.

## Project structure

```text
v4-allocation-risk-lab/
├── app.py
├── risk_engine.py
├── requirements.txt
├── sample_prices.csv
├── README.md
├── assets/
│   └── dashboard-preview.svg
└── tests/
    └── test_risk_engine.py
```

## Limitations

- Demonstration data is synthetic and generated for reproducibility.
- Uploaded data is treated as aligned price history; there is no currency conversion, corporate-action adjustment, or missing-data imputation.
- The model uses historical covariance, which can change materially across market regimes.
- This is an educational analytics project, not investment advice.

## Roadmap

- V5: factor exposure and rolling correlation analysis.
- V6: historical stress testing and scenario analysis.
- V7: portfolio optimisation with constraints and efficient-frontier visualisation.

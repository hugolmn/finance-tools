# Finance tools

A [Streamlit app](https://finance.streamlit.app/) with personal investing tools:

- **Dividends**: price chart with dividend yield percentile bands, yield and drawdown
  charts for a ticker over 5 to 20 years (or max). Same chart as the
  [@DividendChart](https://x.com/DividendChart) bot, interactive.
- **Total Return**: price vs total return and drawdown, optionally against SPY or QQQ.

Data comes from Yahoo Finance through [yfinance](https://github.com/ranaroussi/yfinance).

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run Finance_tools.py
```

Requirements are pinned to the newest releases that still support Python 3.10,
the version the deployed Streamlit Community Cloud app runs on. Moving the app
to a newer Python (delete and redeploy on Community Cloud) would allow
streamlit 1.66+, altair 6.3+, pandas 3 and numpy 2.3+.

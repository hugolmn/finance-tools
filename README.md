# Dividend Chart

Companion app to the [@DividendChart](https://x.com/DividendChart) X account,
live at [finance.streamlit.app](https://finance.streamlit.app/).

The dividend chart is the home page: price with dividend yield percentile
bands, yield and drawdown charts for a ticker over 5 to 20 years (or max),
plus a Returns tab comparing total vs price return against SPY or QQQ.
Deep links work, e.g. `?ticker=KO&period=20y`, so X and newsletter posts can
link straight to a chart.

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


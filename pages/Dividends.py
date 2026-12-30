import streamlit as st
from yfinance.exceptions import YFRateLimitError
from utils import load_css, generate_dividend_chart

st.set_page_config(page_title="Dividend Chart", layout="wide")
load_css()

st.title('Dividend Chart')
st.markdown("""
    - Subscribe to [the newsletter](https://dividendchart.substack.com/) to be the first to receive the most interesting charts!
    - Follow me on X [@DividendChart](https://x.com/DividendChart).
""")
col1, col2 = st.columns(2)
ticker = col1.text_input("Ticker", value='MSFT').strip().upper()
period = col2.selectbox("Period", options=[
        '5y', '10y', '15y', '20y', 'max'
    ],
    index=3
)

if ticker:
    try:
        with st.spinner(f'Loading {ticker}...'):
            price_chart, yield_chart, drawdown_chart, stats = generate_dividend_chart(ticker, period)
    except YFRateLimitError:
        st.error('Yahoo Finance is rate limiting requests right now. Please try again in a few minutes.')
        st.stop()
    except (ValueError, IndexError, KeyError):
        st.error(f'Could not build a dividend chart for {ticker}: unknown ticker, or not enough dividend history over {period}.')
        st.stop()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric(label='Price', value=f"${stats['price']:,.0f}")
    col2.metric(label='Yield', value=f"{stats['yield']:.1%}")
    col3.metric(label='Yield percentile', value=f"{stats['percentile']}")
    col4.metric(label='To median yield', value=f"{stats['to_median']:+.0%}")

    st.altair_chart(price_chart, width="stretch", theme=None)
    st.altair_chart(yield_chart, width="stretch", theme=None)
    st.altair_chart(drawdown_chart, width="stretch", theme=None)

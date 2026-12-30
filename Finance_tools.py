import streamlit as st

st.set_page_config(page_title="Finance tools")

st.title("Finance tools")

st.write("""
    This streamlit app was built to host some personal tools I need when it comes to investing.
    It's free to use and will always be."""
)

st.write("""
## Available pages:
- <a href='Dividends' target='_self'>Dividends</a>: Current and historical dividend yields of stocks.
- <a href='Total_Return' target='_self'>Total Return</a>: Visualize price and total returns, drawdown of stocks.
""", unsafe_allow_html=True)

st.write("""
Any suggestion?
Hit me up on X <a href='https://x.com/hugo_le_moine_'>@hugo_le_moine_</a>.
""", unsafe_allow_html=True)

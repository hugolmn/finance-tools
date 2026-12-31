import urllib.parse

import streamlit as st
import streamlit.components.v1 as components

# This app has moved. The Dividend Chart app now lives in the
# hugolmn/dividend-chart repository; this shell only redirects,
# carrying deep-link parameters (?ticker=KO&period=20y) across.
NEW_APP = "https://dividend-chart.streamlit.app/"

params = {k: v for k, v in st.query_params.items()}
url = NEW_APP + ("?" + urllib.parse.urlencode(params) if params else "")

st.set_page_config(page_title="Dividend Chart", page_icon="📈")
components.html(
    f'<script>window.parent.location.replace("{url}");</script>',
    height=0,
)
st.markdown(
    f'The Dividend Chart app has moved to '
    f'[dividend-chart.streamlit.app]({url}).'
)

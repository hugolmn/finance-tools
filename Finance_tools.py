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

# Component iframes are sandboxed without allow-top-navigation, so a
# plain window.parent.location change is blocked. Create the link in
# the parent document instead and click it there.
components.html(
    f"""
    <script>
    const link = window.parent.document.createElement('a');
    link.href = "{url}";
    link.target = "_top";
    window.parent.document.body.appendChild(link);
    link.click();
    </script>
    """,
    height=0,
)
st.markdown(
    f'<meta http-equiv="refresh" content="2; url={url}">'
    f'The Dividend Chart app has moved to '
    f'[dividend-chart.streamlit.app]({url}).',
    unsafe_allow_html=True,
)

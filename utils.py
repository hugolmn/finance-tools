import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import altair as alt
import datetime

# Colors of the app, also used by the Total Return page
BLUE = "#3B97F3"
ORANGE = "#F27716"

# Yield percentile bands, expensive (red) to cheap (blue).
# This is the seaborn "vlag_r" palette, inlined to drop the dependency.
PALETTE = [
    "#b95b5a", "#c87e7b", "#d7a09d", "#e6c5c3", "#f7eae8",
    "#efeef1", "#cad0dd", "#a3b4cd", "#7e9ac2", "#5782bc",
]

def load_css():
    return st.markdown(
        """
        <style>
        div[data-testid="stMetric"] {
        background-color: rgba(59, 151, 243, 0.05);
        border: 1px solid rgba(59, 151, 243, 0.25);
        padding: 5% 5% 5% 10%;
        border-radius: 5px;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

def streamlit_theme():
    font = "Lato"
    font_color = "#FAFAFA"
    grey_color = "#49494a"
    label_color = "#787878"
    base_size = 16
    lg_font = base_size * 1.20
    sm_font = base_size * 0.8
    xl_font = base_size * 2

    config = {
        "config": {
            "padding": 20,
            "background": "#0e1117",
            "title": {
                "font": font,
                "fontSize": xl_font,
                "color": font_color,
            },
            "axis": {
                "titleFont": font,
                "titleColor": font_color,
                "titleFontSize": lg_font,
                "labelFont": font,
                "labelColor": label_color,
                "labelFontSize": sm_font,
                "gridColor": grey_color,
                "domainColor": grey_color,
                "tickColor": grey_color,
            },
            "axisX": {
                "labelAngle": -90,
            },
            "axisY": {
                "orient": "left",
                "titleY": -5,
                "titleX": -35,
                "titleAngle": 0,
                "titleAlign": "left",
                "labelPadding": 5
            },
            "header": {
                "labelFont": font,
                "titleFont": font,
                "labelFontSize": base_size,
                "titleFontSize": base_size,
            },
            "legend": {
                "padding": 25,
                "titleFont": font,
                "titleColor": label_color,
                "titleFontSize": base_size,
                "titleOrient": "left",
                "labelFont": font,
                "labelColor": label_color,
                "labelFontSize": base_size,
            },
            "view": {
                "strokeWidth": 0
            },
            "text": {
                "color": font_color,
                "align": "left",
                "baseline": "middle",
                "fontWeight": "bold",
                "fontSize": lg_font,
                "dx": 3
            }
        }
    }
    return config

alt.theme.register("finance_tools", enable=True)(streamlit_theme)
alt.data_transformers.disable_max_rows()

@st.cache_data(ttl=3600, show_spinner=False)
def load_ticker_data(ticker: str, period: str) -> pd.DataFrame:
    """
    Returns stock history from a ticker and a period.

    Parameters:
    ----------
    - ticker: str
        Ticker from yahoo finance
    - period: str
        Period to collect data from (ytd, 1wk, 1m, 6m, 1y, 10y, ..., max)

    Returns:
    -------
    - pd.DataFrame containing stock historical data
    """
    return yf.Ticker(ticker).history(
        period=period,
        auto_adjust=False
    )

def process_dividend_history(history: pd.DataFrame) -> pd.DataFrame:
    # Get df with dividend distributions
    dividends = history.loc[history.Dividends > 0, 'Dividends'].to_frame()

    # Keep one distribution per month
    dividends['Month'] = dividends.index.tz_localize(None).to_period('M')
    dividends = (dividends
        .reset_index()
        .groupby('Month', as_index=False)
        .first()
        .set_index('Date')
        .drop(columns=['Month'])
    )

    if len(dividends) < 4:
        raise ValueError('Not enough dividend history')

    # Count distributions per year
    yearly_distributions = dividends.groupby(dividends.index.year).Dividends.count()
    # First and current year do not have all distributions, use next and previous year's numbers
    yearly_distributions.iloc[0] = yearly_distributions.iloc[1]
    yearly_distributions.iloc[-1] = yearly_distributions.iloc[-2]
    # Map values
    dividends['AnnualDividendCount'] = dividends.index.year.map(yearly_distributions)
    dividends['AnnualDividendCount'] = pd.cut(
        dividends.AnnualDividendCount,
        bins=[-np.inf, 0, 1, 2, 3, 4, 8, 12],
        labels=[0, 1, 2, 4, 4, 4, 12],
        ordered=False,
    ).astype(int)

    dividends['SmoothedDividends'] = (dividends
        .Dividends
        .rolling(5, center=True)
        .median()
    )
    dividends['SmoothedDividends'] = dividends.SmoothedDividends.combine_first(dividends.Dividends)

    dividends['YearlyDividends'] = np.where(
        dividends.AnnualDividendCount <= 3,
        dividends.index.year.map(dividends.groupby(dividends.index.year).Dividends.sum()),
        dividends.SmoothedDividends * dividends.AnnualDividendCount
    )

    # Get at least one full year
    dividends = dividends.loc[dividends.index > dividends.index[0] + datetime.timedelta(days=365)]
    if len(dividends) == 0:
        raise ValueError('Not enough dividend history')

    # Growth in dividends since beginning of timeframe
    dividends['DivGrowth'] = dividends['YearlyDividends'] / dividends['YearlyDividends'].iloc[0] - 1
    dividends = dividends.reset_index()

    return dividends

def generate_dividend_chart(ticker, period, currency_symbol='$'):
    # Fetch one extra year, the first year of dividends is dropped
    # in process_dividend_history, so the chart covers the full period
    if period.endswith('y'):
        fetch_period = f"{int(period[:-1]) + 1}y"
    else:
        fetch_period = period
    history = load_ticker_data(ticker=ticker, period=fetch_period)
    if history.empty:
        raise ValueError(f'No data for ticker {ticker}')

    dividends = process_dividend_history(history)

    # Merge dividends with price history
    df = pd.merge(
        left=history.reset_index(),
        right=dividends.drop(columns=['Dividends']),
        on='Date',
        how='left'
    ).ffill(limit=300).fillna(0)

    df['Drawdown'] = df.Close / df.Close.cummax() - 1

    # Keep data from first dividend
    index_first_dividend = df[df.YearlyDividends > 0].index[0]
    df = df.loc[index_first_dividend:]

    # Drop where dividends is null
    df = df[df.YearlyDividends.notna()].copy()
    # Calculate dividend yield based on TTM distributions
    df['DividendYield'] = df.YearlyDividends / df.Close

    # Ignore token-dividend initiation years: a near-zero yield at the
    # start (UnitedHealth paid 3 cents a year until 2010) makes the
    # lowest-yield bound explode and squeezes every band. Drop the
    # leading stretch paying under 5% of today's yearly dividend, at
    # most 5 years of it, and always keep at least 10.
    below_token_yield = df.YearlyDividends < .05 * df.YearlyDividends.iloc[-1]
    if below_token_yield.iloc[0] and not below_token_yield.all():
        first_real_dividend = below_token_yield.values.argmin()
        trimmed_years = (df.Date.iloc[first_real_dividend] - df.Date.min()).days / 365
        if trimmed_years > 5:
            first_real_dividend = (df.Date >= df.Date.min() + pd.Timedelta(days=5 * 365)).values.argmax()
        remaining_years = (df.Date.max() - df.Date.iloc[first_real_dividend]).days / 365
        if remaining_years >= 10:
            df = df.iloc[first_real_dividend:]

    # Calculate quantiles of dividend yield
    quantiles = df.DividendYield.quantile(q=np.arange(0, 1.1, .1))
    yield_df = pd.DataFrame(df.YearlyDividends.to_numpy()[:, None] / quantiles.to_numpy(), index=df.Date)
    yield_df.columns = [f"{decile * 10:.0f}%" for decile in yield_df.columns[::-1]]
    yield_df = yield_df.reset_index()

    # Set locale options
    if currency_symbol in ['€', 'CHF']:
        alt.renderers.set_embed_options(
            formatLocale={
                'currency': ['', f'\u00a0{currency_symbol}']
            }
        )
    else:
        alt.renderers.set_embed_options(
            formatLocale={
                'currency': [f'\u00a0{currency_symbol}', '']
            }
        )

    # Create color scale for the bands, expensive to cheap
    scale = alt.Scale(domain=yield_df.columns[1:-1].tolist(), range=PALETTE)

    upside_downside = df.DividendYield.iloc[-1] / df.DividendYield.quantile(q=0.5)
    if upside_downside > 1:
        upside_downside_str = f'{upside_downside - 1: .0%} upside to median yield (~{currency_symbol}{upside_downside * df.Close.iloc[-1]:.0f}).'
    else:
        upside_downside_str = f'{upside_downside - 1: .0%} downside to median yield (~{currency_symbol}{upside_downside * df.Close.iloc[-1]:.0f}).'

    # Create layers for chart, one per yield decile band
    def make_layer(yield_df, col1, col2):
        return alt.Chart(yield_df.assign(color=col1)).mark_area().encode(
            x=alt.X(
                'Date:T',
                title='',
                axis=alt.Axis(format='%Y', tickCount='year')
            ),
            y=alt.Y(
                f"{col1}:Q",
                title=f'Price: {upside_downside_str}',
                axis=alt.Axis(format='$.0f'),
                scale=alt.Scale(zero=False, domain=[df.Close.min()*0.9, df.Close.max()*1.15], clamp=True),
            ),
            y2=alt.Y2(
                f"{col2}:Q",
            ),
            color=alt.Color(
                "color:N",
                title='Yield percentile',
                scale=scale,
                legend=None,
            ),
            opacity=alt.value(0.75),
            tooltip=alt.value(None)
        )

    layers = []
    for col1, col2 in zip(yield_df.columns[1:], yield_df.columns[2:]):
        layers.append(make_layer(yield_df, col1, col2))

    price = alt.Chart(df).mark_line(color="white").encode(
        x=alt.X(
            'Date:T',
            axis=alt.Axis(
                format='%Y',
                labels=True,
                ticks=False,
                domain=True,
                tickCount='year'
            ),
        ),
        y=alt.Y(
            'Close:Q',
            scale=alt.Scale(zero=False),
        ),
        tooltip=alt.value(None)
    )
    layers.append(price)

    price_text = alt.Chart(df.tail(1)).mark_text().encode(
        x=alt.X(
            'Date:T',
            title='',
            axis=alt.Axis(format='%Y', labels=False, ticks=False, domain=False, tickCount='year'),
        ),
        y=alt.Y('Close:Q', scale=alt.Scale(zero=False)),
        text=alt.Text('Close:Q', format='$.0f')
    )
    layers.append(price_text)

    yield_chart = price.encode(
        y=alt.Y(
            'DividendYield:Q',
            axis=alt.Axis(format='.1%',),
            scale=alt.Scale(zero=False),
            title=f'Dividend yield: higher than {df.DividendYield.rank(pct=True).iloc[-1]:.0%} of the period (median {df.DividendYield.quantile(q=0.5):.2%}).',
        ),
        tooltip=alt.value(None)
    )
    median_yield = price.mark_rule(
        color='white',
        strokeDash=[16, 16],
        strokeWidth=.5
    ).encode(
        x=alt.X(),
        y='median(DividendYield):Q'
    )

    yield_text = price_text.encode(
        y=alt.Y('DividendYield:Q', scale=alt.Scale(zero=False)),
        text=alt.Text('DividendYield:Q', format='.1%')
    )

    drawdown_chart = price.encode(
        x=alt.X(
            'Date:T',
            title='',
            axis=alt.Axis(
                format='%Y',
                labels=True,
                tickCount='year'
            ),
        ),
        y=alt.Y(
            'Drawdown:Q',
            axis=alt.Axis(
                format='.0%',
            ),
            scale=alt.Scale(zero=False)
        ),
        tooltip=alt.value(None)
    )
    drawdown_text = price_text.encode(
        y=alt.Y('Drawdown:Q', scale=alt.Scale(zero=False)),
        text=alt.Text('Drawdown:Q', format='.0%')
    )

    price_chart = alt.layer(*layers).properties(
        width=1200,
        height=400,
    )
    yield_chart = (yield_chart + yield_text + median_yield).properties(
        width=1200,
        height=300
    )
    drawdown_chart = (drawdown_chart + drawdown_text).properties(
        width=1200,
        height=300
    )

    # Headline numbers for the page, same definitions as the charts
    stats = {
        'price': df.Close.iloc[-1],
        'yield': df.DividendYield.iloc[-1],
        'percentile': min(99, max(1, round((df.DividendYield < df.DividendYield.iloc[-1]).mean() * 100))),
        'to_median': upside_downside - 1,
    }

    return price_chart, yield_chart, drawdown_chart, stats

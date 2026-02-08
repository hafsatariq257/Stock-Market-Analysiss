import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# --- 1. PAGE SETUP & FULL BLACK THEME ---
st.set_page_config(page_title="Apple And Netflix Stock Market Analysis", layout="wide")

# This CSS forces the app to be black and removes all white borders/backgrounds
st.markdown("""
    <style>
    /* Entire App Background */
    .stApp { background-color: #000000; color: #FFFFFF; }
    
    /* Sidebar Styling */
    section[data-testid="stSidebar"] { 
        background-color: #050505 !important; 
        border-right: 1px solid #1a1a1a; 
    }
    
    /* Metric Card Styling (The boxes at the top) */
    div[data-testid="metric-container"] {
        background-color: #0a0a0a;
        border: 1px solid #222;
        padding: 20px;
        border-radius: 8px;
        box-shadow: 0 4px 10px rgba(0,0,0,0.8);
    }
    
    /* Text Color Overrides */
    h1, h2, h3, p, span { color: #FFFFFF !important; }
    label { color: #888 !important; }
    
    /* Scrollbar */
    ::-webkit-scrollbar { width: 5px; background: #000; }
    ::-webkit-scrollbar-thumb { background: #333; border-radius: 10px; }
    </style>
    """, unsafe_allow_html=True)

# --- 2. DATA ENGINE (Using pd.concat) ---
@st.cache_data
def load_data():
    # Loading datasets
    aapl = pd.read_csv('AAPL.csv')
    nflx = pd.read_csv('NFLX.csv')
    
    # Adding the source column before concatenation
    aapl['Source'] = 'AAPL'
    nflx['Source'] = 'NFLX'
    
    # Using Concat to combine them vertically
    df = pd.concat([aapl, nflx], ignore_index=True)
    df['Date'] = pd.to_datetime(df['Date'])
    
    # Feature Engineering: 50-day Moving Average
    df['MA50'] = df.groupby('Source')['Adj Close'].transform(lambda x: x.rolling(window=50).mean())
    return df

# Helper to apply Black Theme to every Plotly Figure
def apply_dark_style(fig):
    fig.update_layout(
        plot_bgcolor="#000000",
        paper_bgcolor="#000000",
        font_color="#FFFFFF",
        margin=dict(l=10, r=10, t=40, b=10),
        xaxis=dict(gridcolor='#111', zerolinecolor='#111'),
        yaxis=dict(gridcolor='#111', zerolinecolor='#111'),
        template="plotly_dark"
    )
    return fig

df = load_data()

# --- 3. SIDEBAR NAVIGATION ---
st.sidebar.title("Apple And Netflix Stock Market Analysis")
view_mode = st.sidebar.selectbox("Dashboard Mode", ["Comparison View", "Deep Dive (AAPL)", "Deep Dive (NFLX)"])

# Date Filter
min_date = df['Date'].min().to_pydatetime()
max_date = df['Date'].max().to_pydatetime()
date_range = st.sidebar.slider("Select Time Horizon", min_date, max_date, (min_date, max_date))

# Filtering Logic
if "AAPL" in view_mode:
    filtered_df = df[(df['Source'] == 'AAPL') & (df['Date'] >= pd.Timestamp(date_range[0])) & (df['Date'] <= pd.Timestamp(date_range[1]))]
elif "NFLX" in view_mode:
    filtered_df = df[(df['Source'] == 'NFLX') & (df['Date'] >= pd.Timestamp(date_range[0])) & (df['Date'] <= pd.Timestamp(date_range[1]))]
else:
    filtered_df = df[(df['Date'] >= pd.Timestamp(date_range[0])) & (df['Date'] <= pd.Timestamp(date_range[1]))]

# --- 4. TOP METRICS (KPIs) ---
st.title("Apple And Netflix Stock Market Analysis")
c1, c2, c3, c4 = st.columns(4)

latest_data = filtered_df.sort_values('Date').iloc[-1]
with c1:
    st.metric("CURRENT ASSET", "MULTI" if "Comparison" in view_mode else filtered_df['Source'].iloc[0])
with c2:
    st.metric("LATEST ADJ CLOSE", f"${latest_data['Adj Close']:.2f}")
with c3:
    st.metric("AVG VOLUME", f"{filtered_df['Volume'].mean()/1e6:.1f}M")
with c4:
    st.metric("MAX HIGH (PERIOD)", f"${filtered_df['High'].max():.2f}")

st.markdown("---")

# --- 5. MAIN GRAPHS ---

# CHART 1: Area Performance Chart
st.subheader("Asset Performance Index")
fig_area = px.area(filtered_df, x='Date', y='Adj Close', color='Source', 
                   color_discrete_map={"AAPL": "#00D4FF", "NFLX": "#E50914"},
                   title="Adjusted Close Growth")
st.plotly_chart(apply_dark_style(fig_area), use_container_width=True)

# ROW 2: Two Columns of Graphs
row2_c1, row2_c2 = st.columns(2)

with row2_c1:
    st.subheader("Price vs Moving Average (50D)")
    fig_ma = px.line(filtered_df, x='Date', y=['Adj Close', 'MA50'], color='Source',
                     color_discrete_map={"AAPL": "#00D4FF", "NFLX": "#E50914"},
                     title="Volatility vs Trendline")
    st.plotly_chart(apply_dark_style(fig_ma), use_container_width=True)

with row2_c2:
    st.subheader("Trading Volume Intensity")
    fig_vol = px.bar(filtered_df, x='Date', y='Volume', color='Source',
                     color_discrete_map={"AAPL": "#00D4FF", "NFLX": "#E50914"},
                     title="Daily Trading Activity")
    st.plotly_chart(apply_dark_style(fig_vol), use_container_width=True)

# ROW 3: Advanced Visuals
row3_c1, row3_c2 = st.columns([1, 2])

with row3_c1:
    st.subheader("Asset Volume Mix")
    fig_donut = px.pie(filtered_df, values='Volume', names='Source', hole=0.7,
                       color_discrete_map={"AAPL": "#00D4FF", "NFLX": "#E50914"})
    st.plotly_chart(apply_dark_style(fig_donut), use_container_width=True)

with row3_c2:
    st.subheader("High-Low Variance Scatter")
    fig_scatter = px.scatter(filtered_df, x='Low', y='High', color='Source', size='Volume',
                             color_discrete_map={"AAPL": "#00D4FF", "NFLX": "#E50914"},
                             opacity=0.4)
    st.plotly_chart(apply_dark_style(fig_scatter), use_container_width=True)

# --- 6. RAW DATA INSPECTION ---
with st.expander("📂 OPEN RAW TERMINAL LOGS"):
    st.dataframe(filtered_df.sort_values('Date', ascending=False), use_container_width=True)







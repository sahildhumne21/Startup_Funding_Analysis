import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(layout='wide', page_title="Startup Analysis")

# ---------------- DATA LOAD ----------------
df = pd.read_csv("startup_cleaned.csv")
df['date'] = pd.to_datetime(df['date'], errors='coerce')
df['year'] = df['date'].dt.year
df['month'] = df['date'].dt.month

# ---------------- OVERALL ANALYSIS ----------------
def overall_analysis():
    st.title("Overall Analysis")

    total = round(df['amount'].sum())
    max_funding = df.groupby('startup')['amount'].max().max()
    avg_funding = df.groupby('startup')['amount'].sum().mean()
    num_startup = df['startup'].nunique()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total", f"{total} Cr")
    col2.metric("Max", f"{max_funding} Cr")
    col3.metric("Avg", f"{round(avg_funding)} Cr")
    col4.metric("Funded Startups", num_startup)

    st.header("MoM Growth")

    option = st.selectbox("Select Type", ["Total", "Count"])

    if option == "Total":
        temp_df = df.groupby(['year', 'month'], as_index=False)['amount'].sum()
    else:
        temp_df = df.groupby(['year', 'month'], as_index=False)['amount'].count()

    temp_df['x_axis'] = temp_df['month'].astype(str) + '-' + temp_df['year'].astype(str)

    fig = px.line(temp_df, x='x_axis', y='amount', markers=True)
    st.plotly_chart(fig, use_container_width=True)

# ---------------- STARTUP ANALYSIS ----------------
def startup_analysis(startup):
    st.title(startup)

    startup_df = df[df['startup'] == startup]

    total_funding = startup_df['amount'].sum()
    rounds = startup_df['round'].nunique()
    investors = startup_df['investors'].nunique()

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Funding", f"{round(total_funding)} Cr")
    col2.metric("Funding Rounds", rounds)
    col3.metric("Investors", investors)

    # -------- Round-wise funding --------
    st.subheader("Funding by Round")

    round_df = startup_df.groupby('round', as_index=False)['amount'].sum()

    fig1 = px.bar(round_df, x='round', y='amount')
    st.plotly_chart(fig1, use_container_width=True)

    # -------- City-wise funding --------
    st.subheader("City-wise Funding")

    city_df = startup_df.groupby('city', as_index=False)['amount'].sum()

    fig2 = px.pie(city_df, names='city', values='amount', hole=0.4)
    st.plotly_chart(fig2, use_container_width=True)

    # -------- Year-wise trend --------
    st.subheader("Year-wise Funding Trend")

    year_df = startup_df.groupby('year', as_index=False)['amount'].sum()

    fig3 = px.line(year_df, x='year', y='amount', markers=True)
    st.plotly_chart(fig3, use_container_width=True)

    # -------- Investors list --------
    st.subheader("Investors")

    investor_list = set(
        startup_df['investors']
        .dropna()
        .str.split(',')
        .sum()
    )

    st.write(", ".join(sorted(investor_list)))

# ---------------- INVESTOR ANALYSIS ----------------
def investor_analysis(investor):
    st.title(investor)

    inv_df = df[df['investors'].str.contains(investor, na=False)]

    st.subheader("Recent Investments")
    st.dataframe(inv_df.head(5)[
        ['date', 'startup', 'vertical', 'city', 'round', 'amount']
    ], use_container_width=True)

    col1, col2 = st.columns(2)

    with col1:
        big_df = inv_df.groupby('startup', as_index=False)['amount'].sum() \
            .sort_values(by='amount', ascending=False).head(10)

        fig1 = px.bar(big_df, x='startup', y='amount')
        st.plotly_chart(fig1, use_container_width=True)

    with col2:
        sector_df = inv_df.groupby('vertical', as_index=False)['amount'].sum()
        fig2 = px.pie(sector_df, names='vertical', values='amount')
        st.plotly_chart(fig2, use_container_width=True)

    year_df = inv_df.groupby('year', as_index=False)['amount'].sum()
    fig3 = px.line(year_df, x='year', y='amount', markers=True)
    st.plotly_chart(fig3, use_container_width=True)

# ---------------- SIDEBAR ----------------
st.sidebar.title("Startup Funding Analysis")

option = st.sidebar.selectbox(
    "Select One",
    ["Overall Analysis", "Startup", "Investor"]
)

if option == "Overall Analysis":
    overall_analysis()

elif option == "Startup":
    selected_startup = st.sidebar.selectbox(
        "Select Startup",
        sorted(df['startup'].dropna().unique())
    )
    if st.sidebar.button("Find Startup Details"):
        startup_analysis(selected_startup)

else:
    selected_investor = st.sidebar.selectbox(
        "Select Investor",
        sorted(set(df['investors'].dropna().str.split(',').sum()))
    )
    if st.sidebar.button("Find Investor Details"):
        investor_analysis(selected_investor)

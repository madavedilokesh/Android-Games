import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(
    page_title="Android Games Analytics",
    page_icon="🎮",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------- Styling ----------
st.markdown("""
<style>
    .main {background-color: #f7f9fc;}
    [data-testid="stMetric"] {
        background: #ffffff;
        border: 1px solid #e7ebf2;
        padding: 16px;
        border-radius: 12px;
    }
    div[data-testid="stMetricLabel"] {font-weight: 600;}
    .section-note {color: #64748b; font-size: 0.92rem;}
</style>
""", unsafe_allow_html=True)

DATA_PATH = Path(__file__).parent / "AG_project.csv"

@st.cache_data
def load_data(path):
    data = pd.read_csv(path)
    # Convert date columns when available
    for col in ["release_date", "soft_launch_date", "last_update_date",
                "featured_start_date", "featured_end_date"]:
        if col in data.columns:
            data[col] = pd.to_datetime(data[col], errors="coerce")
    return data

def money(value):
    if pd.isna(value):
        return "—"
    if abs(value) >= 1_000_000:
        return f"${value / 1_000_000:,.2f}M"
    if abs(value) >= 1_000:
        return f"${value / 1_000:,.1f}K"
    return f"${value:,.2f}"

def add_year(data):
    if "release_date" in data.columns:
        data = data.copy()
        data["release_year"] = data["release_date"].dt.year
    return data

# ---------- Load dataset ----------
st.title("🎮 Android Games Data Analysis & Business Insights")
st.markdown(
    "Explore game revenue, downloads, engagement, retention, ratings, "
    "and marketing performance through interactive filters."
)

if not DATA_PATH.exists():
    st.error("Dataset file not found. Upload AG_project.csv to the same GitHub folder as streamlit_app.py.")
    st.stop()

try:
    df = load_data(DATA_PATH)
except Exception as exc:
    st.error(f"Unable to read the dataset: {exc}")
    st.stop()

df = add_year(df)
required_for_core = ["total_revenue_usd", "downloads", "active_users"]
missing_core = [c for c in required_for_core if c not in df.columns]
if missing_core:
    st.error("The dataset is missing required columns: " + ", ".join(missing_core))
    st.stop()

# ---------- Sidebar filters ----------
st.sidebar.header("🎛️ Dashboard Filters")
st.sidebar.caption("Choose one or more values to explore the dataset.")

filtered = df.copy()

def multiselect_filter(frame, column, label):
    if column in frame.columns:
        options = sorted(frame[column].dropna().astype(str).unique().tolist())
        selected = st.sidebar.multiselect(label, options, default=[])
        if selected:
            return frame[frame[column].astype(str).isin(selected)]
    return frame

for col, label in [
    ("genre", "Game Genre"),
    ("region_focus", "Region"),
    ("monetization_model", "Monetization Model"),
    ("publisher_tier", "Publisher Tier"),
    ("art_style", "Art Style"),
]:
    filtered = multiselect_filter(filtered, col, label)

if "release_year" in filtered.columns:
    years = filtered["release_year"].dropna()
    if not years.empty:
        min_year, max_year = int(years.min()), int(years.max())
        year_range = st.sidebar.slider(
            "Release Year",
            min_value=min_year,
            max_value=max_year,
            value=(min_year, max_year)
        )
        filtered = filtered[
            filtered["release_year"].between(year_range[0], year_range[1])
            | filtered["release_year"].isna()
        ]

if filtered.empty:
    st.warning("No games match the selected filters. Adjust the filters in the sidebar.")
    st.stop()

# ---------- KPI row ----------
st.subheader("📌 Performance Overview")
total_revenue = filtered["total_revenue_usd"].sum()
total_downloads = filtered["downloads"].sum()
total_active_users = filtered["active_users"].sum()
avg_rating = filtered["rating_avg"].mean() if "rating_avg" in filtered.columns else float("nan")
avg_session = filtered["avg_session_minutes"].mean() if "avg_session_minutes" in filtered.columns else float("nan")

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Games Analyzed", f"{len(filtered):,}")
k2.metric("Total Revenue", money(total_revenue))
k3.metric("Total Downloads", f"{total_downloads / 1_000_000:,.2f}M")
k4.metric("Active Users", f"{total_active_users / 1_000_000:,.2f}M")
k5.metric("Average Rating", f"{avg_rating:.2f}" if pd.notna(avg_rating) else "—")

st.markdown(
    f"<p class='section-note'>Showing {len(filtered):,} of {len(df):,} dataset records after filters.</p>",
    unsafe_allow_html=True
)

tab1, tab2, tab3 = st.tabs([
    "📊 Overview",
    "💰 Revenue & Marketing",
    "👥 Engagement & Ratings"
])

# ---------- Tab 1: Overview ----------
with tab1:
    left, right = st.columns(2)

    with left:
        if "genre" in filtered.columns:
            genre_rev = (filtered.groupby("genre", dropna=False)["total_revenue_usd"]
                         .sum().reset_index().sort_values("total_revenue_usd", ascending=False))
            fig = px.bar(
                genre_rev, x="genre", y="total_revenue_usd",
                title="Total Revenue by Genre",
                labels={"genre": "Genre", "total_revenue_usd": "Revenue (USD)"},
                text_auto=".2s"
            )
            fig.update_layout(xaxis_title="", yaxis_title="Revenue (USD)")
            st.plotly_chart(fig, use_container_width=True)

    with right:
        if "monetization_model" in filtered.columns:
            model_rev = (filtered.groupby("monetization_model", dropna=False)["total_revenue_usd"]
                         .sum().reset_index().sort_values("total_revenue_usd", ascending=False))
            fig = px.pie(
                model_rev, names="monetization_model", values="total_revenue_usd",
                title="Revenue Share by Monetization Model", hole=0.45
            )
            st.plotly_chart(fig, use_container_width=True)

    left, right = st.columns(2)
    with left:
        if "region_focus" in filtered.columns:
            region = (filtered.groupby("region_focus", dropna=False)["downloads"]
                      .sum().reset_index().sort_values("downloads", ascending=False))
            fig = px.bar(
                region, x="region_focus", y="downloads",
                title="Downloads by Region",
                labels={"region_focus": "Region", "downloads": "Downloads"},
                text_auto=".2s"
            )
            fig.update_layout(xaxis_title="", yaxis_title="Downloads")
            st.plotly_chart(fig, use_container_width=True)
    with right:
        if "release_year" in filtered.columns:
            yearly = (filtered.dropna(subset=["release_year"])
                      .groupby("release_year")["total_revenue_usd"].sum()
                      .reset_index().sort_values("release_year"))
            if not yearly.empty:
                fig = px.line(
                    yearly, x="release_year", y="total_revenue_usd", markers=True,
                    title="Revenue by Release Year",
                    labels={"release_year": "Release Year", "total_revenue_usd": "Revenue (USD)"}
                )
                st.plotly_chart(fig, use_container_width=True)

# ---------- Tab 2: Revenue & Marketing ----------
with tab2:
    st.subheader("Revenue and Marketing Performance")
    left, right = st.columns(2)

    with left:
        if {"genre", "marketing_spend_usd"}.issubset(filtered.columns):
            roi_data = filtered.copy()
            roi_data["marketing_roi"] = roi_data["total_revenue_usd"] / roi_data["marketing_spend_usd"].replace(0, pd.NA)
            roi_genre = (roi_data.groupby("genre", dropna=False)["marketing_roi"]
                         .mean().reset_index().dropna()
                         .sort_values("marketing_roi", ascending=False))
            if not roi_genre.empty:
                fig = px.bar(
                    roi_genre, x="genre", y="marketing_roi",
                    title="Average Marketing ROI by Genre",
                    labels={"genre": "Genre", "marketing_roi": "Revenue / Marketing Spend"},
                    text_auto=".2f"
                )
                fig.update_layout(xaxis_title="", yaxis_title="ROI (x)")
                st.plotly_chart(fig, use_container_width=True)

    with right:
        if {"marketing_spend_usd", "total_revenue_usd"}.issubset(filtered.columns):
            scatter = filtered.dropna(subset=["marketing_spend_usd", "total_revenue_usd"])
            fig = px.scatter(
                scatter, x="marketing_spend_usd", y="total_revenue_usd",
                color="genre" if "genre" in scatter.columns else None,
                hover_name="game_name" if "game_name" in scatter.columns else None,
                title="Marketing Spend vs Total Revenue",
                labels={"marketing_spend_usd": "Marketing Spend (USD)",
                        "total_revenue_usd": "Total Revenue (USD)"}
            )
            st.plotly_chart(fig, use_container_width=True)

    left, right = st.columns(2)
    with left:
        if "publisher_tier" in filtered.columns:
            pub = (filtered.groupby("publisher_tier", dropna=False)["total_revenue_usd"]
                   .sum().reset_index().sort_values("total_revenue_usd", ascending=False))
            fig = px.bar(
                pub, x="publisher_tier", y="total_revenue_usd",
                title="Revenue by Publisher Tier",
                labels={"publisher_tier": "Publisher Tier", "total_revenue_usd": "Revenue (USD)"},
                text_auto=".2s"
            )
            fig.update_layout(xaxis_title="")
            st.plotly_chart(fig, use_container_width=True)
    with right:
        if {"genre", "downloads", "active_users"}.issubset(filtered.columns):
            funnel = filtered.groupby("genre")[["downloads", "active_users"]].sum().reset_index()
            funnel["active_user_conversion_pct"] = (
                funnel["active_users"] / funnel["downloads"].replace(0, pd.NA) * 100
            )
            funnel = funnel.dropna(subset=["active_user_conversion_pct"]).sort_values(
                "active_user_conversion_pct", ascending=False
            )
            fig = px.bar(
                funnel, x="genre", y="active_user_conversion_pct",
                title="Active Users as a Share of Downloads",
                labels={"genre": "Genre", "active_user_conversion_pct": "Conversion (%)"},
                text_auto=".1f"
            )
            fig.update_layout(xaxis_title="", yaxis_title="Percent")
            st.plotly_chart(fig, use_container_width=True)

# ---------- Tab 3: Engagement & Ratings ----------
with tab3:
    st.subheader("User Engagement, Retention and Ratings")
    left, right = st.columns(2)

    retention_cols = ["retention_day1_pct", "retention_day7_pct", "retention_day30_pct"]
    if all(c in filtered.columns for c in retention_cols):
        retention = pd.DataFrame({
            "Retention Period": ["Day 1", "Day 7", "Day 30"],
            "Average Retention (%)": [filtered[c].mean() for c in retention_cols]
        })
        fig = px.bar(
            retention, x="Retention Period", y="Average Retention (%)",
            title="Average Player Retention",
            text_auto=".1f"
        )
        st.plotly_chart(fig, use_container_width=True)

    with right:
        if {"crash_rate_pct", "rating_avg"}.issubset(filtered.columns):
            crash = filtered.dropna(subset=["crash_rate_pct", "rating_avg"])
            fig = px.scatter(
                crash, x="crash_rate_pct", y="rating_avg",
                color="genre" if "genre" in crash.columns else None,
                title="Crash Rate vs Average Rating",
                labels={"crash_rate_pct": "Crash Rate (%)", "rating_avg": "Average Rating"}
            )
            st.plotly_chart(fig, use_container_width=True)

    left, right = st.columns(2)
    with left:
        if {"genre", "avg_session_minutes"}.issubset(filtered.columns):
            session = (filtered.groupby("genre")["avg_session_minutes"]
                       .mean().reset_index().sort_values("avg_session_minutes", ascending=False))
            fig = px.bar(
                session, x="genre", y="avg_session_minutes",
                title="Average Session Duration by Genre",
                labels={"genre": "Genre", "avg_session_minutes": "Minutes"},
                text_auto=".1f"
            )
            fig.update_layout(xaxis_title="", yaxis_title="Minutes")
            st.plotly_chart(fig, use_container_width=True)
    with right:
        if {"genre", "rating_avg"}.issubset(filtered.columns):
            ratings = (filtered.groupby("genre")["rating_avg"]
                       .mean().reset_index().sort_values("rating_avg", ascending=False))
            fig = px.bar(
                ratings, x="genre", y="rating_avg",
                title="Average Rating by Genre",
                labels={"genre": "Genre", "rating_avg": "Average Rating"},
                text_auto=".2f"
            )
            fig.update_layout(xaxis_title="", yaxis_title="Rating")
            st.plotly_chart(fig, use_container_width=True)

# ---------- Data preview and download ----------
st.divider()
with st.expander("🔎 Explore filtered game records"):
    display_cols = [c for c in [
        "game_name", "genre", "region_focus", "monetization_model",
        "downloads", "active_users", "total_revenue_usd", "rating_avg"
    ] if c in filtered.columns]
    st.dataframe(filtered[display_cols], use_container_width=True, hide_index=True)

csv_bytes = filtered.to_csv(index=False).encode("utf-8")
st.download_button(
    "⬇️ Download filtered data (CSV)",
    data=csv_bytes,
    file_name="android_games_filtered.csv",
    mime="text/csv"
)

st.caption("Built with Python, Pandas, Plotly and Streamlit. Insights describe patterns in the available dataset; correlation does not imply causation.")

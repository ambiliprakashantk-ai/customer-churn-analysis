import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

# ---------------------------------------------------------------- setup
st.set_page_config(page_title="Customer Churn Analytics", page_icon="📉", layout="wide")

BLUE, RED, NAVY, TEAL, AMBER = "#4c9be8", "#e8574c", "#1f2a44", "#2ec4b6", "#f4a261"
CMAP = {"Retained": BLUE, "Churned": RED}
DEFAULT_PATH = r"C:\Users\Ambili\Documents\customers.csv"

st.markdown(
    f"""
    <style>
    .block-container {{padding-top: 1.5rem;}}
    h1, h2, h3 {{color: {NAVY};}}
    div[data-testid="stMetric"] {{
        background: linear-gradient(135deg, #ffffff 0%, #f1f6fd 100%);
        border: 1px solid #dde8f7; border-left: 5px solid {BLUE};
        padding: 14px 16px; border-radius: 12px;
        box-shadow: 0 2px 8px rgba(31,42,68,.06);
    }}
    div[data-testid="stMetricValue"] {{color: {NAVY};}}
    .insight {{background:#f1f6fd; border-left:5px solid {TEAL};
        padding:10px 14px; border-radius:8px; margin-bottom:8px; color:{NAVY};}}
    </style>
    """,
    unsafe_allow_html=True,
)


def style(fig, height=380):
    fig.update_layout(
        template="plotly_white", height=height,
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=10, t=50, b=10),
        font=dict(color=NAVY), title_font_size=16,
    )
    return fig


# ---------------------------------------------------------------- data
@st.cache_data
def load(src):
    df = pd.read_csv(src)
    df = df.drop_duplicates()
    df["registration_date"] = pd.to_datetime(df["registration_date"], errors="coerce")
    labels = ["Young adult", "Adult", "Middle aged", "Senior"]
    df["age_group"] = pd.qcut(df["age"], q=4, labels=labels)
    df["status"] = np.where(df["churned"] == 1, "Churned", "Retained")
    return df


st.sidebar.title("📉 Churn Analytics")
upload = st.sidebar.file_uploader("Upload customers.csv", type="csv")
try:
    df = load(upload) if upload else load(DEFAULT_PATH)
except Exception:
    st.info("👈 Upload your **customers.csv** in the sidebar to begin.")
    st.stop()

# ---------------------------------------------------------------- filters
st.sidebar.subheader("Filters")
countries = st.sidebar.multiselect("Country", sorted(df["country"].unique()),
                                   default=sorted(df["country"].unique()))
groups = st.sidebar.multiselect("Age group", df["age_group"].cat.categories.tolist(),
                                default=df["age_group"].cat.categories.tolist())
age_rng = st.sidebar.slider("Age", int(df.age.min()), int(df.age.max()),
                            (int(df.age.min()), int(df.age.max())))
spend_rng = st.sidebar.slider("Total spend (USD)", 0, int(df.total_spend_usd.max()),
                              (0, int(df.total_spend_usd.max())))
threshold = st.sidebar.slider("Inactivity threshold (days)", 30, 365, 180, step=15)
top_pct = st.sidebar.slider("High-value = top x% spenders", 5, 50, 25, step=5)

f = df[
    df["country"].isin(countries)
    & df["age_group"].isin(groups)
    & df["age"].between(*age_rng)
    & df["total_spend_usd"].between(*spend_rng)
].copy()

if f.empty:
    st.warning("No customers match these filters.")
    st.stop()

f["inactive"] = f["days_since_last_purchase"] > threshold
high_cut = f["total_spend_usd"].quantile(1 - top_pct / 100)
at_risk = f[(f.total_spend_usd > high_cut) & f.inactive & (f.churned == 0)]

# ---------------------------------------------------------------- header + KPIs
st.title("Customer Churn Analysis · E-commerce Platform")
st.caption("Which behaviours and customer groups are linked to churn?")

inact_rate = f.loc[f.inactive, "churned"].mean() * 100 if f.inactive.any() else 0
act_rate = f.loc[~f.inactive, "churned"].mean() * 100 if (~f.inactive).any() else 0

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Customers", f"{len(f):,}")
k2.metric("Churned", f"{int(f.churned.sum()):,}")
k3.metric("Churn rate", f"{f.churned.mean() * 100:.1f}%")
k4.metric(f"Churn if inactive >{threshold}d", f"{inact_rate:.1f}%",
          delta=f"{inact_rate - act_rate:+.1f} pts vs active", delta_color="inverse")
k5.metric("High-value at risk", f"{len(at_risk):,}")

st.write("")
tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview", "🧠 Behaviour", "⏳ Inactivity", "🚨 At-risk customers"])

# ---------------------------------------------------------------- Overview
with tab1:
    c1, c2 = st.columns([1, 1.4])
    counts = f["status"].value_counts().reset_index()
    counts.columns = ["status", "customers"]
    fig = px.pie(counts, names="status", values="customers", hole=0.55,
                 color="status", color_discrete_map=CMAP, title="Overall churn")
    fig.update_traces(textinfo="percent+label")
    c1.plotly_chart(style(fig), use_container_width=True)

    by_country = (f.groupby("country")["churned"].agg(["mean", "count"]).reset_index()
                  .sort_values("mean", ascending=False))
    by_country["churn_rate"] = by_country["mean"] * 100
    fig = px.bar(by_country, x="country", y="churn_rate", color="churn_rate",
                 color_continuous_scale=[BLUE, AMBER, RED], hover_data=["count"],
                 title="Churn rate by country (%)")
    fig.update_coloraxes(showscale=False)
    c2.plotly_chart(style(fig), use_container_width=True)

    c3, c4 = st.columns(2)
    by_age = f.groupby("age")["churned"].mean().mul(100).reset_index()
    by_age["smooth"] = by_age["churned"].rolling(5, center=True, min_periods=1).mean()
    fig = px.line(by_age, x="age", y=["churned", "smooth"], title="Churn rate by age (%)",
                  color_discrete_sequence=["#b7d3f5", RED])
    fig.update_layout(legend_title_text="", yaxis_title="Churn rate (%)")
    fig.data[0].name, fig.data[1].name = "Raw", "5-yr average"
    c3.plotly_chart(style(fig), use_container_width=True)

    by_grp = f.groupby("age_group", observed=True)["churned"].mean().mul(100).reset_index()
    fig = px.bar(by_grp, x="age_group", y="churned", text_auto=".1f",
                 title="Churn rate by age group (%)", color_discrete_sequence=[TEAL])
    fig.update_layout(yaxis_title="Churn rate (%)", xaxis_title="")
    c4.plotly_chart(style(fig), use_container_width=True)

# ---------------------------------------------------------------- Behaviour
with tab2:
    metrics = ["total_orders", "total_spend_usd", "days_since_last_purchase",
               "reviews_given", "returns_made", "avg_review_score", "age"]
    metrics = [m for m in metrics if m in f.columns]

    c1, c2 = st.columns([1, 1])
    metric = c1.selectbox("Explore a metric", metrics, index=1)
    view = c2.radio("Chart", ["Box plot", "Histogram"], horizontal=True)

    if view == "Box plot":
        fig = px.box(f, x="status", y=metric, color="status", color_discrete_map=CMAP,
                     points="outliers", title=f"{metric} · retained vs churned")
    else:
        fig = px.histogram(f, x=metric, color="status", color_discrete_map=CMAP,
                           barmode="overlay", opacity=0.7, nbins=40,
                           title=f"Distribution of {metric}")
    st.plotly_chart(style(fig, 400), use_container_width=True)

    c3, c4 = st.columns(2)
    avg = f.groupby("status")[metrics].mean().round(1).T
    avg = avg[[c for c in ["Retained", "Churned"] if c in avg.columns]]
    c3.subheader("Average behaviour")
    c3.dataframe(avg, use_container_width=True)

    corr = f.corr(numeric_only=True)
    fig = px.imshow(corr, text_auto=".2f", aspect="auto", zmin=-1, zmax=1,
                    color_continuous_scale=[RED, "#ffffff", BLUE],
                    title="Correlation with churn")
    c4.plotly_chart(style(fig, 420), use_container_width=True)

    sample = f.sample(min(1500, len(f)), random_state=42)
    xs = c3.selectbox("Scatter X", metrics, index=0)
    ys = c3.selectbox("Scatter Y", metrics, index=1)
    fig = px.scatter(sample, x=xs, y=ys, color="status", color_discrete_map=CMAP,
                     opacity=0.6, title=f"{xs} vs {ys}")
    st.plotly_chart(style(fig, 420), use_container_width=True)

# ---------------------------------------------------------------- Inactivity
with tab3:
    c1, c2 = st.columns(2)
    grp = (f.groupby("inactive")["churned"].mean().mul(100)
           .reindex([False, True]).fillna(0).reset_index())
    grp["label"] = grp["inactive"].map({False: f"Active (≤{threshold} days)",
                                        True: f"Inactive (>{threshold} days)"})
    fig = px.bar(grp, x="label", y="churned", color="label", text_auto=".1f",
                 color_discrete_sequence=[BLUE, RED], title="Churn rate: active vs inactive (%)")
    fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="Churn rate (%)")
    c1.plotly_chart(style(fig), use_container_width=True)

    bins = [-1, 30, 60, 90, 120, 180, 270, 365, np.inf]
    names = ["0-30", "31-60", "61-90", "91-120", "121-180", "181-270", "271-365", "365+"]
    f["bucket"] = pd.cut(f["days_since_last_purchase"], bins=bins, labels=names)
    bk = f.groupby("bucket", observed=True)["churned"].agg(["mean", "count"]).reset_index()
    bk["churn_rate"] = bk["mean"] * 100
    fig = px.bar(bk, x="bucket", y="churn_rate", color="churn_rate", hover_data=["count"],
                 color_continuous_scale=[BLUE, AMBER, RED],
                 title="Churn rate by days since last purchase (%)")
    fig.update_coloraxes(showscale=False)
    fig.update_layout(xaxis_title="Days since last purchase", yaxis_title="Churn rate (%)")
    c2.plotly_chart(style(fig), use_container_width=True)

    share = f[f.churned == 1]["inactive"].mean() * 100 if f.churned.sum() else 0
    st.markdown(f'<div class="insight">💡 Only <b>{share:.0f}%</b> of churners had been inactive '
                f'for more than {threshold} days, so inactivity alone will not catch '
                f'most churn.</div>', unsafe_allow_html=True)

# ---------------------------------------------------------------- At risk
with tab4:
    st.subheader("High-value customers at risk")
    st.caption(f"Top {top_pct}% spenders (> ${high_cut:,.0f}), inactive more than "
               f"{threshold} days, not yet churned.")
    if at_risk.empty:
        st.success("No customers match this definition with the current filters.")
    else:
        show = at_risk.sort_values("total_spend_usd", ascending=False)
        st.dataframe(show.drop(columns=["status", "inactive"], errors="ignore"),
                     use_container_width=True, height=380)
        st.download_button("⬇️ Download at-risk list (CSV)",
                           show.to_csv(index=False).encode(), "high_value_at_risk.csv", "text/csv")
        fig = px.scatter(show, x="days_since_last_purchase", y="total_spend_usd",
                         size="total_orders", color="country", title="At-risk customers")
        st.plotly_chart(style(fig, 400), use_container_width=True)

    st.markdown("### Recommendation")
    st.markdown(
        f'<div class="insight">🎯 Send win-back offers to customers approaching '
        f'<b>{threshold} days</b> of inactivity, starting with the '
        f'<b>{len(at_risk)}</b> high-value customers above.</div>'
        f'<div class="insight">🔭 Next step: build a churn prediction model, since most '
        f'churners were still recently active.</div>',
        unsafe_allow_html=True,
    )

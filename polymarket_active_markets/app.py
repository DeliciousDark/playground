from __future__ import annotations

from pathlib import Path

import pandas as pd
import requests
import streamlit as st

from polymarket_active_markets.pipeline import OUTPUT_FILE, fetch_and_save_markets


st.set_page_config(page_title="Polymarket Active Markets", layout="wide")


@st.cache_data(ttl=300)
def load_data() -> pd.DataFrame:
    csv_path = Path(OUTPUT_FILE)
    if csv_path.exists():
        df = pd.read_csv(csv_path)
    else:
        try:
            df = fetch_and_save_markets(output_file=csv_path)
        except requests.RequestException:
            return pd.DataFrame()

    if "end_date" in df.columns:
        df["end_date"] = pd.to_datetime(df["end_date"], errors="coerce")
    return df


def refresh_data() -> pd.DataFrame:
    df = fetch_and_save_markets(output_file=OUTPUT_FILE)
    load_data.clear()
    return df


st.title("Polymarket 活跃预测市场")
st.caption("展示 Polymarket 当前所有活跃市场的名称、概率和成交量。")

with st.sidebar:
    st.header("控制面板")
    if st.button("刷新数据", use_container_width=True):
        try:
            data = refresh_data()
            st.success("数据已刷新")
        except requests.RequestException as exc:
            st.error(f"刷新失败：{exc}")
            data = load_data()
    else:
        data = load_data()

    min_volume = st.number_input("最小成交量", min_value=0.0, value=0.0, step=1000.0)
    search_text = st.text_input("搜索市场名称", placeholder="例如：Trump, Bitcoin, Election")
    category_filter = st.multiselect(
        "分类筛选",
        options=sorted(data["category"].dropna().astype(str).unique().tolist()) if not data.empty else [],
    )

filtered = data.copy()
if filtered.empty:
    st.warning("当前没有可展示的数据。请检查网络后点击“刷新数据”重新拉取。")
else:
    if search_text:
        filtered = filtered[
            filtered["market_name"].fillna("").str.contains(search_text, case=False, na=False)
        ]

    if category_filter:
        filtered = filtered[filtered["category"].isin(category_filter)]

    filtered = filtered[filtered["volume"] >= min_volume]

metric1, metric2, metric3 = st.columns(3)
metric1.metric("活跃市场数量", len(filtered))
metric2.metric(
    "总成交量",
    f"{filtered['volume'].sum():,.0f}" if not filtered.empty and "volume" in filtered else "0",
)
metric3.metric(
    "平均流动性",
    f"{filtered['liquidity'].mean():,.0f}"
    if not filtered.empty and "liquidity" in filtered
    else "0",
)

if not filtered.empty:
    rank_col, category_col = st.columns(2)

    with rank_col:
        st.subheader("成交量前十市场")
        top_markets = filtered.nlargest(10, "volume")[["market_name", "volume"]].set_index("market_name")
        st.bar_chart(top_markets)

    with category_col:
        st.subheader("分类成交量分布")
        category_volume = (
            filtered.groupby("category", dropna=False)["volume"]
            .sum()
            .sort_values(ascending=False)
            .head(10)
        )
        st.bar_chart(category_volume)

    if "end_date" in filtered.columns:
        timeline_source = filtered.dropna(subset=["end_date"]).copy()
        if not timeline_source.empty:
            st.subheader("临近结束市场数量")
            timeline = (
                timeline_source.assign(end_day=timeline_source["end_date"].dt.date)
                .groupby("end_day")
                .size()
                .rename("market_count")
            )
            st.line_chart(timeline)

st.dataframe(
    filtered,
    use_container_width=True,
    hide_index=True,
    column_config={
        "volume": st.column_config.NumberColumn("volume", format="%.2f"),
        "liquidity": st.column_config.NumberColumn("liquidity", format="%.2f"),
        "end_date": st.column_config.DatetimeColumn("end_date", format="YYYY-MM-DD HH:mm"),
        "market_url": st.column_config.LinkColumn("market_url"),
    },
)

csv_bytes = filtered.to_csv(index=False).encode("utf-8")
st.download_button(
    label="下载当前筛选结果 CSV",
    data=csv_bytes,
    file_name="active_markets_filtered.csv",
    mime="text/csv",
)

"""Browse the same validated CPI figures used in the offline brief."""

import streamlit as st

from cpi_tracker import DATA_PATH, analyze, load_observations, percentage
from trend_chart import headline_chart


st.set_page_config(page_title="Kenya inflation tracker")
st.title("Kenya inflation tracker")
st.caption("National Consumer Price Index • Kenya National Bureau of Statistics")

results = analyze(load_observations(DATA_PATH))
periods = [entry.observation.month.strftime("%Y-%m") for entry in results]
period = st.selectbox("Reporting month", periods[::-1])
position = periods.index(period)
current = results[position]
month = current.observation.month
index, month_change, year_change = st.columns(3)
index.metric("Consumer price index", f"{current.observation.cpi:.2f}")
month_change.metric("Change from last month", percentage(current.mom.published))
year_change.metric("Change from a year earlier", percentage(current.yoy.published))
st.caption("Published values are shown. February 2019 = 100. A dash means the published rate was not included in this snapshot.")

trend = results[max(0, position - 12):position + 1]
st.image(headline_chart([(entry.observation.month, entry.yoy.published) for entry in trend]))

st.subheader("Check the published rates")
st.table([
    {
        "Comparison": label,
        "Calculated from displayed index": percentage(rate.calculated, 3),
        "Published": percentage(rate.published),
        "Check": rate.check,
    }
    for label, rate in (("One month", current.mom), ("Twelve months", current.yoy))
])
st.markdown(f"[Open the KNBS source for {month:%B %Y}]({current.observation.source_url})")

with st.expander("How to read these numbers"):
    st.write(
        "CPI tracks the price of a weighted basket. Monthly inflation compares with the previous "
        "month. Annual inflation compares with the same month a year earlier. An individual "
        "household’s spending can change differently."
    )
    st.write(
        "If a result is tagged rounding-compatible, the displayed CPI values can plausibly "
        "produce the official rounding. Check the source for any row tagged investigate."
    )

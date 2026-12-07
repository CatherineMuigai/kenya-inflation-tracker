"""Explore Kenya CPI and spending divisions using the validated local snapshots."""

import csv
from datetime import timedelta

import altair as alt
import streamlit as st

from cpi_tracker import findings, load_snapshot, percentage
from division_data import DIVISION_NAMES, annual_moves, summary_lines
from trend_chart import headline_chart


def render_divisions(current, results, divisions) -> None:
    month = current.observation.month
    rows = divisions.get(month)
    if rows is None:
        st.info(f"The spending-division snapshot begins in {min(divisions):%B %Y}.")
        return

    previous_month = (month - timedelta(days=1)).replace(day=1)
    previous = divisions.get(previous_month)
    st.subheader(f"Spending divisions in {month:%B %Y}")
    for text in summary_lines(rows, previous, current.yoy.published):
        st.markdown(text)

    left, right = st.columns(2)
    period = left.selectbox("Compare price changes over", ("Twelve months", "One month"))
    division = right.selectbox(
        "Division to track over time",
        list(DIVISION_NAMES),
        index=6,
        format_func=DIVISION_NAMES.__getitem__,
    )
    annual = period == "Twelve months"
    comparison = "Annual price change (%)" if annual else "Monthly price change (%)"
    values = [
        {
            "Division": DIVISION_NAMES[code],
            "Rate": float(rate.yoy if annual else rate.mom),
            "Basket weight": float(rate.weight),
        }
        for code, rate in rows.items()
    ]
    bars = alt.Chart(alt.Data(values=values)).mark_bar(cornerRadiusEnd=3).encode(
        x=alt.X("Rate:Q", title=comparison),
        y=alt.Y("Division:N", title=None, sort="-x", axis=alt.Axis(labelLimit=190)),
        color=alt.condition(alt.datum.Rate >= 0, alt.value("#15604b"), alt.value("#ad3d2b")),
        tooltip=[
            "Division:N",
            alt.Tooltip("Rate:Q", title="Price change (%)", format=".1f"),
            alt.Tooltip("Basket weight:Q", title="Basket weight (%)", format=".2f"),
        ],
    ).properties(height=336)
    st.altair_chart(bars)
    st.caption("Basket weights describe expenditure shares. The bars show price changes within each division.")

    headline = {
        entry.observation.month: (entry.yoy if annual else entry.mom).published
        for entry in results
    }
    series = []
    for point, readings in divisions.items():
        if point > month:
            break
        row = readings[division]
        series.append({
            "Month": point.isoformat(),
            "Series": DIVISION_NAMES[division],
            "Rate": float(row.yoy if annual else row.mom),
        })
        if headline[point] is not None:
            series.append({"Month": point.isoformat(), "Series": "All items", "Rate": float(headline[point])})
    trend = alt.Chart(alt.Data(values=series)).mark_line(point=True).encode(
        x=alt.X("Month:T", title=None, axis=alt.Axis(format="%b %y")),
        y=alt.Y("Rate:Q", title=comparison),
        color=alt.Color("Series:N", legend=alt.Legend(title=None, orient="bottom")),
        tooltip=[alt.Tooltip("Month:T", format="%b %Y"), "Series:N", alt.Tooltip("Rate:Q", format=".1f")],
    ).properties(height=220)
    st.subheader(f"{DIVISION_NAMES[division]} and the headline")
    st.altair_chart(trend)

    changes = annual_moves(rows, previous) if previous is not None else {}
    with st.expander("See rates and basket weights"):
        st.table([
            {
                "Division": DIVISION_NAMES[code],
                "Basket weight": f"{row.weight:.2f}%",
                "One month": percentage(row.mom),
                "Twelve months": percentage(row.yoy),
                "Change in annual rate since prior month": f"{changes[code]:+.1f} pp" if code in changes else "—",
            }
            for code, row in sorted(rows.items(), key=lambda item: (-item[1].yoy, item[0]))
        ])
    st.markdown(f"[Open KNBS Table 1 for {month:%B %Y}]({next(iter(rows.values())).source_url})")


st.set_page_config(page_title="Kenya inflation tracker", layout="wide")
st.title("Kenya inflation tracker")
st.caption("National Consumer Price Index · Kenya National Bureau of Statistics")

try:
    results, divisions = load_snapshot()
except (OSError, ValueError, csv.Error) as error:
    st.error(f"The CPI snapshot could not be read. {error}")
    st.stop()

if any(rate.check == "investigate" for _, _, rate in findings(results)):
    st.error("A rate differs from its source check. Run cpi_tracker.py --check and review the flagged input.")
    st.stop()

periods = [entry.observation.month.strftime("%Y-%m") for entry in results]
period = st.selectbox("Reporting month", periods[::-1])
position = periods.index(period)
current = results[position]
month = current.observation.month
index, month_change, year_change = st.columns(3)
index.metric("Consumer price index", f"{current.observation.cpi:.2f}")
month_change.metric("Change from last month", percentage(current.mom.published))
year_change.metric("Change from a year earlier", percentage(current.yoy.published))
st.caption("February 2019 = 100. A dash means this snapshot has no published rate for the comparison.")

headline_tab, division_tab = st.tabs(["Headline and checks", "Spending divisions"])
with headline_tab:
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

with division_tab:
    render_divisions(current, results, divisions)

with st.expander("How to read these numbers"):
    st.write(
        "Monthly inflation compares with the previous month. Annual inflation compares with the same "
        "month a year earlier. A household’s own spending can change differently from the national basket."
    )
    st.write(
        "A rounding-compatible check means the displayed CPI values can plausibly produce the official "
        "rounding. Division rates come from the published table. The input has no division index levels "
        "from which to recalculate them."
    )

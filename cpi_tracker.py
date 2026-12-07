"""Validate a KNBS CPI snapshot and regenerate the offline monthly brief."""

import argparse
import csv
import re
import sys
from collections import Counter
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from urllib.parse import urlsplit

from trend_chart import headline_chart


ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "kenya_cpi.csv"
FIELDS = ("month", "cpi", "published_mom_pct", "published_yoy_pct", "source_url")
INDEX_HALF_STEP = Decimal("0.005")
RATE_HALF_STEP = Decimal("0.05")
ONE_DECIMAL = Decimal("0.1")


@dataclass(frozen=True)
class Observation:
    month: date
    cpi: Decimal
    published_mom: Decimal | None
    published_yoy: Decimal | None
    source_url: str


@dataclass(frozen=True)
class Rate:
    calculated: Decimal | None
    published: Decimal | None
    check: str


@dataclass(frozen=True)
class MonthMetrics:
    observation: Observation
    mom: Rate
    yoy: Rate


def parse_month(value: str) -> date:
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}", value):
        raise ValueError("use YYYY-MM for month")
    return date.fromisoformat(f"{value}-01")


def parse_rate(value: str) -> Decimal | None:
    if not value:
        return None
    if not re.fullmatch(r"-?[0-9]+\.[0-9]", value):
        raise ValueError("use one decimal place for rates, without a % sign")
    rate = Decimal(value)
    if rate <= -100:
        raise ValueError("the rate must be greater than -100%")
    return rate


def month_number(month: date) -> int:
    return month.year * 12 + month.month


def load_observations(path: Path) -> list[Observation]:
    observations = []
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        if tuple(reader.fieldnames or ()) != FIELDS:
            raise ValueError(f"expected columns in this order: {', '.join(FIELDS)}")
        for row in reader:
            try:
                if None in row or None in row.values():
                    raise ValueError("expected five CSV fields")
                month = parse_month(row["month"])
                if observations and month_number(month) != month_number(observations[-1].month) + 1:
                    raise ValueError("months must be consecutive and in ascending order")
                if not re.fullmatch(r"[0-9]+\.[0-9]{2}", row["cpi"]):
                    raise ValueError("use two decimal places for the CPI")
                cpi = Decimal(row["cpi"])
                if cpi <= INDEX_HALF_STEP:
                    raise ValueError("the CPI must be positive")
                url = urlsplit(row["source_url"])
                host = url.hostname or ""
                if url.scheme != "https" or not (
                    host == "knbs.or.ke" or host.endswith(".knbs.or.ke")
                ):
                    raise ValueError("use an official KNBS HTTPS source URL")
                observations.append(
                    Observation(
                        month,
                        cpi,
                        parse_rate(row["published_mom_pct"]),
                        parse_rate(row["published_yoy_pct"]),
                        row["source_url"],
                    )
                )
            except ValueError as error:
                raise ValueError(f"{path.name}, line {reader.line_num}: {error}") from error
    if not observations:
        raise ValueError(f"{path.name} has no observations")
    return observations


def rate_of_change(current: Decimal, previous: Decimal) -> Decimal:
    return (current / previous - 1) * 100


def compare_rate(current: Decimal, previous: Decimal | None, published: Decimal | None) -> Rate:
    if previous is None:
        return Rate(None, published, "no baseline")
    calculated = rate_of_change(current, previous)
    if published is None:
        return Rate(calculated, None, "not transcribed")
    if calculated.quantize(ONE_DECIMAL, rounding=ROUND_HALF_UP) == published:
        return Rate(calculated, published, "match")

    # The smallest ratio uses the lowest numerator and the highest denominator.
    possible_min = rate_of_change(current - INDEX_HALF_STEP, previous + INDEX_HALF_STEP)
    possible_max = rate_of_change(current + INDEX_HALF_STEP, previous - INDEX_HALF_STEP)
    if possible_min < published + RATE_HALF_STEP and possible_max > published - RATE_HALF_STEP:
        return Rate(calculated, published, "rounding-compatible")
    return Rate(calculated, published, "investigate")


def analyze(observations: list[Observation]) -> list[MonthMetrics]:
    months = {month_number(row.month): row.cpi for row in observations}
    results = []
    for row in observations:
        period = month_number(row.month)
        results.append(
            MonthMetrics(
                row,
                compare_rate(row.cpi, months.get(period - 1), row.published_mom),
                compare_rate(row.cpi, months.get(period - 12), row.published_yoy),
            )
        )
    return results


def findings(results: list[MonthMetrics]) -> list[tuple[str, str, Rate]]:
    return [
        (entry.observation.month.strftime("%Y-%m"), measure, rate)
        for entry in results
        for measure, rate in (("MoM", entry.mom), ("YoY", entry.yoy))
        if rate.check in {"rounding-compatible", "investigate"}
    ]


def percentage(value: Decimal | None, places: int = 1) -> str:
    if value is None:
        return "—"
    rounded = value.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)
    return f"{rounded:.{places}f}%"


def render_report(results: list[MonthMetrics]) -> str:
    latest = results[-1]
    row = latest.observation
    prior_yoy = results[-2].yoy.published if len(results) > 1 else None
    change = (
        f"{latest.yoy.published - prior_yoy:+.1f} percentage points"
        if latest.yoy.published is not None and prior_yoy is not None
        else "—"
    )
    counts = Counter(rate.check for entry in results for rate in (entry.mom, entry.yoy))
    lines = [
        f"# Kenya inflation brief | {row.month:%B %Y}",
        "",
        f"**{row.cpi:.2f} CPI** · **{percentage(latest.mom.published)} monthly inflation**"
        f" · **{percentage(latest.yoy.published)} annual inflation**",
        "",
        f"Change in the published annual rate since the prior month was **{change}**."
        if change != "—"
        else "The previous published annual rate is unavailable in this snapshot.",
        "",
        f"The CPI is an index with February 2019 = 100. [Latest KNBS source]({row.source_url})",
        "",
        "![Line chart of published year-on-year inflation](headline-inflation.svg)",
        "",
        "## Reconciliation",
        "",
        f"Across {len(results)} months of index observations, {counts['match']} published rates "
        f"match at one decimal place, {counts['rounding-compatible']} are compatible with "
        f"input rounding, and {counts['investigate']} need investigation.",
        "",
    ]
    for month, measure, rate in findings(results):
        lines.append(
            f"- **{month} {measure}** calculated {percentage(rate.calculated, 3)} "
            f"and published {percentage(rate.published)} ({rate.check})."
        )
    lines += [
        "",
        "## Latest 13 observations",
        "",
        "The calculated columns show three decimals to make precision differences visible. "
        "A dash indicates missing reference data or a rate that was not transcribed.",
        "",
        "| Month | CPI | MoM calc. | MoM published | MoM check | YoY calc. | YoY published | YoY check |",
        "| --- | ---: | ---: | ---: | --- | ---: | ---: | --- |",
    ]
    for entry in results[-13:]:
        item = entry.observation
        cells = [f"{item.month:%Y-%m}", f"{item.cpi:.2f}"]
        for rate in (entry.mom, entry.yoy):
            cells += [
                percentage(rate.calculated, 3),
                percentage(rate.published),
                rate.check,
            ]
        lines.append("| " + " | ".join(cells) + " |")
    lines += ["", "See the [data and method notes](../docs/methodology.md) for sources and limits.", ""]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DATA_PATH)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "reports")
    parser.add_argument("--check", action="store_true", help="validate without rewriting reports")
    args = parser.parse_args()
    try:
        results = analyze(load_observations(args.input))
        for month, measure, rate in findings(results):
            print(
                f"{month} {measure}: {rate.check}; {percentage(rate.calculated, 3)} calculated, "
                f"{percentage(rate.published)} published"
            )
        if any(rate.check == "investigate" for _, _, rate in findings(results)):
            print("Review the source before generating reports.", file=sys.stderr)
            return 1
        latest = results[-1]
        print(
            f"{len(results)} months through {latest.observation.month:%Y-%m}. "
            f"Latest CPI {latest.observation.cpi:.2f}, "
            f"MoM {percentage(latest.mom.published)}, YoY {percentage(latest.yoy.published)}."
        )
        if not args.check:
            report = render_report(results)
            chart = headline_chart([
                (entry.observation.month, entry.yoy.published)
                for entry in results[-13:]
            ])
            args.output_dir.mkdir(parents=True, exist_ok=True)
            (args.output_dir / "headline-inflation.svg").write_text(chart, encoding="utf-8")
            (args.output_dir / "latest.md").write_text(report, encoding="utf-8")
            print(f"Saved monthly brief and chart in {args.output_dir}.")
    except (OSError, ValueError, csv.Error) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

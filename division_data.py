"""Check the spending-division snapshot and compare published rates."""

import csv
import re
from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from pathlib import Path

from cpi_inputs import month_number, parse_knbs_url, parse_month, parse_rate


DIVISIONS_PATH = Path(__file__).resolve().parent / "data" / "division_rates.csv"
DIVISION_NAMES = {
    "01": "Food and non-alcoholic beverages",
    "02": "Alcohol, tobacco and narcotics",
    "03": "Clothing and footwear",
    "04": "Housing and utilities",
    "05": "Furnishings and household maintenance",
    "06": "Health",
    "07": "Transport",
    "08": "Information and communication",
    "09": "Recreation, sport and culture",
    "10": "Education services",
    "11": "Restaurants and accommodation",
    "12": "Insurance and financial services",
    "13": "Personal care and miscellaneous",
}
FIELDS = ("month", "division_code", "weight_pct", "mom_pct", "yoy_pct", "source_url")
WEIGHT_ROUNDING_ALLOWANCE = Decimal("0.00005") * len(DIVISION_NAMES)


@dataclass(frozen=True)
class DivisionRate:
    code: str
    weight: Decimal
    mom: Decimal
    yoy: Decimal
    source_url: str


def load_divisions(path: Path = DIVISIONS_PATH) -> dict[date, dict[str, DivisionRate]]:
    grouped = defaultdict(dict)
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        if tuple(reader.fieldnames or ()) != FIELDS:
            raise ValueError(f"{path.name} must have columns {', '.join(FIELDS)}")
        for row in reader:
            try:
                if None in row or None in row.values():
                    raise ValueError("expected six CSV fields")
                period = parse_month(row["month"])
                code = row["division_code"]
                if code not in DIVISION_NAMES:
                    raise ValueError(f"unknown COICOP division {code!r}")
                if code in grouped[period]:
                    raise ValueError(f"duplicate observation for {period:%Y-%m}, division {code}")
                if not re.fullmatch(r"[0-9]+\.[0-9]{4}", row["weight_pct"]):
                    raise ValueError("use four decimal places for basket weights")
                weight = Decimal(row["weight_pct"])
                if not 0 < weight < 100:
                    raise ValueError("basket weights must be between 0 and 100")
                mom, yoy = parse_rate(row["mom_pct"]), parse_rate(row["yoy_pct"])
                if mom is None or yoy is None:
                    raise ValueError("both published rates are required for each division")
                grouped[period][code] = DivisionRate(
                    code, weight, mom, yoy, parse_knbs_url(row["source_url"])
                )
            except ValueError as error:
                raise ValueError(f"{path.name}, line {reader.line_num}: {error}") from error
    if not grouped:
        raise ValueError(f"{path.name} has no observations")

    months = sorted(grouped)
    for prior, current in zip(months, months[1:]):
        if month_number(current) != month_number(prior) + 1:
            raise ValueError(f"{path.name} has a gap before {current:%Y-%m}")
    for period, rates in grouped.items():
        missing = DIVISION_NAMES.keys() - rates.keys()
        if missing:
            raise ValueError(f"{period:%Y-%m} is missing divisions {', '.join(sorted(missing))}")
        if len({rate.source_url for rate in rates.values()}) != 1:
            raise ValueError(f"{period:%Y-%m} must use one Table 1 source for all divisions")
        total = sum(rate.weight for rate in rates.values())
        if abs(total - 100) > WEIGHT_ROUNDING_ALLOWANCE:
            raise ValueError(f"{period:%Y-%m} weights sum to {total:.4f}%, outside rounding allowance")
    return {month: grouped[month] for month in months}


def annual_moves(
    current: dict[str, DivisionRate], previous: dict[str, DivisionRate],
) -> dict[str, Decimal]:
    return {code: rate.yoy - previous[code].yoy for code, rate in current.items()}


def summary_lines(
    current: dict[str, DivisionRate],
    previous: dict[str, DivisionRate] | None,
    headline_yoy: Decimal | None,
) -> list[str]:
    highest = max(row.yoy for row in current.values())
    leaders = ", ".join(DIVISION_NAMES[code] for code in DIVISION_NAMES if current[code].yoy == highest)
    heaviest = max(current.values(), key=lambda row: row.weight)
    lines = [
        f"**Highest annual rate:** {leaders}, **{highest:.1f}%**.",
        f"**Largest basket weight:** {DIVISION_NAMES[heaviest.code]}, **{heaviest.weight:.2f}%** of "
        f"the basket and **{heaviest.yoy:.1f}%** annual inflation.",
    ]
    if headline_yoy is not None:
        above = sum(row.yoy > headline_yoy for row in current.values())
        lines.append(f"**{above} of {len(current)} divisions** had annual rates above the **{headline_yoy:.1f}%** headline.")
    if previous is not None:
        changes = annual_moves(current, previous)
        biggest_move = max(map(abs, changes.values()))
        if biggest_move:
            movers = ", ".join(
                f"{DIVISION_NAMES[code]} ({changes[code]:+.1f} pp)"
                for code in DIVISION_NAMES
                if abs(changes[code]) == biggest_move
            )
            lines.append(f"**Largest shifts in the annual rate since last month:** {movers}.")
    return lines


def render_division_brief(
    history: dict[date, dict[str, DivisionRate]],
    headline: dict[date, Decimal | None],
) -> str:
    periods = list(history)
    latest = periods[-1]
    current = history[latest]
    prior = history[periods[-2]] if len(periods) > 1 else None
    changes = annual_moves(current, prior) if prior is not None else {}
    lines = [
        f"# Kenya CPI division watch | {latest:%B %Y}",
        "",
        f"{len(current)} spending divisions, {periods[0]:%b %Y} to {latest:%b %Y}.",
        "",
        *[f"- {item}" for item in summary_lines(current, prior, headline[latest])],
        "",
        "The rate is the price change for that division. Basket weight measures its expenditure share. "
        "The dashed line marks the published national rate.",
        "",
        "![Bar chart comparing twelve-month rates by division](division-inflation.svg)",
        "",
        "| Spending division | Share of basket | One month | Twelve months | Change in annual rate vs prior month |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for rate in sorted(current.values(), key=lambda row: (-row.yoy, row.code)):
        change = f"{changes[rate.code]:+.1f} pp" if rate.code in changes else "—"
        lines.append(
            f"| {DIVISION_NAMES[rate.code]} | {rate.weight:.2f}% | {rate.mom:.1f}% | "
            f"{rate.yoy:.1f}% | {change} |"
        )
    lines += [
        "",
        f"[KNBS Table 1 for {latest:%B %Y}]({next(iter(current.values())).source_url}) · "
        "[All observed division rates](../data/division_rates.csv) · [Methodology](../docs/methodology.md)",
        "",
    ]
    return "\n".join(lines)

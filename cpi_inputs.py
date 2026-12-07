"""Shared parsing rules for the two CPI inputs."""

import re
from datetime import date
from decimal import Decimal
from urllib.parse import urlsplit


def parse_month(value: str) -> date:
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}", value):
        raise ValueError("use YYYY-MM for month")
    return date.fromisoformat(f"{value}-01")


def month_number(month: date) -> int:
    return month.year * 12 + month.month


def parse_rate(value: str) -> Decimal | None:
    if not value:
        return None
    if not re.fullmatch(r"-?[0-9]+\.[0-9]", value):
        raise ValueError("use one decimal place for rates, without a % sign")
    rate = Decimal(value)
    if rate <= -100:
        raise ValueError("the rate must be greater than -100%")
    return rate


def parse_knbs_url(value: str) -> str:
    url = urlsplit(value)
    host = url.hostname or ""
    if url.scheme != "https" or not (host == "knbs.or.ke" or host.endswith(".knbs.or.ke")):
        raise ValueError("use an official KNBS HTTPS source URL")
    if url.username or url.password or any(ch.isspace() or ch in "<>()" for ch in value):
        raise ValueError("the KNBS source URL contains unexpected characters")
    return value

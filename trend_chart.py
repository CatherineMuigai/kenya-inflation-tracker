"""Draw a small, GitHub-readable SVG without a plotting dependency."""

from datetime import date
from decimal import Decimal
from html import escape
from math import ceil, floor


def headline_chart(series: list[tuple[date, Decimal | None]]) -> str:
    values = [float(rate) for _, rate in series if rate is not None]
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 361" '
        'role="img" aria-labelledby="title description" '
        'font-family="system-ui, Segoe UI, sans-serif">',
        '<title id="title">Kenya annual inflation</title>',
        '<desc id="description">Published KNBS year-on-year inflation, in percent. '
        'Exact values are in the accompanying table.</desc>',
        '<rect width="800" height="361" rx="16" fill="#f6f6f0"/>',
        '<text x="34" y="44" fill="#162b27" font-size="27" font-weight="700">'
        'Kenya annual inflation</text>',
        '<text x="35" y="70" fill="#456059" font-size="14">Change from the same month a year earlier (%)</text>',
    ]
    if not values:
        lines += [
            '<text x="35" y="158" fill="#456059">No published annual rates in this snapshot.</text>',
            "</svg>",
        ]
        return "\n".join(lines) + "\n"

    left, right, top, bottom = 76, 723, 100, 278
    low, high = min(0, min(values)), max(1, max(values))
    step = max(1, ceil((high - low) / 5))
    low, high = floor(low / step) * step, ceil(high / step) * step

    def y(rate: float) -> float:
        return top + (high - rate) / (high - low) * (bottom - top)

    def x(index: int) -> float:
        return left + index / max(1, len(series) - 1) * (right - left)

    for tick in range(low, high + 1, step):
        shade = "#b0bfb8" if tick == 0 else "#d3ddd5"
        lines.append(
            f'<line x1="{left}" y1="{y(tick):.1f}" x2="{right}" y2="{y(tick):.1f}" stroke="{shade}"/>'
            f'<text x="62" y="{y(tick) + 4:.1f}" text-anchor="end" fill="#456059" font-size="13">'
            f'{tick}</text>'
        )
    commands = []
    dots = []
    connect = False
    for index, (_, rate) in enumerate(series):
        if rate is None:
            connect = False
            continue
        px, py = x(index), y(float(rate))
        commands.append(f"{'L' if connect else 'M'} {px:.1f} {py:.1f}")
        dots.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3" fill="#15604b"/>')
        connect = True
    lines.append(
        f'<path d="{" ".join(commands)}" fill="none" stroke="#15604b" '
        'stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
    )
    lines.extend(dots)
    for index in sorted({0, len(series) // 2, len(series) - 1}):
        lines.append(
            f'<text x="{x(index):.1f}" y="305" text-anchor="middle" fill="#456059" font-size="13">'
            f'{series[index][0]:%b %Y}</text>'
        )
    last_index = max(index for index, (_, rate) in enumerate(series) if rate is not None)
    last_rate = series[last_index][1]
    px, py = x(last_index), y(float(last_rate))
    lines.extend([
        f'<circle cx="{px:.1f}" cy="{py:.1f}" r="5" fill="#15604b" stroke="#f6f6f0" stroke-width="2"/>',
        f'<text x="{px + 11:.1f}" y="{py + 4:.1f}" fill="#15604b" font-size="15" font-weight="700">'
        f'{last_rate:.1f}%</text>',
        '<text x="35" y="338" fill="#456059" font-size="13">Source · Kenya National Bureau of Statistics</text>',
        "</svg>",
    ])
    return "\n".join(lines) + "\n"


def division_chart(month: date, rows: list[tuple[str, Decimal]], headline: Decimal | None) -> str:
    """Draw the latest division comparison with a labelled headline reference."""
    values = [float(rate) for _, rate in rows]
    if headline is not None:
        values.append(float(headline))
    low, high = min(0, min(values)), max(1, max(values))
    step = max(1, ceil((high - low) / 5))
    low, high = floor(low / step) * step, ceil(high / step) * step
    left, right, top, row_height = 320, 738, 112, 24
    bottom = top + len(rows) * row_height
    height = bottom + 70

    def x(value: float) -> float:
        return left + (value - low) / (high - low) * (right - left)

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 {height}" role="img" '
        'aria-labelledby="title desc" font-family="system-ui, Segoe UI, sans-serif">',
        '<title id="title">Annual price changes by spending division</title>',
        '<desc id="desc">A sorted comparison of published KNBS year-on-year rates in percent. '
        'Exact numbers and basket weights appear in the accompanying table.</desc>',
        f'<rect width="800" height="{height}" rx="16" fill="#f6f6f0"/>',
        '<text x="29" y="43" fill="#162b27" font-size="24" font-weight="700">'
        'Annual price changes by spending division</text>',
        f'<text x="30" y="66" fill="#456059" font-size="13">{month:%B %Y} · Change from a year earlier (%)</text>',
    ]
    for tick in range(low, high + 1, step):
        point = x(tick)
        shade = "#aabbb2" if tick == 0 else "#d3ddd5"
        lines.append(
            f'<line x1="{point:.1f}" y1="{top - 14}" x2="{point:.1f}" y2="{bottom}" stroke="{shade}"/>'
            f'<text x="{point:.1f}" y="{bottom + 21}" text-anchor="middle" fill="#456059" font-size="12">'
            f'{tick}</text>'
        )
    for index, (name, rate) in enumerate(rows):
        point = x(float(rate))
        start = min(point, x(0))
        y = top + index * row_height
        color = "#ad3d2b" if rate < 0 else "#15604b"
        if rate:
            lines.append(
                f'<rect x="{start:.1f}" y="{y - 7}" width="{abs(point - x(0)):.1f}" '
                f'height="14" rx="3" fill="{color}"/>'
            )
        lines.append(
            f'<text x="303" y="{y + 4}" text-anchor="end" fill="#162b27" font-size="12">{escape(name)}</text>'
            f'<text x="{max(point, x(0)) + 6:.1f}" y="{y + 4}" fill="#162b27" font-size="12">{rate:.1f}%</text>'
        )
    reference = ""
    if headline is not None:
        point = x(float(headline))
        lines.append(
            f'<line x1="{point:.1f}" y1="{top - 14}" x2="{point:.1f}" y2="{bottom}" '
            'stroke="#805722" stroke-width="2" stroke-dasharray="4 4"/>'
        )
        reference = f" · Dashed line marks the national rate of {headline:.1f}%"
    lines.extend([
        f'<text x="30" y="{height - 24}" fill="#456059" font-size="12">Source · KNBS monthly release, Table 1{reference}</text>',
        "</svg>",
    ])
    return "\n".join(lines) + "\n"

"""Draw a small, GitHub-readable SVG without a plotting dependency."""

from datetime import date
from decimal import Decimal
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

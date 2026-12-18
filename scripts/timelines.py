#!/usr/bin/env python3
"""Regenerate the project effort timelines in index.html.

Edit DATA below, then run from anywhere:

    python3 scripts/timelines.py

Each project's timeline in index.html is found by its marker comment
(<!-- name (timeline): ... -->) and replaced in place. This is a local
authoring tool; the site itself is plain static HTML.
"""
import datetime
import pathlib
import re

PAGE = pathlib.Path(__file__).resolve().parent.parent / "index.html"

# Axis: START month and number of months shown.
START = (2024, 1)
N = 36

# Effort per month on a 1-5 scale, relative to each project's own peak (5 = busiest month): "YYYY-MM" -> level.
# Omit months with no work.
DATA = {
 "probalog": {
     "2026-07": 2,
     "2026-08": 4,
     "2026-09": 5,
     "2026-10": 5,
     "2026-11": 4,
     "2026-12": 2,
  },
 "roulette": {
     "2025-05": 1,
     "2025-06": 1,
     "2025-07": 1,
     "2025-08": 2,
     "2025-09": 4,
     "2025-10": 5,
     "2025-11": 5,
     "2025-12": 4,
     "2026-01": 2,
     "2026-02": 2,
     "2026-03": 2,
     "2026-04": 2,
     "2026-05": 1,
  },
 "feedbot": {
     "2024-05": 1,
     "2024-06": 1,
     "2024-07": 2,
     "2024-08": 3,
     "2024-09": 5,
     "2024-10": 4,
     "2024-11": 4,
     "2024-12": 2,
  },
 "synth": {
     "2024-01": 1,
     "2024-02": 1,
     "2024-03": 5,
     "2024-04": 3,
     "2024-05": 4,
     "2024-06": 2,
     "2024-07": 1,
     "2025-01": 1,
     "2025-02": 2,
     "2025-03": 5,
     "2025-04": 5,
     "2025-05": 1,
  },
}

SCALE = 5  # top of the effort scale; a bar at SCALE fills the full height

# Bar geometry (px): bar width, gap between bars, plot height, height with labels.
BW, GAP, H = 6, 2, 16
AX = H + 12


def months():
    y, m = START
    for _ in range(N):
        yield datetime.date(y, m, 1)
        m += 1
        if m > 12:
            y, m = y + 1, 1


def render(name, counts, mths, captioned):
    """Return the inline SVG markup for one project's timeline."""
    width = N * (BW + GAP) - GAP
    ks = sorted(counts)
    rng = f"{mths[ks[0]]:%b '%y} – {mths[ks[-1]]:%b '%y}"
    out = [f'<!-- {name} (timeline): {counts} -->',
           f'<span class="timeline"><svg class="spark" width="{width}" height="{AX}" role="img" aria-label="{name} contribution timeline: effort per month on a 1 to {SCALE} scale, {rng}">',
           f'<line x1="0" y1="{H + .5}" x2="{width}" y2="{H + .5}"/>']
    for i, mo in enumerate(mths):
        if mo.month in (1, 7):
            x = i * (BW + GAP)
            tick = f'<line x1="{x + .5}" y1="{H}" x2="{x + .5}" y2="{H + 3}"/>'
            label = f"<text x=\"{x}\" y=\"{AX - 1}\">{mo:%b '%y}</text>"
            out.append(tick + label)
    for i, v in sorted(counts.items()):
        h = max(2, round(v / SCALE * H))
        out.append(f'<rect x="{i * (BW + GAP)}" y="{H - h}" width="{BW}" height="{h}" rx="1"><title>{mths[i]:%b %Y}: effort {v}/{SCALE}</title></rect>')
    out.append('</svg>' + ('<span class="timeline-label">Contribution timeline</span>' if captioned else '') + '</span>')
    return "\n".join(out)


def main():
    mths = list(months())
    index = {f"{mo:%Y-%m}": i for i, mo in enumerate(mths)}
    data = {}
    for name, d in DATA.items():
        bad = [k for k in d if k not in index]
        bad_levels = {k: v for k, v in d.items() if not (isinstance(v, int) and 1 <= v <= SCALE)}
        if bad_levels:
            raise SystemExit(f"{name}: effort levels must be whole numbers from 1 to {SCALE}: {bad_levels}")
        if bad:
            raise SystemExit(f"{name}: months outside the axis {mths[0]:%Y-%m}..{mths[-1]:%Y-%m}: {bad}")
        data[name] = {index[k]: v for k, v in d.items()}

    page = PAGE.read_text()
    first = list(data)[0]  # the first timeline carries the "contribution timeline" label
    for name, counts in data.items():
        svg = render(name, counts, mths, name == first)
        page, n = re.subn(r'<!-- ' + re.escape(name) + r' \(timeline\).*?</span>',
                          lambda m: svg.replace("\n", "\n        "), page, flags=re.S)
        print(f"{name}: {'updated' if n == 1 else 'NOT FOUND in index.html'}")
    PAGE.write_text(page)


if __name__ == "__main__":
    main()

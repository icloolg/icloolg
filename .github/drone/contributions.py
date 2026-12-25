"""Draws assets/contributions-<hash>.svg: a drone scanning the last year of contributions.

Reads the public contribution calendar, so it needs no token.
"""
import hashlib, re, sys, urllib.request
from datetime import date
from pathlib import Path

from make_art import snow

USER = "icloolg"
ASSETS = Path(__file__).resolve().parents[2] / "assets"
HEAT = {1: "#a82e5f", 2: "#dd513a", 3: "#fb9b06", 4: "#fcef6e"}
PITCH, LEFT, TOP = 17, 36, 110


def fetch():
    with urllib.request.urlopen(f"https://github.com/users/{USER}/contributions", timeout=30) as r:
        html = r.read().decode()
    days = []
    for tag in re.findall(r"<td[^>]*data-date[^>]*>", html):
        days.append((date.fromisoformat(re.search(r'data-date="([\d-]+)"', tag)[1]), int(re.search(r'data-level="(\d)"', tag)[1])))
    total = re.search(r"([\d,]+)\s+contributions?\s+in the last year", html)
    if len(days) < 300 or not total:
        sys.exit("Could not read the contribution calendar; keeping the old image.")
    return sorted(days), total[1]


def draw(days, total):
    first = days[0][0]
    offset = (first.weekday() + 1) % 7  # weeks start on Sunday
    cells = []
    for day, level in days:
        n = (day - first).days + offset
        cells.append((LEFT + n // 7 * PITCH, TOP + n % 7 * PITCH, level, day))
    width, height = max(c[0] for c in cells) + PITCH + LEFT - 3, TOP + 7 * PITCH + 20

    # Fly to every active day in order, pausing briefly at each one.
    stops, t, pos = [], 0.0, (LEFT, TOP)
    for i, (x, y, level, _) in enumerate(cells):
        if level:
            t += .12 + (abs(x - pos[0]) + abs(y - pos[1])) / 420
            stops.append((i, x, y, t, t + .16))
            t, pos = t + .16, (x, y)
    total_time = t + 3.5
    pct = lambda s: f"{s / total_time * 100:.2f}%"
    hit = {i: arrive for i, _, _, arrive, _ in stops}
    css, body = [], []
    for i, (x, y, level, day) in enumerate(cells):
        if not level:
            body.append(f'<rect x="{x}" y="{y}" width="14" height="14" rx="3" fill="#24124d"/>')
            continue
        css.append(f"@keyframes c{i}{{0%,{pct(hit[i])}{{fill:#4a2a80}}{pct(hit[i] + .08)}{{fill:#fff}}{pct(hit[i] + .5)},98%{{fill:{HEAT[level]}}}}}")
        body.append(f'<rect class="c" x="{x}" y="{y}" width="14" height="14" rx="3" fill="{HEAT[level]}" style="animation-name:c{i}"/>')
    frames = [f"0%{{transform:translate({LEFT + 7}px,{TOP + 7}px)}}"]
    frames += [f"{pct(a)},{pct(b)}{{transform:translate({x + 7}px,{y + 7}px)}}" for _, x, y, a, b in stops]
    end = stops[-1] if stops else (0, LEFT, TOP, 0, 0)
    frames.append(f"100%{{transform:translate({end[1] + 7}px,{end[2] + 7}px)}}")
    months, last = [], -99
    for x, y, _, day in cells:
        if day.day == 1 and x - last > 40 and x < width - 50:
            months.append(f'<text x="{x}" y="{TOP - 12}" font-size="14" fill="#b9a9d9">{day:%b}</text>')
            last = x
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" font-family="'Segoe UI',system-ui,-apple-system,'Helvetica Neue',Arial,sans-serif">
<title>A drone scanning {total} contributions from the last year</title>
<defs><linearGradient id="b" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fcffa4" stop-opacity=".2"/><stop offset="1" stop-color="#fcffa4" stop-opacity=".75"/></linearGradient></defs>
<style>.c,.d{{animation-duration:{total_time:.1f}s;animation-iteration-count:infinite}}.d{{animation-name:d;animation-timing-function:ease-in-out}}@keyframes d{{{"".join(frames)}}}{"".join(css)}@media (prefers-reduced-motion:reduce){{.c,.d{{animation:none}}.d{{transform:translate({end[1] + 7}px,{end[2] + 7}px)}}}}</style>
<rect width="{width}" height="{height}" rx="14" fill="#0d0829"/>
{snow(width, height, 40)}
<text x="{LEFT}" y="44" font-size="25" font-weight="700" fill="#fff">{total} contributions in the last year</text>
{"".join(months)}
{"".join(body)}
<g class="d"><path d="M-3-36L-11 9H11L3-36Z" fill="url(#b)"/><path d="M-19-46H19M-19-46V-51M19-46V-51M-29-52H-9M9-52H29" fill="none" stroke="#f3eefc" stroke-width="3" stroke-linecap="round"/><rect x="-10" y="-50" width="20" height="12" rx="4" fill="#f3eefc"/><circle cy="-38" r="4" fill="#fca50a"/></g>
</svg>'''


if __name__ == "__main__":
    svg = draw(*fetch())
    # Name the file after its content, so browsers never show a cached old one.
    # (GitHub drops query strings such as ?v=2 when it serves images.)
    name = f"contributions-{hashlib.sha256(svg.encode()).hexdigest()[:8]}.svg"
    for old in ASSETS.glob("contributions*.svg"):
        old.unlink()
    (ASSETS / name).write_text(svg, encoding="utf-8")
    readme = ASSETS.parent / "README.md"
    text = re.sub(r"assets/contributions[^\"]*", f"assets/{name}", readme.read_text(encoding="utf-8"))
    readme.write_text(text, encoding="utf-8")

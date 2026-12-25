"""Regenerates every SVG in assets/. Run: python .github/drone/make_art.py"""
import math, random
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "assets"
FONT = "font-family=\"'Segoe UI',system-ui,-apple-system,'Helvetica Neue',Arial,sans-serif\""
W, H = 1200, 460


def ridge(seed, base, amp):
    r = random.Random(seed)
    waves = [(amp / k, r.uniform(.6, 1.2) * k, r.uniform(0, 6.3)) for k in (1, 2, 4, 9, 17)]
    pts = [(x, base + sum(a * math.sin(x / W * 6.3 * f + p) for a, f, p in waves)) for x in range(0, W + 1, 12)]
    return "M0 %d L" % H + " ".join(f"{x} {y:.0f}" for x, y in pts) + f" L{W} {H}Z", pts


def hero():
    layers, tops = [], []
    for seed, base, amp, col in [(5, 292, 26, "#2d0f52"), (11, 326, 24, "#5a176e"), (23, 362, 20, "#93266a"), (42, 402, 15, "#cf4446")]:
        d, pts = ridge(seed, base, amp)
        tops.append(pts)
        layers.append(f'<path d="{d}" fill="{col}"/>')
    # x, ridge index, label, animation delay
    targets = [(640, 1, "backend", 0), (850, 2, "computer vision", 2), (1060, 1, "security", 4)]
    marks = []
    for x, i, label, delay in targets:
        y = min(tops[i], key=lambda p: abs(p[0] - x))[1]
        w = len(label) * 11.5 + 20
        marks.append(f'''<g transform="translate({x} {y:.0f})">
<circle r="46" fill="url(#hot)"/>
<g class="box" style="animation-delay:{delay}s"><path d="M-44-22V-40H-26M26-40H44V-22M44 14V32H26M-26 32H-44V14" fill="none" stroke="#fcffa4" stroke-width="3"/>
<rect x="-44" y="-74" width="{w:.0f}" height="28" fill="#fcffa4"/><text x="-34" y="-53" font-size="21" font-weight="600" fill="#1b0c41">{label}</text></g></g>''')
    (OUT / "hero.svg").write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t" {FONT}>
<title id="t">İclal Gül, software engineer. A drone scans a thermal landscape and labels backend, computer vision and security.</title>
<defs>
<radialGradient id="hot"><stop offset="0" stop-color="#fcffa4"/><stop offset=".3" stop-color="#fca50a"/><stop offset="1" stop-color="#fca50a" stop-opacity="0"/></radialGradient>
<linearGradient id="beam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fcffa4" stop-opacity=".5"/><stop offset="1" stop-color="#fcffa4" stop-opacity="0"/></linearGradient>
<clipPath id="r"><rect width="{W}" height="{H}" rx="18"/></clipPath>
</defs>
<style>
.fly{{animation:fly 6s ease-in-out infinite}}
.bob{{animation:bob 1.5s ease-in-out infinite alternate}}
.rot{{animation:rot .18s linear infinite alternate}}
.box{{animation:lock 6s infinite;opacity:.35}}
@keyframes fly{{0%,18%{{transform:translateX(640px)}}33%,51%{{transform:translateX(850px)}}66%,84%{{transform:translateX(1060px)}}100%{{transform:translateX(640px)}}}}
@keyframes bob{{to{{transform:translateY(7px)}}}}
@keyframes rot{{from{{transform:scaleX(1)}}to{{transform:scaleX(.35)}}}}
@keyframes lock{{0%,20%{{opacity:1}}32%,95%{{opacity:.35}}100%{{opacity:1}}}}
@media (prefers-reduced-motion:reduce){{.fly,.bob,.rot,.box{{animation:none}}.fly{{transform:translateX(850px)}}.box{{opacity:1}}}}
</style>
<g clip-path="url(#r)">
<rect width="{W}" height="{H}" fill="#0d0829"/>
{"".join(layers)}
{"".join(marks)}
<g class="fly"><path d="M-10 92L-90 {H}H90L10 92Z" fill="url(#beam)"/>
<g class="bob"><path d="M-44 70H44M-44 70V58M44 70V58M-14 84L-22 98M14 84L22 98" fill="none" stroke="#f3eefc" stroke-width="5" stroke-linecap="round"/>
<rect x="-20" y="62" width="40" height="22" rx="8" fill="#f3eefc"/><circle cy="84" r="7" fill="#fca50a"/>
<g transform="translate(-44 56)"><rect class="rot" x="-28" y="-2" width="56" height="4" rx="2" fill="#b9a9d9"/></g><g transform="translate(44 56)"><rect class="rot" x="-28" y="-2" width="56" height="4" rx="2" fill="#b9a9d9"/></g>
</g></g>
<text x="56" y="140" font-size="104" font-weight="700" letter-spacing="-3" fill="#fff">İclal Gül</text>
<text x="60" y="196" font-size="34" fill="#e3d8f5">Software engineer who teaches</text>
<text x="60" y="238" font-size="34" fill="#e3d8f5">machines to see</text>
</g></svg>''', encoding="utf-8")


def tile(name, bg, body):
    (OUT / "tiles" / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" {FONT}><rect x="2" y="2" width="96" height="96" rx="10" fill="{bg}"/>{body}</svg>', encoding="utf-8")


def tiles():
    tile("fog", "#1b0c41", '<path d="M2 64Q26 44 50 62T98 56M2 82Q30 64 54 80T98 74" fill="none" stroke="#43237a" stroke-width="3"/><path d="M50 30V46M42 38H58" stroke="#8d6cc9" stroke-width="4" stroke-linecap="round"/>')
    for n, bg, fg in [("1", "#fbd324", "#1b0c41"), ("2", "#fb9b06", "#1b0c41"), ("3", "#ed6925", "#1b0c41"), ("4", "#a82e5f", "#fff"), ("5", "#6a176e", "#fff")]:
        tile(f"d{n}", bg, f'<text x="50" y="68" text-anchor="middle" font-size="52" font-weight="700" fill="{fg}">{n}{"+" if n == "5" else ""}</text>')
    tile("out", "#0f766e", '<path d="M28 52L44 68L74 34" fill="none" stroke="#fff" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"/>')


if __name__ == "__main__":
    (OUT / "tiles").mkdir(parents=True, exist_ok=True)
    hero()
    tiles()

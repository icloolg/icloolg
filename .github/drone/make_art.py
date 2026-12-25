"""Regenerates every SVG in assets/. Run: python .github/drone/make_art.py"""
import math, random
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "assets"
FONT = "font-family=\"'Segoe UI',system-ui,-apple-system,'Helvetica Neue',Arial,sans-serif\""
W, H = 1200, 460


SNOW = True  # set to False when winter is over


def snow(w, h, count):
    """Looping snowfall. The negative delays spread the flakes out from the first frame."""
    if not SNOW:
        return ""
    r = random.Random(7)
    flakes = ""
    for _ in range(count):
        size, y = r.uniform(1.5, 4.5), r.random()
        secs = 34 / (size + 1.2)
        flakes += (f'<circle class="sn" cx="{r.uniform(0, w):.0f}" r="{size:.1f}" opacity="{.4 + size / 9:.2f}" '
                   f'style="transform:translateY({y * h:.0f}px);animation-duration:{secs:.1f}s;animation-delay:-{y * secs:.1f}s"/>')
    return (f'<style>.sn{{animation:sn linear infinite}}@keyframes sn{{from{{transform:translate(-12px,-8px)}}50%{{transform:translate(14px,{h / 2:.0f}px)}}'
            f'to{{transform:translate(-6px,{h + 8}px)}}}}@media (prefers-reduced-motion:reduce){{.sn{{animation:none}}}}</style><g fill="#fff">{flakes}</g>')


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
        if SNOW:
            cap = " ".join(f"{x} {y + 2:.0f}" for x, y in pts)
            layers.append(f'<path d="M{cap}" fill="none" stroke="#f3eefc" stroke-width="{3 + len(tops) * 1.5}" stroke-linejoin="round" opacity="{.25 + len(tops) * .17:.2f}"/>')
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
{snow(W, H, 70)}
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


def card(name, title, desc, css, art):
    (OUT / "cards").mkdir(parents=True, exist_ok=True)
    (OUT / "cards" / f"{name}.svg").write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 230" {FONT}>
<style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<clipPath id="c"><rect width="400" height="230" rx="14"/></clipPath>
<g clip-path="url(#c)"><rect width="400" height="230" fill="#1b0c41"/><g>{art}</g>
<rect y="140" width="400" height="90" fill="#0d0829"/>
<text x="20" y="176" font-size="25" font-weight="700" fill="#fff">{title}</text>
<text x="20" y="206" font-size="17" fill="#d6c8ee">{desc}</text></g></svg>''', encoding="utf-8")


def cards():
    heat = ["#2d0f52", "#6a176e", "#a82e5f", "#dd513a", "#fb9b06", "#fbd324"]
    px = "".join(
        f'<rect x="{x * 20}" y="{y * 20}" width="20" height="20" fill="{heat[max(0, 5 - int(math.hypot(x - 9.5, (y - 3) * 1.4) / 1.5))]}"/>'
        for x in range(20) for y in range(7))
    card("image-lab", "Image Processing Lab", "PyQt5 app for filters and panoramas",
         ".s{animation:s 5s ease-in-out infinite alternate}@keyframes s{to{transform:translateX(330px)}}",
         px + '<g class="s"><rect x="30" width="10" height="140" fill="#fff" opacity=".25"/><rect x="34" width="3" height="140" fill="#fff"/></g>')
    dots = "".join(f'<circle cx="{200 + r * math.cos(a):.0f}" cy="{70 + .55 * r * math.sin(a):.0f}" r="3" fill="#fb9b06"/>'
                   for a, r in ((i * math.pi / 18, 96 + 14 * math.sin(i * 1.7)) for i in range(36)))
    card("ros2", "ROS 2 and TurtleBot3", "Simulation setup and fixes, in Turkish",
         ".w{transform-origin:200px 70px;animation:w 4s linear infinite}@keyframes w{to{transform:rotate(360deg)}}",
         f'<g class="w"><path d="M200 70L320 40A124 124 0 0 1 320 100Z" fill="#fbd324" opacity=".3"/></g>{dots}<circle cx="200" cy="70" r="17" fill="#f3eefc"/><circle cx="200" cy="70" r="7" fill="#cf4446"/>')
    nodes = [(60, 70), (150, 32), (150, 108), (250, 70), (340, 34), (340, 106)]
    links = [(0, 1), (0, 2), (1, 3), (2, 3), (3, 4), (3, 5)]
    lines = "".join(f'<path d="M{nodes[a][0]} {nodes[a][1]}L{nodes[b][0]} {nodes[b][1]}" stroke="#6b45a8" stroke-width="3"/>' for a, b in links)
    dotn = "".join(f'<circle cx="{x}" cy="{y}" r="13" fill="{"#fb9b06" if i in (0, 3) else "#b9a9d9"}"/>' for i, (x, y) in enumerate(nodes))
    card("active-directory", "Active Directory attacks", "LLMNR spoofing lab notes",
         ".p{stroke-dasharray:26 400;animation:p 3s linear infinite}@keyframes p{from{stroke-dashoffset:26}to{stroke-dashoffset:-300}}",
         f'{lines}<path class="p" d="M60 70L150 32L250 70L340 106" fill="none" stroke="#fbd324" stroke-width="5"/>{dotn}')
    card("shell", "Shell lessons", "Read them in your browser, in Turkish",
         ".b{animation:b 1s steps(2,jump-none) infinite}@keyframes b{to{opacity:0}}",
         '<g font-family="Consolas,Menlo,monospace" font-size="21"><text x="24" y="42" fill="#fbd324">$ cat log | grep fire | wc -l</text><text x="24" y="74" fill="#f3eefc">3</text><text x="24" y="106" fill="#fbd324">$</text></g><rect class="b" x="46" y="89" width="12" height="21" fill="#f3eefc"/>')


if __name__ == "__main__":
    (OUT / "tiles").mkdir(parents=True, exist_ok=True)
    hero()
    tiles()
    cards()

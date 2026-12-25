"""Fire Watch: a tiny game played through GitHub issues.

Visitors click a sector in the README, which opens a pre-filled issue titled
"scan: C4". The workflow runs this script to apply the scan and redraw the board.

  play.py            apply every open "scan:" issue, rewrite state + README
  play.py --reply    comment on and close the issues handled by the last run
  play.py --render   only redraw the board from state.json
"""
import json, os, random, re, subprocess, sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[2]
STATE = Path(__file__).with_name("state.json")
README = ROOT / "README.md"
REPO = os.environ.get("GITHUB_REPOSITORY", "icloolg/icloolg")
REPLIES = Path(os.environ.get("RUNNER_TEMP", Path(__file__).parent)) / "replies.json"
COLS, ROWS, FIRES, BATTERY = "ABCDEFGH", 5, 3, 14
CELLS = [f"{c}{r}" for r in range(1, ROWS + 1) for c in COLS]


def new_mission(state):
    state.update(mission=state.get("mission", 0) + 1, fires=random.sample(CELLS, FIRES), scanned=[])


def load():
    if STATE.exists():
        return json.loads(STATE.read_text(encoding="utf-8"))
    state = {"mission": 0, "won": 0, "pilots": {}, "log": []}
    new_mission(state)
    return state


def distance(a, b):
    return abs(COLS.index(a[0]) - COLS.index(b[0])) + abs(int(a[1]) - int(b[1]))


def steps(n):
    return f"{n} step{'' if n == 1 else 's'} away"


def remaining(state):
    return [f for f in state["fires"] if f not in state["scanned"]]


def scan(state, cell, pilot):
    """Apply one scan and return the message shown to the player."""
    if cell not in CELLS:
        return f"That sector is off the map. Use A1 to {COLS[-1]}{ROWS}, for example `scan: C4`."
    if cell in state["scanned"]:
        return f"Sector {cell} was already scanned, so no battery was used. Pick another one."
    state["scanned"].append(cell)
    stats = state["pilots"].setdefault(pilot, {"fires": 0, "scans": 0})
    stats["scans"] += 1
    left = remaining(state)
    if cell in state["fires"]:
        stats["fires"] += 1
        text = f"🔥 Fire found in {cell}, and you put it out. {len(left)} left."
        event = f"put out a fire in {cell}"
    else:
        text = f"No fire in {cell}. The nearest one is {steps(min(distance(cell, f) for f in left))}."
        event = f"scanned {cell}"
    state["log"] = [[pilot, event]] + state["log"][:2]
    battery = BATTERY - len(state["scanned"])
    if not left:
        state["won"] += 1
        text += f"\n\n🏆 That was the last fire. Mission {state['mission']} complete! A new map is ready."
        new_mission(state)
    elif battery == 0:
        text += f"\n\n🪫 The battery is empty. Still burning: {', '.join(left)}. A new map is ready."
        new_mission(state)
    else:
        text += f" Scans left: {battery}."
    return text


def board(state):
    left, battery = remaining(state), BATTERY - len(state["scanned"])
    out = ['<p align="center">']
    for r in range(1, ROWS + 1):
        row = ""
        for c in COLS:
            cell = f"{c}{r}"
            if cell not in state["scanned"]:
                body = quote("Submit this issue to launch the scan. The board updates in about a minute.")
                url = f"https://github.com/{REPO}/issues/new?title={quote('scan: ' + cell, safe='')}&amp;body={body}"
                tile, alt = "fog", f"Scan {cell}"
            else:
                url = "#fire-watch"
                if cell in state["fires"]:
                    tile, alt = "out", f"{cell}: fire put out"
                else:
                    d = min(distance(cell, f) for f in left)
                    tile, alt = f"d{min(d, 5)}", f"{cell}: nearest fire {steps(d)}"
            row += f'<a href="{url}"><img src="assets/tiles/{tile}.svg" width="10%" align="top" alt="{alt}" title="{alt}"></a>'
        out.append(row + ("<br>" if r < ROWS else ""))
    out += ["</p>", "", f'<p align="center"><b>Mission {state["mission"]}</b> · {len(left)} of {FIRES} fires burning · scans left: {battery} · missions won: {state["won"]}</p>', ""]
    top = sorted(state["pilots"].items(), key=lambda p: (-p[1]["fires"], p[1]["scans"]))[:5]
    if top:
        out += ["| Pilot | Fires put out | Scans |", "| :-- | --: | --: |"]
        out += [f"| [{n}](https://github.com/{n}) | {s['fires']} | {s['scans']} |" for n, s in top]
        out += ["", "Latest: " + ", ".join(f"{n} {e}" for n, e in state["log"]) + "."]
    else:
        out.append('<p align="center">No pilots yet. The first scan puts your name here.</p>')
    return "\n".join(out)


def save(state):
    STATE.write_text(json.dumps(state, indent=1) + "\n", encoding="utf-8")
    text = README.read_text(encoding="utf-8")
    start, end = "<!-- game:start -->", "<!-- game:end -->"
    head, rest = text.split(start)
    README.write_text(f"{head}{start}\n{board(state)}\n{end}{rest.split(end)[1]}", encoding="utf-8")


def gh(*args):
    return subprocess.run(["gh", *args], check=True, capture_output=True, text=True, encoding="utf-8").stdout


def main():
    if "--reply" in sys.argv:
        for number, text in json.loads(REPLIES.read_text(encoding="utf-8")):
            gh("issue", "close", str(number), "--repo", REPO, "--comment", f"{text}\n\n[Back to the board](https://github.com/{REPO.split('/')[0]}#fire-watch)")
        return
    state = load()
    if "--render" not in sys.argv:
        # Handle every waiting scan, because GitHub drops queued runs when many arrive at once.
        issues = json.loads(gh("api", f"repos/{REPO}/issues?state=open&sort=created&direction=asc&per_page=100"))
        replies = []
        for issue in issues:
            match = re.match(r"scan:\s*([a-z0-9]{0,4})", issue["title"], re.I)
            if match and "pull_request" not in issue:
                replies.append([issue["number"], scan(state, match[1].upper(), issue["user"]["login"])])
        REPLIES.write_text(json.dumps(replies), encoding="utf-8")
    save(state)


if __name__ == "__main__":
    main()

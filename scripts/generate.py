"""Draws the pixel-art panels of the profile README. Standard library only.

Needs GITHUB_TOKEN. Run: python scripts/generate.py
"""
import json
import os
import urllib.request
from collections import Counter
from pathlib import Path

USER = "rusdany33"
ASSETS = Path(__file__).resolve().parent.parent / "assets"
W = 846
CREAM, GOLD, MINT, PINK, BLUE = "#f5efcf", "#ffc857", "#78dfbe", "#f07888", "#8fbcd8"
BG, PANEL, LINE, BRONZE = "#111b27", "#1c3140", "#294a60", "#af8542"
DIALOG = [
    "I BUILD WEB APPS AND DIGITAL PRODUCTS",
    "FROM PRODUCT IDEA TO WORKING CODE",
    "SIDE QUEST: ROBOTS WITH ARDUINO AND C",
]

# Each glyph is seven rows of seven bits, written as hex.
FONT = {k: [int(v[i:i + 2], 16) for i in range(0, 14, 2)] for k, v in {
    "A": "1c36637f636363", "B": "7e63637e63637e", "C": "1e33606060331e",
    "D": "7c66636363667c", "E": "7f60607e60607f", "F": "7f60607e606060",
    "G": "1f30606763331f", "H": "6363637f636363", "I": "3f0c0c0c0c0c3f",
    "J": "0303030303633e", "K": "63666c787c6e67", "L": "3030303030303f",
    "M": "63777f7f6b6363", "N": "63737b7f6f6763", "O": "3e63636363633e",
    "P": "7e6363637e6060", "Q": "3e6363636f663d", "R": "7e6363677c6e67",
    "S": "3c66603e03633e", "T": "3f0c0c0c0c0c0c", "U": "6363636363633e",
    "V": "636363773e1c08", "W": "63636b7f7f7763", "X": "63773e1c3e7763",
    "Y": "3333331e0c0c0c", "Z": "7f070e1c38707f",
    "0": "1c26636363321c", "1": "0c1c0c0c0c0c3f", "2": "3e63071e3c707f",
    "3": "3f060c1e03633e", "4": "0e1e36667f0606", "5": "7e607e0303633e",
    "6": "1e30607e63633e", "7": "7f63060c181818", "8": "3c62723c4f433e",
    "9": "3e63633f03063c", ":": "00181800181800", "+": "000c0c3f0c0c00",
    "#": "36367f367f3636", ".": "00000000001818", "!": "1c1c1c18180018",
}.items()}

HERO = """..KKKKKKKK..
.KKKKKKKKKK.
.KKKKKKKKKK.
.KSHSSSSHSK.
.SSHSSSSHSS.
.SSSSSSSSSS.
..SSSBBSSS..
....SSSS....
.MMMMMMMMMM.
SMMMMMMMMMMS
SMPMMMMMMPMS
SMPMMMMMMPMS
S.NNNNNNNN.S""".split("\n")
LEGS_A = [".YYYYYYYY.", ".YYY..YYY.", ".YY....YY.", "YYY....YYY", "TT......TT"]
LEGS_B = ["YYYYYYYY", ".YYYYYY.", "..YYYY..", "..YYYY..", "..TTTT.."]
TREE = ["....G....", "...GGG...", "..GGGGG..", "...GGG...", "..GGGGG..",
        ".GGGGGGG.", "GGGGGGGGG", "....K....", "....K...."]
COIN = [".gg.", "gwgg", "gggg", ".gg."]
COLORS = {"K": "#674d43", "S": "#f4c894", "H": BG, "B": "#a9505f", "M": MINT,
          "P": "#39a48b", "N": GOLD, "Y": "#5d86a2", "T": LINE, "G": "#315f48"}


def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{fill}"{extra}/>'


def sprite(rows, x, y, px, colors=COLORS):
    out = []
    for r, row in enumerate(rows):
        c = 0
        while c < len(row):
            run = 1
            while c + run < len(row) and row[c + run] == row[c]:
                run += 1
            if row[c] in colors:
                out.append(rect(x + c * px, y + r * px, run * px, px, colors[row[c]]))
            c += run
    return "".join(out)


def text(s, x, y, px, fill, anchor="start"):
    width = len(s) * 8 * px - px
    x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
    d = []
    for i, ch in enumerate(s):
        for r, bits in enumerate(FONT.get(ch, [])):
            c = 0
            while c < 7:
                run = 0
                while c + run < 7 and bits >> (6 - c - run) & 1:
                    run += 1
                if run:
                    d.append(f"M{x + (i * 8 + c) * px:g} {y + r * px:g}h{run * px:g}v{px:g}h-{run * px:g}z")
                c += run or 1
    return f'<path fill="{fill}" d="{"".join(d)}"/>'


def svg(name, h, title, body, css=""):
    css += "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    (ASSETS / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" '
        f'role="img" shape-rendering="crispEdges"><title>{title}</title><style>{css}</style>{body}</svg>\n',
        encoding="utf-8", newline="\n")


def frame(x, y, w, h, color):
    return (rect(x + 6, y + 6, w, h, color, ' opacity=".45"') + rect(x, y, w, h, color)
            + rect(x + 3, y + 3, w - 6, h - 6, BG))


def fetch():
    query = """query($u:String!){user(login:$u){createdAt
      contributionsCollection{contributionCalendar{totalContributions
        weeks{contributionDays{contributionCount contributionLevel weekday}}}}
      repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false){totalCount
        nodes{languages(first:20){nodes{name}}}}}}"""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": query, "variables": {"u": USER}}).encode(),
        {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "profile-readme"})
    with urllib.request.urlopen(req, timeout=30) as res:
        data = json.load(res)
    if data.get("errors"):
        raise SystemExit(data["errors"])
    return data["data"]["user"]


def dialog():
    n, slot = len(DIALOG), 5
    total = n * slot
    end = 100 / n
    css = (f".l{{opacity:0;animation:l {total}s steps(1) infinite}}.l0{{opacity:1}}"
           f"@keyframes l{{0%{{opacity:1}}{end:.3f}%,100%{{opacity:0}}}}"
           ".cur{animation:cur 1s steps(1) infinite}@keyframes cur{50%{opacity:0}}")
    body = frame(0, 0, W - 6, 84, CREAM) + rect(3, 3, 84, 78, PANEL) + sprite(HERO[:9], 15, 18, 5)
    # The panel edge covers whatever the hero sprite would draw below the box.
    body += '<clipPath id="t"><rect x="100" y="20" width="700" height="44"/></clipPath><g clip-path="url(#t)">'
    for i, line in enumerate(DIALOG):
        width = len(line) * 16
        css += (f".c{i}{{transform:translateX({width}px);animation:c{i} {total}s infinite;animation-delay:{i * slot - total}s}}"
                f"@keyframes c{i}{{0%{{transform:none;animation-timing-function:steps({len(line)})}}"
                f"{end * .45:.3f}%,100%{{transform:translateX({width}px)}}}}")
        body += (f'<g class="l l{i}" style="animation-delay:{i * slot - total}s">{text(line, 110, 35, 2, CREAM)}'
                 f'<g class="c{i}">{rect(110, 30, 720, 26, BG)}{rect(112, 35, 10, 14, GOLD)}</g></g>')
    body += f'</g><g class="cur">{sprite(["ggggg", ".ggg.", "..g.."], 810, 62, 3, {"g": GOLD})}</g>'
    svg("dialog.svg", 90, ". ".join(DIALOG).capitalize(), body, css)


def stats(user):
    langs = Counter(l["name"] for r in user["repositories"]["nodes"] for l in r["languages"]["nodes"])
    rows = [("PUBLIC REPOS", user["repositories"]["totalCount"], GOLD),
            ("CONTRIBUTIONS", user["contributionsCollection"]["contributionCalendar"]["totalContributions"], MINT),
            ("LANGUAGES", len(langs), PINK),
            ("PLAYER SINCE", user["createdAt"][:4], BLUE)]
    body = frame(0, 0, 390, 236, GOLD) + text("PLAYER STATS", 24, 24, 2, GOLD)
    for i, (label, value, color) in enumerate(rows):
        y = 64 + i * 40
        body += rect(24, y, 342, 32, PANEL) + rect(24, y, 6, 32, color)
        body += text(label, 44, y + 9, 2, CREAM) + text(str(value), 354, y + 9, 2, color, "end")
    body += frame(410, 0, 430, 236, MINT) + text("LANGUAGES BY REPO", 434, 24, 2, MINT)
    top = langs.most_common(6)
    peak = top[0][1] if top else 1
    for i, (name, count) in enumerate(top):
        y, color = 62 + i * 27, [GOLD, MINT, PINK, BLUE][i % 4]
        body += text(name.upper()[:10], 434, y, 2, CREAM)
        filled = max(1, round(count / peak * 12))
        body += "".join(rect(602 + b * 15, y, 12, 14, color if b < filled else PANEL) for b in range(12))
        body += text(str(count), 822, y, 2, color, "end")
    svg("stats.svg", 242, "Player stats: " + ", ".join(f"{a.lower()} {b}" for a, b, _ in rows)
        + ". Languages by repository: " + ", ".join(f"{a} {b}" for a, b in top), body)


def arcade(user):
    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"][-53:]
    run, x0, pitch, start = 26, 27, 15, -60
    span = W + 60
    levels = {"FIRST_QUARTILE": BRONZE, "SECOND_QUARTILE": GOLD, "THIRD_QUARTILE": GOLD, "FOURTH_QUARTILE": MINT}
    css = (f".hero{{transform:translateX(400px);animation:run {run}s linear infinite}}"
           f"@keyframes run{{from{{transform:translateX({start}px)}}to{{transform:translateX({start + span}px)}}}}"
           ".a{animation:s .44s steps(1) infinite}.b{opacity:0;animation:s .44s steps(1) -.22s infinite}"
           "@keyframes s{0%{opacity:1}50%{opacity:0}}.s{opacity:0}.last{opacity:1}")
    body = rect(0, 0, W, 286, MINT) + rect(4, 4, W - 8, 278, BG)
    body += text("COIN RUN", 27, 24, 2, GOLD) + text("COINS", 740, 24, 2, CREAM, "end")
    scores, score = [(0, 0)], 0
    for w, week in enumerate(weeks):
        x, coins = x0 + w * pitch, ""
        for day in week["contributionDays"]:
            y = 60 + day["weekday"] * pitch
            body += rect(x, y, 12, 12, PANEL)
            score += day["contributionCount"]
            if day["contributionLevel"] in levels:
                coins += sprite(COIN, x, y, 3, {"g": levels[day["contributionLevel"]], "w": CREAM})
        if coins:
            # The moment the middle of the hero (18px in) is under this week.
            at = (x + 6 - 18 - start) / span * 100
            css += (f"@keyframes k{w}{{0%,{at:.2f}%{{opacity:1;transform:none}}"
                    f"{at + 1.2:.2f}%,100%{{opacity:0;transform:translateY(-14px)}}}}"
                    f".k{w}{{animation:k{w} {run}s linear infinite}}")
            body += f'<g class="k{w}">{coins}</g>'
            scores.append((at, score))
    for i, (at, value) in enumerate(scores):
        until = scores[i + 1][0] if i + 1 < len(scores) else 100
        last = i + 1 == len(scores)
        css += (f"@keyframes s{i}{{0%{{opacity:{int(i == 0)}}}{at:.2f}%{{opacity:1}}"
                f"{until:.2f}%{{opacity:{int(last)}}}100%{{opacity:{int(last)}}}}}"
                f".s{i}{{animation:s{i} {run}s steps(1) infinite}}")
        body += f'<g class="s s{i}{" last" if last else ""}">{text(str(value), 819, 24, 2, GOLD, "end")}</g>'
    for x in (90, 330, 610, 760):
        body += sprite(TREE, x, 192, 6)
    body += ground(246, 36)
    body += (f'<g class="hero">{sprite(HERO, 0, 192, 3)}<g class="a">{sprite(LEGS_A, 3, 231, 3)}</g>'
             f'<g class="b">{sprite(LEGS_B, 6, 231, 3)}</g></g>')
    svg("arcade.svg", 286, f"Coin run: a pixel character collects {score} contributions from the last year", body, css)


def ground(y, h):
    out = rect(4, y, W - 8, h, "#315f48") + rect(4, y, W - 8, 4, MINT)
    for r, by in enumerate(range(y + 10, y + h - 6, 12)):
        out += "".join(rect(x, by, 14, 6, "#24483a") for x in range(14 + r % 2 * 24, W - 22, 48))
    return out


def footer():
    css = ".p{animation:p 1.6s steps(1) infinite}@keyframes p{50%{opacity:0}}"
    body = rect(0, 0, W, 130, MINT) + rect(4, 4, W - 8, 122, BG)
    for x, y in ((40, 22), (150, 50), (262, 20), (590, 30), (700, 18), (806, 46)):
        body += rect(x, y, 4, 4, CREAM)
    body += text("THANKS FOR VISITING", W / 2, 30, 2, CREAM, "middle")
    body += f'<g class="p">{text("SEE YOU IN THE NEXT LEVEL", W / 2, 58, 1.5, GOLD, "middle")}</g>'
    for x in (60, 200, 640, 740):
        body += sprite(TREE, x, 46, 6)
    body += ground(100, 26)
    svg("footer.svg", 130, "Thanks for visiting. See you in the next level.", body, css)


if __name__ == "__main__":
    profile = fetch()
    dialog()
    stats(profile)
    arcade(profile)
    footer()

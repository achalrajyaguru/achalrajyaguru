"""Draw the profile header and project cards as SVGs, light and dark.

GitHub shows README images through its image proxy, which won't load web
fonts, so every piece of text is converted to outlined paths here using the
same font as my portfolio (Schibsted Grotesk, OFL). The look matches the
portfolio: a tracking record, solid lines for finished work, dashed for
what's in progress.

    pip install -r tools/requirements.txt
    python tools/make_svgs.py
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "assets" / "fonts"
OUT = ROOT / "assets"

THEMES = {
    "light": {"ground": "#f3f4f2", "sheet": "#ffffff", "ink": "#17191d", "soft": "#44484f", "faint": "#61656d",
              "rule": "#dcdfdb", "rule2": "#b9bdb8", "done": "#1c6b55", "tint": "#e2efe9", "open": "#a8610a", "open_tint": "#fbefdc"},
    "dark": {"ground": "#14161a", "sheet": "#1b1e23", "ink": "#eceeea", "soft": "#c2c6c1", "faint": "#9a9f9a",
             "rule": "#2c3036", "rule2": "#454a52", "done": "#5cc5a3", "tint": "#173129", "open": "#f0b35c", "open_tint": "#33270f"},
}


@lru_cache(maxsize=None)
def font(wght: int) -> TTFont:
    return instantiateVariableFont(TTFont(FONTS / "schibsted-grotesk-latin.woff2"), {"wght": wght}, inplace=False)


def measure(f: TTFont, s: str, size: float) -> float:
    cmap, hmtx = f.getBestCmap(), f["hmtx"]
    return sum(hmtx[cmap.get(ord(c), cmap[ord("?")])][0] for c in s) * size / f["head"].unitsPerEm


def text(f: TTFont, s: str, x: float, y: float, size: float, fill: str, anchor: str = "start", track: float = 0) -> str:
    """Outline `s` as a single <path>, baseline at y."""
    if anchor == "end":
        x -= measure(f, s, size) + track * max(len(s) - 1, 0)
    gs, cmap, hmtx = f.getGlyphSet(), f.getBestCmap(), f["hmtx"]
    scale = size / f["head"].unitsPerEm
    pen = SVGPathPen(gs, ntos=lambda v: ("%.1f" % v).rstrip("0").rstrip("."))
    for c in s:
        name = cmap.get(ord(c), cmap[ord("?")])
        gs[name].draw(TransformPen(pen, (scale, 0, 0, -scale, x, y)))
        x += hmtx[name][0] * scale + track
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


def wrap(f: TTFont, s: str, size: float, width: float) -> list[str]:
    lines, line = [], ""
    for word in s.split():
        trial = f"{line} {word}".strip()
        if measure(f, trial, size) > width and line:
            lines.append(line)
            line = word
        else:
            line = trial
    return lines + [line]


def svg(w: int, h: int, body: str, title: str, style: str = "") -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{title}">'
            f"<title>{title}</title><style>{style}</style>{body}</svg>\n")


def header(t: dict) -> str:
    W, H, M = 1200, 374, 48
    b = [f'<rect width="{W}" height="{H}" rx="18" fill="{t["ground"]}"/>']
    b.append(text(font(750), "Achal Rajyaguru", M, 120, 86, t["ink"], track=-2.6))
    role, rest = "Data Analyst", "  ·  SQL, Excel, Power BI  ·  Toronto, ON"
    b.append(text(font(650), role, M, 172, 30, t["done"]))
    b.append(text(font(500), rest, M + measure(font(650), role, 30), 172, 30, t["soft"]))
    for i, line in enumerate(["3 years in San Jose, California on Stryker Endoscopy's device trial program.",
                              "Tracked $1M+ in endoscopy systems from hospital trial to purchase or return."]):
        b.append(text(font(450), line, M, 222 + i * 32, 22, t["soft"]))
    # Career rail: four stages, the last one still open.
    x0, y, step = M, 304, 230
    stages = [("Studied", "2017–2023"), ("Analyzed", "2023–2026"), ("Building", "Now"), ("Next", "Your team")]
    for i, (name, when) in enumerate(stages):
        x = x0 + i * step
        if i < 3:
            dash = ' stroke-dasharray="6 5"' if i == 2 else ""
            colour = t["open"] if i == 2 else t["done"]
            b.append(f'<path d="M{x + 7} {y}H{x + step + 7}" stroke="{colour}" stroke-width="3"{dash}/>')
        if i == 3:
            b.append(f'<circle cx="{x + 7}" cy="{y}" r="6.5" fill="{t["ground"]}" stroke="{t["rule2"]}" stroke-width="2.5" stroke-dasharray="3 3"/>')
        else:
            b.append(f'<circle cx="{x + 7}" cy="{y}" r="7.5" fill="{t["open"] if i == 2 else t["done"]}"/>')
        b.append(text(font(650), name, x, y + 36, 18, t["ink"]))
        b.append(text(font(450), when, x + measure(font(650), name, 18) + 8, y + 36, 16, t["faint"]))
    # Status tag, top right.
    tag = "Open to data analyst roles"
    tw = measure(font(600), tag, 17)
    b.append(f'<rect x="{W - M - tw - 50}" y="40" width="{tw + 50}" height="38" rx="19" fill="{t["tint"]}"/>')
    b.append(f'<circle class="pulse" cx="{W - M - tw - 26}" cy="59" r="5.5" fill="{t["done"]}"/>')
    b.append(text(font(600), tag, W - M - 16, 65, 17, t["done"], anchor="end"))
    style = ("@media (prefers-reduced-motion:no-preference){"
             ".pulse{animation:pulse 2.4s ease-in-out infinite}}"
             "@keyframes pulse{50%{opacity:.3}}")
    return svg(W, H, "".join(b), "Achal Rajyaguru, data analyst in Toronto. 3 years in San Jose, California on Stryker Endoscopy's device trial program, tracking $1M+ in endoscopy systems.", style)


def card(t: dict, p: dict) -> str:
    W, H, M = 800, 440, 36
    now = p["state"].startswith("In progress")
    edge = t["open"] if now else t["rule"]
    dash = ' stroke-dasharray="10 7"' if now else ""
    b = [f'<rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="16" fill="{t["sheet"]}" stroke="{edge}" stroke-width="3"{dash}/>']
    b.append(text(font(500), p["stack"], M, 64, 18, t["faint"]))
    b.append(text(font(650), p["state"], W - M, 64, 18, t["open"] if now else t["done"], anchor="end"))
    b.append(text(font(750), p["title"], M, 128, 50, t["ink"], track=-1.2))
    y = 172
    for i, line in enumerate(wrap(font(450), p["desc"], 21, W - 2 * M)):
        b.append(text(font(450), line, M, y + i * 30, 21, t["soft"]))
    y = 266
    for label, value in p["figs"]:
        b.append(f'<rect x="{M}" y="{y}" width="{W - 2 * M}" height="1.5" fill="{t["rule"]}"/>')
        b.append(text(font(450), label, M, y + 33, 18, t["faint"]))
        b.append(text(font(700), value, W - M, y + 34, 22, t["ink"], anchor="end"))
        y += 48
    b.append(f'<rect x="{M}" y="{y}" width="{W - 2 * M}" height="1.5" fill="{t["rule"]}"/>')
    return svg(W, H, "".join(b), f'{p["title"]}: {p["desc"]}')


PROJECTS = [
    {"slug": "crawlcost", "title": "Crawl Cost", "state": "In progress · live demo", "stack": "SQL · dbt · DuckDB · Python",
     "desc": "A data pipeline that sorts website traffic into humans, AI crawlers, scrapers and attackers, and estimates what each one costs.",
     "figs": [("Synthetic log lines classified", "2.6M"), ("Accuracy by request volume", "99%"), ("Automated data tests", "63")]},
    {"slug": "zorecc", "title": "ZoRecc", "state": "Live dashboard", "stack": "Python · SQL · SQLite · scikit-learn",
     "desc": "Scores Bangalore neighbourhoods and cuisines to show where to open a restaurant and what to serve.",
     "figs": [("Zomato rows cleaned", "51,717"), ("Unique restaurants", "12,499"), ("Areas × cuisines scored", "45 × 49")]},
    {"slug": "mortgage", "title": "Mortgage Loan Analytics", "state": "Repo", "stack": "Python · pandas · scikit-learn · Jupyter",
     "desc": "A NY/NJ mortgage bank's loan applications set next to interest rates, to forecast demand and explain what moves it.",
     "figs": [("Loan applications", "2,501"), ("Period", "Oct 2014 – Dec 2018"), ("Methods", "Bootstrap CI, AR forecast")]},
    {"slug": "humain", "title": "HumAIn Tag Classifier", "state": "Live demo", "stack": "Python · scikit-learn · JavaScript",
     "desc": "Predicts the tags a Stack Exchange question should be filed under, with the model running right in the page.",
     "figs": [("Held-out questions", "7,049"), ("Micro-F1 vs baseline", "0.54 vs 0.18"), ("Model size in browser", "1.6 MB")]},
]


def main() -> None:
    for theme, t in THEMES.items():
        (OUT / f"header-{theme}.svg").write_text(header(t), encoding="utf-8")
        for p in PROJECTS:
            (OUT / f"card-{p['slug']}-{theme}.svg").write_text(card(t, p), encoding="utf-8")
    print("wrote", sorted(f.name for f in OUT.glob("*.svg")))


if __name__ == "__main__":
    main()

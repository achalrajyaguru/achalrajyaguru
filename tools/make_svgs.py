"""Draw the profile header and project cards as SVGs, light and dark.

GitHub shows README images through its image proxy, which won't load web
fonts, so every piece of text is converted to outlined paths here using the
same fonts as my portfolio (Anybody and Source Serif 4, both OFL).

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
    "light": {"paper": "#e4e2dc", "ink": "#141414", "soft": "#3d3d39", "faint": "#66665f", "mark": "#f5e663", "blend": "multiply"},
    "dark": {"paper": "#161614", "ink": "#ebe9e2", "soft": "#c4c2ba", "faint": "#9a988f", "mark": "#f5e663", "blend": "normal"},
}

# Same hand-drawn loop as the portfolio's highlighter ring.
RING = "M8 10 C30 1, 78 2, 95 9 C100 30, 99 74, 93 92 C70 99, 26 99, 6 93 C1 72, 0 30, 6 13 C9 8, 16 6, 22 5"


@lru_cache(maxsize=None)
def font(file: str, **axes) -> TTFont:
    return instantiateVariableFont(TTFont(FONTS / file), axes, inplace=False)


def head(wdth: int, wght: int) -> TTFont:
    return font("anybody-latin.woff2", wdth=wdth, wght=wght)


def serif(wght: int = 400) -> TTFont:
    return font("source-serif-4-latin.woff2", wght=wght)


def measure(f: TTFont, text: str, size: float, track: float = 0) -> float:
    cmap, hmtx, upm = f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm
    adv = sum(hmtx[cmap.get(ord(c), cmap[ord("?")])][0] for c in text)
    return adv * size / upm + track * max(len(text) - 1, 0)


def text(f: TTFont, s: str, x: float, y: float, size: float, fill: str, track: float = 0, anchor: str = "start") -> str:
    """Outline `s` as a single <path>, baseline at y."""
    if anchor == "end":
        x -= measure(f, s, size, track)
    gs, cmap, hmtx = f.getGlyphSet(), f.getBestCmap(), f["hmtx"]
    scale = size / f["head"].unitsPerEm
    pen = SVGPathPen(gs, ntos=lambda v: ("%.1f" % v).rstrip("0").rstrip("."))  # 0.1px is plenty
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
    W, M = 1200, 48
    ink, b = t["ink"], []
    # Masthead: thick rule over thin rule, like a newspaper's classifieds page.
    b.append(f'<rect x="{M}" y="34" width="{W - 2 * M}" height="7" fill="{ink}"/><rect x="{M}" y="46" width="{W - 2 * M}" height="2" fill="{ink}"/>')
    b.append(text(head(80, 700), "CLASSIFIEDS  ·  TORONTO EDITION", M, 78, 17, ink, track=1.6))
    # "Open to work" tag, inverted, with a slow pulse on the dot.
    tag = "OPEN TO WORK"
    tw = measure(head(80, 800), tag, 17, 1.6)
    b.append(f'<rect x="{W - M - tw - 52}" y="58" width="{tw + 52}" height="30" fill="{ink}"/>')
    b.append(f'<circle class="pulse" cx="{W - M - tw - 30}" cy="73" r="5" fill="{t["mark"]}"/>')
    b.append(text(head(80, 800), tag, W - M - 14, 79, 17, t["paper"], track=1.6, anchor="end"))
    # The name, squeezed to fill the column exactly.
    name, nf = "ACHAL RAJYAGURU", head(50, 900)
    size = (W - 2 * M) / measure(nf, name, 1, 0)
    b.append(text(nf, name, M, 112 + size * 0.72, size, ink))
    y = 118 + size * 0.72
    b.append(f'<rect x="{M}" y="{y + 16:.0f}" width="{W - 2 * M}" height="2" fill="{ink}"/>')
    # Role line with the highlighter ring around the part that matters.
    rf, rs, ry = head(90, 800), 40, y + 76
    lead, key = "SOFTWARE ENGINEER, SPECIALIZING IN THE ", "DATA LAYER"
    lw, kw = measure(rf, lead, rs, 0.5), measure(rf, key, rs, 0.5)
    b.append(text(rf, lead, M, ry, rs, ink, track=0.5))
    b.append(f'<svg x="{M + lw - 16:.0f}" y="{ry - rs - 10:.0f}" width="{kw + 32:.0f}" height="{rs + 30}" viewBox="0 0 100 100" preserveAspectRatio="none">'
             f'<path class="ring" pathLength="1" d="{RING}" fill="none" stroke="{t["mark"]}" stroke-width="9" stroke-linecap="round" '
             f'vector-effect="non-scaling-stroke" style="mix-blend-mode:{t["blend"]}"/></svg>')
    b.append(text(rf, key, M + lw, ry, rs, ink, track=0.5))
    sf = serif(400)
    b.append(text(sf, "Three years of production backend and full-stack work, and the common thread was always the data.", M, ry + 52, 23, t["soft"]))
    H = int(ry + 52 + 50 + 40)  # height follows the content above
    b.insert(0, f'<rect width="{W}" height="{H}" fill="{t["paper"]}"/>')
    b.append(f'<rect x="{M}" y="{H - 40}" width="{W - 2 * M}" height="2" fill="{ink}"/><rect x="{M}" y="{H - 33}" width="{W - 2 * M}" height="7" fill="{ink}"/>')
    style = ("@media (prefers-reduced-motion:no-preference){"
             ".ring{stroke-dasharray:1;stroke-dashoffset:1;animation:draw 1.2s cubic-bezier(.65,0,.35,1) .5s forwards}"
             ".pulse{animation:pulse 2.4s ease-in-out infinite}}"
             "@keyframes draw{to{stroke-dashoffset:0}}@keyframes pulse{50%{opacity:.25}}")
    return svg(W, H, "".join(b), "Achal Rajyaguru, software engineer specializing in the data layer. Toronto, open to work.", style)


def card(t: dict, p: dict) -> str:
    W, H, M = 800, 430, 34
    ink, b = t["ink"], []
    b.append(f'<rect x="3" y="3" width="{W - 6}" height="{H - 6}" fill="{t["paper"]}" stroke="{ink}" stroke-width="6"/>')
    b.append(text(head(80, 800), p["cat"], M, 62, 19, ink, track=1.4))
    if p.get("live"):
        lw = measure(head(80, 900), "LIVE DEMO", 17, 1.4)
        b.append(f'<rect x="{W - M - lw - 24}" y="40" width="{lw + 24}" height="30" fill="{t["mark"]}"/>')
        b.append(text(head(80, 900), "LIVE DEMO", W - M - 12, 61, 17, "#141414", track=1.4, anchor="end"))
    b.append(f'<rect x="{M}" y="82" width="{W - 2 * M}" height="3" fill="{ink}"/>')
    tf = head(55, 900)
    ts = min(96, (W - 2 * M) / measure(tf, p["title"], 1))
    b.append(text(tf, p["title"], M, 92 + ts * 0.74, ts, ink))
    y = 92 + ts * 0.74 + 46
    b.append(text(head(90, 800), p["role"], M, y, 26, ink, track=0.3))
    sf = serif(400)
    for i, line in enumerate(wrap(sf, p["desc"], 23, W - 2 * M)):
        b.append(text(sf, line, M, y + 42 + i * 31, 23, t["soft"]))
    b.append(f'<rect x="{M}" y="{H - 76}" width="{W - 2 * M}" height="2" fill="{ink}"/>')
    b.append(text(head(85, 700), p["facts"], M, H - 42, 17, t["faint"], track=1.2))
    # The fonts have no arrow glyph, so draw one.
    ax, ay = W - M, H - 48
    b.append(f'<path d="M{ax - 22} {ay}h20M{ax - 9} {ay - 7}l7 7-7 7" fill="none" stroke="{ink}" stroke-width="3"/>')
    b.append(text(head(80, 900), "SEE REPO", ax - 32, H - 42, 17, ink, track=1.4, anchor="end"))
    return svg(W, H, "".join(b), f'{p["title"]}: {p["role"].lower()}. {p["desc"]}')


PROJECTS = [
    {"slug": "zorecc", "cat": "DATA ANALYTICS  ·  PYTHON", "title": "ZORECC", "live": True,
     "role": "WHERE TO OPEN WHAT IN BANGALORE",
     "desc": "Scores every neighbourhood and cuisine as a restaurant opening, from 12,499 Zomato listings. Started by fixing a 4x overcount in the original analysis.",
     "facts": "PANDAS · SCIKIT-LEARN · SQLITE · DASHBOARD"},
    {"slug": "terraform", "cat": "CLOUD  ·  INFRASTRUCTURE AS CODE", "title": "AWS WEB TIER",
     "role": "LOAD-BALANCED, AUTO-SCALING, TESTED",
     "desc": "ALB and Auto Scaling across zones, SSM instead of SSH, IMDSv2. Tested in CI against a mocked provider, so no AWS account needed.",
     "facts": "TERRAFORM · AWS · TRIVY · TERRAFORM TEST"},
    {"slug": "kodeshala", "cat": "WEB  ·  FRONT END", "title": "KODESHALA",
     "role": "A TRAINING INSTITUTE'S WEBSITE",
     "desc": "Course catalog, corporate training, campus programs and an enquiry form. Follows light or dark mode, with a static build step.",
     "facts": "BOOTSTRAP 5 · JAVASCRIPT · GITHUB PAGES"},
    {"slug": "banking", "cat": "SYSTEMS  ·  C++17", "title": "TERMINAL BANK",
     "role": "MY 2017 COLLEGE PROJECT, REBUILT",
     "desc": "Customers, savings and checking accounts, transfers, interest and CSV statements. One 190-line file became a tested library and CLI.",
     "facts": "C++17 · CMAKE · 6 TEST SUITES · CI ON 3 OSES"},
]


def main() -> None:
    for theme, t in THEMES.items():
        (OUT / f"header-{theme}.svg").write_text(header(t), encoding="utf-8")
        for p in PROJECTS:
            (OUT / f"card-{p['slug']}-{theme}.svg").write_text(card(t, p), encoding="utf-8")
    print("wrote", sorted(f.name for f in OUT.glob("*.svg")))


if __name__ == "__main__":
    main()

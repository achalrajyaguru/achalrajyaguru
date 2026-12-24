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
    "light": {"ink": "#1f2328", "soft": "#424a53", "faint": "#6e7781", "line": "#d0d7de", "mark": "#d9c400"},
    "dark": {"ink": "#e6edf3", "soft": "#c9d1d9", "faint": "#8d96a0", "line": "#30363d", "mark": "#f5e663"},
}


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
    elif anchor == "middle":
        x -= measure(f, s, size, track) / 2
    gs, cmap, hmtx = f.getGlyphSet(), f.getBestCmap(), f["hmtx"]
    scale = size / f["head"].unitsPerEm
    pen = SVGPathPen(gs, ntos=lambda v: ("%.1f" % v).rstrip("0").rstrip("."))  # 0.1px is plenty
    for c in s:
        name = cmap.get(ord(c), cmap[ord("?")])
        gs[name].draw(TransformPen(pen, (scale, 0, 0, -scale, x, y)))
        x += hmtx[name][0] * scale + track
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


def svg(w: int, h: int, body: str, title: str, style: str = "") -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{title}">'
            f"<title>{title}</title><style>{style}</style>{body}</svg>\n")


def header(t: dict) -> str:
    """Centred name, role and status. No background, so it sits on GitHub's page colour."""
    W, H, c = 1200, 250, 600
    status = "Toronto  \u00b7  open to work"
    sw = measure(serif(400), status, 26)
    b = [
        text(head(100, 700), "Achal Rajyaguru", c, 100, 96, t["ink"], anchor="middle"),
        text(serif(400), "Software engineer specializing in the data layer", c, 162, 36, t["soft"], anchor="middle"),
        f'<circle cx="{c - sw / 2 - 4:.0f}" cy="203" r="7" fill="{t["mark"]}"/>',
        text(serif(400), status, c + 12, 211, 26, t["faint"], anchor="middle"),
        f'<rect x="{c - 40}" y="{H - 2}" width="80" height="2" fill="{t["line"]}"/>',
    ]
    return svg(W, H, "".join(b), "Achal Rajyaguru, software engineer specializing in the data layer. Toronto, open to work.")


def card(t: dict, p: dict) -> str:
    """A small project card: label, name, one line, stack. Hairline border, no fill."""
    W, H, M = 800, 340, 44
    b = [
        f'<rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="18" fill="none" stroke="{t["line"]}" stroke-width="3"/>',
        text(head(100, 600), p["cat"], M, 78, 24, t["faint"], track=2),
        text(head(100, 700), p["title"], M, 156, 60, t["ink"]),
        text(serif(400), p["desc"], M, 214, 32, t["soft"]),
        text(head(100, 500), p["stack"], M, H - 50, 24, t["faint"], track=0.5),
        # The fonts have no arrow glyph, so draw one.
        f'<path d="M{W - M - 26} {H - 58}h24M{W - M - 11} {H - 67}l9 9-9 9" fill="none" stroke="{t["faint"]}" stroke-width="3"/>',
    ]
    return svg(W, H, "".join(b), f'{p["title"]}: {p["desc"]}')


PROJECTS = [
    {"slug": "zorecc", "cat": "DATA ANALYTICS", "title": "ZoRecc",
     "desc": "Where to open what in Bangalore.", "stack": "Python  \u00b7  pandas  \u00b7  scikit-learn"},
    {"slug": "terraform", "cat": "CLOUD", "title": "AWS web tier",
     "desc": "Auto-scaling, tested Terraform.", "stack": "Terraform  \u00b7  AWS  \u00b7  CI"},
    {"slug": "kodeshala", "cat": "WEB", "title": "Kodeshala",
     "desc": "A training institute's website.", "stack": "Bootstrap 5  \u00b7  JavaScript"},
    {"slug": "banking", "cat": "SYSTEMS", "title": "Terminal Bank",
     "desc": "A C++ banking system, rebuilt.", "stack": "C++17  \u00b7  CMake  \u00b7  tests"},
]


def main() -> None:
    for theme, t in THEMES.items():
        (OUT / f"header-{theme}.svg").write_text(header(t), encoding="utf-8")
        for p in PROJECTS:
            (OUT / f"card-{p['slug']}-{theme}.svg").write_text(card(t, p), encoding="utf-8")
    print("wrote", sorted(f.name for f in OUT.glob("*.svg")))


if __name__ == "__main__":
    main()

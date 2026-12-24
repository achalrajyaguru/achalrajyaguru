"""Draw the profile header as SVGs, light and dark.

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
    "light": {"ink": "#141414", "soft": "#3d3d39", "faint": "#66665f", "mark": "#d9c400"},
    "dark": {"ink": "#ebe9e2", "soft": "#c4c2ba", "faint": "#9a988f", "mark": "#f5e663"},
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
    """Name, role, status. No background, so it sits on GitHub's own page colour."""
    W, H = 1200, 230
    b = [
        text(head(100, 700), "Achal Rajyaguru", 0, 96, 92, t["ink"]),
        text(serif(400), "Software engineer specializing in the data layer.", 2, 158, 36, t["soft"]),
        f'<circle cx="9" cy="203" r="7" fill="{t["mark"]}"/>',
        text(serif(400), "Toronto  \u00b7  open to work", 28, 211, 26, t["faint"]),
    ]
    return svg(W, H, "".join(b), "Achal Rajyaguru, software engineer specializing in the data layer. Toronto, open to work.")


def main() -> None:
    for theme, t in THEMES.items():
        (OUT / f"header-{theme}.svg").write_text(header(t), encoding="utf-8")
    print("wrote", sorted(f.name for f in OUT.glob("*.svg")))


if __name__ == "__main__":
    main()

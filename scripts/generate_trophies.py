"""Render the profile's featured trophies using the same colours as the ID card.

The fork supplies scores only. Its markup and network resources are never
embedded in the generated SVGs. Keep the last known cards if the feed is down.
"""
import re
from pathlib import Path
from http.client import HTTPException
from urllib.request import urlopen
from xml.etree import ElementTree as ET

from theme import CREAM, NAVY, INK, CORAL, SAFFRON, SOFT, FONT, BOLD_CSS

SOURCE = ("https://github-profile-trophy.screw-hand.vercel.app/?username=goyalvansh4"
          "&theme=nord&column=3&rank=SECRET,SSS,SS,S,AAA,AA,A,B,C&margin-w=8&margin-h=8")
DEST = Path(__file__).resolve().parents[1] / "profile"
# Feed key, filename, heading, engraved symbol (a 24px viewBox).
CARDS = [
    ("AchieveSSSRank", "rank", "Top rank",
     '<path d="M3 6l5 4 4-7 4 7 5-4-2 11H5zM6 21h12"/>'),
    ("MultiLanguage", "languages", "Languages",
     '<path d="M7 6l-6 6 6 6M17 6l6 6-6 6M14 3l-4 18"/>'),
    ("LongTimeUser", "years", "On GitHub",
     '<circle cx="12" cy="12" r="9"/><path d="M12 6v6l4 2"/>'),
    ("Commits", "commits", "Commits",
     '<circle cx="12" cy="12" r="6"/><path d="M1 12h5m12 0h5"/>'),
    ("Repositories", "repos", "Repositories",
     '<rect x="4" y="2" width="16" height="20" rx="2"/><path d="M4 17h16M9 2v9l3-2 3 2V2"/>'),
    ("PullRequest", "pulls", "Pull requests",
     '<circle cx="5" cy="5" r="2.5"/><circle cx="5" cy="19" r="2.5"/><circle cx="19" cy="19" r="2.5"/>'
     '<path d="M5 8v8m14 0V9q0-4-4-4h-3m3-3-3 3 3 3"/>'),
    ("Followers", "followers", "Followers",
     '<circle cx="9" cy="8" r="4"/><path d="M2 20v-1a7 6 0 0 1 14 0v1m0-16a4 4 0 0 1 0 8m2 3q4 1 4 5"/>'),
    ("Issues", "issues", "Issues",
     '<circle cx="12" cy="12" r="9.5"/><circle cx="12" cy="12" r="2" fill="currentColor"/>'),
    ("Reviews", "reviews", "Reviews",
     '<path d="M5 3h14q2 0 2 2v10q0 2-2 2h-8l-6 5v-5q-2 0-2-2V5q0-2 2-2ZM8 10l3 3 5-6"/>'),
]
RANKS = {"S", "SS", "SSS", "AAA", "AA", "A", "B", "C", "SECRET"}


def parse(data):
    if len(data) > 512_000 or b'<!' in data:
        raise ValueError("unexpected XML")
    root = ET.fromstring(data)
    scores = {}
    for tile in root.findall("{*}svg"):
        lines = [t.text or "" for t in tile.findall("{*}text")]
        if len(lines) != 3:
            continue
        key, _, raw = lines
        gradient = tile.find(".//{*}linearGradient")
        rank = gradient.get("id") if gradient is not None else None
        if rank not in RANKS:
            continue
        if key == "AchieveSSSRank" and raw == "Have SSS Rank":
            value = "SSS unlocked"
        elif key == "LongTimeUser" and re.fullmatch(r"\d{1,2}years?", raw):
            years = int(raw.split("y")[0])
            value = "1 year" if years == 1 else f"{years} years"
        elif re.fullmatch(r"\d{1,6}(?:\.\d{1,2})?[kKmM]?pt", raw):
            value = raw[:-2] + (" point" if raw == "1pt" else " points")
        else:
            continue
        scores[key] = (rank, value)
    if not all(key in scores for key, *_ in CARDS):
        raise ValueError("incomplete trophy scores")
    return scores


# Coordinates below share a 112 x 112 drawing area.
DEFS = f"""
<defs>
  <linearGradient id="gold" x2="1" y2=".25">
    <stop stop-color="{SAFFRON}"/><stop offset=".31" stop-color="#FFD578"/>
    <stop offset=".6" stop-color="#FFBD55"/><stop offset="1" stop-color="#E57930"/>
  </linearGradient>
  <linearGradient id="enamel" x2=".2" y2="1">
    <stop stop-color="#FF9964"/><stop offset=".52" stop-color="{CORAL}"/><stop offset="1" stop-color="#DB5027"/>
  </linearGradient>
  <path id="glint" d="M0-7Q.8-.8 6 0 .8.8 0 7-.8.8-6 0-.8-.8 0-7Z"/>
</defs>
<style>{BOLD_CSS}
text{{font-family:{FONT};font-weight:700}}
@media (prefers-reduced-motion:no-preference){{
  .shine{{animation:gleam 5s ease-in-out infinite;transform-origin:center;transform-box:fill-box}}
  @keyframes gleam{{0%,28%,100%{{transform:scale(.8);opacity:.65}}13%{{transform:scale(1.24);opacity:1}}}}
}}
</style>"""


def emblem(rank, icon):
    special = rank == "SECRET"
    mark = f'<g transform="translate(44 34)" stroke="{INK}" color="{INK}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" fill="none">{icon}</g>'
    if special:
        shape = f"""
  <g stroke="#DE652F" stroke-width="5" fill="none">
    <path d="M31 29H15Q16 53 39 55M81 29H97Q96 53 73 55"/>
  </g>
  <path fill="url(#gold)" d="M50 64h12l1 15 10 6H39l10-6Z"/>
  <path fill="url(#enamel)" d="M26 21H86L82 46Q78 70 56 71 34 70 30 46Z"/>
  <path d="M32 29l3 16q2 10 7 14" fill="none" stroke="#FFB27B" stroke-width="3.5" stroke-linecap="round"/>
  <rect x="23" y="17" width="66" height="7" rx="3.5" fill="url(#gold)"/>
  <circle cx="56" cy="46" r="16.5" fill="{CREAM}"/>{mark}
  <rect x="34" y="83" width="44" height="11" rx="3" fill="{INK}"/>
  <path d="M30 96h52" stroke="{CORAL}" stroke-width="4" stroke-linecap="round"/>
  <path d="M50 88.5h12" stroke="{CREAM}" stroke-width="2.5" stroke-linecap="round"/>"""
    else:
        shape = f"""
  <path d="M42 63 28 102 45 95 54 107 61 72M70 63 84 102 67 95 58 107 51 72" fill="url(#enamel)"/>
  <circle cx="56" cy="46" r="36" fill="url(#gold)"/>
  <circle cx="56" cy="46" r="31" fill="none" stroke="#AC5419" stroke-opacity=".6" stroke-width="1.5"/>
  <circle cx="56" cy="46" r="25" fill="{CREAM}"/>{mark}
  <path d="M25 70H87L83 79 87 88H25L29 79Z" fill="{INK}" stroke="#FFBD55" stroke-width="1.5" stroke-linejoin="round"/>
  <text x="56" y="84" text-anchor="middle" font-size="14" letter-spacing="1" fill="{CREAM}">{rank}</text>"""
    return shape + f"""
  <g fill="{CORAL if special else '#FFC871'}">
    <use href="#glint" x="13" y="66" class="shine"/>
    <use href="#glint" x="78" y="8" class="shine"/>
    <circle cx="22" cy="9" r="2"/><circle cx="99" cy="74" r="2"/>
  </g>"""


def card(title, icon, rank, value, mobile):
    light = rank == "SECRET"
    bg, fg, muted = (CREAM, INK, "#90401F") if light else (NAVY, CREAM, SOFT)
    accent = "#AF4522" if light else CORAL
    w, h = (140, 170) if mobile else (292, 136)
    tx, ty, size = (70, 125, 15) if mobile else (120, 65, 19)
    scale, dx, dy = (.85, 22.4, 9) if mobile else (.89, 10, 16)
    label = f"{title} — {value}" if light else f"{title} — {rank}, {value}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{label}">
<title>{label}</title>{DEFS}
<rect x="2" y="2" width="{w-4}" height="{h-6}" rx="16" fill="{bg}" stroke="{accent}" stroke-opacity=".44"/>
<g transform="translate({dx} {dy}) scale({scale})">{emblem(rank, icon)}</g>
<g fill="{fg}" text-anchor="{'middle' if mobile else 'start'}">
  <text x="{tx}" y="{ty}" font-size="{size}">{title}</text>
  <text x="{tx}" y="{ty + (22 if mobile else 25)}" font-size="{14 if mobile else 16}" fill="{muted}">{value}</text>
</g>
<path d="M{w-27} 26l10-10m-9 0h9v9" stroke="{accent}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
</svg>
"""


def generate():
    try:
        with urlopen(SOURCE, timeout=10) as response:
            scores = parse(response.read(512_001))
    except (OSError, HTTPException, ValueError, ET.ParseError) as exc:
        print("Skipping trophy refresh, keeping saved cards:", exc)
        return
    for key, slug, title, icon in CARDS:
        for mobile in (False, True):
            svg = card(title, icon, *scores[key], mobile)
            path = DEST / f"trophy-{slug}{'-m' if mobile else ''}.svg"
            path.write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    generate()

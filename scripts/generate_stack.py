"""Build the two stack layouts with the original Skill Icons artwork.

The source sheet is a snapshot of the profile's previous skillicons.dev image.
Icons by tandpfun/skill-icons (MIT), see icons/LICENSE.
Run from the repo root with python scripts/generate_stack.py.
"""
import xml.etree.ElementTree as ET
from pathlib import Path
from theme import SIZES, frame, CORAL, IVORY, SOFT

SOURCE = Path(__file__).parent / "icons" / "skill-icons.svg"
NAMES = [
    "JavaScript", "TypeScript", "C++", "Python", "React", "Next.js",
    "Tailwind CSS", "Node.js", "NestJS", "GraphQL", "PostgreSQL", "MongoDB",
    "Redis", "Docker", "AWS", "Cloudflare",
]
GROUPS = [
    ("Languages", ["JavaScript", "TypeScript", "Python", "C++"]),
    ("Web & APIs", ["React", "Next.js", "Tailwind CSS", "GraphQL"]),
    ("Backend", ["Node.js", "NestJS", "PostgreSQL", "MongoDB"]),
    ("Infrastructure", ["Docker", "AWS", "Cloudflare", "Redis"]),
]

ET.register_namespace("", "http://www.w3.org/2000/svg")
icons = {name: g[0] for name, g in zip(NAMES, ET.parse(SOURCE).getroot(), strict=True)}


def build(t, desktop):
    cols, pad, step, size = (4, 26, 44, 30) if desktop else (2, 18, 38, 26)
    col_width = (t["W"] - 2 * pad) / cols
    group_h = step * 4 + 50
    h = (len(GROUPS) // cols) * group_h + 8
    body = []
    for i, (title, skills) in enumerate(GROUPS):
        col, row = i % cols, i // cols
        x = pad + col_width * col + (12 if col else 0)
        top = row * group_h
        if col:
            body.append(f'<path d="M{x-24} {top+22}v{group_h-30}" stroke="{SOFT}" opacity=".13"/>')
        if row and not col:
            body.append(f'<path d="M{pad} {top+4}h{t["W"]-pad*2}" stroke="{SOFT}" opacity=".13"/>')
        body.append(f'<text x="{x}" y="{top+34}" fill="{CORAL}" font-size="{17 if desktop else 16}">{title.replace("&", "&amp;")}</text>')
        for j, name in enumerate(skills):
            y = top + 52 + j * step
            icon = icons[name]
            icon.attrib.update(x=str(x), y=str(y), width=str(size), height=str(size))
            body.append(ET.tostring(icon, encoding="unicode"))
            body.append(f'<text x="{x+size+11}" y="{y+size/2+5.5}" fill="{IVORY}" font-size="{16 if desktop else 15}" font-weight="600">{name}</text>')
    svg = frame(t, h, "Tech stack — " + ", ".join(NAMES), "".join(body))
    Path(f"assets/stack{t['suffix']}.svg").write_text(svg)


if __name__ == "__main__":
    for kind, tokens in SIZES.items():
        build(tokens, kind == "desktop")

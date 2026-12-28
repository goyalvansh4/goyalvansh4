#!/usr/bin/env python3
"""Generates the static README cards — selected-work cards, tech thought of the day and the contact buttons —
in desktop (file.svg) and mobile (file-m.svg) sizes, using the tokens in scripts/theme.py.
Usage: python scripts/generate_cards.py
"""
import datetime, html
from pathlib import Path
from zoneinfo import ZoneInfo
from theme import SIZES, frame, NAVY, CORAL, IVORY, SOFT, CREAM, INK, FONT, FONT_CSS, BOLD_CSS, MOTION_CSS

WORK = [
    ("fairshare", "FairShare", "Split group expenses and see who owes what.",
     '<path d="M20 12a8 8 0 1 1-8-8v8z"/><path d="M15 2v7h7a8 8 0 0 0-7-7Z"/>'),
    ("dsa-real-world", "DSA Real World", "Commit LeetCode and GFG solutions in one click.",
     '<circle cx="6" cy="5" r="2.5"/><circle cx="6" cy="19" r="2.5"/>'
     '<circle cx="18" cy="5" r="2.5"/><path d="M6 7.5v9M18 7.5c0 7-12 2-12 9"/>'),
    ("recap", "Recap / StoryCode", "Learn programming through short stories.",
     '<path d="M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14"/>'
     '<path d="M5 9l4 1m-4 3 4 1m6-4 4-1m-4 5 4-1"/>'),
]

THOUGHTS = [
    "Ship it. Then make it better.",
    "Done and deployed beats perfect and pending.",
    "Simple scales. Clever breaks at 3 AM.",
    "Every bug is a lesson the code wanted to teach.",
    "Logs are love letters to your future self.",
    "Good naming is half the documentation.",
    "If you do it twice, script it.",
    "Read the error message. Then read it again.",
    "Systems fail. Great engineers plan for it.",
    "Small commits. Big progress.",
    "Tests are the net that lets you move fast.",
    "The best feature is the one users actually use.",
    "Premature optimization is a beautiful trap.",
    "Build. Break. Ship. Restart.",
]


def wrap(text, n):
    lines, cur = [], ""
    for w in text.split():
        if cur and len(cur) + 1 + len(w) > n:
            lines.append(cur); cur = w
        else:
            cur = f"{cur} {w}".strip()
    return lines + [cur]


def project(t, desk, slug, name, desc, icon):
    """A single link target for the icon, project summary and open affordance."""
    x0, x1 = t["X0"], t["X1"]
    h, size, gap = (108, 60, 20) if desk else (112, 46, 13)
    cx, cy = x0 + size / 2, h / 2
    tx = x0 + size + gap
    lines = wrap(desc, 60 if desk else 27)
    title_y = 50 if desk else 37
    title_size, body_size = (22, 16) if desk else (19, 15)
    inner = (
        f'<rect x="{x0}" y="{cy-size/2}" width="{size}" height="{size}" rx="{size/3}" fill="{CREAM}"/>'
        f'<g transform="translate({cx} {cy}) scale({size/46}) translate(-12 -12)" fill="none" '
        f'stroke="{INK}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">{icon}</g>'
        f'<text x="{tx}" y="{title_y}" font-size="{title_size}" fill="{IVORY}">{html.escape(name)}</text>'
    )
    for i, line in enumerate(lines):
        y = title_y + 26 + i * 21
        inner += (f'<text x="{tx}" y="{y}" font-size="{body_size}" font-weight="600" '
                  f'fill="{SOFT}">{html.escape(line)}</text>')
    if desk:
        inner += (f'<rect x="{x1-155}" y="{cy-21}" width="155" height="42" rx="21" fill="{CORAL}"/>'
                  f'<text x="{x1-46}" y="{cy+5}" font-size="15" fill="{NAVY}" text-anchor="end">View project</text>')
    inner += (f'<g transform="translate({x1-(25 if desk else 12)} {cy if desk else 30})" stroke="{NAVY if desk else CORAL}" stroke-width="2.3" '
              'fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="M-7 7 7-7M-6-7H7V6"/></g>')
    Path(f"assets/work-{slug}{t['suffix']}.svg").write_text(
        frame(t, h, f"{name} — {desc}", inner, stroke_opacity=".33"))


def date_chip(x, base, L, label):
    fs = L - 1; h = fs * 1.9; w = sum(0.3 if c in " ·:" else 0.62 for c in label) * fs + len(label) * 1.2 + fs * 1.6; y = base - fs * 0.36 - h / 2
    return (f'<rect x="{x:.0f}" y="{y:.1f}" width="{w:.0f}" height="{h:.0f}" rx="{h/2:.0f}" fill="{INK}" fill-opacity=".06" '
            f'stroke="{INK}" stroke-opacity=".28"/>'
            f'<text x="{x+w/2:.0f}" y="{base-0.5:.1f}" font-size="{fs}" letter-spacing="1.2" fill="{INK}" text-anchor="middle">{label}</text>')


# India time: the card flips right after 11:59 PM IST (the workflow runs at 00:00 IST = 18:30 UTC)
now = datetime.datetime.now(ZoneInfo("Asia/Kolkata")); today = now.date()
def stamp(desk):
    """Date + time of this update in IST, e.g. "19 NOV 2026 · 12:00 AM IST" (shorter on mobile)."""
    t = now.strftime("%I:%M %p").lstrip("0")
    return (now.strftime("%d %b %Y") + f" · {t} IST" if desk else now.strftime("%d %b") + f" · {t}").upper()


thought = THOUGHTS[today.toordinal() % len(THOUGHTS)]

for kind, t in SIZES.items():
    X0, X1, L, B, T, P, W = t["X0"], t["X1"], t["LABEL"], t["BODY"], t["TITLE"], t["PAD"], t["W"]
    desk = kind == "desktop"

    for item in WORK:
        project(t, desk, *item)

    # ---- tech thought of the day: cream card styled like the hero banner (rotates daily via the workflow) ----
    lines = wrap(thought, 52 if desk else 26)
    cr = 100 if desk else 56; ccx, ccy = W - (50 if desk else 24), -40 if desk else -30
    deco = (f'<g clip-path="url(#card)"><circle cx="{ccx}" cy="{ccy}" r="{cr}" fill="{CORAL}"/>'
            f'<circle cx="{ccx}" cy="{ccy}" r="{cr*1.45:.0f}" fill="none" stroke="{CORAL}" stroke-opacity=".55" stroke-width="1.5"/></g>')
    yl = P + L; fs = L / 13
    flag = (f'<path transform="translate({X0},{yl-L*0.95:.0f}) scale({fs:.2f})" d="M1 0v16M1 1h11l-3 4 3 4H1" '
            f'fill="#994023" stroke="#994023" stroke-width="2" stroke-linejoin="round"/>')
    inner = deco + flag + (
        f'<text x="{X0+L*1.6:.0f}" y="{yl}" font-size="{L}" letter-spacing="1.5" fill="#994023">TECH THOUGHT</text>'
        # date chip sits right after the label, clear of the coral corner decoration
        + date_chip(X0 + L*1.6 + L*10.6, yl, L, stamp(desk)))
    qs = round(T * 1.2); yq = yl + 16 + qs
    inner += "".join(f'<text x="{X0}" y="{yq+j*qs*1.3:.0f}" font-size="{qs}" fill="{INK}">{html.escape(l)}</text>' for j, l in enumerate(lines))
    ph = t["HEAD"] * 2.6; pw = t["HEAD"] * 13.5; py = yq + (len(lines) - 1) * qs * 1.3 + 18
    inner += (f'<text x="{X0}" y="{py+ph/2+L*0.36:.0f}" font-size="{L}" letter-spacing="1.5" fill="#994023">— THE HUSTLER</text>'
              f'<rect x="{X1-pw:.0f}" y="{py:.0f}" width="{pw:.0f}" height="{ph:.0f}" rx="{ph/2:.0f}" fill="{CORAL}"/>'
              f'<text x="{X1-pw/2:.0f}" y="{py+ph/2+t["HEAD"]*0.36:.0f}" font-size="{t["HEAD"]}" letter-spacing="1.5" fill="{INK}" text-anchor="middle">FOLLOW FOR MORE</text>')
    h = round(py + ph + P)
    open(f"assets/thought{t['suffix']}.svg", "w").write(
        frame(t, h, f"Tech thought: {thought} — The Hustler. Follow for more.", inner,
              fill=CREAM, stroke=INK, stroke_opacity="1"))

# ---- contact buttons (icon + label centred; widths measured for Poppins Bold 14px, letter-spacing .8) ----
ICONS = {
    "portfolio": '<circle cx="12" cy="12" r="10"/><ellipse cx="12" cy="12" rx="4.2" ry="10"/><path d="M2 12h20"/>',
    "linkedin": '<rect x="2" y="2" width="20" height="20" rx="4"/><path d="M7.5 10.5v6M7.5 7.6v.1M11.5 16.5v-6M11.5 13c0-1.7 1.2-2.5 2.5-2.5s2.5.8 2.5 2.5v3.5"/>',
    "email": '<rect x="2" y="4" width="20" height="16" rx="3"/><path d="m3 7 9 6.5L21 7"/>',
}
# The README scales each link to 31% of its container. Use a shorter viewBox
# on phones so the icons and labels remain readable without wrapping links.
BUTTONS = [("portfolio", "Portfolio", 67), ("linkedin", "LinkedIn", 64), ("email", "Email", 42)]
for name, label, label_width in BUTTONS:
    primary = name == "portfolio"
    fg = NAVY if primary else CORAL
    tc = NAVY if primary else IVORY
    for kind, t in SIZES.items():
        desk = kind == "desktop"
        w, h, icon, gap, fs = (244, 60, 24, 10, 17) if desk else (116, 52, 19, 6, 15)
        x = round((w - icon - gap - label_width * fs / 15) / 2)
        Path(f"assets/btn-{name}{t['suffix']}.svg").write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{label}">
<title>{label}</title>
<style>{FONT_CSS}
{MOTION_CSS}
text{{font-family:{FONT};font-weight:700;font-size:{fs}px}}
</style>
<g class="in">
<rect x="3" y="4" width="{w-6}" height="{h-8}" rx="{(h-8)/2}" fill="{CORAL if primary else NAVY}" stroke="{CORAL}" stroke-width="2"/>
<g transform="translate({x} {(h-icon)/2}) scale({icon/24})" fill="none" stroke="{fg}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</g>
<text x="{x+icon+gap}" y="{h/2+fs*.35}" fill="{tc}">{label}</text>
</g></svg>''')

# Contiguous links behave as a single nav bar without relying on styles in the README.
NAV = [
    ("Work", '<rect x="2" y="7" width="20" height="14" rx="3"/><path d="M8 7V4q0-1 1-1h6q1 0 1 1v3M2 12q10 4 20 0M12 13v3"/>'),
    ("Stack", '<path d="M2 7l10-5 10 5-10 5ZM2 12l10 5 10-5M2 17l10 5 10-5"/>'),
    ("Stats", '<path d="M3 3v18h18M8 16v-4m5 4V5m5 11V9"/>'),
    ("Trophies", '<path d="M6 3h12v5a6 6 0 0 1-12 0zM6 5H2q0 6 5 6m11-6h4q0 6-5 6M12 14v6m-5 1h10"/>'),
    ("Contact", '<path d="M3 18V6a3 3 0 0 1 3-3h12a3 3 0 0 1 3 3v10a3 3 0 0 1-3 3H9l-6 3zM8 9h8m-8 5h5"/>'),
]


def shortcut(i, label, symbol, desktop):
    w, h, fs = (176, 56, 16) if desktop else (88, 78, 16)
    icon = 21 if desktop else 26
    if desktop:
        x = round((w - icon - 10 - len(label)*9) / 2)
        y, tx, ty, align = (h-icon)/2, x+icon+10, 34, "start"
    else:
        x, y, tx, ty, align = (w-icon)/2, 12, w/2, 61, "middle"
    # Only the two outer ends have rounded corners.
    left = 0 if i == 0 else -16
    right = w if i == len(NAV)-1 else w+16
    divider = f'<path d="M.5 {h*.25}v{h*.5}" stroke="{IVORY}" opacity=".18"/>' if i else ""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<title>{label}</title>
<style>{BOLD_CSS}text{{font-family:{FONT};font-weight:700}}</style>
<rect x="{left}" width="{right-left}" height="{h}" rx="15" fill="{NAVY}"/>
{divider}
<g transform="translate({x} {y}) scale({icon/24})" fill="none" stroke="{CORAL}" stroke-linecap="round" stroke-linejoin="round" stroke-width="2">{symbol}</g>
<text x="{tx}" y="{ty}" text-anchor="{align}" font-size="{fs}" fill="{CREAM}">{label}</text>
</svg>'''


for i, (label, symbol) in enumerate(NAV):
    for kind, t in SIZES.items():
        path = Path(f"assets/nav-{label.lower()}{t['suffix']}.svg")
        path.write_text(shortcut(i, label, symbol, kind == "desktop"))

print("cards written; thought:", thought)


# The scheduled workflow already runs this script and commits profile/*.svg.
if __name__ == "__main__":
    from generate_trophies import generate
    generate()

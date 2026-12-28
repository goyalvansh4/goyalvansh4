"""Build the two About cards. Run once after changing the profile fields.
Requires the qrcode package. Usage: python scripts/generate_id_card.py
"""
import base64
from html import escape
from pathlib import Path

import qrcode

from theme import CORAL, IVORY, NAVY, SIZES, frame

ASSETS = Path(__file__).resolve().parent.parent / "assets"
PORTFOLIO = "https://aboutvansh.vercel.app"
FIELDS = [
    ("Name", "Vansh Gupta"),
    ("Designation", "SDE"),
    ("Engineering Focus", "Backend Systems & API Design"),
    ("Location", "Saharanpur, India"),
]


def portfolio_code(x, y, size):
    qr = qrcode.QRCode(border=4, error_correction=qrcode.constants.ERROR_CORRECT_M)
    qr.add_data(PORTFOLIO)
    cells = qr.get_matrix()
    path = "".join(f"M{col} {row}h1v1h-1z" for row, line in enumerate(cells)
                   for col, dark in enumerate(line) if dark)
    return (f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="{size*.08}" fill="{IVORY}"/>'
            f'<path transform="translate({x} {y}) scale({size/len(cells)})" d="{path}" '
            f'fill="{NAVY}" shape-rendering="crispEdges"/>')


def portrait(cx, cy, r):
    mascot = base64.b64encode((ASSETS / "vansh-mascot.png").read_bytes()).decode("ascii")
    diameter = r * 2
    return f"""
<defs><clipPath id="portrait"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath></defs>
<circle cx="{cx}" cy="{cy}" r="{r}" fill="{IVORY}"/>
<image x="{cx-r*1.16}" y="{cy-r*.95}" width="{diameter*1.18}" height="{diameter*.9}" preserveAspectRatio="xMidYMid meet"
       clip-path="url(#portrait)" href="data:image/png;base64,{mascot}"/>
<circle cx="{cx}" cy="{cy}" r="{r}" stroke="{CORAL}" stroke-width="{r*.06}" fill="none"/>"""


def render(kind):
    phone = kind == "mobile"
    t = dict(SIZES[kind], GAP=0)
    if phone:
        t.update(HEAD=11, X0=17, X1=383)
        h, x, anchor = 470, 200, "middle"
        picture = portrait(200, 137, 74)
        sizes = (10.5, 20, 15)
        baselines = [(242, 265), (297, 318), (349, 370), (404, 425)]
        qr_x, qr_y, side = 305, 378, 84
    else:
        t.update(HDR=52, HEAD=12, PILL=(92, 12))
        h, x, anchor = 318, 255, "start"
        picture = portrait(122, 184, 103)
        sizes = (12, 29, 20)
        baselines = [(82, 114), (144, 169), (204, 229), (264, 289)]
        qr_x, qr_y, side = 640, 76, 190
    label_size, name_size, value_size = sizes
    body = [picture]
    for i, ((label, value), (top, bottom)) in enumerate(zip(FIELDS, baselines)):
        body.append(f'<text x="{x}" y="{top}" text-anchor="{anchor}" font-size="{label_size}" '
                    f'letter-spacing="1.4" fill="{CORAL}">{escape(label.upper())}</text>')
        body.append(f'<text x="{x}" y="{bottom}" text-anchor="{anchor}" '
                    f'font-size="{value_size if i else name_size}" font-weight="{600 if i else 700}" '
                    f'fill="{IVORY}">{escape(value if i else value.upper())}</text>')
    body.append(portfolio_code(qr_x, qr_y, side))
    if not phone:
        body.append(f'<text x="{qr_x+side/2}" y="286" font-size="12" letter-spacing="1.4" '
                    f'text-anchor="middle" fill="{CORAL}">SCAN FOR PORTFOLIO</text>')
    title = " · ".join(value for _, value in FIELDS)
    return frame(t, h, title, "".join(body), header=("DEVELOPER ID", "THE HUSTLER"))


if __name__ == "__main__":
    for kind, filename in (("desktop", "id-card.svg"), ("mobile", "id-card-mobile.svg")):
        (ASSETS / filename).write_text(render(kind), encoding="utf-8")

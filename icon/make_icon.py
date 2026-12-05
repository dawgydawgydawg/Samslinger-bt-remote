#!/usr/bin/env python3
"""Samslinger app icon, drawn from primitives.

One description of the icon produces: SVG (for previews and the store icon)
and Android VectorDrawable XML (for the app). Run with the project venv:

    python icon/make_icon.py                    # preview sheet of all variants
    python icon/make_icon.py --emit NAME REPO   # app resources + store images

Needs cairosvg, fonttools and pillow.

Lettering uses Montserrat ExtraBold outlines (SIL Open Font License).
"""
import io
import math
import os
import sys

import cairosvg
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
FONT = "/usr/share/fonts/julietaula-montserrat-fonts/Montserrat-ExtraBold.otf"

# name: (centre colour, edge colour)
VARIANTS = {
    "A-sunset": ("#FFC766", "#EE4E1B"),
    "B-teal": ("#7CEBD8", "#0A8780"),
    "C-purple": ("#CDBBFF", "#5A2AD4"),
}

C = 54.0  # centre of the 108 x 108 adaptive-icon canvas
TILT = -20.0

# Remote body (before tilting)
BX, BY, BW, BH = 21.0, 41.0, 66.0, 26.0
BR = BH / 2

WHITE = "#F4F5F7"
# Buttons are a faint lightening of the body so the lettering stands out.
BTN = 0.07
GLYPH = "#7E828C"
POWER = "#9A433D"  # muted red, close to the button colour


def f(v):
    return ("%.3f" % v).rstrip("0").rstrip(".")


def circle(cx, cy, r):
    return (f"M{f(cx - r)},{f(cy)}a{f(r)},{f(r)} 0 1,0 {f(2 * r)},0"
            f"a{f(r)},{f(r)} 0 1,0 {f(-2 * r)},0Z")


def rrect(x, y, w, h, r):
    return (f"M{f(x + r)},{f(y)}h{f(w - 2 * r)}a{f(r)},{f(r)} 0 0,1 {f(r)},{f(r)}"
            f"v{f(h - 2 * r)}a{f(r)},{f(r)} 0 0,1 {f(-r)},{f(r)}h{f(-(w - 2 * r))}"
            f"a{f(r)},{f(r)} 0 0,1 {f(-r)},{f(-r)}v{f(-(h - 2 * r))}"
            f"a{f(r)},{f(r)} 0 0,1 {f(r)},{f(-r)}Z")


def poly(pts):
    return "M" + "L".join(f"{f(x)},{f(y)}" for x, y in pts) + "Z"


def text_path(text, x0, x1, cy):
    """Outline `text`, fitted to the width x0..x1 and centred on cy."""
    font = TTFont(FONT)
    gs = font.getGlyphSet()
    cmap = font.getBestCmap()
    cap = font["OS/2"].sCapHeight
    tracking = 30
    names = [cmap[ord(ch)] for ch in text]
    width = sum(gs[n].width for n in names) + tracking * (len(names) - 1)
    s = (x1 - x0) / width
    base = cy + cap * s / 2
    out, x = [], 0
    for n in names:
        pen = SVGPathPen(gs, ntos=lambda v: f(v))
        gs[n].draw(TransformPen(pen, (s, 0, 0, -s, x0 + x * s, base)))
        out.append(pen.getCommands())
        x += gs[n].width + tracking
    return "".join(out), cap * s


def remote():
    """Layers of the tilted remote: (path, fill, stroke, stroke_width, alpha)."""
    L = []
    # the body sits flat on the backdrop, with no drop shadow
    L.append((rrect(BX, BY, BW, BH, BR), "BODY", None, 0, 1))
    L.append((rrect(BX + 0.9, BY + 0.9, BW - 1.8, BH - 1.8, BR - 0.9),
              None, "#FFFFFF", 0.5, 0.10))

    # D-pad
    dx, dy, dr = 33.6, C, 8.4
    L.append((circle(dx, dy, dr), "#FFFFFF", None, 0, BTN))
    for a in (45, 135, 225, 315):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        L.append((f"M{f(dx + 3.2 * ca)},{f(dy + 3.2 * sa)}L{f(dx + dr * ca)},{f(dy + dr * sa)}",
                  None, "#15161A", 0.5, 1))
    for a in (0, 90, 180, 270):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        tip, back, half = 6.7, 4.8, 1.35
        L.append((poly([(dx + tip * ca, dy + tip * sa),
                        (dx + back * ca - half * sa, dy + back * sa + half * ca),
                        (dx + back * ca + half * sa, dy + back * sa - half * ca)]),
                  GLYPH, None, 0, 1))
    L.append((circle(dx, dy, 3.2), "#000000", None, 0, 0.35))
    L.append((circle(dx, dy, 0.95), GLYPH, None, 0, 1))

    # lettering
    d, _ = text_path("SAM", 44.4, 71.8, C)
    L.append((d, WHITE, None, 0, 1))

    # buttons, 2 x 2. Their symbols are turned a quarter turn so they read
    # upright when the remote is held upright (power end at the top).
    r = 2.5
    xs, ys = (76.0, 81.8), (C - 3.7, C + 3.7)
    # play / pause
    cx, cy = xs[0], ys[0]
    L.append((circle(cx, cy, r), "#FFFFFF", None, 0, BTN))
    L.append((poly([(cx - 1.6, cy - 1.15), (cx - 1.6, cy + 1.15), (cx - 0.15, cy)])
              + rrect(cx + 0.3, cy - 1.15, 0.5, 2.3, 0.1)
              + rrect(cx + 1.1, cy - 1.15, 0.5, 2.3, 0.1), GLYPH, None, 0, 1, (90, cx, cy)))
    # power
    cx, cy = xs[1], ys[0]
    L.append((circle(cx, cy, r), "#FFFFFF", None, 0, BTN))
    pr, g = 1.2, math.radians(38)
    L.append((f"M{f(cx + pr * math.sin(g))},{f(cy - pr * math.cos(g))}"
              f"A{f(pr)},{f(pr)} 0 1,1 {f(cx - pr * math.sin(g))},{f(cy - pr * math.cos(g))}"
              f"M{f(cx)},{f(cy - 1.6)}V{f(cy - 0.25)}", None, POWER, 0.55, 1, (90, cx, cy)))
    # minus
    cx, cy = xs[0], ys[1]
    L.append((circle(cx, cy, r), "#FFFFFF", None, 0, BTN))
    L.append((rrect(cx - 1.35, cy - 0.28, 2.7, 0.56, 0.1), GLYPH, None, 0, 1, (90, cx, cy)))
    # plus
    cx, cy = xs[1], ys[1]
    L.append((circle(cx, cy, r), "#FFFFFF", None, 0, BTN))
    L.append((rrect(cx - 1.35, cy - 0.28, 2.7, 0.56, 0.1)
              + rrect(cx - 0.28, cy - 1.35, 0.56, 2.7, 0.1), GLYPH, None, 0, 1))
    return L


def svg(variant, viewbox="0 0 108 108", background=True):
    light, dark = VARIANTS[variant]
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{viewbox}">',
             "<defs>",
             f'<radialGradient id="bg" gradientUnits="userSpaceOnUse" cx="50" cy="44" r="52">'
             f'<stop offset="0" stop-color="{light}"/><stop offset="1" stop-color="{dark}"/>'
             "</radialGradient>",
             f'<linearGradient id="body" gradientUnits="userSpaceOnUse" x1="0" y1="{f(BY)}" x2="0" y2="{f(BY + BH)}">'
             '<stop offset="0" stop-color="#34373F"/><stop offset="0.55" stop-color="#17181C"/>'
             '<stop offset="1" stop-color="#0B0C0E"/></linearGradient>',
             "</defs>"]
    if background:
        parts.append('<rect width="108" height="108" fill="url(#bg)"/>')
    parts.append(f'<g transform="rotate({f(TILT)} {f(C)} {f(C)})">')
    for d, fill, stroke, sw, alpha, *rot in remote():
        a = f'd="{d}"'
        if rot:
            a += f' transform="rotate({f(rot[0][0])} {f(rot[0][1])} {f(rot[0][2])})"'
        a += f' fill="{"url(#body)" if fill == "BODY" else fill}"' if fill else ' fill="none"'
        if stroke:
            a += f' stroke="{stroke}" stroke-width="{f(sw)}" stroke-linecap="round"'
        if alpha != 1:
            a += f' opacity="{alpha}"'
        parts.append(f"<path {a}/>")
    parts.append("</g></svg>")
    return "\n".join(parts)


def render(svg_text, px):
    png = cairosvg.svg2png(bytestring=svg_text.encode(), output_width=px, output_height=px)
    return Image.open(io.BytesIO(png)).convert("RGBA")


def masked(img, shape):
    n = img.size[0] * 4
    m = Image.new("L", (n, n), 0)
    d = ImageDraw.Draw(m)
    if shape == "circle":
        d.ellipse((0, 0, n - 1, n - 1), fill=255)
    else:
        d.rounded_rectangle((0, 0, n - 1, n - 1), radius=int(n * 0.24), fill=255)
    out = img.copy()
    out.putalpha(m.resize(img.size, Image.LANCZOS))
    return out


def preview():
    os.makedirs(OUT, exist_ok=True)
    big, small, pad, label_h = 300, 72, 28, 44
    cols = 2 * big + 2 * small + 5 * pad
    rows = len(VARIANTS) * (big + label_h + pad) + pad
    sheet = Image.new("RGBA", (cols, rows), "#ECEDEF")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.truetype(FONT, 24)
    y = pad
    for name in VARIANTS:
        # launchers show the middle 72 of the 108 canvas
        s = svg(name, viewbox="18 18 72 72")
        with open(os.path.join(OUT, f"{name}.svg"), "w") as fh:
            fh.write(svg(name))
        draw.text((pad, y), name, fill="#1B1C1F", font=font)
        yy = y + label_h
        hi = render(s, big)
        lo = render(s, small)
        sheet.alpha_composite(masked(hi, "circle"), (pad, yy))
        sheet.alpha_composite(masked(hi, "squircle"), (2 * pad + big, yy))
        x = 3 * pad + 2 * big
        # phone-size samples on a dark and a light home screen
        draw.rounded_rectangle((x - 10, yy, x + small + 10, yy + big), radius=14, fill="#15171C")
        draw.rounded_rectangle((x + small + pad - 10, yy, x + 2 * small + pad + 10, yy + big),
                               radius=14, fill="#FFFFFF")
        sheet.alpha_composite(masked(lo, "circle"), (x, yy + 40))
        sheet.alpha_composite(masked(lo, "squircle"), (x, yy + 180))
        sheet.alpha_composite(masked(lo, "circle"), (x + small + pad, yy + 40))
        sheet.alpha_composite(masked(lo, "squircle"), (x + small + pad, yy + 180))
        y += big + label_h + pad
    path = os.path.join(OUT, "preview.png")
    sheet.convert("RGB").save(path)
    print(path)


# ---------------------------------------------------------------- Android

NS = 'xmlns:android="http://schemas.android.com/apk/res/android"'
NS_AAPT = 'xmlns:aapt="http://schemas.android.com/aapt"'
SPLASH_BG = {"A-sunset": "#F47A2E", "B-teal": "#2FB5A6", "C-purple": "#7A4AE3"}


def argb(colour):
    return "#FF" + colour.lstrip("#").upper()


def vd_open(size_dp, viewport=108):
    return (f'<vector {NS}\n    {NS_AAPT}\n    android:width="{size_dp}dp"\n'
            f'    android:height="{size_dp}dp"\n    android:viewportWidth="{viewport}"\n'
            f'    android:viewportHeight="{viewport}">')


def vd_foreground(size_dp=108):
    """The full-colour remote, tilted, on a transparent 108 canvas."""
    o = [vd_open(size_dp),
         f'    <group android:pivotX="{f(C)}" android:pivotY="{f(C)}" android:rotation="{f(TILT)}">']
    for d, fill, stroke, sw, alpha, *rot in remote():
        pad = "        "
        if rot:
            o.append(f'{pad}<group android:pivotX="{f(rot[0][1])}" android:pivotY="{f(rot[0][2])}"'
                     f' android:rotation="{f(rot[0][0])}">')
            pad += "    "
        if fill == "BODY":
            o += [f'{pad}<path android:pathData="{d}">',
                  f'{pad}    <aapt:attr name="android:fillColor">',
                  f'{pad}        <gradient android:type="linear" android:startX="0" android:startY="{f(BY)}"'
                  f' android:endX="0" android:endY="{f(BY + BH)}">',
                  f'{pad}            <item android:offset="0" android:color="#FF34373F"/>',
                  f'{pad}            <item android:offset="0.55" android:color="#FF17181C"/>',
                  f'{pad}            <item android:offset="1" android:color="#FF0B0C0E"/>',
                  f'{pad}        </gradient>',
                  f'{pad}    </aapt:attr>',
                  f'{pad}</path>']
        elif fill:
            extra = f' android:fillAlpha="{alpha}"' if alpha != 1 else ""
            o.append(f'{pad}<path android:fillColor="{argb(fill)}"{extra}\n{pad}    android:pathData="{d}"/>')
        else:
            extra = f' android:strokeAlpha="{alpha}"' if alpha != 1 else ""
            o.append(f'{pad}<path android:strokeColor="{argb(stroke)}" android:strokeWidth="{f(sw)}"'
                     f' android:strokeLineCap="round"{extra}\n{pad}    android:pathData="{d}"/>')
        if rot:
            o.append("        </group>")
    o += ["    </group>", "</vector>", ""]
    return "\n".join(o)


def vd_background(variant):
    light, dark = VARIANTS[variant]
    return "\n".join([
        vd_open(108),
        '    <path android:pathData="M0,0h108v108h-108z">',
        '        <aapt:attr name="android:fillColor">',
        '            <gradient android:type="radial" android:centerX="50" android:centerY="44"'
        ' android:gradientRadius="52">',
        f'                <item android:offset="0" android:color="{argb(light)}"/>',
        f'                <item android:offset="1" android:color="{argb(dark)}"/>',
        '            </gradient>',
        '        </aapt:attr>',
        '    </path>',
        '</vector>', ''])


def silhouette(letters):
    """One-colour remote: the body with the D-pad, buttons (and lettering) cut out."""
    d = rrect(BX, BY, BW, BH, BR) + circle(33.6, C, 8.4) + circle(33.6, C, 3.2)
    if letters:
        d += text_path("SAM", 44.4, 71.8, C)[0]
    for x in (76.0, 81.8):
        for y in (C - 3.7, C + 3.7):
            d += circle(x, y, 2.5)
    return d


def vd_monochrome():
    return "\n".join([
        vd_open(108),
        f'    <group android:pivotX="{f(C)}" android:pivotY="{f(C)}" android:rotation="{f(TILT)}">',
        f'        <path android:fillColor="#FFFFFFFF" android:fillType="evenOdd"\n'
        f'            android:pathData="{silhouette(True)}"/>',
        '    </group>', '</vector>', ''])


def vd_notification():
    # the middle 72 of the 108 canvas, scaled down to a 24dp status-bar icon
    return "\n".join([
        vd_open(24, viewport=24),
        '    <group android:scaleX="0.33333" android:scaleY="0.33333"'
        ' android:translateX="-6" android:translateY="-6">',
        f'        <group android:pivotX="{f(C)}" android:pivotY="{f(C)}" android:rotation="{f(TILT)}">',
        f'            <path android:fillColor="#FFFFFFFF" android:fillType="evenOdd"\n'
        f'                android:pathData="{silhouette(False)}"/>',
        '        </group>', '    </group>', '</vector>', ''])


ADAPTIVE = f"""<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon {NS}>
    <background android:drawable="@drawable/ic_launcher_background"/>
    <foreground android:drawable="@drawable/ic_launcher_foreground"/>
    <monochrome android:drawable="@drawable/ic_launcher_monochrome"/>
</adaptive-icon>
"""


def emit(variant, repo):
    """Write the app resources and store images for one variant into the repo."""
    def write(rel, text):
        path = os.path.join(repo, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as fh:
            fh.write(text)
        print("wrote", rel)

    write("res/drawable/ic_launcher_foreground.xml", vd_foreground(108))
    write("res/drawable/ic_splash_screen.xml", vd_foreground(288))
    write("res/drawable/ic_launcher_background.xml", vd_background(variant))
    write("res/drawable/ic_launcher_monochrome.xml", vd_monochrome())
    write("res/drawable/notification_icon.xml", vd_notification())
    write("res/mipmap-anydpi-v26/ic_launcher.xml", ADAPTIVE)
    write("res/mipmap-anydpi-v26/ic_launcher_round.xml", ADAPTIVE)
    write("icon/samslinger.svg", svg(variant) + "\n")

    images = os.path.join(repo, "fastlane/metadata/android/en-US/images")
    # store icon: the round version
    masked(render(svg(variant, viewbox="18 18 72 72"), 512), "circle").save(
        os.path.join(images, "icon.png"), optimize=True)
    # feature graphic: the remote on the same backdrop, 1024 x 500
    light, dark = VARIANTS[variant]
    bg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 500"><defs>'
          '<radialGradient id="g" gradientUnits="userSpaceOnUse" cx="470" cy="190" r="640">'
          f'<stop offset="0" stop-color="{light}"/><stop offset="1" stop-color="{dark}"/>'
          '</radialGradient></defs><rect width="1024" height="500" fill="url(#g)"/></svg>')
    png = cairosvg.svg2png(bytestring=bg.encode(), output_width=1024, output_height=500)
    feature = Image.open(io.BytesIO(png)).convert("RGBA")
    art = render(svg(variant, viewbox="18 18 72 72", background=False), 460)
    feature.alpha_composite(art, ((1024 - 460) // 2, (500 - 460) // 2))
    feature.convert("RGB").save(os.path.join(images, "featureGraphic.png"), optimize=True)
    print("wrote store icon and feature graphic; splash colour", SPLASH_BG[variant])


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--emit":
        emit(sys.argv[2], sys.argv[3])
    else:
        preview()

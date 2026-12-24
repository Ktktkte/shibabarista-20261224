#!/usr/bin/env python3
"""One Perfect Rosetta - a focused Shiba Inu barista pouring latte art.

Procedural illustration drawn with Pillow at 4x supersample, downscaled
to exactly 1024x1024 and written to $MAKEFUN_OUTPUT_DIR/entry.png.
"""
import math
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

S = 4                      # supersample factor
W = H = 1024 * S


def C(hexstr, a=255):
    h = hexstr.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def lerp(c1, c2, t):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(4))


def sc(box):
    return [v * S for v in box]


def pts(seq):
    return [(x * S, y * S) for x, y in seq]


def vgrad(img, top, bottom, y0=0, y1=1024):
    d = ImageDraw.Draw(img)
    for y in range(int(y0 * S), int(y1 * S)):
        t = (y / S - y0) / max(1, (y1 - y0))
        d.line([(0, y), (W, y)], fill=lerp(C(top), C(bottom), t))


def glow(img, cx, cy, r, color, alpha=90):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse(sc([cx - r, cy - r, cx + r, cy + r]), fill=C(color, alpha))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(60 * S // 4)))


def shadow(img, cx, cy, rx, ry, alpha=90, blur=18):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse(sc([cx - rx, cy - ry, cx + rx, cy + ry]), fill=(60, 30, 10, alpha))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(blur * S // 4)))


def bez(p0, p1, p2, n=40):
    out = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        out.append((x, y))
    return out


def thick_line(d, seq, fill, width):
    d.line(pts(seq), fill=fill, width=int(width * S), joint="curve")
    for x, y in (seq[0], seq[-1]):
        r = width / 2
        d.ellipse(sc([x - r, y - r, x + r, y + r]), fill=fill)


def background(img):
    vgrad(img, "#f9e7c8", "#eebd85", 0, 790)
    d = ImageDraw.Draw(img)
    # arched window, right background, morning light
    d.rounded_rectangle(sc([700, 70, 960, 560]), radius=130 * S, fill=C("#fff3d6"))
    d.rounded_rectangle(sc([722, 92, 938, 538]), radius=112 * S, fill=C("#ffe9b8"))
    d.ellipse(sc([760, 130, 880, 250]), fill=C("#fff8e2"))          # sun disc
    for x in (790, 830, 870):                                       # distant rooftops
        d.polygon(pts([(x - 34, 538), (x, 452), (x + 34, 538)]), fill=C("#f2c98d"))
    d.line(pts([(830, 92), (830, 538)]), fill=C("#d99a55"), width=10 * S)
    d.line(pts([(722, 330), (938, 330)]), fill=C("#d99a55"), width=10 * S)
    d.rounded_rectangle(sc([700, 70, 960, 560]), radius=130 * S,
                        outline=C("#b97a3e"), width=12 * S)
    glow(img, 830, 300, 300, "#ffd98a", 70)
    d = ImageDraw.Draw(img)
    # shelf with cups and jars, left
    d.rectangle(sc([40, 250, 330, 268]), fill=C("#8a5a33"))
    for i, (x, col) in enumerate([(70, "#c96f4a"), (130, "#4f7d74"), (190, "#e3b34c")]):
        d.rounded_rectangle(sc([x, 196, x + 44, 250]), radius=8 * S, fill=C(col))
        d.arc(sc([x + 36, 208, x + 62, 240]), -70, 70, fill=C(col), width=7 * S)
    d.rounded_rectangle(sc([258, 172, 312, 250]), radius=10 * S, fill=C("#a4713f"))
    d.rectangle(sc([252, 160, 318, 178]), fill=C("#7c4f28"))
    for bx, by in [(272, 205), (292, 222), (280, 236)]:             # beans in jar
        d.ellipse(sc([bx, by, bx + 14, by + 10]), fill=C("#5b3a1e"))
    # chalkboard menu
    d.rounded_rectangle(sc([52, 320, 238, 520]), radius=14 * S, fill=C("#33524c"))
    d.rounded_rectangle(sc([52, 320, 238, 520]), radius=14 * S,
                        outline=C("#8a5a33"), width=10 * S)
    d.ellipse(sc([118, 352, 172, 386]), outline=C("#f4ead2"), width=5 * S)  # cup icon
    d.arc(sc([162, 358, 192, 384]), -80, 80, fill=C("#f4ead2"), width=5 * S)
    for i, ln in enumerate([120, 92, 108, 74]):
        y = 420 + i * 24
        d.line(pts([(78, y), (78 + ln, y)]), fill=C("#e8dcc0", 200), width=6 * S)
    # pendant lamps
    for cx in (330, 560):
        d.line(pts([(cx, 0), (cx, 96)]), fill=C("#6b4a2a"), width=6 * S)
        d.polygon(pts([(cx - 52, 150), (cx + 52, 150), (cx + 22, 92), (cx - 22, 92)]),
                  fill=C("#2f5d57"))
        d.ellipse(sc([cx - 16, 140, cx + 16, 172]), fill=C("#ffe6a3"))
    glow(img, 330, 170, 130, "#ffdf94", 80)
    glow(img, 560, 170, 130, "#ffdf94", 80)
    # soft bokeh (overlay + blur so alpha truly blends)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    for cx, cy, r, a in [(120, 110, 34, 46), (640, 90, 26, 40), (960, 640, 40, 34),
                         (70, 620, 28, 34), (620, 640, 20, 30)]:
        ld.ellipse(sc([cx - r, cy - r, cx + r, cy + r]), fill=C("#fff6da", a))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(10 * S // 4)))
    # wooden counter
    vgrad(img, "#a06a3a", "#7c4f28", 780, 1024)
    d = ImageDraw.Draw(img)
    d.rectangle(sc([0, 768, 1024, 792]), fill=C("#b57e46"))
    for y in (845, 915, 975):
        d.line(pts([(0, y), (1024, y)]), fill=C("#6e4525", 160), width=4 * S)
    for x in range(60, 1024, 170):
        d.line(pts([(x, 792), (x - 26, 1024)]), fill=C("#6e4525", 90), width=4 * S)


def shiba(img):
    d = ImageDraw.Draw(img)
    fur, fur_d, cream = C("#e08a3c"), C("#c46f2a"), C("#fdf3e0")
    # curled tail, left of body
    d.ellipse(sc([96, 560, 300, 764]), fill=fur)
    d.ellipse(sc([150, 606, 262, 718]), fill=cream)
    d.ellipse(sc([188, 640, 246, 700]), fill=fur_d)
    # body
    d.ellipse(sc([196, 470, 620, 798]), fill=fur)
    d.ellipse(sc([262, 540, 556, 798]), fill=C("#f6e7cd"))          # chest
    # white shirt sleeves hint at shoulders
    d.ellipse(sc([196, 520, 330, 680]), fill=C("#fffaf0"))
    d.ellipse(sc([500, 520, 640, 690]), fill=C("#fffaf0"))
    # apron
    d.polygon(pts([(300, 560), (522, 560), (552, 796), (270, 796)]), fill=C("#24544e"))
    d.polygon(pts([(300, 560), (522, 560), (532, 660), (290, 660)]), fill=C("#2c655d"))
    d.line(pts([(330, 560), (372, 470)]), fill=C("#1d443f"), width=22 * S)   # straps
    d.line(pts([(492, 560), (452, 470)]), fill=C("#1d443f"), width=22 * S)
    d.rounded_rectangle(sc([352, 676, 472, 776]), radius=16 * S, fill=C("#1d443f"))  # pocket
    d.rounded_rectangle(sc([352, 676, 472, 776]), radius=16 * S,
                        outline=C("#e3b34c"), width=4 * S)
    # paw-print patch on pocket
    d.ellipse(sc([392, 724, 432, 758]), fill=C("#f2c14e"))
    for px, py in [(384, 706), (404, 696), (424, 706), (440, 720)]:
        d.ellipse(sc([px, py, px + 16, py + 20]), fill=C("#f2c14e"))
    # name tag
    d.rounded_rectangle(sc([452, 586, 516, 622]), radius=8 * S, fill=C("#f7ecd4"))
    d.line(pts([(464, 604), (504, 604)]), fill=C("#8a5a33"), width=6 * S)
    # ears
    for ex, flip in [(252, 1), (572, -1)]:
        d.polygon(pts([(ex, 300), (ex + 44 * flip, 108), (ex + 128 * flip, 238)]), fill=fur)
        d.polygon(pts([(ex + 26 * flip, 272), (ex + 48 * flip, 158),
                       (ex + 96 * flip, 240)]), fill=C("#f2b8a0"))
        d.polygon(pts([(ex + 30 * flip, 168), (ex + 44 * flip, 108),
                       (ex + 66 * flip, 150)]), fill=C("#8a4f22"))  # dark tip
    # head
    d.ellipse(sc([216, 200, 608, 580]), fill=fur)
    d.ellipse(sc([216, 200, 608, 420]), fill=C("#e89448"))          # crown light
    # cream cheeks + muzzle (shiba urajiro)
    d.ellipse(sc([252, 360, 470, 570]), fill=cream)
    d.ellipse(sc([360, 360, 576, 570]), fill=cream)
    d.ellipse(sc([318, 420, 510, 576]), fill=C("#fff8ea"))
    # brow spots
    d.ellipse(sc([300, 318, 356, 348]), fill=cream)
    d.ellipse(sc([468, 318, 524, 348]), fill=cream)
    # focused eyes gazing down-right toward the cup: lowered lids,
    # pupils pushed to the lower-right of each eye
    for ex in (330, 496):
        d.ellipse(sc([ex - 27, 354, ex + 27, 406]), fill=C("#ffffff"))
        d.ellipse(sc([ex - 8, 366, ex + 26, 406]), fill=C("#2b1a10"))
        d.ellipse(sc([ex + 2, 372, ex + 14, 386]), fill=C("#ffffff"))
        d.pieslice(sc([ex - 29, 346, ex + 29, 402]), 180, 360, fill=C("#e08a3c"))
        thick_line(d, bez((ex - 28, 378), (ex, 366), (ex + 28, 378)),
                   C("#8a4f22"), 8)
    # raised concentrated brows
    thick_line(d, bez((296, 338), (330, 322), (364, 336)), C("#8a4f22"), 11)
    thick_line(d, bez((462, 336), (496, 322), (530, 338)), C("#8a4f22"), 11)
    # nose + mouth + tongue tip of concentration
    d.ellipse(sc([382, 452, 446, 500]), fill=C("#2b1a10"))
    d.ellipse(sc([394, 458, 420, 474]), fill=C("#5a4030"))
    thick_line(d, bez((414, 500), (414, 524), (386, 534)), C("#7a4a26"), 7)
    thick_line(d, bez((414, 500), (414, 524), (442, 534)), C("#7a4a26"), 7)
    d.rounded_rectangle(sc([398, 522, 432, 566]), radius=16 * S, fill=C("#f28ba0"))
    d.line(pts([(415, 532), (415, 556)]), fill=C("#d96b84"), width=5 * S)
    # cheek blush
    for bx in (268, 520):
        d.ellipse(sc([bx, 440, bx + 56, 476]), fill=C("#f0a56e", 130))
    # sweat drop of concentration
    d.polygon(pts([(606, 300), (626, 344), (586, 344)]), fill=C("#9fd4e8"))
    d.ellipse(sc([586, 330, 626, 368]), fill=C("#9fd4e8"))
    d.ellipse(sc([596, 336, 608, 352]), fill=C("#e2f4fb"))
    # neckerchief over the chin/chest junction (drawn last so it shows)
    d.polygon(pts([(322, 556), (502, 556), (412, 648)]), fill=C("#c9503c"))
    d.polygon(pts([(322, 556), (502, 556), (470, 592), (354, 592)]), fill=C("#d95f47"))
    d.ellipse(sc([390, 566, 434, 608]), fill=C("#a83e2e"))
    d.ellipse(sc([400, 574, 418, 590]), fill=C("#c9503c"))


def pitcher_and_paws(img):
    d = ImageDraw.Draw(img)
    fur, cream = C("#e08a3c"), C("#fdf3e0")
    # left paw steadying on counter
    d.ellipse(sc([238, 742, 368, 822]), fill=fur)
    d.ellipse(sc([262, 772, 352, 822]), fill=cream)
    for tx in (282, 308, 334):
        d.line(pts([(tx, 786), (tx, 812)]), fill=C("#c46f2a"), width=5 * S)
    # right arm reaching to pitcher: white sleeve cuff, then fur forearm
    thick_line(d, bez((524, 636), (576, 622), (618, 592)), C("#fffaf0"), 86)
    thick_line(d, bez((588, 614), (634, 590), (668, 562)), fur, 66)
    # stainless pitcher, tilted, spout toward cup at (716, 612)
    body = [(648, 520), (742, 492), (770, 600), (700, 660), (640, 616)]
    d.polygon(pts(body), fill=C("#b9c2c9"))
    d.polygon(pts([(648, 520), (700, 506), (716, 648), (640, 616)]), fill=C("#d7dee3"))
    d.polygon(pts([(742, 492), (770, 600), (724, 640), (716, 648), (700, 506)]),
              fill=C("#93a1ab"))
    d.ellipse(sc([640, 486, 752, 532]), fill=C("#eef3f6"))          # milk surface
    d.ellipse(sc([656, 494, 736, 524]), fill=C("#ffffff"))
    d.polygon(pts([(742, 500), (786, 528), (748, 548)]), fill=C("#c9d3da"))  # spout
    d.arc(sc([596, 520, 676, 620]), 90, 280, fill=C("#8b98a2"), width=13 * S)  # handle
    thick_line(d, [(668, 536), (684, 622)], C("#ffffff", 200), 12)  # highlight
    # paw gripping handle
    d.ellipse(sc([612, 540, 692, 616]), fill=fur)
    d.ellipse(sc([632, 572, 686, 616]), fill=cream)
    for tx in (644, 664):
        d.line(pts([(tx, 584), (tx, 608)]), fill=C("#c46f2a"), width=5 * S)
    # milk stream arcing into the cup
    stream = bez((778, 534), (792, 640), (756, 762), 48)
    thick_line(d, stream, C("#ffffff", 235), 7)
    thick_line(d, stream, C("#ffffff"), 3.5)
    d.ellipse(sc([742, 752, 772, 772]), fill=C("#ffffff"))          # splash ripple


def cup(img):
    shadow(img, 740, 952, 230, 34, 110)
    d = ImageDraw.Draw(img)
    # saucer
    d.ellipse(sc([548, 908, 932, 982]), fill=C("#e8ddc8"))
    d.ellipse(sc([596, 920, 884, 968]), fill=C("#f7efdc"))
    # cup body (big foreground ceramic)
    d.polygon(pts([(576, 764), (904, 764), (862, 934), (618, 934)]), fill=C("#fdfaf2"))
    d.polygon(pts([(576, 764), (660, 764), (640, 934), (618, 934)]), fill=C("#ffffff"))
    d.polygon(pts([(812, 764), (904, 764), (862, 934), (800, 934)]), fill=C("#e6dcc6"))
    d.arc(sc([856, 786, 972, 906]), -78, 78, fill=C("#f3ead6"), width=30 * S)  # handle
    d.arc(sc([856, 786, 972, 906]), -78, 78, fill=C("#fdfaf2"), width=18 * S)
    # teal band + paw logo on cup
    d.polygon(pts([(590, 856), (892, 856), (878, 900), (602, 900)]), fill=C("#24544e"))
    d.ellipse(sc([718, 864, 750, 892]), fill=C("#f2c14e"))
    for px, py in [(706, 852), (724, 846), (744, 852), (758, 862)]:
        d.ellipse(sc([px, py, px + 13, py + 16]), fill=C("#f2c14e"))
    # coffee surface
    d.ellipse(sc([576, 716, 904, 812]), fill=C("#8a4f26"))
    d.ellipse(sc([592, 724, 888, 804]), fill=C("#a5622f"))
    d.ellipse(sc([576, 716, 904, 812]), outline=C("#fdfaf2"), width=10 * S)
    # rosetta latte art: bold filled leaves fanning from a stem, heart tip.
    # Kept inside the coffee ellipse (576..904 x 716..812) with margin.
    cx, top, bot = 740, 732, 800
    milk = C("#fff6e6")
    for i in range(5):
        y = bot - 6 - i * 13
        wdt = 118 - i * 20
        rise = 30 - i * 3
        for sgn in (-1, 1):
            upper = bez((cx, y), (cx + sgn * wdt * 0.72, y - rise),
                        (cx + sgn * wdt, y - rise * 0.55))
            lower = bez((cx + sgn * wdt, y - rise * 0.55),
                        (cx + sgn * wdt * 0.55, y + 7), (cx, y + 4))
            d.polygon(pts(upper + lower), fill=milk)
    thick_line(d, [(cx, bot + 2), (cx, top + 16)], milk, 9)
    d.ellipse(sc([cx - 24, top, cx - 1, top + 26]), fill=milk)     # heart lobes
    d.ellipse(sc([cx + 1, top, cx + 24, top + 26]), fill=milk)
    d.polygon(pts([(cx - 21, top + 14), (cx + 21, top + 14), (cx, top + 42)]),
              fill=milk)
    # steam curls
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    for sx, ph in [(676, 0), (806, 3)]:
        seq = [(sx + 16 * math.sin(ph + t / 30), 706 - t) for t in range(0, 118, 6)]
        ld.line(pts(seq), fill=(255, 252, 244, 105), width=9 * S, joint="curve")
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(9 * S // 4)))


def foreground(img):
    d = ImageDraw.Draw(img)
    # croissant on a plate, left
    shadow(img, 150, 928, 120, 20, 80)
    d = ImageDraw.Draw(img)
    d.ellipse(sc([44, 888, 262, 952]), fill=C("#f7efdc"))
    d.ellipse(sc([70, 850, 236, 924]), fill=C("#d98e3e"))
    for x in (104, 140, 176):
        d.arc(sc([x - 26, 848, x + 26, 922]), 300, 70, fill=C("#b06a28"), width=7 * S)
    d.ellipse(sc([96, 856, 150, 884]), fill=C("#eda958"))
    # tiny waiting cup with paw-print art, right
    shadow(img, 948, 966, 66, 14, 80)
    d = ImageDraw.Draw(img)
    d.polygon(pts([(896, 896), (1000, 896), (986, 962), (910, 962)]), fill=C("#fdfaf2"))
    d.ellipse(sc([896, 876, 1000, 916]), fill=C("#a5622f"))
    d.ellipse(sc([896, 876, 1000, 916]), outline=C("#fdfaf2"), width=7 * S)
    d.ellipse(sc([936, 890, 962, 906]), fill=C("#fff6e6"))
    for px, py in [(928, 882), (944, 878), (960, 882)]:
        d.ellipse(sc([px, py, px + 10, py + 9]), fill=C("#fff6e6"))
    # scattered coffee beans
    for bx, by, ang in [(420, 920, 20), (470, 950, -30), (520, 918, 55),
                        (330, 958, 10), (580, 962, -15)]:
        d.ellipse(sc([bx, by, bx + 34, by + 24]), fill=C("#5b3a1e"))
        mx, my = bx + 17, by + 12
        dx, dy = 13 * math.cos(math.radians(ang)), 13 * math.sin(math.radians(ang))
        d.line(pts([(mx - dx, my - dy), (mx + dx, my + dy)]), fill=C("#3d2612"),
               width=4 * S)
    # warm vignette
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse(sc([-340, -340, 1364, 1364]), outline=(90, 45, 10, 74), width=300 * S)
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(110 * S // 4)))


def main():
    img = Image.new("RGBA", (W, H), C("#f9e7c8"))
    background(img)
    shadow(img, 420, 856, 300, 40, 70)
    shiba(img)
    cup(img)
    pitcher_and_paws(img)
    foreground(img)
    out = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)
    dest = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    dest.mkdir(parents=True, exist_ok=True)
    out.save(dest / "entry.png", optimize=True)


if __name__ == "__main__":
    main()

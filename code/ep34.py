"""ep34 - Airport check-in: Leo's bag is 26.4 kg, limit 23. To dodge the $90 fee he wears it: 9 jumpers, 3 hats, socks on his hands. Still 400 g over. Wren unzips his bag and lifts out a 3.5 kg fruitcake she hid in there. 19.9 kg. 'It's my personal item.'"""
import cairo, math, random, subprocess, os, sys
import make_video as mv
from make_video import W, H, hexc, circle, rrect, ctext, ease, wren
import ep4 as e4
from ep5 import kid
from ep7 import wm, header
from ep9 import bubble_ml, burst

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep34"))
os.makedirs(OUT, exist_ok=True)
RED = '#e63946'; YEL = '#ffd166'; GREEN = '#2ecc71'
def clamp01(x): return max(0.0, min(1.0, x))
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return ease(clamp01((t - a) / (b - a)))
GY = 1700

def meter(ctx, label, val, a=1.0, col=YEL):
    rrect(ctx, 90, 524, 900, 60, 30); ctx.set_source_rgba(*hexc('#10132b', 0.92 * a)); ctx.fill()
    mv.font(ctx, 26); ctx.move_to(122, 564); ctx.set_source_rgba(1, 1, 1, a); ctx.show_text(label)
    mv.font(ctx, 34); e = ctx.text_extents(val); ctx.move_to(960 - e.x_advance, 566); ctx.set_source_rgba(*hexc(col, a)); ctx.show_text(val)

def txt(ctx, s, x, y, size, col, center=True, bold=True):
    mv.font(ctx, size, bold); e = ctx.text_extents(s); ctx.move_to(x - (e.x_advance / 2 if center else 0), y); ctx.set_source_rgba(*col); ctx.show_text(s)

def sfx(ctx, s, x, y, a, col=RED, size=50, rot=-0.1):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); txt(ctx, s, 0, 0, size, hexc(col, a)); ctx.restore()

# ------------------------------------------------------------ terminal
def terminal_bg(ctx, t):
    mv.vgrad(ctx, '#e8f1f8', '#d3e3ef')
    # big window onto the apron
    ctx.save(); rrect(ctx, 0, 620, W, 600, 0); ctx.clip()
    g = cairo.LinearGradient(0, 620, 0, 1220); g.add_color_stop_rgb(0, *hexc('#7cc4f5')[:3]); g.add_color_stop_rgb(1, *hexc('#dff2ff')[:3]); ctx.set_source(g); ctx.paint()
    mv.cloud(ctx, 560 + 12 * math.sin(t * 0.4), 760, 0.8); mv.cloud(ctx, 900, 700, 0.55)
    ctx.rectangle(0, 1120, W, 100); ctx.set_source_rgba(*hexc('#9aa5ae')); ctx.fill()
    for x in range(-40, W, 160): ctx.rectangle(x + (t * 40) % 160, 1165, 80, 8); ctx.set_source_rgba(1, 1, 1, 0.8); ctx.fill()
    # parked plane tail
    ctx.move_to(760, 1120); ctx.line_to(850, 880); ctx.line_to(930, 880); ctx.line_to(900, 1120); ctx.close_path(); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    ctx.move_to(845, 895); ctx.line_to(930, 880); ctx.line_to(918, 960); ctx.line_to(820, 960); ctx.close_path(); ctx.set_source_rgba(*hexc(RED)); ctx.fill()
    rrect(ctx, 620, 1060, 460, 70, 35); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    # tiny plane taking off in the distance
    px = (120 + t * 70) % (W + 200) - 100; py = 1000 - 0.25 * px
    ctx.save(); ctx.translate(px, py); ctx.rotate(-0.25); rrect(ctx, -40, -7, 80, 14, 7); ctx.set_source_rgba(1, 1, 1, 0.9); ctx.fill()
    ctx.move_to(-5, 0); ctx.line_to(-20, 22); ctx.line_to(8, 0); ctx.fill(); ctx.restore()
    ctx.restore()
    ctx.set_line_width(14); ctx.set_source_rgba(*hexc('#b0bec5'))
    for x in (0, 270, 540, 810, 1080): ctx.move_to(x, 620); ctx.line_to(x, 1220); ctx.stroke()
    ctx.move_to(0, 620); ctx.line_to(W, 620); ctx.stroke(); ctx.move_to(0, 1220); ctx.line_to(W, 1220); ctx.stroke()
    # floor
    ctx.rectangle(0, 1220, W, H - 1220); ctx.set_source_rgba(*hexc('#cfd8dc')); ctx.fill()
    ctx.set_line_width(3); ctx.set_source_rgba(*hexc('#b8c4c9'))
    for y in (1330, 1470, 1620, 1800): ctx.move_to(0, y); ctx.line_to(W, y); ctx.stroke()
    for x in range(-60, W + 60, 180): ctx.move_to(x, 1220); ctx.line_to(x - 120, H); ctx.stroke()
    # queue stanchions behind Wren
    for sx in (840, 1040):
        ctx.set_line_width(10); ctx.set_source_rgba(*hexc('#90a4ae')); ctx.move_to(sx, 1300); ctx.line_to(sx, 1440); ctx.stroke()
        e4.ell(ctx, sx, 1442, 30, 9, hexc('#78909c')); circle(ctx, sx, 1298, 10, hexc('#b0bec5'))
    ctx.set_line_width(12); ctx.set_source_rgba(*hexc('#3a6ea5')); ctx.move_to(840, 1310); ctx.curve_to(900, 1340, 980, 1340, 1040, 1310); ctx.stroke()

def checkin_sign(ctx):
    rrect(ctx, 40, 650, 300, 74, 14); ctx.set_source_rgba(*hexc('#1d4e89')); ctx.fill()
    txt(ctx, "CHECK-IN", 190, 703, 40, (1, 1, 1, 1))

def agent(ctx, x, t, talk=False, point=False):
    b = 2 * math.sin(t * 3)
    rrect(ctx, x - 95, 1060 + b, 190, 220, 50); ctx.set_source_rgba(*hexc('#1d4e89')); ctx.fill()            # jacket
    ctx.move_to(x - 30, 1060 + b); ctx.line_to(x + 30, 1060 + b); ctx.line_to(x, 1130 + b); ctx.close_path(); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    ctx.move_to(x - 36, 1062 + b); ctx.line_to(x, 1100 + b); ctx.line_to(x + 36, 1062 + b); ctx.line_to(x, 1080 + b); ctx.close_path(); ctx.set_source_rgba(*hexc(YEL)); ctx.fill()  # neck scarf
    rrect(ctx, x + 38, 1100 + b, 40, 14, 4); ctx.set_source_rgba(*hexc(YEL)); ctx.fill()                     # badge
    skin = hexc('#a86b46')
    circle(ctx, x, 975 + b, 68, skin)
    ctx.arc(x, 960 + b, 72, math.pi * 1.05, math.pi * 1.95); ctx.close_path(); ctx.set_source_rgba(*hexc('#2b1d14')); ctx.fill()
    circle(ctx, x - 60, 945 + b, 30, hexc('#2b1d14')); circle(ctx, x + 50, 930 + b, 26, hexc('#2b1d14'))
    for dx in (-24, 24): circle(ctx, x + dx, 978 + b, 7, hexc('#22223b'))
    ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgba(*hexc('#5c2a1e'))
    if talk and int(t * 8) % 2 == 0: e4.ell(ctx, x, 1012 + b, 12, 9, hexc('#7a1f2b'))
    else: ctx.arc(x, 1000 + b, 18, 0.3, math.pi - 0.3); ctx.stroke()
    if point:
        ctx.set_line_width(36); ctx.set_source_rgba(*hexc('#1d4e89')); ctx.move_to(x + 80, 1110 + b); ctx.line_to(x + 170, 1190 + b); ctx.stroke()
        circle(ctx, x + 178, 1196 + b, 20, skin)

def counter(ctx, weight, col):
    rrect(ctx, -20, 1236, 420, 40, 12); ctx.set_source_rgba(*hexc('#546e7a')); ctx.fill()
    ctx.rectangle(-20, 1270, 410, H - 1270); ctx.set_source_rgba(*hexc('#90a4ae')); ctx.fill()
    ctx.rectangle(-20, 1270, 410, 16); ctx.set_source_rgba(*hexc('#78909c')); ctx.fill()
    # weight display
    rrect(ctx, 150, 1320, 225, 110, 16); ctx.set_source_rgba(*hexc('#10132b')); ctx.fill()
    txt(ctx, weight, 262, 1396, 56, hexc(col))
    txt(ctx, "kg", 262, 1462, 30, hexc('#37474f'))
    # belt scale
    rrect(ctx, 396, 1620, 250, 80, 12); ctx.set_source_rgba(*hexc('#455a64')); ctx.fill()
    rrect(ctx, 404, 1612, 234, 18, 8); ctx.set_source_rgba(*hexc('#263238')); ctx.fill()

def suitcase(ctx, x, base, s=1.0, sq=0.0, lid=0.0):
    ctx.save(); ctx.translate(x, base); ctx.scale(s * (1 + 0.06 * sq), s * (1 - 0.06 * sq))
    for wx in (-70, 70): circle(ctx, wx, -6, 14, hexc('#22223b'))
    rrect(ctx, -105, -270, 210, 262, 30); ctx.set_source_rgba(*hexc('#f77f00')); ctx.fill()
    for k in (-50, 0, 50): rrect(ctx, k - 6, -250, 12, 222, 6); ctx.set_source_rgba(*hexc('#d96c00')); ctx.fill()
    ctx.set_line_width(12); ctx.set_source_rgba(*hexc('#22223b')); ctx.move_to(-40, -270); ctx.line_to(-40, -300); ctx.line_to(40, -300); ctx.line_to(40, -270); ctx.stroke()
    circle(ctx, -50, -120, 26, hexc('#4cc9f0')); rrect(ctx, 20, -200, 64, 40, 8); ctx.set_source_rgba(*hexc(YEL)); ctx.fill()   # stickers
    if lid > 0:                                                               # unzipped top flap
        ctx.save(); ctx.translate(0, -270); ctx.rotate(-1.1 * lid)
        rrect(ctx, -105, -26, 210, 34, 14); ctx.set_source_rgba(*hexc('#ff9a2e')); ctx.fill(); ctx.restore()
        e4.ell(ctx, 0, -266, 90, 16, hexc('#5a2d0c'))
    ctx.restore()

def jumper(ctx, x, y, s, ang, col):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(26); ctx.set_source_rgba(*hexc(col))
    ctx.move_to(-40, -30); ctx.line_to(-78, 20); ctx.stroke(); ctx.move_to(40, -30); ctx.line_to(78, 20); ctx.stroke()
    rrect(ctx, -46, -44, 92, 96, 18); ctx.fill()
    e4.ell(ctx, 0, -42, 18, 8, hexc('#22223b', 0.35))
    ctx.restore()

def fruitcake(ctx, x, y, s=1.0, ang=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    rrect(ctx, -95, -45, 190, 100, 22); ctx.set_source_rgba(*hexc('#7b3f1d')); ctx.fill()
    for cx, cy, c in ((-60, 10, RED), (-20, 30, '#2a9d8f'), (25, 5, RED), (60, 32, YEL), (-45, 38, YEL), (70, -2, '#2a9d8f'), (0, 12, '#e9b96e')):
        circle(ctx, cx, cy, 8, hexc(c))
    ctx.move_to(-95, -24); ctx.line_to(95, -24)                               # icing drip
    for k in range(7): ctx.line_to(95 - k * 31.6 - 16, -10 + (k % 2) * 8)
    ctx.line_to(-95, -14); ctx.close_path(); rrect(ctx, -95, -50, 190, 34, 18); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    circle(ctx, 0, -54, 12, hexc(RED)); ctx.set_line_width(4); ctx.set_source_rgba(*hexc('#2a9d8f')); ctx.move_to(0, -64); ctx.line_to(10, -82); ctx.stroke()
    ctx.restore()

LAYER = ['#ffd166', '#4cc9f0', '#8338ec', '#06d6a0', '#f78c6b', '#118ab2', '#ef476f', '#ffffff', '#ff9f1c']
def leo(ctx, x, gy, s, t, n=0, hats=0, socks=False, scarf=False, sweat=0.0, expr="smile", rock=0.0):
    ctx.save(); ctx.translate(x, gy); ctx.rotate(rock * math.sin(t * 7)); ctx.translate(-x, -gy)
    kid(ctx, x, gy, s, t, expr, (0, -170) if n else (0, -200))
    if n == 0 and not hats: ctx.restore(); return
    ctx.save(); ctx.translate(x, gy); ctx.scale(s, s); ctx.translate(0, math.sin(t * 2 * math.pi * 1.6) * 3)
    skin = hexc('#c68642')
    wo = 108 + 24 * n; ho = 150 + 8 * n
    # stiff arms sticking out
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(40 + 3 * n); ctx.set_source_rgba(*hexc(LAYER[(n - 1) % 9] if n else '#ff6b6b'))
    for sg in (-1, 1): ctx.move_to(sg * (wo / 2 - 20), -215); ctx.line_to(sg * (wo / 2 + 55), -140); ctx.stroke()
    for sg in (-1, 1):
        hx, hy = sg * (wo / 2 + 62), -132
        if socks: e4.ell(ctx, hx, hy, 26, 22, hexc('#f1faee')); rrect(ctx, hx - 22, hy - 30, 44, 14, 6); ctx.set_source_rgba(*hexc(RED)); ctx.fill()
        else: circle(ctx, hx, hy, 18, skin)
    for i in reversed(range(n)):
        w = 108 + 24 * (i + 1); h = 150 + 8 * (i + 1)
        rrect(ctx, -w / 2, -250, w, h, 30 + 4 * i); ctx.set_source_rgba(*hexc(LAYER[i % 9])); ctx.fill()
    if scarf:
        e4.ell(ctx, 0, -238, 70, 18, hexc(RED)); rrect(ctx, 20, -236, 30, 110, 12); ctx.set_source_rgba(*hexc(RED)); ctx.fill()
        e4.ell(ctx, 0, -248, 56, 10, hexc('#4361ee'))
    # stacked hats on top of his cap
    if hats >= 1:
        ctx.arc(0, -352, 62, math.pi, 0); ctx.close_path(); ctx.set_source_rgba(*hexc('#e63946')); ctx.fill()
        rrect(ctx, -64, -362, 128, 22, 10); ctx.set_source_rgba(*hexc('#ffffff')); ctx.fill(); circle(ctx, 0, -418, 18, (1, 1, 1, 1))
    if hats >= 2:
        e4.ell(ctx, 0, -432, 86, 16, hexc('#e9c46a')); ctx.arc(0, -436, 46, math.pi, 0); ctx.close_path(); ctx.set_source_rgba(*hexc('#e9c46a')); ctx.fill()
        ctx.rectangle(-46, -450, 92, 10); ctx.set_source_rgba(*hexc(RED)); ctx.fill()
    if hats >= 3:
        rrect(ctx, -42, -540, 84, 90, 10); ctx.set_source_rgba(*hexc('#4a3f35')); ctx.fill()
        e4.ell(ctx, 0, -482, 50, 10, hexc('#3a3029')); ctx.rectangle(-42, -500, 84, 14); ctx.set_source_rgba(*hexc(YEL)); ctx.fill()
    if sweat > 0:
        for sg in (-1, 1):
            for k in range(2):
                ph = (t * 1.5 + k * 0.5 + (0.25 if sg > 0 else 0)) % 1
                ctx.save(); ctx.translate(sg * (58 + ph * 6), -320 + ph * 80); ctx.scale(7, 10)
                circle(ctx, 0, 0, 1, hexc('#5ec8ff', (1 - ph) * sweat)); ctx.restore()
    ctx.restore(); ctx.restore()

# ------------------------------------------------------------ scenes
LX, LS = 760, 0.95
WX, WS = 965, 0.82

def s0(ctx, t, d):
    terminal_bg(ctx, t); checkin_sign(ctx)
    agent(ctx, 170, t, talk=1.5 < t < 2.4, point=t > 1.4)
    w = 26.4 * ramp(t, 0.5, 1.3)
    counter(ctx, "%.1f" % w, RED if t > 1.3 else YEL)
    wren(ctx, WX, GY, WS, t, "point", expr="happy", hand=(110, -200))
    drop = ramp(t, 0.15, 0.45)
    suitcase(ctx, 520, 1612 - 60 * (1 - drop), 0.95, sq=ramp(t, 0.45, 0.55) * (1 - ramp(t, 0.55, 0.8)))
    if 0.45 < t < 0.75: burst(ctx, 520, 1600, 1 - (t - 0.45) / 0.3, 110)
    leo(ctx, LX, GY, LS, t, expr="smile" if t < 1.4 else "flat")
    sfx(ctx, "BEEP! BEEP!", 600, 1170 - 10 * ramp(t, 1.3, 1.5), ramp(t, 1.3, 1.45) * (1 - ramp(t, 2.2, 2.4)), RED, 46, -0.08)
    bubble_ml(ctx, 360, 800, ["That's $90", "extra, sir."], 42, ramp(t, 1.5, 1.7), (230, 880))
    bubble_ml(ctx, 700, 1030, ["I'll just...", "wear it."], 42, ramp(t, 2.7, 2.9), (LX, 1300))
    header(ctx, ease(t / 0.2 + 1), "AIRPORT CHECK-IN", "Bag limit: 23 kg.", "Leo's bag: 26.4 kg.", -0.3, t, main_size=56)
    meter(ctx, "EXCESS BAGGAGE FEE", "$90" if t > 1.3 else "$0", col=RED if t > 1.3 else YEL); wm(ctx)

def s1(ctx, t, d):
    terminal_bg(ctx, t); checkin_sign(ctx); agent(ctx, 170, t)
    k = clamp01((t - 0.3) / 2.7); n = int(k * 6 + 1e-6); ph = (k * 6) % 1
    counter(ctx, "%.1f" % (26.4 - 0.3 * n), RED)
    wren(ctx, WX, GY, WS, t, "point", expr="happy" if t < 2.9 else "shock", hand=(110, -200))
    suitcase(ctx, 520, 1612, 0.95, lid=1.0)
    leo(ctx, LX, GY, LS, t, n=n, expr="smile")
    if 0.3 < t < 3.0:                                                         # next jumper flying in
        sx, sy, ex, ey = 520, 1330, LX, 1540
        jumper(ctx, lerp(sx, ex - 40, ph), lerp(sy, ey + 20, ph) - 110 * math.sin(math.pi * ph), 0.9 - 0.3 * ph, ph * 5, LAYER[n % 9])
    bubble_ml(ctx, 790, 890, ["Very fashionable,", "dear."], 40, ramp(t, 3.1, 3.3), (WX - 20, 1080))
    header(ctx, ease(t / 0.2), "PLAN LEO: WEAR IT", "Jumper. Jumper. Jumper.", "Another jumper.", 1.2, t, main_size=56)
    meter(ctx, "LAYERS ON LEO", "%d" % n); wm(ctx)

def s2(ctx, t, d):
    terminal_bg(ctx, t); checkin_sign(ctx)
    agent(ctx, 170, t, talk=2.9 < t < 3.8, point=t > 2.8)
    hats = 1 + int(ramp(t, 0.4, 0.5) > 0.5) + int(ramp(t, 0.9, 1.0) > 0.5)
    n = 6 + int(ramp(t, 1.3, 1.4) > 0.5) + int(ramp(t, 1.7, 1.8) > 0.5) + int(ramp(t, 2.1, 2.2) > 0.5)
    w = 24.6 - 0.15 * (hats - 1) - 0.3 * (n - 6) - (0.0 if t < 2.4 else 0.0)
    w = max(23.4, w)
    counter(ctx, "%.1f" % w, RED)
    wren(ctx, WX, GY, WS, t, "point", expr="happy", hand=(110, -200))
    suitcase(ctx, 520, 1612, 0.95, lid=1.0)
    leo(ctx, LX, GY, LS, t, n=n, hats=hats, socks=t > 2.3, scarf=True, sweat=ramp(t, 1.2, 2.0), expr="flat" if t > 2.9 else "smile", rock=0.03)
    if 2.3 < t < 2.6: burst(ctx, LX - 250, 1580, 1 - (t - 2.3) / 0.3, 90); burst(ctx, LX + 250, 1580, 1 - (t - 2.3) / 0.3, 90)
    bubble_ml(ctx, 700, 990, ["I can't put my", "arms down."], 40, ramp(t, 1.0, 1.2) * (1 - ramp(t, 2.6, 2.75)), (LX - 30, 1170))
    bubble_ml(ctx, 400, 800, ["Still 400 grams", "over, sir."], 40, ramp(t, 2.9, 3.1), (230, 880))
    header(ctx, ease(t / 0.2), "STILL OVER", "3 hats. 9 jumpers.", "Socks on his hands.", 2.2, t, main_size=56)
    meter(ctx, "LEO'S BAG", "%.1f kg" % w, col=RED); wm(ctx)

def s3(ctx, t, d):
    terminal_bg(ctx, t); checkin_sign(ctx); agent(ctx, 170, t, talk=False)
    up = ramp(t, 0.6, 1.4)
    w = lerp(23.4, 19.9, ramp(t, 0.9, 1.4))
    ok = t > 1.4
    counter(ctx, "%.1f" % w, GREEN if ok else RED)
    leo(ctx, 965, GY, 0.82, t, n=9, hats=3, socks=True, scarf=True, sweat=1.0, expr="smile" if t < 1.3 else "flat", rock=0.02)
    suitcase(ctx, 520, 1612, 0.95, lid=1.0)
    FX, FS = 650, 0.95
    hl = (150, lerp(-260, -400, up))
    ctx.save(); ctx.translate(FX, 0); ctx.scale(-1, 1); wren(ctx, 0, GY, FS, t, "point", expr="happy", hand=hl); ctx.restore()
    hx, hy = FX - hl[0] * FS, GY + hl[1] * FS
    fx = lerp(520, hx - 10, up); fy = lerp(1350, hy - 40, up)
    if t > 0.5: fruitcake(ctx, fx, fy, 0.95, -0.1 * up)
    if 1.35 < t < 1.7: burst(ctx, 262, 1380, 1 - (t - 1.35) / 0.35, 130)
    sfx(ctx, "3.5 kg!", fx - 30, fy - 110, ramp(t, 1.0, 1.2) * (1 - ramp(t, 2.0, 2.2)), RED, 48, -0.08)
    bubble_ml(ctx, 760, 980, ["Is that a", "FRUITCAKE?!"], 42, ramp(t, 1.5, 1.7) * (1 - ramp(t, 2.6, 2.75)), (940, 1180))
    bubble_ml(ctx, 560, 830, ["It's my", "personal item."], 44, ramp(t, 2.8, 3.0), (FX + 20, 1000))
    header(ctx, ease(t / 0.2), "WREN UNZIPS THE BAG", "What's this 3.5 kg lump?", "Her fruitcake.", 0.9, t, main_size=52)
    meter(ctx, "LEO'S BAG", "%.1f kg  OK" % w if ok else "%.1f kg" % w, col=GREEN if ok else RED); wm(ctx)

def s4(ctx, t, d):
    mv.vgrad(ctx, '#fff3e0', '#ffd6a5')
    pop = ease(t / 0.4)
    wren(ctx, 540, 1640, 1.0 * (0.92 + 0.08 * pop), t, "wave")
    fruitcake(ctx, 790, 1570, 1.0, 0.1 * math.sin(t * 3))
    a = ease(t / 0.3)
    ctext(ctx, "Wren: “It's a personal item.”", 205 - (1 - a) * 20, 60, hexc('#22223b', a), maxw=940)
    ctext(ctx, "Leo: “I'm wearing 9 jumpers.”", 290, 60, hexc(RED, ease((t - 0.5) / 0.3)), maxw=940)
    a2 = ease((t - 1.0) / 0.3)
    mv.font(ctx, 54); s_ = "@wrentrips"; e = ctx.text_extents(s_)
    rrect(ctx, (W - e.x_advance) / 2 - 40, 400, e.x_advance + 80, 100, 50); ctx.set_source_rgba(*hexc(RED, a2)); ctx.fill()
    ctx.move_to((W - e.x_advance) / 2, 468); ctx.set_source_rgba(1, 1, 1, a2); ctx.show_text(s_)
    ctext(ctx, "Follow for more Leo & Wren", 560, 44, hexc('#5c2a1e', ease((t - 1.4) / 0.3)), bold=False)
    ctext(ctx, "Ever worn your whole suitcase?", 625, 38, hexc('#5c2a1e', ease((t - 1.8) / 0.3)), bold=False, maxw=980)

SCENES = [(s0, 3.8), (s1, 4.4), (s2, 4.4), (s3, 4.0), (s4, 3.2)]   # 19.8s

def frame(fn, t, d):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    fn(ctx, t, d)
    a_in = 0 if fn is s0 else 1 - t / 0.1
    a_out = (t - (d - 0.5)) / 0.5 if fn is s4 else (t - (d - 0.1)) / 0.1
    a = max(a_in, a_out, 0)
    if a > 0:
        ctx.set_source_rgba(*hexc('#fff3e0', min(1, ease(a)))); ctx.paint()
    return surf

if __name__ == "__main__":
    if sys.argv[1] == "preview":
        from PIL import Image
        picks = [(s0, 0.0), (s0, 1.9), (s0, 3.4), (s1, 1.0), (s1, 3.8), (s2, 1.5), (s2, 3.8), (s3, 1.0), (s3, 2.0), (s3, 3.5), (s4, 2.6)]
        dmap = {fn: d for fn, d in SCENES}; ims = []
        for i, (fn, tt) in enumerate(picks):
            p = f"{OUT}/prev_{i}.png"; frame(fn, tt, dmap[fn]).write_to_png(p)
            ims.append(Image.open(p).convert("RGB").resize((300, 533)))
        c = Image.new("RGB", (310 * 6, 543 * 2), "white")
        for i, im in enumerate(ims): c.paste(im, ((i % 6) * 310, (i // 6) * 543))
        c.save(f"{OUT}/contact.png")
    else:
        files = []
        for i, (fn, d) in enumerate(SCENES):
            tmp, final = f"{OUT}/s{i}_tmp.mp4", f"{OUT}/s{i}.mp4"
            p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                                  "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", tmp],
                                 stdin=subprocess.PIPE)
            for k in range(int(round(d * 30))):
                p.stdin.write(bytes(frame(fn, k / 30, d).get_data()))
            p.stdin.close()
            if p.wait() == 0: os.replace(tmp, final)
            files.append(final)
        with open(f"{OUT}/list.txt", "w") as f:
            for fl in files: f.write(f"file '{fl}'\n")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{OUT}/list.txt", "-c", "copy", f"{OUT}/video_only.mp4"], check=True)
        print("video done")

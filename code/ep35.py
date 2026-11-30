"""ep35 - Petrol station: Leo's first fill-up in the rental car. Petrol cap on the wrong side. He drives round the pump 3 times: still the wrong side. He stretches the hose over the roof: 20 cm short, it snaps back. Wren points at the little arrow next to the fuel gauge. One spin, pump on the right side, full tank."""
import cairo, math, random, subprocess, os, sys
import make_video as mv
from make_video import W, H, hexc, circle, rrect, ctext, ease, wren
import ep4 as e4
from ep5 import kid
from ep7 import wm, header
from ep9 import bubble_ml, burst

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep35"))
os.makedirs(OUT, exist_ok=True)
RED = '#e63946'; YEL = '#ffd166'; GREEN = '#2ecc71'
def clamp01(x): return max(0.0, min(1.0, x))
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return ease(clamp01((t - a) / (b - a)))
GY = 1700
CGY = 1692                                     # car ground line
CX = 400                                       # car parked centre
LX, LS = 760, 0.9
WX, WS = 965, 0.82

def meter(ctx, label, val, a=1.0, col=YEL):
    rrect(ctx, 90, 524, 900, 60, 30); ctx.set_source_rgba(*hexc('#10132b', 0.92 * a)); ctx.fill()
    mv.font(ctx, 26); ctx.move_to(122, 564); ctx.set_source_rgba(1, 1, 1, a); ctx.show_text(label)
    mv.font(ctx, 34); e = ctx.text_extents(val); ctx.move_to(960 - e.x_advance, 566); ctx.set_source_rgba(*hexc(col, a)); ctx.show_text(val)

def txt(ctx, s, x, y, size, col, center=True, bold=True):
    mv.font(ctx, size, bold); e = ctx.text_extents(s); ctx.move_to(x - (e.x_advance / 2 if center else 0), y); ctx.set_source_rgba(*col); ctx.show_text(s)

def sfx(ctx, s, x, y, a, col=RED, size=50, rot=-0.1):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); txt(ctx, s, 0, 0, size, hexc(col, a)); ctx.restore()

# ------------------------------------------------------------ petrol station
def pump(ctx, t, litres=None, holster=True):
    x0 = 265
    rrect(ctx, 180, 1430, 330, 46, 14); ctx.set_source_rgba(*hexc('#b0b7bf')); ctx.fill()                 # island kerb
    for k in range(5): ctx.rectangle(190 + k * 66, 1436, 30, 34); ctx.set_source_rgba(*hexc(YEL)); ctx.fill()
    rrect(ctx, x0, 1040, 160, 400, 20); ctx.set_source_rgba(*hexc('#f1f3f5')); ctx.fill()
    rrect(ctx, x0, 1040, 160, 70, 20); ctx.set_source_rgba(*hexc(RED)); ctx.fill()
    txt(ctx, "FUEL", x0 + 80, 1090, 34, (1, 1, 1, 1))
    rrect(ctx, x0 + 18, 1130, 124, 74, 10); ctx.set_source_rgba(*hexc('#10132b')); ctx.fill()
    txt(ctx, ("%.1f L" % litres) if litres is not None else "0.0 L", x0 + 80, 1180, 30, hexc(GREEN if litres else '#9aa5b1'))
    for k in range(3): rrect(ctx, x0 + 22 + k * 42, 1224, 32, 32, 8); ctx.set_source_rgba(*hexc(('#2ecc71', YEL, '#4361ee')[k])); ctx.fill()
    if holster:
        rrect(ctx, x0 + 150, 1250, 34, 70, 8); ctx.set_source_rgba(*hexc('#22223b')); ctx.fill()

def station_bg(ctx, t):
    g = cairo.LinearGradient(0, 600, 0, 1320); g.add_color_stop_rgb(0, *hexc('#8fd3ff')[:3]); g.add_color_stop_rgb(1, *hexc('#e6f6ff')[:3])
    ctx.set_source(g); ctx.rectangle(0, 0, W, 1320); ctx.fill()
    mv.cloud(ctx, 300 + 10 * math.sin(t * 0.4), 820, 0.6); mv.cloud(ctx, 820, 780, 0.45)
    # distant hills
    for cx, r in ((120, 260), (520, 330), (980, 280)): circle(ctx, cx, 1340, r, hexc('#a8dba0'))
    # shop kiosk at the back right
    rrect(ctx, 640, 960, 430, 360, 12); ctx.set_source_rgba(*hexc('#fff4e0')); ctx.fill()
    rrect(ctx, 640, 960, 430, 70, 12); ctx.set_source_rgba(*hexc('#2a9d8f')); ctx.fill()
    txt(ctx, "SHOP · COFFEE", 855, 1008, 34, (1, 1, 1, 1))
    rrect(ctx, 680, 1060, 220, 150, 10); ctx.set_source_rgba(*hexc('#bfe6f5')); ctx.fill()
    ctx.set_line_width(5); ctx.set_source_rgba(1, 1, 1, 0.7); ctx.move_to(700, 1190); ctx.line_to(770, 1080); ctx.stroke()
    rrect(ctx, 930, 1070, 100, 250, 8); ctx.set_source_rgba(*hexc('#8a5a2b')); ctx.fill(); circle(ctx, 1012, 1200, 7, hexc(YEL))
    # tall price sign at the back left
    rrect(ctx, 70, 760, 150, 260, 14); ctx.set_source_rgba(*hexc('#10132b')); ctx.fill()
    ctx.rectangle(135, 1020, 20, 300); ctx.set_source_rgba(*hexc('#6c757d')); ctx.fill()
    for k, (lab, col) in enumerate((("91", '#2ecc71'), ("95", YEL), ("98", '#4cc9f0'))):
        txt(ctx, lab, 112, 830 + k * 70, 34, hexc(col)); txt(ctx, "%.1f" % (189.9 + 12 * k), 178, 830 + k * 70, 26, (1, 1, 1, 1))
    # canopy overhead with pillars
    ctx.rectangle(30, 700, 36, 640); ctx.rectangle(1014, 700, 36, 640); ctx.set_source_rgba(*hexc('#d9dee3')); ctx.fill()
    rrect(ctx, -20, 612, W + 40, 100, 0); ctx.set_source_rgba(*hexc(RED)); ctx.fill()
    ctx.rectangle(-20, 690, W + 40, 22); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    for k in range(6): rrect(ctx, 40 + k * 180, 714, 120, 14, 7); ctx.set_source_rgba(*hexc('#fff3b0', 0.9)); ctx.fill()
    # forecourt
    ctx.rectangle(0, 1320, W, H - 1320); ctx.set_source_rgba(*hexc('#8d949c')); ctx.fill()
    ctx.set_line_width(4); ctx.set_source_rgba(*hexc('#7d848c')); ctx.move_to(0, 1320); ctx.line_to(W, 1320); ctx.stroke()
    for x in range(-40, W, 200): rrect(ctx, x + 60, 1790, 110, 18, 9); ctx.set_source_rgba(1, 1, 1, 0.8); ctx.fill()

def car(ctx, cx, gy, s, t, facing=-1.0, door=0.0, driver=False, col='#3a86ff', rumble=0.0, wheel=0.0, show_door=True):
    """Side view. Built facing right (+x); facing=-1 mirrors. Fuel door on the near side at the rear."""
    ctx.save(); ctx.translate(cx, gy + rumble * math.sin(t * 60)); ctx.scale(facing * s, s)
    ctx.save(); ctx.scale(1, 0.12); circle(ctx, 0, 0, 280, (0, 0, 0, 0.18)); ctx.restore()
    dark = hexc('#22223b')
    ctx.move_to(-170, -200); ctx.line_to(-118, -308); ctx.line_to(92, -308); ctx.line_to(172, -200); ctx.close_path(); ctx.set_source_rgba(*hexc(col)); ctx.fill()
    ctx.move_to(-148, -204); ctx.line_to(-106, -290); ctx.line_to(-22, -290); ctx.line_to(-22, -204); ctx.close_path(); ctx.set_source_rgba(*hexc('#cfeefe')); ctx.fill()
    ctx.move_to(-6, -204); ctx.line_to(-6, -290); ctx.line_to(84, -290); ctx.line_to(148, -204); ctx.close_path(); ctx.fill()
    if driver:                                                                 # Leo at the wheel
        ctx.save(); ctx.rectangle(-6, -290, 160, 86); ctx.clip()
        circle(ctx, 52, -236, 36, hexc('#c68642'))
        ctx.arc(52, -244, 38, math.pi, 2 * math.pi); ctx.close_path(); ctx.set_source_rgba(*hexc('#2a9d8f')); ctx.fill()
        rrect(ctx, 52, -252, 46, 10, 5); ctx.set_source_rgba(*hexc('#1f7a70')); ctx.fill()
        circle(ctx, 66, -232, 4.5, hexc('#2b2d42')); ctx.restore()
    rrect(ctx, -262, -212, 524, 160, 46); ctx.set_source_rgba(*hexc(col)); ctx.fill()
    rrect(ctx, -262, -128, 524, 22, 10); ctx.set_source_rgba(1, 1, 1, 0.35); ctx.fill()                  # stripe
    ctx.set_line_width(4); ctx.set_source_rgba(*hexc('#22223b', 0.35)); ctx.move_to(-14, -206); ctx.line_to(-14, -70); ctx.stroke()
    rrect(ctx, 20, -186, 44, 12, 6); ctx.set_source_rgba(*hexc('#22223b', 0.5)); ctx.fill()                 # handle
    e4.ell(ctx, 250, -170, 16, 20, hexc('#fff3b0')); rrect(ctx, -266, -186, 20, 40, 8); ctx.set_source_rgba(*hexc(RED)); ctx.fill()
    rrect(ctx, 150, -150, 60, 26, 8); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()                         # rental tag
    ctx.save(); ctx.translate(180, -137); ctx.scale(facing, 1); mv.font(ctx, 16); e = ctx.text_extents("RENT"); ctx.move_to(-e.x_advance / 2, 6); ctx.set_source_rgba(*dark); ctx.show_text("RENT"); ctx.restore()
    # fuel door (near side, rear quarter)
    if show_door: rrect(ctx, -238, -196, 46, 42, 10); ctx.set_source_rgba(*hexc('#2a66c9')); ctx.fill()
    if door > 0 and show_door:
        e4.ell(ctx, -215, -175, 16, 16, dark)
        ctx.save(); ctx.translate(-238, -175); ctx.scale(1 - 0.85 * door, 1); rrect(ctx, -46, -21, 46, 42, 10); ctx.set_source_rgba(*hexc('#5b9bff')); ctx.fill(); ctx.restore()
    for wx in (-165, 165):
        e4.ell(ctx, wx, -60, 66, 50, hexc('#2a66c9'))
        circle(ctx, wx, -50, 50, dark); circle(ctx, wx, -50, 22, hexc('#ced4da'))
        ctx.save(); ctx.translate(wx, -50); ctx.rotate(wheel)
        for k in range(4): ctx.rotate(math.pi / 2); rrect(ctx, -3, 6, 6, 14, 2); ctx.set_source_rgba(*hexc('#868e96')); ctx.fill()
        ctx.restore()
    ctx.restore()

def door_xy(cx=CX, facing=-1.0):
    return cx + facing * -215, CGY - 175

def hose(ctx, x1, y1, over=True):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(14); ctx.set_source_rgba(*hexc('#22223b'))
    ctx.move_to(432, 1300)
    if over: ctx.curve_to(470, 1240, (432 + x1) / 2 + 20, 1300, x1, y1)
    else: ctx.curve_to(470, 1420, x1 - 40, y1 + 60, x1, y1)
    ctx.stroke()

def nozzle(ctx, x, y, ang=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    rrect(ctx, -16, -20, 32, 56, 8); ctx.set_source_rgba(*hexc('#22223b')); ctx.fill()
    rrect(ctx, -6, 30, 12, 46, 4); ctx.set_source_rgba(*hexc('#adb5bd')); ctx.fill()
    ctx.restore()

def gauge_inset(ctx, a, t):
    if a <= 0: return
    ctx.save(); ctx.translate(540, 830); ctx.scale(0.7 + 0.3 * a, 0.7 + 0.3 * a); ctx.translate(-540, -830)
    rrect(ctx, 170, 650, 740, 360, 40); ctx.set_source_rgba(*hexc('#10132b', 0.96 * a)); ctx.fill()
    ctx.set_line_width(6); ctx.set_source_rgba(*hexc('#ffffff', 0.25 * a)); rrect(ctx, 170, 650, 740, 360, 40); ctx.stroke()
    gx, gy0, r = 540, 960, 230
    ctx.set_line_width(14); ctx.set_source_rgba(1, 1, 1, a); ctx.arc(gx, gy0, r, math.pi * 1.1, math.pi * 1.9); ctx.stroke()
    ctx.set_source_rgba(*hexc(RED, a)); ctx.arc(gx, gy0, r, math.pi * 1.1, math.pi * 1.2); ctx.stroke()
    txt(ctx, "E", gx - r * math.cos(0.1 * math.pi) - 14, gy0 - r * math.sin(0.1 * math.pi) + 50, 40, hexc(RED, a))
    txt(ctx, "F", gx + r * math.cos(0.1 * math.pi) + 14, gy0 - r * math.sin(0.1 * math.pi) + 50, 40, (1, 1, 1, a))
    ang = math.pi * 1.14
    ctx.set_line_width(10); ctx.set_source_rgba(*hexc('#ff8c42', a)); ctx.move_to(gx, gy0); ctx.line_to(gx + 200 * math.cos(ang), gy0 + 200 * math.sin(ang)); ctx.stroke()
    circle(ctx, gx, gy0, 18, hexc('#ff8c42', a))
    # pump icon + the famous little arrow
    px, py = 540, 830
    rrect(ctx, px - 30, py - 50, 60, 90, 8); ctx.set_source_rgba(1, 1, 1, a); ctx.fill()
    rrect(ctx, px - 20, py - 40, 40, 26, 4); ctx.set_source_rgba(*hexc('#10132b', a)); ctx.fill()
    ctx.set_line_width(7); ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(px + 30, py - 30); ctx.line_to(px + 52, py - 10); ctx.line_to(px + 52, py + 30); ctx.stroke()
    blink = 1.0 if int(t * 5) % 2 == 0 else 0.55
    sc = 1 + 0.15 * math.sin(t * 10)
    ctx.save(); ctx.translate(px - 90, py - 5); ctx.scale(sc, sc)
    ctx.move_to(-30, 0); ctx.line_to(14, -28); ctx.line_to(14, 28); ctx.close_path(); ctx.set_source_rgba(*hexc(YEL, a * blink)); ctx.fill(); ctx.restore()
    ctx.set_line_width(5); ctx.set_source_rgba(*hexc(YEL, a)); ctx.arc(px - 92, py - 5, 58, 0, 2 * math.pi); ctx.stroke()
    ctx.restore()

def lapx(t, t0, dur=1.0):
    """Car parked at CX facing left; drives off left, comes back in from the right."""
    p = clamp01((t - t0) / dur)
    if p <= 0 or p >= 1: return CX
    if p < 0.5: k = p / 0.5; return lerp(CX, -420, k * k)
    k = (p - 0.5) / 0.5; return lerp(1500, CX, 1 - (1 - k) ** 2)

# ------------------------------------------------------------ scenes
def s0(ctx, t, d):
    station_bg(ctx, t); pump(ctx, t)
    nozzle(ctx, 432, 1280)
    wren(ctx, WX, GY, WS, t, "point", expr="happy", hand=(110, -200))
    cxp = lerp(980, CX, 1 - (1 - clamp01(t / 0.9)) ** 2)
    out = t > 1.15
    car(ctx, cxp, CGY, 1.0, t, -1, door=ramp(t, 1.55, 1.75), driver=not out, wheel=-(cxp - CX) / 50)
    if out: kid(ctx, LX, GY, LS, t, "smile" if t < 1.75 else "shock", (-150, -230) if t < 2.3 else (0, -200))
    dx, dy = door_xy()
    if 1.75 < t < 2.05: burst(ctx, dx, dy, 1 - (t - 1.75) / 0.3, 90)
    sfx(ctx, "WRONG SIDE!", 440, 1300 - 10 * ramp(t, 1.75, 1.9), ramp(t, 1.75, 1.9) * (1 - ramp(t, 3.4, 3.6)), RED, 52, -0.08)
    bubble_ml(ctx, 680, 1080, ["Easy.", "Fill her up!"], 42, ramp(t, 1.2, 1.4) * (1 - ramp(t, 1.75, 1.9)), (LX - 10, 1340))
    bubble_ml(ctx, 690, 1080, ["Hose is over THERE.", "Cap is over HERE."], 40, ramp(t, 2.3, 2.5), (LX - 10, 1340))
    header(ctx, ease(t / 0.2 + 1), "RENTAL CAR, FIRST FILL-UP", "Which side is the petrol cap?", "Leo guesses.", -0.3, t, main_size=54)
    meter(ctx, "PETROL CAP SIDE", "the WRONG one" if t > 1.75 else "???", col=RED if t > 1.75 else YEL); wm(ctx)

def s1(ctx, t, d):
    station_bg(ctx, t); pump(ctx, t); nozzle(ctx, 432, 1280)
    wren(ctx, WX, GY, WS, t, "point", expr="happy" if t < 3.3 else "shock", hand=(110, -200))
    T0 = (0.3, 1.3, 2.3)
    x = CX
    for t0 in T0:
        if t0 < t < t0 + 1.0: x = lapx(t, t0)
    n = sum(1 for t0 in T0 if t >= t0 + 1.0)
    moving = any(t0 < t < t0 + 1.0 for t0 in T0)
    car(ctx, x, CGY, 1.0, t, -1, door=0 if moving else 1, driver=True, rumble=1.5 if moving else 0, wheel=-x / 50 + t * 4 * moving)
    dx, dy = door_xy()
    for t0 in T0:
        k = t - (t0 + 1.0)
        if 0 < k < 0.3: burst(ctx, dx, dy, 1 - k / 0.3, 80)
    if n and not moving: sfx(ctx, "STILL WRONG!", 610, 1300, ramp(t, 1.3 if n == 1 else (2.3 if n == 2 else 3.3), 1.45 if n == 1 else (2.45 if n == 2 else 3.45)), RED, 46, -0.08)
    if moving:
        for k in range(3):
            ph = (t * 3 + k / 3) % 1; circle(ctx, x + 300 + ph * 80, CGY - 60 - ph * 30, 14 + 20 * ph, (1, 1, 1, 0.5 * (1 - ph)))
    bubble_ml(ctx, 700, 1050, ["Three laps,", "dear. Lovely."], 40, ramp(t, 3.5, 3.7), (WX - 30, 1150))
    header(ctx, ease(t / 0.2), "PLAN B: DRIVE ROUND AGAIN", "Lap 1. Lap 2. Lap 3.", "Same side. Every time.", 2.4, t, main_size=56)
    meter(ctx, "LAPS OF THE PUMP", "%d" % n); wm(ctx)

def s2(ctx, t, d):
    station_bg(ctx, t); pump(ctx, t, holster=True)
    car(ctx, -150, CGY, 1.0, t, 1, col='#adb5bd')                              # the queue behind
    wren(ctx, WX, GY, WS, t, "point", expr="happy" if t < 2.3 else "shock", hand=(110, -200))
    car(ctx, CX, CGY, 1.0, t, -1, door=1.0)
    RX, RY, RS = 470, 1386, 0.8                                                # Leo up on the roof
    up = ramp(t, 0.15, 0.6); fall = clamp01((t - 2.35) / 0.55)
    tip = 12 * abs(math.sin(t * 9)) * (1 if 0.9 < t < 2.3 else 0)
    if t < 2.35:
        kx, ky, ks = lerp(LX, RX, up), lerp(GY, RY, up) - 160 * math.sin(math.pi * up) - tip, lerp(LS, RS, up); rot = 0.0
    else:
        kx, ky, ks = lerp(RX, LX, fall), lerp(RY, GY, fall * fall) - 120 * math.sin(math.pi * fall), lerp(RS, LS, fall); rot = 2 * math.pi * ease(fall)
    hold = t < 2.35
    hl = (130, -110) if (hold and up > 0.5) else (0, -320)
    snap = ramp(t, 2.3, 2.55)
    nx0, ny0 = kx + hl[0] * ks, ky + hl[1] * ks - 20
    if up < 0.5: nx0, ny0 = 432, 1280
    nx, ny = lerp(nx0, 432, snap), lerp(ny0, 1280, snap)
    if up > 0.0: hose(ctx, nx, ny - 18, over=True)
    nozzle(ctx, nx, ny, -0.25 * (1 - snap))
    dx, dy = door_xy()
    if 0.9 < t < 2.3:                                                          # the missing 20 cm
        ctx.set_line_width(6); ctx.set_source_rgba(*hexc(RED)); ctx.set_dash([12, 10]); ctx.move_to(nx + 14, ny + 80); ctx.line_to(dx, dy - 8); ctx.stroke(); ctx.set_dash([])
        rrect(ctx, 672, 1418, 150, 56, 28); ctx.set_source_rgba(1, 1, 1, 0.95); ctx.fill()
        sfx(ctx, "20 cm", 747, 1460, 1.0, RED, 38, 0)
    ctx.save(); ctx.translate(kx, ky - 170 * ks); ctx.rotate(rot); ctx.translate(-kx, -(ky - 170 * ks))
    kid(ctx, kx, ky, ks, t, "flat" if t < 2.35 else "shock", hl)
    ctx.restore()
    if 2.4 < t < 2.75: burst(ctx, 450, 1270, 1 - (t - 2.4) / 0.35, 110)
    if 2.9 < t < 3.2: burst(ctx, LX, GY - 10, 1 - (t - 2.9) / 0.3, 90)
    sfx(ctx, "SNAP!", 560, 1200, ramp(t, 2.35, 2.45) * (1 - ramp(t, 3.0, 3.2)), RED, 54, -0.1)
    sfx(ctx, "HONK!", 160, 1300, ramp(t, 1.6, 1.7) * (1 - ramp(t, 2.1, 2.2)) + ramp(t, 3.3, 3.4), '#10132b', 44, 0.1)
    bubble_ml(ctx, 660, 960, ["Come ON...", "20 more cm!"], 40, ramp(t, 1.0, 1.2) * (1 - ramp(t, 2.25, 2.4)), (RX + 20, 1060))
    bubble_ml(ctx, 690, 1060, ["Need a hand,", "dear?"], 42, ramp(t, 3.3, 3.5), (WX - 30, 1150))
    header(ctx, ease(t / 0.2), "PLAN C: STRETCH THE HOSE", "Leo climbs on the roof...", "20 cm short.", 1.0, t, main_size=54)
    meter(ctx, "HOSE: 2.5 m   NEEDED", "2.7 m", col=RED); wm(ctx)

def s3(ctx, t, d):
    station_bg(ctx, t)
    spin = ramp(t, 2.0, 2.5)
    face = -math.cos(math.pi * spin)
    lit = 0.0 if t < 2.6 else 42.0 * ramp(t, 2.6, 3.6)
    pump(ctx, t, litres=lit if t > 2.6 else None, holster=t < 2.5)
    if t < 2.5: nozzle(ctx, 432, 1280)
    else:                                                                      # nozzle goes straight in, far side
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(14); ctx.set_source_rgba(*hexc('#22223b'))
        ctx.move_to(432, 1300); ctx.curve_to(400, 1380, 300, 1420, 230, 1470); ctx.stroke()
    wren(ctx, WX, GY, WS, t, "point" if t < 2.6 else "cheer", expr="happy", hand=(-150, -330))
    car(ctx, CX, CGY, max(0.05, abs(face)) * 1.0, t, 1 if face >= 0 else -1, door=0, driver=False, show_door=face < 0)
    if 1.95 < t < 2.55:
        for k in range(4):
            ph = (t * 4 + k / 4) % 1; ctx.set_line_width(6); ctx.set_source_rgba(1, 1, 1, 0.8 * (1 - ph)); ctx.arc(CX, CGY - 180, 200 + 100 * ph, 0.2 + k, 1.2 + k); ctx.stroke()
    if 2.6 < t < 3.0: burst(ctx, 345, 1170, 1 - (t - 2.6) / 0.4, 130)
    kid(ctx, LX, GY, LS, t, "shock" if t < 2.6 else "smile", (0, -200))
    gauge_inset(ctx, ramp(t, 0.25, 0.5) * (1 - ramp(t, 1.9, 2.1)), t)
    bubble_ml(ctx, 640, 1100, ["There's an ARROW?!"], 42, ramp(t, 0.9, 1.1) * (1 - ramp(t, 1.9, 2.05)), (LX - 10, 1320))
    bubble_ml(ctx, 690, 1070, ["It's been there", "all along, dear."], 40, ramp(t, 2.7, 2.9), (WX - 30, 1150))
    header(ctx, ease(t / 0.2), "WREN CHECKS THE DASHBOARD", "That little arrow by the pump", "points to the cap.", 0.5, t, main_size=48)
    if t < 2.6: meter(ctx, "ARROW SAYS", "LEFT", col=YEL)
    else: meter(ctx, "TANK", "FULL" if lit > 41.9 else "%.0f L" % lit, col=GREEN)
    wm(ctx)

def gauge_icon(ctx, x, y, s, t):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(0.08 * math.sin(t * 3))
    circle(ctx, 0, 0, 90, hexc('#10132b'))
    rrect(ctx, -22, -40, 44, 66, 6); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    rrect(ctx, -14, -32, 28, 18, 3); ctx.set_source_rgba(*hexc('#10132b')); ctx.fill()
    ctx.move_to(-72, -6); ctx.line_to(-40, -26); ctx.line_to(-40, 14); ctx.close_path(); ctx.set_source_rgba(*hexc(YEL)); ctx.fill()
    ctx.restore()

def s4(ctx, t, d):
    mv.vgrad(ctx, '#fff3e0', '#ffd6a5')
    pop = ease(t / 0.4)
    wren(ctx, 540, 1640, 1.0 * (0.92 + 0.08 * pop), t, "wave")
    gauge_icon(ctx, 800, 1540, 0.9, t)
    a = ease(t / 0.3)
    ctext(ctx, "Wren: “Follow the arrow.”", 205 - (1 - a) * 20, 60, hexc('#22223b', a), maxw=940)
    ctext(ctx, "Leo: “I did three laps.”", 290, 60, hexc(RED, ease((t - 0.5) / 0.3)), maxw=940)
    a2 = ease((t - 1.0) / 0.3)
    mv.font(ctx, 54); s_ = "@wrentrips"; e = ctx.text_extents(s_)
    rrect(ctx, (W - e.x_advance) / 2 - 40, 400, e.x_advance + 80, 100, 50); ctx.set_source_rgba(*hexc(RED, a2)); ctx.fill()
    ctx.move_to((W - e.x_advance) / 2, 468); ctx.set_source_rgba(1, 1, 1, a2); ctx.show_text(s_)
    ctext(ctx, "Follow for more Leo & Wren", 560, 44, hexc('#5c2a1e', ease((t - 1.4) / 0.3)), bold=False)
    ctext(ctx, "Did you know about the arrow?", 625, 38, hexc('#5c2a1e', ease((t - 1.8) / 0.3)), bold=False, maxw=980)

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
        picks = [(s0, 0.0), (s0, 1.3), (s0, 3.0), (s1, 0.8), (s1, 1.6), (s1, 3.9), (s2, 1.5), (s2, 2.6), (s2, 3.9), (s3, 1.2), (s3, 2.25), (s3, 3.6), (s4, 2.6)]
        dmap = {fn: d for fn, d in SCENES}; ims = []
        for i, (fn, tt) in enumerate(picks):
            p = f"{OUT}/prev_{i}.png"; frame(fn, tt, dmap[fn]).write_to_png(p)
            ims.append(Image.open(p).convert("RGB").resize((300, 533)))
        c = Image.new("RGB", (310 * 7, 543 * 2), "white")
        for i, im in enumerate(ims): c.paste(im, ((i % 7) * 310, (i // 7) * 543))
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

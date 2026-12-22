"""ep57 - Hotel lift, 12th floor: Leo is in a hurry and jabs the 'close doors' button 38 times. The doors do not care. Plan A: press harder: he leans his whole arm on the panel and lights up EVERY floor. Wren: 'Stairs it is, love.' The lift stops at 11, 10, 9... and at floor 9 Wren jogs past the open doors, waving. Ground floor: the doors finally open and Wren is already in the lobby with two coffees. 'Stairs have no buttons, love.' 'I pressed it 38 times!'"""
import cairo, math, random, subprocess, os, sys
import make_video as mv
from make_video import W, H, hexc, circle, rrect, ctext, ease, wren
import ep4 as e4
from ep5 import kid
from ep7 import wm, header
from ep9 import bubble_ml, burst

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep57"))
os.makedirs(OUT, exist_ok=True)
RED = '#e63946'; YEL = '#ffd166'; NAVY = '#22223b'; GREEN = '#2a9d8f'
def clamp01(x): return max(0.0, min(1.0, x))
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return ease(clamp01((t - a) / (b - a)))
def pop(t, t0, t1): return ramp(t, t0, t0 + 0.15) * (1 - ramp(t, t1 - 0.12, t1))
GY = 1700

def meter(ctx, label, val, a=1.0, col=YEL):
    rrect(ctx, 90, 524, 900, 60, 30); ctx.set_source_rgba(*hexc('#10132b', 0.92 * a)); ctx.fill()
    mv.font(ctx, 26); ctx.move_to(122, 564); ctx.set_source_rgba(1, 1, 1, a); ctx.show_text(label)
    mv.font(ctx, 34); e = ctx.text_extents(val); ctx.move_to(960 - e.x_advance, 566); ctx.set_source_rgba(*hexc(col, a)); ctx.show_text(val)

def txt(ctx, s, x, y, size, col, center=True, bold=True):
    mv.font(ctx, size, bold); e = ctx.text_extents(s); ctx.move_to(x - (e.x_advance / 2 if center else 0), y); ctx.set_source_rgba(*col); ctx.show_text(s)

def sfx(ctx, s, x, y, a, col=RED, size=50, rot=-0.1):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(0.7 + 0.3 * a, 0.7 + 0.3 * a)
    mv.font(ctx, size); e = ctx.text_extents(s)
    rrect(ctx, -e.x_advance / 2 - 18, -size * 0.95, e.x_advance + 36, size * 1.3, 18); ctx.set_source_rgba(1, 1, 1, 0.95 * a); ctx.fill()
    txt(ctx, s, 0, 0, size, hexc(col, a)); ctx.restore()

# ------------------------------------------------------------ props
def close_icon(ctx, x, y, r, col):
    """the ▶|◀ 'close doors' symbol"""
    ctx.set_source_rgba(*col)
    ctx.move_to(x - r, y - r * 0.6); ctx.line_to(x - r * 0.15, y); ctx.line_to(x - r, y + r * 0.6); ctx.close_path(); ctx.fill()
    ctx.move_to(x + r, y - r * 0.6); ctx.line_to(x + r * 0.15, y); ctx.line_to(x + r, y + r * 0.6); ctx.close_path(); ctx.fill()
    ctx.rectangle(x - r * 0.06, y - r * 0.7, r * 0.12, r * 1.4); ctx.fill()

def open_icon(ctx, x, y, r, col):
    ctx.set_source_rgba(*col)
    ctx.move_to(x - r * 0.15, y - r * 0.6); ctx.line_to(x - r, y); ctx.line_to(x - r * 0.15, y + r * 0.6); ctx.close_path(); ctx.fill()
    ctx.move_to(x + r * 0.15, y - r * 0.6); ctx.line_to(x + r, y); ctx.line_to(x + r * 0.15, y + r * 0.6); ctx.close_path(); ctx.fill()
    ctx.rectangle(x - r * 0.06, y - r * 0.7, r * 0.12, r * 1.4); ctx.fill()

PX, PY = 810, 1040          # button panel top-left
CLOSE_BTN = (PX + 82, PY + 390)
def panel(ctx, lit=(), close_glow=0.0):
    rrect(ctx, PX, PY, 120, 430, 16); ctx.set_source_rgba(*hexc('#c9ced6')); ctx.fill()
    ctx.set_line_width(4); rrect(ctx, PX, PY, 120, 430, 16); ctx.set_source_rgba(*hexc('#8d96a3')); ctx.stroke()
    labels = ['11', '12', '9', '10', '7', '8', '5', '6', '3', '4', '1', '2', 'G']
    for i, lab in enumerate(labels[:12]):
        bx, by = PX + 34 + (i % 2) * 52, PY + 40 + (i // 2) * 50
        on = lab in lit
        circle(ctx, bx, by, 20, hexc('#ffd166' if on else '#eef1f4'))
        if on: circle(ctx, bx, by, 26, hexc('#ffd166', 0.35))
        txt(ctx, lab, bx, by + 8, 20, hexc(NAVY))
    gx, gy = PX + 60, PY + 340
    on = 'G' in lit
    circle(ctx, gx, gy, 20, hexc('#ffd166' if on else '#eef1f4'))
    if on: circle(ctx, gx, gy, 26, hexc('#ffd166', 0.35))
    txt(ctx, 'G', gx, gy + 8, 20, hexc(NAVY))
    circle(ctx, PX + 34, PY + 390, 20, hexc('#eef1f4')); open_icon(ctx, PX + 34, PY + 390, 12, hexc(NAVY))
    cx, cy = CLOSE_BTN
    if close_glow > 0: circle(ctx, cx, cy, 30 + 8 * close_glow, hexc(GREEN, 0.4 * close_glow))
    circle(ctx, cx, cy, 20, hexc('#7fe0c9' if close_glow > 0.3 else '#eef1f4')); close_icon(ctx, cx, cy, 12, hexc(NAVY))

def indicator(ctx, x, y, floor, arrow=True):
    rrect(ctx, x - 90, y, 180, 64, 14); ctx.set_source_rgba(*hexc('#10132b')); ctx.fill()
    txt(ctx, floor, x + 20, y + 49, 42, hexc('#ff9f1c'))
    if arrow:
        ctx.move_to(x - 64, y + 20); ctx.line_to(x - 34, y + 20); ctx.line_to(x - 49, y + 46); ctx.close_path(); ctx.set_source_rgba(*hexc('#ff9f1c')); ctx.fill()

def coffee(ctx, x, y, s=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.move_to(-30, -70); ctx.line_to(30, -70); ctx.line_to(22, 10); ctx.line_to(-22, 10); ctx.close_path(); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    ctx.rectangle(-27, -40, 52, 26); ctx.set_source_rgba(*hexc('#a0522d')); ctx.fill()
    rrect(ctx, -36, -86, 72, 20, 8); ctx.set_source_rgba(*hexc('#5c3a21')); ctx.fill()
    ctx.restore()

def steam(ctx, x, y, t):
    for k in range(3):
        ph = (t * 0.8 + k / 3) % 1
        circle(ctx, x - 14 + k * 14 + 6 * math.sin(t * 3 + k), y - ph * 70, 7 + 6 * ph, (1, 1, 1, 0.6 * (1 - ph)))

def sweat(ctx, x, y, t):
    for k, (dx, dy) in enumerate(((-70, -20), (70, -40), (80, 10))):
        ph = (t * 1.6 + k * 0.3) % 1
        ctx.save(); ctx.translate(x + dx, y + dy + ph * 40)
        ctx.move_to(0, -16); ctx.curve_to(10, 0, 10, 10, 0, 12); ctx.curve_to(-10, 10, -10, 0, 0, -16)
        ctx.set_source_rgba(*hexc('#7cc6fe', 1 - ph)); ctx.fill(); ctx.restore()

def plant(ctx, x, y, s=1.0, t=0.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.move_to(-50, -90); ctx.line_to(50, -90); ctx.line_to(38, 0); ctx.line_to(-38, 0); ctx.close_path(); ctx.set_source_rgba(*hexc('#c1583a')); ctx.fill()
    for k in range(7):
        a = -math.pi / 2 + (k - 3) * 0.35 + 0.04 * math.sin(t * 2 + k)
        ctx.save(); ctx.translate(0, -90); ctx.rotate(a)
        e4.ell(ctx, 80, 0, 80, 22, hexc('#3a8f5c' if k % 2 else '#4caf6e')); ctx.restore()
    ctx.restore()

# ------------------------------------------------------------ lift seen from the landing
LX0, LX1, LY0, LY1 = 140, 940, 690, 1720
def landing(ctx, t, floor="12", stairs=True):
    mv.vgrad(ctx, '#f3e3cc', '#e6cfae')
    ctx.set_line_width(3); ctx.set_source_rgba(1, 1, 1, 0.3)
    for x in range(-40, W + 100, 90): ctx.move_to(x, 600); ctx.line_to(x, LY1); ctx.stroke()
    ctx.rectangle(0, LY1, W, H - LY1); ctx.set_source_rgba(*hexc('#9b2f3a')); ctx.fill()                   # carpet
    for k in range(10): ctx.rectangle(k * 120, LY1 + 30, 60, 8); ctx.set_source_rgba(*hexc('#b8434f')); ctx.fill()
    rrect(ctx, LX0 - 30, LY0 - 30, LX1 - LX0 + 60, LY1 - LY0 + 30, 10); ctx.set_source_rgba(*hexc('#b8a07a')); ctx.fill()   # frame
    indicator(ctx, (LX0 + LX1) / 2, 604, floor)
    if stairs:
        rrect(ctx, 950, 690, 118, 66, 10); ctx.set_source_rgba(*hexc(GREEN)); ctx.fill()
        txt(ctx, "STAIRS", 1009, 732, 24, (1, 1, 1, 1))
        ctx.set_line_width(6); ctx.set_source_rgba(*hexc(GREEN)); ctx.move_to(990, 790); ctx.line_to(1030, 790); ctx.stroke()
        ctx.move_to(1030, 776); ctx.line_to(1052, 790); ctx.line_to(1030, 804); ctx.close_path(); ctx.fill()

def car_inside(ctx, x0, x1, y0, y1):
    g = cairo.LinearGradient(x0, 0, x1, 0)
    for k, c in ((0, '#aeb6c1'), (0.5, '#dfe4ea'), (1, '#aeb6c1')): g.add_color_stop_rgb(k, *hexc(c)[:3])
    ctx.set_source(g); ctx.rectangle(x0, y0, x1 - x0, y1 - y0); ctx.fill()
    for k in range(1, 4):
        xx = x0 + (x1 - x0) * k / 4; ctx.rectangle(xx - 2, y0, 4, y1 - y0 - 90); ctx.set_source_rgba(*hexc('#98a1ad', 0.6)); ctx.fill()
    rrect(ctx, x0 + 10, y1 - 470, x1 - x0 - 20, 18, 9); ctx.set_source_rgba(*hexc('#8d96a3')); ctx.fill()   # handrail
    ctx.rectangle(x0, y1 - 90, x1 - x0, 90); ctx.set_source_rgba(*hexc('#5b6270')); ctx.fill()                  # floor
    circle(ctx, (x0 + x1) / 2, y0 + 30, 16, hexc('#fff6d5'))

def doors(ctx, x0, x1, y0, y1, o):
    """o = 1 fully open, 0 closed"""
    half = (x1 - x0) / 2; w = half * (1 - o)
    if w <= 0.5: return
    for left in (True, False):
        xa = x0 if left else x1 - w
        g = cairo.LinearGradient(xa, 0, xa + w, 0); g.add_color_stop_rgb(0, *hexc('#c5ccd5')[:3]); g.add_color_stop_rgb(1, *hexc('#e9edf1')[:3])
        ctx.set_source(g); ctx.rectangle(xa, y0, w, y1 - y0); ctx.fill()
        ctx.set_source_rgba(*hexc('#9aa3ae')); ctx.rectangle(xa + w - 3 if left else xa, y0, 3, y1 - y0); ctx.fill()

def leo_press(t, rate, t0, t1):
    """hands bounce on the close button"""
    hx = (CLOSE_BTN[0] - 740) / 0.95; hy = (CLOSE_BTN[1] - GY) / 0.95
    if t0 < t < t1:
        ph = ((t - t0) * rate) % 1; return (hx - 6 * math.sin(ph * math.pi), hy + 16 * math.sin(ph * math.pi)), ph
    return (hx - 6, hy + 16), 0.5

WREN_X = 440
def s0(ctx, t, d):
    landing(ctx, t)
    car_inside(ctx, LX0, LX1, LY0, LY1)
    n = int(38 * clamp01((t - 0.3) / 3.1))
    rate = 38 / 3.1
    hands, ph = leo_press(t, rate, 0.3, 3.4)
    panel(ctx, lit=('G',), close_glow=(1 - ph) if 0.3 < t < 3.4 else 0)
    wren(ctx, WREN_X, GY, 1.0, t, "point", expr="happy", hand=(130, -300))
    kid(ctx, 740, GY, 0.95, t, "flat" if t < 1.5 else "shock", hands)
    doors(ctx, LX0, LX1, LY0, LY1, 1.0 - 0.04 * math.sin(t * 7) * ramp(t, 1.0, 1.4))
    bubble_ml(ctx, 790, 960, ["Close.", "CLOSE!"], 46, ramp(t, 2.2, 2.4), (760, 1330))
    bubble_ml(ctx, 360, 860, ["Patience,", "love."], 40, ramp(t, 2.9, 3.1), (430, 1060))
    header(ctx, ease(t / 0.2 + 1), "HOTEL LIFT, 12TH FLOOR", "Leo is in a hurry.", "The doors are not.", -0.3, t, main_size=56)
    meter(ctx, "“CLOSE DOORS” PRESSES", "%d" % n); wm(ctx)

def s1(ctx, t, d):
    landing(ctx, t)
    car_inside(ctx, LX0, LX1, LY0, LY1)
    slam = ramp(t, 1.15, 1.35)
    lit = ('G',) if t < 1.4 else ('G', '1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12')
    if t < 1.1:
        hands, ph = leo_press(t, 18, 0.0, 1.1); glow = 1 - ph
    else:
        hx = (PX + 60 - 740) / 0.95; hy = (PY + 200 - GY) / 0.95
        hands = (lerp((CLOSE_BTN[0] - 740) / 0.95, hx, slam), lerp((CLOSE_BTN[1] - GY) / 0.95, hy, slam)); glow = 0
    panel(ctx, lit=lit, close_glow=glow)
    if 1.35 < t < 1.75: burst(ctx, PX + 60, PY + 220, 1 - (t - 1.35) / 0.4, 140)
    kid(ctx, 740, GY, 0.95, t, "flat" if t < 1.4 else "shock", hands)
    walking = t > 2.7
    wx = lerp(WREN_X, 1250, ramp(t, 2.7, 3.9))
    if not walking: wren(ctx, wx, GY, 1.0, t, "point", expr="happy" if t < 1.5 else "shock", hand=(130, -300))
    o = 1 - ramp(t, 3.4, 4.25)
    doors(ctx, LX0, LX1, LY0, LY1, o)
    if walking: wren(ctx, wx, GY + 40, 1.0, t * 1.6, "wave", expr="happy")
    sfx(ctx, "BONK!", 690, 900, pop(t, 1.3, 1.95), RED, 52, 0.1)
    bubble_ml(ctx, 760, 960, ["Oops."], 46, pop(t, 1.95, 2.7), (760, 1330))
    bubble_ml(ctx, 400, 830, ["Stairs it is,", "love."], 40, ramp(t, 2.3, 2.5) * (1 - ramp(t, 3.6, 3.8)), (wx, 1050))
    header(ctx, ease(t / 0.2), "PLAN A: PRESS HARDER", "Leo uses his whole arm.", "He presses EVERY floor.", 1.4, t, main_size=56)
    meter(ctx, "STOPS BEFORE THE LOBBY", "1" if t < 1.4 else "12"); wm(ctx)

# ------------------------------------------------------------ inside the car, looking out
DX0, DX1, DY0, DY1 = 230, 850, 720, 1600
def hallway(ctx, t, floor, wren_k=None):
    ctx.save(); ctx.rectangle(DX0, DY0, DX1 - DX0, DY1 - DY0); ctx.clip()
    mv.vgrad(ctx, '#f6e8d6', '#ead7bf')
    ctx.rectangle(DX0, 1480, DX1 - DX0, DY1 - 1480); ctx.set_source_rgba(*hexc('#9b2f3a')); ctx.fill()
    rrect(ctx, 300, 860, 200, 150, 10); ctx.set_source_rgba(*hexc('#8ecae6')); ctx.fill()                         # framed picture
    ctx.set_line_width(10); rrect(ctx, 300, 860, 200, 150, 10); ctx.set_source_rgba(*hexc('#b08900')); ctx.stroke()
    circle(ctx, 440, 900, 22, hexc('#ffd166'))
    ctx.move_to(310, 1000); ctx.line_to(380, 930); ctx.line_to(450, 1000); ctx.close_path(); ctx.set_source_rgba(*hexc('#3a8f5c')); ctx.fill()
    rrect(ctx, 600, 860, 160, 110, 14); ctx.set_source_rgba(*hexc('#3d405b')); ctx.fill()
    txt(ctx, floor, 680, 940, 64, (1, 1, 1, 1))
    plant(ctx, 700, 1500, 1.1, t)
    if wren_k is not None:
        wren(ctx, lerp(150, 950, wren_k), 1540, 0.6, t * 1.8, "wave", expr="happy")
    ctx.restore()

def s2(ctx, t, d):
    # car walls
    mv.vgrad(ctx, '#c7ced7', '#aeb6c1')
    for k in range(6): ctx.rectangle(k * 200 + 90, 600, 4, 1100); ctx.set_source_rgba(*hexc('#98a1ad', 0.6)); ctx.fill()
    ctx.rectangle(0, 1600, W, H - 1600); ctx.set_source_rgba(*hexc('#5b6270')); ctx.fill()
    for k in range(9): ctx.rectangle(k * 130, 1640 + (k % 2) * 60, 70, 6); ctx.set_source_rgba(*hexc('#6c7482')); ctx.fill()
    cyc = [(0.1, '11'), (1.3, '10'), (2.5, '9')]
    floor = '12'; o = 0.0; wk = None; stops = 0
    for i, (t0, f) in enumerate(cyc):
        if t >= t0: floor = f; stops = i + 1
        hold = 1.0 if i == 2 else 0.55
        oo = ramp(t, t0 + 0.1, t0 + 0.4) * (1 - ramp(t, t0 + 0.4 + hold, t0 + 0.7 + hold))
        o = max(o, oo)
    if t > 2.55: wk = clamp01((t - 2.55) / 0.85)
    rrect(ctx, DX0 - 26, DY0 - 26, DX1 - DX0 + 52, DY1 - DY0 + 26, 8); ctx.set_source_rgba(*hexc('#8d96a3')); ctx.fill()
    hallway(ctx, t, floor, wk)
    doors(ctx, DX0, DX1, DY0, DY1, o)
    indicator(ctx, (DX0 + DX1) / 2, 620, floor)
    for i, (t0, f) in enumerate(cyc):
        sfx(ctx, "DING!", 540, 800, pop(t, t0, t0 + 0.6), GREEN, 52, -0.08 + 0.08 * i)
    kid(ctx, 950, 1760, 0.95, t, "flat" if t < 2.8 else "shock", (0, -150))
    if t > 0.6: sweat(ctx, 950, 1760 - 300, t)
    bubble_ml(ctx, 500, 1080, ["Is she...", "BEATING me?!"], 42, ramp(t, 3.4, 3.55), (930, 1400))
    header(ctx, ease(t / 0.2), "PLAN A BACKFIRES", "It stops at every floor.", "Every. Single. Floor.", 1.2, t, main_size=56)
    meter(ctx, "STOPS SO FAR", "%d of 12" % stops); wm(ctx)

# ------------------------------------------------------------ lobby
def s3(ctx, t, d):
    mv.vgrad(ctx, '#fff1dc', '#f1dcc0')
    ctx.set_line_width(3); ctx.set_source_rgba(1, 1, 1, 0.4)
    for x in range(-40, W + 100, 90): ctx.move_to(x, 600); ctx.line_to(x, 1720); ctx.stroke()
    ctx.rectangle(0, 1720, W, H - 1720); ctx.set_source_rgba(*hexc('#d9c4a5')); ctx.fill()                 # marble floor
    for k in range(8): ctx.rectangle(k * 150 - 20, 1720, 6, H - 1720); ctx.set_source_rgba(*hexc('#c7b08d')); ctx.fill()
    rrect(ctx, 700, 700, 330, 90, 16); ctx.set_source_rgba(*hexc(NAVY)); ctx.fill(); txt(ctx, "LOBBY", 865, 765, 46, hexc(YEL))
    plant(ctx, 1010, 1720, 1.3, t)
    x0, x1, y0, y1 = 110, 610, 760, 1720
    rrect(ctx, x0 - 26, y0 - 26, x1 - x0 + 52, y1 - y0 + 26, 10); ctx.set_source_rgba(*hexc('#b8a07a')); ctx.fill()
    car_inside(ctx, x0, x1, y0, y1)
    indicator(ctx, (x0 + x1) / 2, 650, "G", arrow=False)
    kid(ctx, 380, GY, 0.95, t, "shock" if t < 2.4 else "flat", (0, -150))
    sweat(ctx, 380, GY - 300, t)
    doors(ctx, x0, x1, y0, y1, ramp(t, 0.2, 0.7))
    sfx(ctx, "DING!", 360, 1040, pop(t, 0.2, 0.9), GREEN, 52, -0.08)
    hand = (120, -330)
    wren(ctx, 800, GY, 1.05, t, "point", expr="happy", hand=hand)
    hxw, hyw = 800 + hand[0] * 1.05, GY + hand[1] * 1.05
    coffee(ctx, hxw + 4, hyw + 30, 1.0); coffee(ctx, hxw + 66, hyw + 40, 1.0)
    steam(ctx, hxw + 4, hyw - 70, t); steam(ctx, hxw + 66, hyw - 60, t)
    bubble_ml(ctx, 370, 1040, ["HOW?!"], 50, pop(t, 1.0, 2.3), (380, 1330))
    bubble_ml(ctx, 640, 870, ["Stairs have no", "buttons, love."], 40, ramp(t, 2.3, 2.5), (800, 1050))
    header(ctx, ease(t / 0.2), "GROUND FLOOR, AT LAST", "Wren is already there.", "With two coffees.", 0.9, t, main_size=56)
    meter(ctx, "LIFT vs STAIRS", "11 min vs 4 min"); wm(ctx)

def s4(ctx, t, d):
    mv.vgrad(ctx, '#fff3e0', '#ffd6a5')
    pp = ease(t / 0.4)
    wren(ctx, 540, 1640, 1.0 * (0.92 + 0.08 * pp), t, "wave")
    coffee(ctx, 230, 1600, 1.6); steam(ctx, 230, 1440, t)
    ctx.save(); ctx.translate(850, 1520); ctx.scale(1 + 0.06 * math.sin(t * 9), 1 + 0.06 * math.sin(t * 9))
    circle(ctx, 0, 0, 92, hexc('#c9ced6')); circle(ctx, 0, 0, 72, hexc('#7fe0c9')); close_icon(ctx, 0, 0, 44, hexc(NAVY)); ctx.restore()
    a = ease(t / 0.3)
    ctext(ctx, "Wren: “Stairs have no buttons, love.”", 205 - (1 - a) * 20, 50, hexc('#22223b', a), maxw=1010)
    ctext(ctx, "Leo: “I pressed it 38 times!”", 290, 56, hexc(RED, ease((t - 0.5) / 0.3)), maxw=1000)
    a2 = ease((t - 1.0) / 0.3)
    mv.font(ctx, 54); s_ = "@wrentrips"; e = ctx.text_extents(s_)
    rrect(ctx, (W - e.x_advance) / 2 - 40, 400, e.x_advance + 80, 100, 50); ctx.set_source_rgba(*hexc(RED, a2)); ctx.fill()
    ctx.move_to((W - e.x_advance) / 2, 468); ctx.set_source_rgba(1, 1, 1, a2); ctx.show_text(s_)
    ctext(ctx, "Follow for more Leo & Wren", 560, 44, hexc('#5c2a1e', ease((t - 1.4) / 0.3)), bold=False)
    ctext(ctx, "Tag someone who presses it 20 times", 625, 38, hexc('#5c2a1e', ease((t - 1.8) / 0.3)), bold=False, maxw=1000)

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
        picks = [(s0, 0.0), (s0, 1.5), (s0, 3.2), (s1, 0.6), (s1, 1.9), (s1, 3.0), (s1, 3.8), (s2, 0.6), (s2, 3.0), (s2, 3.6), (s3, 0.6), (s3, 1.6), (s3, 3.3), (s4, 2.6)]
        if len(sys.argv) > 2: picks = [(dict(s0=s0, s1=s1, s2=s2, s3=s3, s4=s4)[a.split(':')[0]], float(a.split(':')[1])) for a in sys.argv[2:]]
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

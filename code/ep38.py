"""ep38 - Hotel room, 11 PM: 14 light switches and one bedside lamp that will not go off. Leo flips all 14: curtains, TV, air-con, disco. 2:47 AM he buries it under a towel, a pillow and the ice bucket: still 100%. Wren slips her sleep mask over the lampshade. The lamp falls asleep."""
import cairo, math, random, subprocess, os, sys
import make_video as mv
from make_video import W, H, hexc, circle, rrect, ctext, ease, wren
import ep4 as e4
from ep5 import kid
from ep7 import wm, header
from ep9 import bubble_ml, burst

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep38"))
os.makedirs(OUT, exist_ok=True)
RED = '#e63946'; YEL = '#ffd166'; GREEN = '#2ecc71'; NAVY = '#0b0d2a'; LILAC = '#b8a1e3'; PINK = '#ff4fa3'
def clamp01(x): return max(0.0, min(1.0, x))
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return ease(clamp01((t - a) / (b - a)))
GY = 1700
FLOOR = 1460
LX, LS = 480, 0.95                              # Leo
WX, WS = 935, 0.92                              # Wren
LAMPX, LAMPY = 710, 1240                        # lampshade centre
PX0, PY0 = 110, 1250                            # switch panel

def meter(ctx, label, val, a=1.0, col=YEL):
    rrect(ctx, 90, 524, 900, 60, 30); ctx.set_source_rgba(*hexc('#10132b', 0.92 * a)); ctx.fill()
    mv.font(ctx, 26); ctx.move_to(122, 564); ctx.set_source_rgba(1, 1, 1, a); ctx.show_text(label)
    mv.font(ctx, 34); e = ctx.text_extents(val); ctx.move_to(960 - e.x_advance, 566); ctx.set_source_rgba(*hexc(col, a)); ctx.show_text(val)

def txt(ctx, s, x, y, size, col, center=True, bold=True):
    mv.font(ctx, size, bold); e = ctx.text_extents(s); ctx.move_to(x - (e.x_advance / 2 if center else 0), y); ctx.set_source_rgba(*col); ctx.show_text(s)

def sfx(ctx, s, x, y, a, col=RED, size=50, rot=-0.1):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    mv.font(ctx, size); e = ctx.text_extents(s)
    rrect(ctx, -e.x_advance / 2 - 18, -size * 0.95, e.x_advance + 36, size * 1.3, 18); ctx.set_source_rgba(1, 1, 1, 0.92 * a); ctx.fill()
    txt(ctx, s, 0, 0, size, hexc(col, a)); ctx.restore()

# ------------------------------------------------------------ props
def sleep_mask(ctx, x, y, s=1.0, rot=0.0, closed_eyes=True):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    ctx.set_line_width(7); ctx.set_source_rgba(*hexc('#7b5fb5')); ctx.move_to(-78, -4); ctx.line_to(-96, 0); ctx.move_to(78, -4); ctx.line_to(96, 0); ctx.stroke()
    ctx.move_to(-80, -16); ctx.curve_to(-60, -34, -14, -30, 0, -18); ctx.curve_to(14, -30, 60, -34, 80, -16)
    ctx.curve_to(86, 10, 60, 30, 30, 26); ctx.curve_to(14, 24, 6, 14, 0, 14); ctx.curve_to(-6, 14, -14, 24, -30, 26)
    ctx.curve_to(-60, 30, -86, 10, -80, -16); ctx.close_path(); ctx.set_source_rgba(*hexc(LILAC)); ctx.fill_preserve()
    ctx.set_line_width(3); ctx.set_source_rgba(*hexc('#7b5fb5')); ctx.stroke()
    if closed_eyes:
        ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgba(*hexc('#3d2a6b'))
        for sg in (-1, 1):
            ctx.arc(sg * 38, -2, 16, math.radians(20), math.radians(160)); ctx.stroke()
            for k in (-1, 0, 1):
                a = math.radians(90 + k * 40); ctx.move_to(sg * 38 + 16 * math.cos(a), -2 + 16 * math.sin(a)); ctx.line_to(sg * 38 + 25 * math.cos(a), -2 + 25 * math.sin(a)); ctx.stroke()
    ctx.restore()

def lamp(ctx, t, on=1.0, mask=0.0):
    # base + stem
    e4.ell(ctx, LAMPX, 1388, 52, 12, hexc('#6c4f3d'))
    ctx.rectangle(LAMPX - 8, 1300, 16, 88); ctx.set_source_rgba(*hexc('#8a6a52')); ctx.fill()
    # shade (trapezoid)
    ctx.move_to(LAMPX - 62, 1180); ctx.line_to(LAMPX + 62, 1180); ctx.line_to(LAMPX + 96, 1300); ctx.line_to(LAMPX - 96, 1300); ctx.close_path()
    ctx.set_source_rgba(*hexc(e4_mix('#e8d9b8', '#fff6c9', on))); ctx.fill()
    if on > 0:
        ctx.move_to(LAMPX - 62, 1180); ctx.line_to(LAMPX + 62, 1180); ctx.line_to(LAMPX + 96, 1300); ctx.line_to(LAMPX - 96, 1300); ctx.close_path()
        ctx.set_line_width(6); ctx.set_source_rgba(*hexc('#ffd166', on)); ctx.stroke()
    if mask > 0:
        sleep_mask(ctx, LAMPX, 1245, 1.02 * mask + 0.0001, 0.0)

def e4_mix(a, b, k):
    ca, cb = hexc(a), hexc(b)
    return '#%02x%02x%02x' % tuple(int(255 * lerp(ca[i], cb[i], clamp01(k))) for i in range(3))

def clock(ctx, s):
    rrect(ctx, 598, 1336, 72, 44, 8); ctx.set_source_rgba(*hexc('#1a1c2e')); ctx.fill()
    txt(ctx, s, 634, 1368, 22, hexc('#ff5a5a'))

def panel(ctx, t, flips=0, active=-1):
    rrect(ctx, PX0, PY0, 270, 120, 14); ctx.set_source_rgba(*hexc('#fdfbf6')); ctx.fill()
    ctx.set_line_width(4); ctx.set_source_rgba(*hexc('#c9bfa8')); rrect(ctx, PX0, PY0, 270, 120, 14); ctx.stroke()
    for i in range(14):
        r, c = divmod(i, 7)
        x, y = PX0 + 20 + c * 35, PY0 + 16 + r * 50
        rrect(ctx, x, y, 26, 38, 6); ctx.set_source_rgba(*hexc('#e9e4d8')); ctx.fill()
        down = i < flips
        rrect(ctx, x + 5, y + (20 if down else 4), 16, 14, 4); ctx.set_source_rgba(*hexc(RED if i == active else '#9a917d')); ctx.fill()

def window(ctx, t, opn=0.0, neon=0.0):
    x0, y0, x1, y1 = 470, 680, 780, 990
    ctx.save(); rrect(ctx, x0, y0, x1 - x0, y1 - y0, 10); ctx.clip()
    g = cairo.LinearGradient(0, y0, 0, y1); g.add_color_stop_rgb(0, *hexc('#141a4a')[:3]); g.add_color_stop_rgb(1, *hexc('#3a2f6b')[:3]); ctx.set_source(g); ctx.paint()
    random.seed(4)
    for k in range(40): circle(ctx, random.uniform(x0, x1), random.uniform(y0, y0 + 120), 2, (1, 1, 1, 0.7))
    for bx, bw, bh in ((480, 70, 160), (560, 60, 220), (630, 90, 130), (725, 60, 190)):
        ctx.rectangle(bx, y1 - bh, bw, bh); ctx.set_source_rgba(*hexc('#232552')); ctx.fill()
        for wy in range(y1 - bh + 16, y1 - 10, 34):
            for wx in range(bx + 10, bx + bw - 14, 22): ctx.rectangle(wx, wy, 10, 14); ctx.set_source_rgba(*hexc('#ffd166', 0.55)); ctx.fill()
    # neon sign
    rrect(ctx, 540, 760, 180, 64, 12); ctx.set_source_rgba(*hexc('#1a1030')); ctx.fill()
    txt(ctx, "HOTEL", 630, 808, 40, hexc(PINK, 0.35 + 0.65 * neon))
    ctx.restore()
    # curtains
    cw = (x1 - x0) / 2 * (1 - 0.82 * opn) + 4
    for side in (0, 1):
        cx0 = x0 - 20 if side == 0 else x1 + 20 - cw
        rrect(ctx, cx0, y0 - 20, cw, y1 - y0 + 70, 10); ctx.set_source_rgba(*hexc('#7a3e5c')); ctx.fill()
        for k in range(1, 5):
            ctx.rectangle(cx0 + cw * k / 5, y0 - 20, 5, y1 - y0 + 70); ctx.set_source_rgba(0, 0, 0, 0.14); ctx.fill()
    rrect(ctx, x0 - 40, y0 - 32, x1 - x0 + 80, 16, 8); ctx.set_source_rgba(*hexc('#4a3428')); ctx.fill()

def tv(ctx, t, on=0.0):
    rrect(ctx, 100, 700, 320, 200, 14); ctx.set_source_rgba(*hexc('#14151f')); ctx.fill()
    if on > 0:
        ctx.save(); rrect(ctx, 112, 712, 296, 176, 8); ctx.clip()
        rnd = random.Random(int(t * 24))
        for k in range(160):
            v = rnd.random(); ctx.rectangle(112 + rnd.random() * 296, 712 + rnd.random() * 176, 22, 8); ctx.set_source_rgba(v, v, v + 0.1, on); ctx.fill()
        ctx.restore()
    ctx.rectangle(250, 900, 20, 14); ctx.set_source_rgba(*hexc('#14151f')); ctx.fill()

def aircon(ctx, t, on=0.0):
    rrect(ctx, 830, 680, 210, 80, 18); ctx.set_source_rgba(*hexc('#f4f5f7')); ctx.fill()
    ctx.rectangle(850, 740, 170, 8); ctx.set_source_rgba(*hexc('#c7ccd3')); ctx.fill()
    circle(ctx, 1010, 700, 6, hexc(GREEN if on > 0.5 else '#9aa5b1'))
    if on > 0:
        ctx.set_line_width(6); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for k in range(5):
            ph = (t * 1.4 + k / 5) % 1
            x = 870 + k * 34 - ph * 160; y = 770 + ph * 260
            ctx.move_to(x, y); ctx.curve_to(x - 20, y + 30, x + 20, y + 50, x - 10, y + 80)
            ctx.set_source_rgba(*hexc('#bde0fe', on * (1 - ph))); ctx.stroke()

def bed(ctx):
    rrect(ctx, 820, 1120, 300, 360, 30); ctx.set_source_rgba(*hexc('#5b3a29')); ctx.fill()
    rrect(ctx, 800, 1390, 320, 230, 26); ctx.set_source_rgba(*hexc('#f8f4ec')); ctx.fill()
    rrect(ctx, 800, 1470, 320, 150, 20); ctx.set_source_rgba(*hexc('#4f6d9a')); ctx.fill()
    rrect(ctx, 850, 1330, 200, 80, 34); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()

def nightstand(ctx):
    rrect(ctx, 590, 1390, 230, 230, 12); ctx.set_source_rgba(*hexc('#7a5238')); ctx.fill()
    ctx.rectangle(610, 1470, 190, 6); ctx.set_source_rgba(*hexc('#5e3d29')); ctx.fill()
    circle(ctx, 705, 1440, 8, hexc('#d4a373'))

def room(ctx, t, opn=0.0, neon=0.0, tv_on=0.0, ac=0.0, flips=0, active=-1, clk="11:04"):
    mv.vgrad(ctx, '#f3e3c6', '#e8d2ae')
    ctx.set_line_width(3); ctx.set_source_rgba(1, 1, 1, 0.3)
    for x in range(-20, W + 40, 64): ctx.move_to(x, 620); ctx.line_to(x, FLOOR); ctx.stroke()
    ctx.rectangle(0, FLOOR, W, H - FLOOR); ctx.set_source_rgba(*hexc('#8d5a6b')); ctx.fill()
    for r in range(8):
        for c in range(12): circle(ctx, c * 96 + (48 if r % 2 else 0), FLOOR + 30 + r * 60, 6, hexc('#a0697c'))
    ctx.rectangle(0, FLOOR - 8, W, 12); ctx.set_source_rgba(*hexc('#6e4252')); ctx.fill()
    window(ctx, t, opn, neon); tv(ctx, t, tv_on); aircon(ctx, t, ac)
    panel(ctx, t, flips, active)
    bed(ctx); nightstand(ctx); clock(ctx, clk)

def darkness(ctx, ceil, lamp_on, neon=0.0, tv_on=0.0):
    D = 0.74 * (1 - ceil)
    if D > 0.001:
        g = cairo.RadialGradient(LAMPX, LAMPY, 30, LAMPX, LAMPY, 700)
        c = hexc(NAVY)
        g.add_color_stop_rgba(0, c[0], c[1], c[2], D * (1 - 0.95 * lamp_on))
        g.add_color_stop_rgba(0.4, c[0], c[1], c[2], D * (1 - 0.5 * lamp_on))
        g.add_color_stop_rgba(1, c[0], c[1], c[2], D)
        ctx.set_source(g); ctx.paint()
    if lamp_on > 0:
        g = cairo.RadialGradient(LAMPX, LAMPY, 20, LAMPX, LAMPY, 420)
        g.add_color_stop_rgba(0, 1, 0.88, 0.5, 0.35 * lamp_on); g.add_color_stop_rgba(1, 1, 0.88, 0.5, 0)
        ctx.set_source(g); ctx.paint()
    if neon > 0:
        g = cairo.RadialGradient(625, 840, 20, 625, 840, 520)
        g.add_color_stop_rgba(0, 1, 0.3, 0.65, 0.35 * neon); g.add_color_stop_rgba(1, 1, 0.3, 0.65, 0)
        ctx.set_source(g); ctx.paint()
    if tv_on > 0:
        g = cairo.RadialGradient(260, 800, 20, 260, 800, 420)
        g.add_color_stop_rgba(0, 0.6, 0.8, 1, 0.3 * tv_on); g.add_color_stop_rgba(1, 0.6, 0.8, 1, 0)
        ctx.set_source(g); ctx.paint()

def wren_bob(t): return math.sin(t * 2 * math.pi * 1.1) * 5
def wren_forehead(t, x=WX): return x, GY + (-618 + wren_bob(t)) * WS
def wren_eyes(t, x=WX): return x, GY + (-543 + wren_bob(t)) * WS

def leo_eyes(ctx, t, x=LX, a=1.0):
    by = math.sin(t * 2 * math.pi * 1.6) * 3
    for ex in (-20, 20):
        px, py = x + ex * LS, GY + (-306 + by) * LS
        circle(ctx, px, py, 11, (1, 1, 1, a)); circle(ctx, px + 2, py, 5, hexc('#2b2d42', a))

def lamp_glow_text(ctx, t, a):
    ctx.save(); ctx.translate(LAMPX, 1150); ctx.rotate(-0.06)
    txt(ctx, "100%", 0, 0, 34, hexc('#ffd166', a)); ctx.restore()

# ------------------------------------------------------------ scenes
def s0(ctx, t, d):
    flip = t > 1.5
    room(ctx, t, flips=1 if flip else 0, active=0 if flip else -1, clk="11:04")
    hand = (-130, -350) if 1.2 < t < 1.8 else (-60, -200)
    lamp(ctx, t, on=1.0)
    kid(ctx, LX, GY, LS, t, "smug" if t < 1.5 else ("smile" if t < 2.1 else "flat"), hand)
    wren(ctx, WX, GY, WS, t, "point", expr="happy" if t < 2.1 else "shock", hand=(-60, -260))
    fx, fy = wren_forehead(t); sleep_mask(ctx, fx, fy, 0.95, 0.0, closed_eyes=False)
    darkness(ctx, 1 - ramp(t, 1.5, 1.6), 1.0)
    if flip: leo_eyes(ctx, t, a=ramp(t, 1.6, 1.8) * 0.6)
    sfx(ctx, "click.", 300, 1200, ramp(t, 1.5, 1.6) * (1 - ramp(t, 2.0, 2.2)), '#10132b', 40, -0.08)
    bubble_ml(ctx, 380, 1110, ["Lights out.", "Easy."], 44, ramp(t, 0.3, 0.5) * (1 - ramp(t, 1.4, 1.5)), (LX - 10, 1330))
    bubble_ml(ctx, 380, 1110, ["...except", "the lamp?"], 44, ramp(t, 2.3, 2.45), (LX - 10, 1330))
    header(ctx, ease(t / 0.2 + 1), "HOTEL ROOM, 11 PM", "14 light switches.", "One lamp won't go off.", -0.3, t, main_size=56)
    meter(ctx, "SWITCHES TRIED", "%d / 14" % (1 if flip else 0)); wm(ctx)

EV = [(0.3, "curtains"), (0.75, "tv"), (1.2, "ac"), (1.65, "ceil"), (2.0, "ceil"), (2.35, "ceil"), (2.7, "fan"), (3.05, "dnd")]
def s1(ctx, t, d):
    n = sum(1 for et, _ in EV if t > et)
    opn = ramp(t, 0.3, 0.7); tv_on = 1.0 if t > 0.75 else 0.0; ac = ramp(t, 1.2, 1.4)
    neon = opn * (0.55 + 0.45 * (1 if int(t * 4) % 2 else 0))
    ceil = 1.0 if (1.65 < t < 2.0 or t > 2.35 and t < 2.5) else 0.0
    room(ctx, t, opn, neon, tv_on, ac, flips=1 + n, active=n, clk="11:31")
    lamp(ctx, t, on=1.0)
    k = (t * 6) % 1
    hand = (-130 + 8 * math.sin(t * 20), -350 + 10 * math.sin(t * 13)) if 0.2 < t < 3.2 else (-60, -200)
    kid(ctx, LX, GY, LS, t, "shock" if 0.8 < t < 3.2 else "flat", hand)
    wren(ctx, WX, GY, WS, t, "cheer" if t > 3.0 else "point", expr="happy", hand=(-60, -260))
    fx, fy = wren_forehead(t); sleep_mask(ctx, fx, fy, 0.95, 0.0, closed_eyes=False)
    darkness(ctx, ceil, 1.0, neon, tv_on)
    if ceil < 0.5: leo_eyes(ctx, t, a=0.6)
    sfx(ctx, "LOUD!", 260, 980, ramp(t, 0.75, 0.85) * (1 - ramp(t, 1.4, 1.55)), RED, 48, -0.1)
    sfx(ctx, "WHOOSH", 900, 1000, ramp(t, 1.2, 1.3) * (1 - ramp(t, 1.8, 1.95)), '#4361ee', 44, 0.08)
    sfx(ctx, "WHIRRR", 260, 980, ramp(t, 2.7, 2.8) * (1 - ramp(t, 3.2, 3.35)), '#10132b', 44, -0.08)
    lamp_glow_text(ctx, t, 0.9)
    bubble_ml(ctx, 380, 1110, ["WHY are", "there 14?!"], 44, ramp(t, 1.7, 1.85) * (1 - ramp(t, 3.0, 3.15)), (LX - 10, 1330))
    bubble_ml(ctx, 720, 900, ["Ooh,", "a disco!"], 46, ramp(t, 3.2, 3.35), (WX - 40, 1040))
    header(ctx, ease(t / 0.2), "SWITCHES 2 TO 9", "Curtains. TV. Air-con.", "Lamp: still on.", 1.4, t, main_size=56)
    meter(ctx, "SWITCHES TRIED", "%d / 14" % min(14, 1 + n + (5 if t > 3.3 else 0)), col=YEL if t < 3.3 else RED); wm(ctx)

def towel_cover(ctx, x, y, a):
    ctx.move_to(x - 110, y + 70); ctx.curve_to(x - 100, y - 40, x - 60, y - 80, x, y - 82); ctx.curve_to(x + 60, y - 80, x + 100, y - 40, x + 110, y + 70)
    for k in range(4): ctx.line_to(x + 110 - 55 * (k + 1), y + 70 + (14 if k % 2 == 0 else 0))
    ctx.close_path(); ctx.set_source_rgba(*hexc('#fff8dc', a)); ctx.fill_preserve(); ctx.set_line_width(6); ctx.set_source_rgba(*hexc('#ffd166', a)); ctx.stroke()

def pillow_cover(ctx, x, y, a):
    rrect(ctx, x - 120, y - 45, 240, 90, 40); ctx.set_source_rgba(*hexc('#fffbe6', a)); ctx.fill_preserve(); ctx.set_line_width(6); ctx.set_source_rgba(*hexc('#ffd166', a)); ctx.stroke()

def bucket_cover(ctx, x, y, a):
    ctx.move_to(x - 70, y - 60); ctx.line_to(x + 70, y - 60); ctx.line_to(x + 55, y + 50); ctx.line_to(x - 55, y + 50); ctx.close_path()
    ctx.set_source_rgba(*hexc('#e9eef5', a)); ctx.fill_preserve(); ctx.set_line_width(6); ctx.set_source_rgba(*hexc('#ffd166', a)); ctx.stroke()
    ctx.rectangle(x - 70, y - 36, 140, 10); ctx.set_source_rgba(*hexc('#b8c0c8', a)); ctx.fill()

L2X = 540
def s2(ctx, t, d):
    room(ctx, t, flips=14, active=-1, clk="2:47")
    lamp(ctx, t, on=1.0)
    drops = [(0.3, towel_cover, 1240), (1.3, pillow_cover, 1112), (2.3, bucket_cover, 1018)]
    for t0, fn, ty in drops:
        u = clamp01((t - t0) / 0.4)
        if u > 0: fn(ctx, LAMPX, lerp(ty - 320, ty, u * u), 1.0)
    for t0, _, ty in drops:
        if 0 < t - t0 - 0.4 < 0.3: burst(ctx, LAMPX, ty - 40, 1 - (t - t0 - 0.4) / 0.3, 140)
    lift = any(t0 - 0.25 < t < t0 + 0.35 for t0, _, _ in drops)
    hand = (170, -460) if lift else (60, -230)
    kid(ctx, L2X, GY, LS, t, "flat" if t < 3.0 else "smug", hand)
    wren(ctx, WX, GY, WS, t, "point", expr="happy", hand=(-30, -230))
    fx, fy = wren_forehead(t); sleep_mask(ctx, fx, fy, 0.95, 0.0, closed_eyes=False)
    darkness(ctx, 0.0, 1.0)
    leo_eyes(ctx, t, x=L2X, a=0.5)
    lamp_glow_text(ctx, t, 1.0) if t < 0.3 else None
    for t0, _, ty in drops:
        if t > t0 + 0.45: sfx(ctx, "still 100%", LAMPX - 250, ty - 70, ramp(t, t0 + 0.45, t0 + 0.55) * (1 - ramp(t, t0 + 0.95, t0 + 1.05)), RED, 34, 0.08)
    bubble_ml(ctx, 330, 1100, ["It's personal", "now."], 44, ramp(t, 3.25, 3.4), (L2X - 10, 1330))
    header(ctx, ease(t / 0.2), "2:47 AM. PLAN B.", "Bury the lamp.", "It glows through everything.", 0.9, t, main_size=56)
    meter(ctx, "LAMP BRIGHTNESS", "100%", col=RED); wm(ctx)

def zzz(ctx, t, t0, x, y, a):
    for k in range(3):
        ph = ((t - t0) * 0.6 + k / 3) % 1
        if t - t0 < k * 0.4: continue
        txt(ctx, "z" if k < 2 else "Z", x + 30 * k + 40 * ph, y - 90 * ph - 30 * k, 34 + 12 * k, (1, 1, 1, a * (1 - ph)))

def s3(ctx, t, d):
    room(ctx, t, flips=14, active=-1, clk="2:48")
    u = clamp01((t - 0.55) / 0.5); landed = t >= 1.05
    off = ramp(t, 1.05, 1.35)
    lamp(ctx, t, on=1 - off, mask=1.0 if landed else 0.0)
    kid(ctx, LX, GY, LS, t, "flat" if t < 1.3 else "shock", (-60, -200))
    hand = (-160, -470) if 0.35 < t < 1.2 else (-40, -240)
    wren(ctx, WX, GY, WS, t, "point", expr="happy", hand=hand)
    fx, fy = wren_forehead(t)
    if t < 0.55: sleep_mask(ctx, fx, fy, 0.95, 0.0, closed_eyes=False)
    elif not landed:
        sleep_mask(ctx, lerp(fx, LAMPX, u), lerp(fy, 1245, u) - 160 * math.sin(math.pi * u), 0.95 + 0.07 * u, -u * 6.283)
    eye_mask = ramp(t, 2.6, 2.8)
    if eye_mask > 0:
        ex, ey = wren_eyes(t); sleep_mask(ctx, ex, ey - (1 - eye_mask) * 60, 0.95, 0.0, closed_eyes=True)
    darkness(ctx, 0.0, 1 - off)
    if landed and t < 1.35: burst(ctx, LAMPX, 1245, 1 - (t - 1.05) / 0.3, 150)
    if off > 0.5:
        zzz(ctx, t, 1.4, LAMPX + 40, 1150, 1.0)
        leo_eyes(ctx, t, a=0.9)
    if eye_mask > 0.5: zzz(ctx, t, 2.9, WX + 60, 1040, 0.8)
    bubble_ml(ctx, 690, 880, ["Goodnight,", "lamp."], 46, ramp(t, 1.4, 1.55) * (1 - ramp(t, 2.45, 2.6)), (WX - 40, 1040))
    bubble_ml(ctx, 690, 880, ["I always", "pack two."], 46, ramp(t, 2.8, 2.95), (WX - 40, 1040))
    bubble_ml(ctx, 330, 1110, ["...how?!"], 46, ramp(t, 1.9, 2.05), (LX - 10, 1330))
    header(ctx, ease(t / 0.2), "WREN'S TRAVEL HACK", "Don't fight the lamp.", "Put it to sleep.", 0.9, t, main_size=56)
    meter(ctx, "LAMP STATUS", "ASLEEP" if off > 0.5 else "ON", col=GREEN if off > 0.5 else RED); wm(ctx)

def s4(ctx, t, d):
    mv.vgrad(ctx, '#fff3e0', '#ffd6a5')
    pop = ease(t / 0.4)
    wren(ctx, 540, 1640, 1.0 * (0.92 + 0.08 * pop), t, "wave")
    # little sleeping lamp prop
    ctx.save(); ctx.translate(860 - LAMPX, 1420 - 1388 + 8 * math.sin(t * 2)); lamp(ctx, t, on=0.0, mask=1.0); ctx.restore()
    zzz(ctx, t, 0.0, 900, 1170, 0.9) if False else None
    for k in range(3):
        ph = (t * 0.6 + k / 3) % 1
        txt(ctx, "z" if k < 2 else "Z", 910 + 26 * k + 30 * ph, 1180 - 80 * ph - 26 * k, 34 + 10 * k, hexc('#7b5fb5', 1 - ph))
    a = ease(t / 0.3)
    ctext(ctx, "Wren: “Lamps need naps.”", 205 - (1 - a) * 20, 60, hexc('#22223b', a), maxw=940)
    ctext(ctx, "Leo: “I tried 14 switches!”", 290, 60, hexc(RED, ease((t - 0.5) / 0.3)), maxw=940)
    a2 = ease((t - 1.0) / 0.3)
    mv.font(ctx, 54); s_ = "@wrentrips"; e = ctx.text_extents(s_)
    rrect(ctx, (W - e.x_advance) / 2 - 40, 400, e.x_advance + 80, 100, 50); ctx.set_source_rgba(*hexc(RED, a2)); ctx.fill()
    ctx.move_to((W - e.x_advance) / 2, 468); ctx.set_source_rgba(1, 1, 1, a2); ctx.show_text(s_)
    ctext(ctx, "Follow for more Leo & Wren", 560, 44, hexc('#5c2a1e', ease((t - 1.4) / 0.3)), bold=False)
    ctext(ctx, "Tag someone who flips every switch", 625, 38, hexc('#5c2a1e', ease((t - 1.8) / 0.3)), bold=False, maxw=980)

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
        picks = [(s0, 0.0), (s0, 1.0), (s0, 3.0), (s1, 1.0), (s1, 2.4), (s1, 3.8), (s2, 1.0), (s2, 2.0), (s2, 3.8), (s3, 0.8), (s3, 2.2), (s3, 3.5), (s4, 2.6), (s1, 1.8)]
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

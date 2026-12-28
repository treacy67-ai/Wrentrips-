"""ep63 - Garden hedge maze: the sign says 'Average time: 20 min'. Leo: 'Two minutes, tops.' Plan A: always turn left: he passes the same garden gnome 3 times. Plan B: jump to see over the hedge: HEDGE, MORE HEDGE... then he dives head-first into it. 2 hours in, he staggers into the centre. Wren is already there with tea and a scone. She flips her entry ticket: the map is on the back. 'TWO HOURS?!'"""
import cairo, math, random, subprocess, os, sys
import make_video as mv
from make_video import W, H, hexc, circle, rrect, ctext, ease, wren
import ep4 as e4
from ep5 import kid
from ep7 import header
from ep9 import bubble_ml, burst

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep63"))
os.makedirs(OUT, exist_ok=True)
RED = '#e63946'; YEL = '#ffd166'; NAVY = '#22223b'; GREEN = '#06d6a0'
HEDGE, HEDGE_D, HEDGE_L = '#2f7d32', '#1f5e24', '#4caf50'
def clamp01(x): return max(0.0, min(1.0, x))
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return ease(clamp01((t - a) / (b - a)))
def pop(t, t0, t1): return ramp(t, t0, t0 + 0.15) * (1 - ramp(t, t1 - 0.12, t1))
GY = 1700
LX, LS = 330, 0.95         # Leo (left)
WX, WS = 840, 1.05         # Wren (right)
HT, HB = 900, 1530         # hedge top / bottom

def meter(ctx, label, val, a=1.0, col=YEL):
    rrect(ctx, 90, 524, 900, 60, 30); ctx.set_source_rgba(*hexc('#10132b', 0.92 * a)); ctx.fill()
    mv.font(ctx, 26); ctx.move_to(122, 564); ctx.set_source_rgba(1, 1, 1, a); ctx.show_text(label)
    mv.font(ctx, 34); e = ctx.text_extents(val); ctx.move_to(960 - e.x_advance, 566); ctx.set_source_rgba(*hexc(col, a)); ctx.show_text(val)

def wm(ctx):                 # bottom-left on the gravel, below everyone's feet
    rrect(ctx, 60, 1840, 262, 54, 27); ctx.set_source_rgba(1, 1, 1, 0.9); ctx.fill()
    mv.font(ctx, 28); s_ = "@wrentrips"; e = ctx.text_extents(s_)
    ctx.move_to(60 + (262 - e.x_advance) / 2, 1877); ctx.set_source_rgba(*hexc(RED)); ctx.show_text(s_)

def txt(ctx, s, x, y, size, col, center=True, bold=True):
    mv.font(ctx, size, bold); e = ctx.text_extents(s); ctx.move_to(x - (e.x_advance / 2 if center else 0), y); ctx.set_source_rgba(*col); ctx.show_text(s)

def sfx(ctx, s, x, y, a, col=RED, size=50, rot=-0.1):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(0.7 + 0.3 * a, 0.7 + 0.3 * a)
    mv.font(ctx, size); e = ctx.text_extents(s)
    rrect(ctx, -e.x_advance / 2 - 18, -size * 0.95, e.x_advance + 36, size * 1.3, 18); ctx.set_source_rgba(1, 1, 1, 0.95 * a); ctx.fill()
    txt(ctx, s, 0, 0, size, hexc(col, a)); ctx.restore()

def kbob(t): return math.sin(t * 2 * math.pi * 1.6) * 3

def leo_face(ctx, x, gy, s, t, mood):
    """open mouth ('gasp') or a dizzy squint ('dizzy') over Leo's face"""
    ctx.save(); ctx.translate(x, gy); ctx.scale(s, s); ctx.translate(0, kbob(t))
    e4.ell(ctx, 0, -282, 26, 14, hexc('#c68642'))
    if mood == "gasp":
        e4.ell(ctx, 0, -280, 11, 14, hexc('#7a3e2b'))
    else:
        for ex in (-20, 20):
            circle(ctx, ex, -306, 11, hexc('#c68642'))
            ctx.set_line_width(4); ctx.set_source_rgba(*hexc('#2b2d42')); ctx.arc(ex, -306, 8, t * 9, t * 9 + 4.6); ctx.stroke()
        ctx.set_line_width(5); ctx.set_source_rgba(*hexc('#7a3e2b')); ctx.move_to(-16, -278)
        for k in range(1, 5): ctx.line_to(-16 + 8 * k, -278 + (5 if k % 2 else -1))
        ctx.stroke()
    ctx.restore()

def leaves(ctx, x, gy, s, t):
    """a few hedge leaves stuck in Leo's cap"""
    ctx.save(); ctx.translate(x, gy); ctx.scale(s, s); ctx.translate(0, kbob(t))
    for dx, dy, r in ((-40, -372, 0.6), (-8, -390, -0.3), (30, -380, 0.9), (60, -350, 0.2), (-58, -340, -0.8)):
        e4.ell(ctx, dx, dy, 18, 9, hexc(HEDGE_L), r); e4.ell(ctx, dx, dy, 10, 3, hexc(HEDGE_D), r)
    ctx.set_line_width(4); ctx.set_source_rgba(*hexc('#6b4423')); ctx.move_to(10, -386); ctx.line_to(24, -430); ctx.stroke()
    ctx.restore()

def leo(ctx, x, gy, t, mood="smile", hands=(0, -200), leafy=False):
    if mood == "shock": mood = "gasp"
    base = {"smile": "smile", "smug": "smug", "flat": "flat", "shock": "shock", "gasp": "flat", "dizzy": "flat"}[mood]
    kid(ctx, x, gy, LS, t, base, hands)
    if mood in ("gasp", "dizzy"): leo_face(ctx, x, gy, LS, t, mood)
    if leafy: leaves(ctx, x, gy, LS, t)

# ------------------------------------------------------------ props
def teacup(ctx, x, y):
    rrect(ctx, x - 30, y - 50, 60, 50, 12); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill(); e4.ell(ctx, x, y + 4, 50, 9, (1, 1, 1, 1))
    ctx.set_line_width(7); ctx.set_source_rgba(1, 1, 1, 1); ctx.arc(x + 34, y - 28, 14, -1.4, 1.4); ctx.stroke()
    e4.ell(ctx, x, y - 48, 26, 6, hexc('#b5733b'))

def scone(ctx, x, y, s=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -46, -50, 92, 52, 20); ctx.set_source_rgba(*hexc('#e0b06a')); ctx.fill()
    e4.ell(ctx, 0, -50, 40, 12, hexc('#fff6e0')); circle(ctx, 0, -62, 14, hexc(RED))
    ctx.restore()

def gnome(ctx, x, y, s=1.0, t=0.0, wink=False):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.save(); ctx.scale(1, 0.2); circle(ctx, 0, 0, 70, (0, 0, 0, 0.18)); ctx.restore()
    for dx in (-22, 22): e4.ell(ctx, dx, -10, 26, 13, hexc('#5a2d1a'))
    rrect(ctx, -52, -150, 104, 140, 36); ctx.set_source_rgba(*hexc('#4361ee')); ctx.fill()
    ctx.rectangle(-52, -82, 104, 14); ctx.set_source_rgba(*hexc('#3a2a1a')); ctx.fill()
    circle(ctx, 0, -175, 40, hexc('#f4c7a1'))
    ctx.move_to(-44, -175); ctx.curve_to(-50, -90, 50, -90, 44, -175); ctx.curve_to(20, -150, -20, -150, -44, -175); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    circle(ctx, 0, -168, 11, hexc('#f28b82'))
    for ex in (-15, 15):
        if wink and ex > 0:
            ctx.set_line_width(4); ctx.set_source_rgba(*hexc('#2b2d42')); ctx.move_to(ex - 7, -186); ctx.line_to(ex + 7, -186); ctx.stroke()
        else: circle(ctx, ex, -186, 5, hexc('#2b2d42'))
    sw = 6 * math.sin(t * 2)
    ctx.move_to(-46, -200); ctx.curve_to(-30, -260, 0 + sw, -300, 10 + sw, -330); ctx.curve_to(20, -290, 40, -250, 46, -200); ctx.close_path()
    ctx.set_source_rgba(*hexc(RED)); ctx.fill()
    ctx.restore()

def ticket(ctx, x, y, s=1.0, side="front", rot=-0.08):
    """entry ticket; (x, y) = centre. Back side shows the maze map with the way in red."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    rrect(ctx, -130, -86, 260, 172, 14); ctx.set_source_rgba(*hexc('#fff3c4')); ctx.fill()
    ctx.set_line_width(4); ctx.set_source_rgba(*hexc('#c9822f')); rrect(ctx, -122, -78, 244, 156, 10); ctx.stroke()
    if side == "front":
        txt(ctx, "ADMIT ONE", 0, -18, 34, hexc(RED)); txt(ctx, "HEDGE MAZE", 0, 30, 28, hexc(NAVY))
    else:
        txt(ctx, "MAP", 0, -50, 22, hexc(RED))
        ctx.set_line_width(5); ctx.set_source_rgba(*hexc(HEDGE_D)); ctx.set_line_cap(cairo.LINE_CAP_SQUARE)
        for r in (64, 44, 24):
            ctx.rectangle(-r * 1.6, -r * 0.62 + 12, r * 3.2, r * 1.24); ctx.stroke()
        ctx.set_line_width(4); ctx.set_source_rgba(*hexc(RED)); ctx.set_dash([8, 6])
        ctx.move_to(0, 70); ctx.line_to(0, 54); ctx.line_to(80, 54); ctx.line_to(80, 24); ctx.line_to(-50, 24); ctx.line_to(-50, 12); ctx.line_to(0, 12); ctx.stroke()
        ctx.set_dash([]); circle(ctx, 0, 12, 7, hexc(RED))
    ctx.restore()

# ------------------------------------------------------------ hedges
_rnd = random.Random(63)
LEAF = [(_rnd.uniform(0, W), _rnd.uniform(0, 1), _rnd.uniform(-1, 1)) for _ in range(160)]
def hedge_block(ctx, x0, x1, top, bot, col=HEDGE):
    ctx.rectangle(x0, top + 20, x1 - x0, bot - top - 20); ctx.set_source_rgba(*hexc(col)); ctx.fill()
    n = max(1, int((x1 - x0) / 70))
    for k in range(n + 1):                                  # clipped, bumpy top
        circle(ctx, x0 + (x1 - x0) * k / n, top + 26, 38, hexc(col))
    ctx.rectangle(x0, top + 6, x1 - x0, 6); ctx.set_source_rgba(*hexc(HEDGE_L, 0.5)); ctx.fill()
    ctx.save(); ctx.rectangle(x0, top, x1 - x0, bot - top); ctx.clip()
    for lx, ly, r in LEAF:
        e4.ell(ctx, lx, top + 40 + ly * (bot - top - 60), 14, 6, hexc(HEDGE_L if r > 0 else HEDGE_D, 0.55), r)
    ctx.restore()
    ctx.rectangle(x0, bot - 24, x1 - x0, 24); ctx.set_source_rgba(*hexc(HEDGE_D)); ctx.fill()

def sky(ctx, t):
    g = cairo.LinearGradient(0, 500, 0, HT + 40); g.add_color_stop_rgb(0, *hexc('#7fd3ff')[:3]); g.add_color_stop_rgb(1, *hexc('#e6f7ff')[:3])
    ctx.set_source(g); ctx.paint()
    for cx, cy, s in ((620 + (t * 10) % 160, 700, 0.9), (150 + (t * 7) % 100, 820, 0.6)):
        for dx, dy, r in ((-60, 10, 44), (0, -14, 60), (64, 8, 46)): circle(ctx, cx + dx * s, cy + dy * s, r * s, (1, 1, 1, 0.92))

def gravel(ctx):
    ctx.rectangle(0, HB - 10, W, H - HB + 10); ctx.set_source_rgba(*hexc('#e3cfa4')); ctx.fill()
    r = random.Random(7)
    for _ in range(220):
        e4.ell(ctx, r.uniform(0, W), r.uniform(HB, H), r.uniform(4, 9), r.uniform(2, 5), hexc('#c4ab7c', 0.8))

def birds(ctx, t):
    for k in range(2):
        x = (t * 90 + k * 380) % (W + 200) - 100; y = 760 + 40 * k + 10 * math.sin(t * 3 + k)
        fl = 14 * math.sin(t * 14 + k)
        ctx.set_line_width(5); ctx.set_source_rgba(*hexc(NAVY, 0.7)); ctx.move_to(x - 22, y - fl); ctx.line_to(x, y); ctx.line_to(x + 22, y - fl); ctx.stroke()

def entrance_bg(ctx, t):
    sky(ctx, t); birds(ctx, t)
    # sign above the hedge on two posts
    for px in (330, 840): ctx.rectangle(px - 9, 760, 18, 200); ctx.set_source_rgba(*hexc('#6b4423')); ctx.fill()
    rrect(ctx, 210, 618, 760, 170, 22); ctx.set_source_rgba(*hexc('#8a5a2b')); ctx.fill()
    rrect(ctx, 226, 634, 728, 138, 16); ctx.set_source_rgba(*hexc('#fff3c4')); ctx.fill()
    txt(ctx, "THE GREAT HEDGE MAZE", 590, 696, 46, hexc(HEDGE_D))
    txt(ctx, "Average time: 20 min", 590, 752, 36, hexc(RED), bold=False)
    hedge_block(ctx, -40, 470, HT, HB); hedge_block(ctx, 700, W + 40, HT, HB)
    # arch over the entrance + dark path inside
    ctx.rectangle(470, HT + 150, 230, HB - HT - 150); ctx.set_source_rgba(*hexc('#14401a')); ctx.fill()
    ctx.move_to(520, HB); ctx.line_to(650, HB); ctx.line_to(620, HT + 260); ctx.line_to(550, HT + 260); ctx.close_path(); ctx.set_source_rgba(*hexc('#cdb88e')); ctx.fill()
    hedge_block(ctx, 470, 700, HT - 40, HT + 150)
    ctx.arc(585, HT + 150, 115, math.pi, 0); ctx.close_path(); ctx.set_source_rgba(*hexc('#14401a')); ctx.fill()
    gravel(ctx)

def corridor_bg(ctx, t, gaps=((140, 300), (820, 960))):
    sky(ctx, t)
    hedge_block(ctx, -40, W + 40, HT, HB)
    for g0, g1 in gaps:                                     # side turnings into the maze
        ctx.rectangle(g0, HT + 80, g1 - g0, HB - HT - 80); ctx.set_source_rgba(*hexc('#14401a')); ctx.fill()
        hedge_block(ctx, g0 + 30, g1 - 30, HT + 120, HB - 40, HEDGE_D)
    gravel(ctx)

def centre_bg(ctx, t):
    sky(ctx, t); birds(ctx, t)
    hedge_block(ctx, -40, W + 40, HT, HB)
    # little garden fountain in the middle of the maze
    fx = 585
    e4.ell(ctx, fx, HB + 30, 200, 40, hexc('#b8c0c8')); rrect(ctx, fx - 200, HB - 60, 400, 90, 30); ctx.set_source_rgba(*hexc('#cfd6de')); ctx.fill()
    e4.ell(ctx, fx, HB - 60, 200, 34, hexc('#9ad7f0'))
    rrect(ctx, fx - 24, HB - 260, 48, 200, 14); ctx.set_source_rgba(*hexc('#cfd6de')); ctx.fill()
    e4.ell(ctx, fx, HB - 260, 90, 20, hexc('#b8c0c8'))
    for k in range(6):
        ph = (t * 1.2 + k / 6) % 1; side = -1 if k % 2 else 1
        circle(ctx, fx + side * 100 * ph, HB - 300 - 120 * math.sin(math.pi * min(1, ph * 1.3)) + 200 * ph * ph, 9, hexc('#5ec8ff', 0.85))
    # bunting for the centre
    cols = ['#e63946', '#ffd166', '#4361ee', '#06d6a0', '#f72585']
    for k in range(10):
        u0, u1 = k / 10, (k + 0.8) / 10
        x0, x1 = lerp(-20, W + 20, u0), lerp(-20, W + 20, u1)
        y0, y1 = 640 + 80 * math.sin(math.pi * u0), 640 + 80 * math.sin(math.pi * u1)
        ctx.move_to(x0, y0); ctx.line_to(x1, y1); ctx.line_to((x0 + x1) / 2, (y0 + y1) / 2 + 50); ctx.close_path(); ctx.set_source_rgba(*hexc(cols[k % 5])); ctx.fill()
    gravel(ctx)

def wren_cup(ctx, t, x=WX, expr="happy"):
    hx, hy = 150, -330
    wren(ctx, x, GY, WS, t, "point", expr=expr, hand=(hx, hy))
    teacup(ctx, x + hx * WS + 6, GY + hy * WS)

# ------------------------------------------------------------ scenes
def s0(ctx, t, d):
    entrance_bg(ctx, t)
    leo(ctx, LX, GY, t, "smug" if t > 1.9 else "smile", (60, -330) if 0.4 < t < 1.9 else (0, -200))
    wren_cup(ctx, t)
    bubble_ml(ctx, 790, 870, ["Off you go,", "love."], 44, pop(t, 0.6, 1.9), (WX - 20, GY - 640))
    bubble_ml(ctx, 360, 1150, ["Two minutes,", "tops, Gran."], 44, ramp(t, 2.0, 2.2), (LX, GY - 390))
    header(ctx, ease(t / 0.2 + 1), "THE GARDEN HEDGE MAZE", "“Average time: 20 min.”", "Leo: “Watch this.”", -0.3, t, main_size=54)
    meter(ctx, "LEO IN THE MAZE", "0 min"); wm(ctx)

PASSES = ((0.2, 1.1), (1.2, 2.1), (2.2, 3.0))
GNX = 720
def s1(ctx, t, d):
    corridor_bg(ctx, t)
    count = sum(1 for a, b in PASSES if t > lerp(a, b, (GNX + 120) / (W + 240)))
    gnome(ctx, GNX, HB + 40, 0.95, t, wink=count >= 3)
    walking = None
    for a, b in PASSES:
        if a <= t < b: walking = lerp(-120, W + 120, (t - a) / (b - a))
    if walking is not None:
        leo(ctx, walking, GY - abs(math.sin(t * 14)) * 14, t, "smile" if count < 2 else "flat", (40, -200))
    elif t >= PASSES[-1][1]:
        x = lerp(-120, 420, ramp(t, 3.0, 3.4))
        leo(ctx, x, GY, t, "gasp", (0, -150))
    for i, (a, b) in enumerate(PASSES):
        tc = lerp(a, b, (GNX + 120) / (W + 240))
        sfx(ctx, "x%d" % (i + 1), GNX + 20, HB - 320, pop(t, tc, tc + 0.6), RED, 54, 0.1)
    bubble_ml(ctx, 360, 1150, ["Always turn", "left!"], 46, pop(t, 0.3, 1.1), (200, GY - 390))
    bubble_ml(ctx, 400, 1120, ["Is that the", "SAME gnome?!"], 44, ramp(t, 3.45, 3.65), (420, GY - 390))
    header(ctx, ease(t / 0.2), "PLAN A: ALWAYS TURN LEFT", "Left, left, left...", "Hello again, gnome.", 2.6, t, main_size=56)
    meter(ctx, "LEO IN THE MAZE", "%d min" % int(round(lerp(9, 47, ramp(t, 0.2, 3.4))))); wm(ctx)

JUMPS = ((0.3, 0.9, 230), (1.1, 1.8, 470), (2.1, 2.7, 0))
DIVE_X = 620
def s2(ctx, t, d):
    corridor_bg(ctx, t, gaps=((820, 960),))
    gnome(ctx, 930, HB + 40, 0.7, t)
    x = LX + 40; y = GY; mood = "flat"
    for i, (a, b, hgt) in enumerate(JUMPS):
        if a <= t < b:
            k = (t - a) / (b - a)
            if i < 2: y = GY - hgt * math.sin(math.pi * k); mood = "smile"
            else:      # the dive: arc up and over into the hedge top
                x = lerp(LX + 40, DIVE_X, k); y = lerp(GY, HT - 120, k) - 300 * math.sin(math.pi * k)
                ctx.save(); ctx.translate(x, y - 180); ctx.rotate(math.pi * k); ctx.translate(-x, -(y - 180))
                leo(ctx, x, y, t, "shock", (0, -400)); ctx.restore(); mood = None
    dived = t >= JUMPS[2][1]
    if dived:              # legs sticking out of the hedge top, kicking
        ctx.save(); ctx.rectangle(0, 0, W, HT + 30); ctx.clip()
        kick = 0.12 * math.sin(t * 16)
        ctx.translate(DIVE_X, HT - 150); ctx.rotate(math.pi + kick); kid(ctx, 0, 0, LS, t, "flat", (0, -150))
        ctx.restore()
        # redraw a few leaves over the hole
        for k in range(5): circle(ctx, DIVE_X - 90 + k * 45, HT + 30 + (k % 2) * 8, 30, hexc(HEDGE))
        if t - JUMPS[2][1] < 0.35: burst(ctx, DIVE_X, HT + 10, 1 - (t - JUMPS[2][1]) / 0.35, 170)
        for k in range(6):             # falling leaves
            ph = clamp01((t - JUMPS[2][1]) / 1.4); lx = DIVE_X - 120 + k * 48 + 30 * math.sin(t * 4 + k)
            if ph < 1: e4.ell(ctx, lx, HT - 40 + ph * 400 + k * 12, 14, 6, hexc(HEDGE_L, 1 - ph), t * 3 + k)
    elif mood:
        leo(ctx, x, y, t, mood, (0, -150) if y > GY - 5 else (0, -400))
    sfx(ctx, "HEDGE.", 300, 820, pop(t, 0.55, 1.05), HEDGE_D, 50, -0.08)
    sfx(ctx, "MORE HEDGE.", 720, 800, pop(t, 1.35, 2.0), HEDGE_D, 50, 0.06)
    sfx(ctx, "CRUNCH!", 640, 760, pop(t, JUMPS[2][1], JUMPS[2][1] + 0.9), RED, 60, -0.06)
    bubble_ml(ctx, 330, 1150, ["I'm fine!"], 50, ramp(t, 3.2, 3.4), (DIVE_X - 40, HT + 60))
    header(ctx, ease(t / 0.2), "PLAN B: SEE OVER THE TOP", "Jump. Jump.", "Dive.", JUMPS[2][0], t, main_size=58)
    m = ramp(t, 0.2, 3.6)
    mins = int(round(lerp(47, 118, m)))
    meter(ctx, "LEO IN THE MAZE", "%d h %02d min" % (mins // 60, mins % 60) if mins >= 60 else "%d min" % mins); wm(ctx)

ARRIVE, FLIP = 1.0, 2.0
def s3(ctx, t, d):
    centre_bg(ctx, t)
    scone(ctx, 540, HB - 62, 0.7)
    if t < FLIP:
        wren_cup(ctx, t)
    else:
        teacup(ctx, 650, HB - 62)
        hx, hy = -150, -390
        wren(ctx, WX, GY, WS, t, "point", expr="happy", hand=(hx, hy))
        k = ramp(t, FLIP, FLIP + 0.3)
        tx, ty = WX + hx * WS - 60, GY + hy * WS - 60
        ctx.save(); ctx.translate(tx, ty); ctx.scale(max(0.05, abs(math.cos(math.pi * k))), 1); ctx.translate(-tx, -ty)
        ticket(ctx, tx, ty, 1.0, "front" if k < 0.5 else "back"); ctx.restore()
    x = lerp(-140, LX, ramp(t, 0.0, ARRIVE))
    mood = "dizzy" if t < ARRIVE + 0.2 else ("smile" if t < FLIP + 0.3 else "gasp")
    leo(ctx, x, GY, t, mood, (0, -400) if ARRIVE < t < FLIP else (0, -150), leafy=True)
    sfx(ctx, "THE CENTRE!", 380, 1000, pop(t, ARRIVE, FLIP), GREEN, 52, -0.06)
    bubble_ml(ctx, 790, 880, ["Scone, love?"], 44, pop(t, 0.9, FLIP), (WX - 20, GY - 640))
    bubble_ml(ctx, 780, 1340 - 470, ["Map's on the", "back, love."], 42, pop(t, FLIP + 0.35, 3.2), (WX - 60, GY - 640))
    bubble_ml(ctx, 360, 1150, ["TWO HOURS?!"], 50, ramp(t, 3.15, 3.35), (LX, GY - 390))
    header(ctx, ease(t / 0.2), "2 HOURS LATER", "Leo finds the centre.", "Wren is already there.", ARRIVE, t, main_size=58)
    if t < FLIP + 0.3: meter(ctx, "LEO IN THE MAZE", "2 h 03 min", col=RED)
    else: meter(ctx, "WREN IN THE MAZE", "6 min", col=GREEN)
    wm(ctx)

def s4(ctx, t, d):
    mv.vgrad(ctx, '#fff3e0', '#ffd6a5')
    pp = ease(t / 0.4)
    wren(ctx, 540, 1640, 1.0 * (0.92 + 0.08 * pp), t, "wave")
    gnome(ctx, 890, 1660, 0.85, t, wink=int(t * 1.5) % 2 == 1)
    ticket(ctx, 180, 1520, 0.8, "back", 0.1 + 0.05 * math.sin(t * 2))
    a = ease(t / 0.3)
    ctext(ctx, "Wren: “Always read the back, love.”", 205 - (1 - a) * 20, 54, hexc('#22223b', a), maxw=1000)
    ctext(ctx, "Leo: “The gnome was in on it.”", 290, 56, hexc(RED, ease((t - 0.5) / 0.3)), maxw=1000)
    a2 = ease((t - 1.0) / 0.3)
    mv.font(ctx, 54); s_ = "@wrentrips"; e = ctx.text_extents(s_)
    rrect(ctx, (W - e.x_advance) / 2 - 40, 400, e.x_advance + 80, 100, 50); ctx.set_source_rgba(*hexc(RED, a2)); ctx.fill()
    ctx.move_to((W - e.x_advance) / 2, 468); ctx.set_source_rgba(1, 1, 1, a2); ctx.show_text(s_)
    ctext(ctx, "Follow for more Leo & Wren", 560, 44, hexc('#5c2a1e', ease((t - 1.4) / 0.3)), bold=False)
    ctext(ctx, "Tag someone who'd still be in there", 625, 38, hexc('#5c2a1e', ease((t - 1.8) / 0.3)), bold=False, maxw=1000)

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
        picks = [(s0, 0.0), (s0, 1.2), (s0, 3.2), (s1, 0.6), (s1, 2.6), (s1, 3.9), (s2, 1.5), (s2, 2.4), (s2, 3.8), (s3, 0.5), (s3, 1.5), (s3, 2.8), (s3, 3.7), (s4, 2.6)]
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

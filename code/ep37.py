"""ep37 - Holiday laundromat: Leo washes everything at once. One red sock. Every white turns pink. Plan B: the dryer on HOT. His shirt now fits a hamster. Wren opens her suitcase: everything pink, on purpose. 'One colour. One wash.'"""
import cairo, math, random, subprocess, os, sys
import make_video as mv
from make_video import W, H, hexc, circle, rrect, ctext, ease, wren
import ep4 as e4
from ep5 import kid
from ep7 import wm, header
from ep9 import bubble_ml, burst

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep37"))
os.makedirs(OUT, exist_ok=True)
RED = '#e63946'; YEL = '#ffd166'; GREEN = '#2ecc71'
WHITE = '#f8f9fa'; PINKS = ['#ff8fab', '#ffb3c6', '#fb6f92', '#ffc2d1', '#ff99b9']
def clamp01(x): return max(0.0, min(1.0, x))
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return ease(clamp01((t - a) / (b - a)))
GY = 1700
FLOOR = 1460
LX, LS = 560, 0.95                              # Leo
WX, WS = 870, 0.95                              # Wren
MX0, MX1, MTOP = 70, 390, 1060                  # machine box
DCX, DCY = 230, 1290                            # machine door centre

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

# ------------------------------------------------------------ clothes
def tee(ctx, x, y, s, col, rot=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    ctx.move_to(-28, -52); ctx.line_to(-70, -30); ctx.line_to(-56, 2); ctx.line_to(-40, -6); ctx.line_to(-40, 56)
    ctx.line_to(40, 56); ctx.line_to(40, -6); ctx.line_to(56, 2); ctx.line_to(70, -30); ctx.line_to(28, -52)
    ctx.curve_to(18, -36, -18, -36, -28, -52); ctx.close_path()
    ctx.set_source_rgba(*hexc(col)); ctx.fill_preserve()
    ctx.set_line_width(3); ctx.set_source_rgba(0, 0, 0, 0.12); ctx.stroke()
    ctx.restore()

def sock(ctx, x, y, s, col, rot=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_width(30)
    ctx.move_to(0, -44); ctx.line_to(0, 18); ctx.line_to(30, 26); ctx.set_source_rgba(*hexc(col)); ctx.stroke()
    ctx.set_line_width(30); ctx.set_line_cap(cairo.LINE_CAP_BUTT); ctx.move_to(0, -52); ctx.line_to(0, -38); ctx.set_source_rgba(0, 0, 0, 0.14); ctx.stroke()
    ctx.restore()

def towel(ctx, x, y, s, col, rot=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    rrect(ctx, -50, -36, 100, 72, 12); ctx.set_source_rgba(*hexc(col)); ctx.fill()
    ctx.rectangle(-50, 18, 100, 7); ctx.set_source_rgba(0, 0, 0, 0.1); ctx.fill()
    ctx.restore()

def item(ctx, kind, x, y, s, col, rot=0.0):
    {"tee": tee, "sock": sock, "towel": towel}[kind](ctx, x, y, s, col, rot)

# ------------------------------------------------------------ laundromat
def laundromat_bg(ctx, t, poster=True):
    mv.vgrad(ctx, '#d7f2ee', '#bfe6e0')
    # tiled wall band
    ctx.set_line_width(2); ctx.set_source_rgba(1, 1, 1, 0.45)
    for y in range(1160, FLOOR, 60): ctx.move_to(0, y); ctx.line_to(W, y)
    for x in range(0, W, 60): ctx.move_to(x, 1160); ctx.line_to(x, FLOOR)
    ctx.stroke()
    ctx.rectangle(0, 1148, W, 12); ctx.set_source_rgba(*hexc('#7fc8bd')); ctx.fill()
    # window strip with a sunny street
    ctx.save(); rrect(ctx, 470, 640, 540, 250, 18); ctx.clip()
    g = cairo.LinearGradient(0, 640, 0, 890); g.add_color_stop_rgb(0, *hexc('#8ecae6')[:3]); g.add_color_stop_rgb(1, *hexc('#e1f4ff')[:3]); ctx.set_source(g); ctx.paint()
    for bx, bw, bh, c in ((480, 90, 150, '#f4a261'), (580, 70, 190, '#e9c46a'), (660, 110, 130, '#f28482'), (780, 80, 170, '#84a59d'), (870, 120, 140, '#f6bd60')):
        ctx.rectangle(bx, 890 - bh, bw, bh); ctx.set_source_rgba(*hexc(c)); ctx.fill()
        for wy in range(890 - bh + 20, 870, 44):
            for wx in range(bx + 14, bx + bw - 20, 30): ctx.rectangle(wx, wy, 14, 18); ctx.set_source_rgba(1, 1, 1, 0.6); ctx.fill()
    mv.cloud(ctx, 560 + t * 8, 690, 0.35); ctx.restore()
    ctx.set_line_width(12); ctx.set_source_rgba(1, 1, 1, 1); rrect(ctx, 470, 640, 540, 250, 18); ctx.stroke()
    # neon-ish sign
    rrect(ctx, 80, 650, 340, 90, 20); ctx.set_source_rgba(*hexc('#10132b')); ctx.fill()
    txt(ctx, "WASH & DRY", 250, 712, 40, hexc('#4cc9f0'))
    # clock
    circle(ctx, 250, 850, 58, (1, 1, 1, 1)); ctx.set_line_width(8); ctx.set_source_rgba(*hexc('#22223b')); ctx.arc(250, 850, 58, 0, 2 * math.pi); ctx.stroke()
    ctx.set_line_width(6); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for ang, ln in ((t * 0.8 - 1.2, 40), (t * 0.07 + 0.7, 26)):
        ctx.move_to(250, 850); ctx.line_to(250 + ln * math.sin(ang), 850 - ln * math.cos(ang)); ctx.stroke()
    # ironic poster
    if poster:
        ctx.save(); ctx.translate(590, 1050); ctx.rotate(-0.03)
        rrect(ctx, -130, -70, 260, 140, 12); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
        ctx.set_line_width(5); ctx.set_source_rgba(*hexc(RED)); rrect(ctx, -130, -70, 260, 140, 12); ctx.stroke()
        txt(ctx, "PLEASE", 0, -26, 26, hexc('#22223b')); txt(ctx, "SEPARATE", 0, 8, 30, hexc(RED)); txt(ctx, "YOUR COLOURS", 0, 42, 26, hexc('#22223b'))
        ctx.restore()
    # row of machines in the background, right side
    for k, mx in enumerate((1000,)):
        pass
    # floor: chequered
    ctx.rectangle(0, FLOOR, W, H - FLOOR); ctx.set_source_rgba(*hexc('#f1f3f5')); ctx.fill()
    for r in range(6):
        for c in range(10):
            if (r + c) % 2: ctx.rectangle(c * 120 - 30, FLOOR + r * 80, 120, 80); ctx.set_source_rgba(*hexc('#adb5bd')); ctx.fill()
    ctx.rectangle(0, FLOOR - 6, W, 10); ctx.set_source_rgba(*hexc('#7fc8bd')); ctx.fill()

def machine(ctx, t, kind="washer", shake=0.0, door=0.0, spin=0.0, cols=None, display="", dial=0.0, shrink=0.0):
    ctx.save(); ctx.translate(math.sin(t * 55) * 6 * shake, math.cos(t * 47) * 3 * shake)
    rrect(ctx, MX0, MTOP, MX1 - MX0, FLOOR - MTOP, 22); ctx.set_source_rgba(*hexc('#f8f9fa' if kind == "washer" else '#e9ecef')); ctx.fill()
    ctx.set_line_width(4); ctx.set_source_rgba(*hexc('#adb5bd')); rrect(ctx, MX0, MTOP, MX1 - MX0, FLOOR - MTOP, 22); ctx.stroke()
    rrect(ctx, MX0 + 10, MTOP + 10, MX1 - MX0 - 20, 80, 14); ctx.set_source_rgba(*hexc('#dee2e6')); ctx.fill()
    rrect(ctx, MX0 + 30, MTOP + 28, 140, 46, 10); ctx.set_source_rgba(*hexc('#10132b')); ctx.fill()
    if display: txt(ctx, display, MX0 + 100, MTOP + 63, 28, hexc(RED if display in ("HOT", "LAVA") else '#4ade80'))
    circle(ctx, 320, MTOP + 50, 30, hexc('#adb5bd')); circle(ctx, 320, MTOP + 50, 24, (1, 1, 1, 1))
    ang = -2.2 + dial * 4.0
    ctx.set_line_width(6); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgba(*hexc(RED))
    ctx.move_to(320, MTOP + 50); ctx.line_to(320 + 20 * math.sin(ang), MTOP + 50 - 20 * math.cos(ang)); ctx.stroke()
    txt(ctx, "WASHER" if kind == "washer" else "DRYER", 230, FLOOR - 26, 24, hexc('#868e96'))
    # door opening (dark drum)
    circle(ctx, DCX, DCY, 118, hexc('#ced4da'))
    circle(ctx, DCX, DCY, 96, hexc('#343a40'))
    if cols and door < 1:
        ctx.save(); ctx.arc(DCX, DCY, 96, 0, 2 * math.pi); ctx.clip()
        if kind == "washer": ctx.rectangle(DCX - 100, DCY + 10 - 15 * math.sin(t * 6), 200, 100); ctx.set_source_rgba(*hexc('#74c0fc', 0.55)); ctx.fill()
        for i, c in enumerate(cols):
            a = spin * t + i * 2 * math.pi / len(cols); r = 52 + 12 * math.sin(i)
            s = 0.55 * (1 - 0.6 * shrink)
            item(ctx, ("tee", "sock", "towel")[i % 3], DCX + r * math.cos(a), DCY + r * math.sin(a), s, c, a)
        ctx.restore()
    # door glass (swings to the left when open)
    if door < 1:
        pass
    dx = DCX - 175 * door; sx = 1 - 0.7 * door
    ctx.save(); ctx.translate(dx, DCY); ctx.scale(sx, 1)
    ctx.set_line_width(18); ctx.set_source_rgba(*hexc('#868e96')); ctx.arc(0, 0, 104, 0, 2 * math.pi); ctx.stroke()
    if door < 0.05:
        circle(ctx, 0, 0, 95, hexc('#a5d8ff' if kind == "washer" else '#ffe8cc', 0.35))
        ctx.set_line_width(10); ctx.set_source_rgba(1, 1, 1, 0.5); ctx.arc(0, 0, 70, math.radians(200), math.radians(250)); ctx.stroke()
    else:
        circle(ctx, 0, 0, 95, hexc('#a5d8ff', 0.6))
    ctx.restore()
    ctx.restore()

def basket(ctx, x, y, cols):
    for i, c in enumerate(cols[:4]): tee(ctx, x - 45 + i * 30, y - 34, 0.45, c, -0.4 + 0.25 * i)
    ctx.move_to(x - 95, y - 30); ctx.line_to(x + 95, y - 30); ctx.line_to(x + 78, y + 50); ctx.line_to(x - 78, y + 50); ctx.close_path()
    ctx.set_source_rgba(*hexc('#d4a373')); ctx.fill()
    ctx.set_line_width(4); ctx.set_source_rgba(*hexc('#a47148'))
    for k in range(3): ctx.move_to(x - 90 + 3 * k, y - 4 + k * 20); ctx.line_to(x + 90 - 3 * k, y - 4 + k * 20)
    ctx.stroke()

def steam(ctx, t, a):
    if a <= 0: return
    for k in range(6):
        ph = (t * 0.9 + k / 6) % 1
        circle(ctx, 110 + k * 50 + 15 * math.sin(t * 3 + k), MTOP - 10 - ph * 220, 18 + 26 * ph, (1, 1, 1, 0.75 * a * (1 - ph)))

def pink_hat(ctx, x, y, s=1.0, rot=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    e4.ell(ctx, 0, 0, 92, 20, hexc('#fb6f92'))
    ctx.move_to(-56, 2); ctx.curve_to(-54, -66, 54, -66, 56, 2); ctx.close_path(); ctx.set_source_rgba(*hexc('#ff8fab')); ctx.fill()
    ctx.rectangle(-55, -14, 110, 12); ctx.set_source_rgba(1, 1, 1, 0.9); ctx.fill()
    ctx.restore()

def leo_hand(hand, x=LX, s=LS): return x + hand[0] * s, GY + hand[1] * s
def wren_hand(hand, x=WX, s=WS): return x + hand[0] * s, GY + hand[1] * s

# ------------------------------------------------------------ scenes
LOAD = [("tee", WHITE), ("sock", WHITE), ("towel", WHITE), ("tee", WHITE), ("sock", WHITE), ("tee", WHITE)]
def s0(ctx, t, d):
    laundromat_bg(ctx, t)
    machine(ctx, t, door=1.0, display="HOT", dial=0.75)
    hand = (-60, -190); hx, hy = leo_hand(hand)
    n_in = 0
    for i, (kind, col) in enumerate(LOAD + [("sock", RED)]):
        t0 = 0.15 + i * 0.3 if i < len(LOAD) else 2.15
        dur = 0.4 if i < len(LOAD) else 0.75
        u = (t - t0) / dur
        if u >= 1: n_in += 1; continue
        if u <= 0: continue
        x = lerp(hx, DCX, u); y = lerp(hy - 40, DCY, u) - 260 * math.sin(math.pi * u)
        item(ctx, kind, x, y, 0.8 if kind != "sock" else 1.0, col, u * 7)
        if col == RED:
            ctx.set_line_width(5); ctx.set_source_rgba(*hexc(RED, 0.7)); ctx.arc(x, y, 62, 0, 2 * math.pi); ctx.stroke()
    whites_left = max(0, len(LOAD) - min(n_in, len(LOAD)))
    basket(ctx, hx, hy + 10, [WHITE] * max(1, whites_left))
    kid(ctx, LX, GY, LS, t, "smug" if t < 2.6 else "smile", hand)
    wren(ctx, WX, GY, WS, t, "point", expr="happy" if t < 2.4 else "shock", hand=(140, -250))
    sfx(ctx, "uh-oh.", 330, 960, ramp(t, 2.6, 2.7), RED, 46, -0.08)
    bubble_ml(ctx, 760, 880, ["Was that my", "red sock?"], 42, ramp(t, 2.9, 3.05), (WX - 30, 1030))
    header(ctx, ease(t / 0.2 + 1), "HOLIDAY LAUNDRY DAY", "Leo washes everything.", "At once. On HOT.", -0.3, t, main_size=56)
    whites = min(n_in, len(LOAD)) * 2
    meter(ctx, "WHITES IN THE WASH", ("%d" % whites) + (" + 1 RED SOCK" if t > 2.9 else ""), col=RED if t > 2.9 else YEL); wm(ctx)

def s1(ctx, t, d):
    laundromat_bg(ctx, t)
    done = t > 1.0
    door = ramp(t, 1.15, 1.45)
    cols = [lerp_col(WHITE, PINKS[i % 5], ramp(t, 0.0, 0.9)) for i in range(7)]
    machine(ctx, t, shake=0.0 if done else 1.0, door=door, spin=9 if not done else 0, cols=cols, display="0:00" if done else "45:00")
    if 1.0 < t < 1.3: burst(ctx, MX0 + 100, MTOP + 50, 1 - (t - 1.0) / 0.3, 80)
    # pink pile spills onto the floor
    spill = [("tee", 140, 1500), ("towel", 300, 1520), ("sock", 230, 1480), ("tee", 400, 1540), ("sock", 110, 1550)]
    for i, (kind, ex, ey) in enumerate(spill):
        u = ramp(t, 1.45 + i * 0.12, 1.85 + i * 0.12)
        if u <= 0: continue
        item(ctx, kind, lerp(DCX, ex, u), lerp(DCY, ey, u) - 120 * math.sin(math.pi * u), 0.8, PINKS[i % 5], (1 - u) * 4 + 0.2 * i)
    up = ramp(t, 1.5, 1.9)
    hand = (lerp(-60, -130, up), lerp(-190, -440, up)); hx, hy = leo_hand(hand)
    kid(ctx, LX, GY, LS, t, "smile" if t < 1.5 else "shock", hand)
    if up > 0: tee(ctx, hx, hy + 60, 1.05, PINKS[0], 0.05 * math.sin(t * 3))
    wren(ctx, WX, GY, WS, t, "point", expr="happy", hand=(140, -250))
    sfx(ctx, "DING!", 520, 980, ramp(t, 1.0, 1.1) * (1 - ramp(t, 1.7, 1.85)), '#10132b', 50, 0.08)
    bubble_ml(ctx, 400, 940, ["Everything", "is PINK!"], 46, ramp(t, 2.0, 2.2) * (1 - ramp(t, 3.0, 3.15)), (LX - 20, 1320))
    bubble_ml(ctx, 720, 880, ["It's called", "blush, dear."], 42, ramp(t, 3.15, 3.3), (WX - 30, 1030))
    header(ctx, ease(t / 0.2), "45 MINUTES LATER", "The wash is done.", "So are the whites.", 1.3, t, main_size=56)
    meter(ctx, "WHITE CLOTHES LEFT", "12" if t < 1.45 else "0", col=YEL if t < 1.45 else RED); wm(ctx)

def lerp_col(c0, c1, k):
    a, b = hexc(c0), hexc(c1)
    return '#%02x%02x%02x' % tuple(int(255 * lerp(a[i], b[i], k)) for i in range(3))

SIZES = ["L", "M", "S", "XS", "XXS", "HAMSTER"]
def s2(ctx, t, d):
    laundromat_bg(ctx, t)
    dial = ramp(t, 0.35, 1.0)
    run = 1.1 < t < 2.5
    pop_ = ramp(t, 2.5, 2.7)
    k = clamp01((t - 1.1) / 1.4)
    machine(ctx, t, kind="dryer", shake=1.6 if run else 0.0, door=pop_, spin=12 if run else 0, cols=PINKS + PINKS[:2],
            display=("LOW", "HOT", "LAVA")[min(2, int(dial * 2.99))], dial=dial, shrink=k)
    steam(ctx, t, ramp(t, 1.1, 1.4) * (1 - ramp(t, 2.6, 3.0)))
    if 2.5 < t < 2.85: burst(ctx, DCX, DCY, 1 - (t - 2.5) / 0.35, 130)
    # hand on the dial, then holds up the tiny shirt
    reach = ramp(t, 0.15, 0.4) * (1 - ramp(t, 1.0, 1.2))
    up = ramp(t, 2.7, 3.0)
    if up > 0: hand = (lerp(-60, -110, up), lerp(-190, -400, up))
    else: hand = (lerp(-60, -130, reach), lerp(-190, -250, reach))
    hx, hy = leo_hand(hand)
    kid(ctx, LX, GY, LS, t, "smug" if t < 2.6 else "shock", hand)
    if up > 0:
        tee(ctx, hx, hy + 18, 0.28, PINKS[2], 0.1 * math.sin(t * 4))
        ctx.set_line_width(4); ctx.set_source_rgba(*hexc(RED, up)); ctx.arc(hx, hy + 18, 44, 0, 2 * math.pi); ctx.stroke()
    wren(ctx, WX, GY, WS, t, "point", expr="happy" if t < 2.6 else "shock", hand=(140, -250))
    sfx(ctx, "SHRINK!", 560, 1010, ramp(t, 2.6, 2.7) * (1 - ramp(t, 3.3, 3.45)), RED, 50, -0.08)
    bubble_ml(ctx, 420, 930, ["Heat fixes", "everything."], 44, ramp(t, 0.5, 0.7) * (1 - ramp(t, 2.2, 2.35)), (LX - 20, 1320))
    bubble_ml(ctx, 420, 930, ["It fits a", "HAMSTER."], 46, ramp(t, 3.4, 3.55), (LX - 20, 1320))
    header(ctx, ease(t / 0.2), "PLAN B: THE DRYER", "Maybe heat fades it?", "Heat shrinks it.", 2.6, t, main_size=56)
    si = min(len(SIZES) - 1, int(k * (len(SIZES) - 1) + 0.0001)) if t < 2.5 else len(SIZES) - 1
    meter(ctx, "SHIRT SIZE", SIZES[si], col=YEL if si < 3 else RED); wm(ctx)

W3X, L3X = 690, 420
SX0, SX1, STOP = 840, 1060, 1560                  # suitcase base
def suitcase(ctx, t, k):
    # base
    rrect(ctx, SX0, STOP, SX1 - SX0, GY - STOP, 18); ctx.set_source_rgba(*hexc('#fb6f92')); ctx.fill()
    rrect(ctx, SX0 + 12, STOP + 10, SX1 - SX0 - 24, 60, 10); ctx.set_source_rgba(*hexc('#c9184a')); ctx.fill()
    # contents (all pink)
    for i in range(5):
        pp = ramp(t, 0.6 + i * 0.1, 0.9 + i * 0.1)
        if pp > 0: item(ctx, ("tee", "sock", "towel", "tee", "sock")[i], SX0 + 40 + i * 36, STOP + 12 - 40 * math.sin(math.pi * pp) * (1 - pp) - 4 * (i % 2), 0.55, PINKS[i], -0.3 + 0.15 * i)
    # lid swings up
    lh = 170 * k
    if k > 0.02:
        rrect(ctx, SX0, STOP - lh, SX1 - SX0, lh, 18); ctx.set_source_rgba(*hexc('#ff8fab')); ctx.fill()
        if k > 0.6:
            ctx.save(); ctx.translate((SX0 + SX1) / 2, STOP - lh / 2); ctx.rotate(-0.06)
            rrect(ctx, -82, -30, 164, 60, 14); ctx.set_source_rgba(1, 1, 1, 0.95); ctx.fill()
            txt(ctx, "SINCE 1974", 0, 10, 26, hexc('#c9184a')); ctx.restore()
    else:
        rrect(ctx, SX0, STOP - 10, SX1 - SX0, 22, 10); ctx.set_source_rgba(*hexc('#ff8fab')); ctx.fill()

def s3(ctx, t, d):
    laundromat_bg(ctx, t, poster=False)
    machine(ctx, t, kind="dryer", door=1.0, display="", dial=1.0)
    k = ramp(t, 0.3, 0.75)
    suitcase(ctx, t, k)
    # sparkles over the suitcase
    for j in range(5):
        ph = (t * 0.8 + j / 5) % 1
        if k > 0.5:
            sx = SX0 + 30 + j * 40; sy = STOP - 190 - ph * 120
            ctx.save(); ctx.translate(sx, sy); ctx.rotate(t * 2 + j)
            ctx.move_to(0, -14); ctx.line_to(4, -4); ctx.line_to(14, 0); ctx.line_to(4, 4); ctx.line_to(0, 14); ctx.line_to(-4, 4); ctx.line_to(-14, 0); ctx.line_to(-4, -4); ctx.close_path()
            ctx.set_source_rgba(*hexc('#ff4d8d', 1 - ph)); ctx.fill(); ctx.restore()
    kid(ctx, L3X, GY, LS, t, "shock" if t < 2.6 else "smile", (40, -170))
    tee(ctx, L3X + 40 * LS, GY - 170 * LS + 12, 0.28, PINKS[2], 0.0)
    wren(ctx, W3X, GY, WS, t, "point" if t < 3.0 else "cheer", expr="happy", hand=(150, -250))
    # hat flies from the suitcase onto Leo's head
    hu = ramp(t, 2.2, 2.6)
    if hu > 0:
        hx = lerp(950, L3X, hu); hy = lerp(STOP - 40, GY - 352 * LS, hu) - 200 * math.sin(math.pi * hu)
        pink_hat(ctx, hx, hy, 0.85, (1 - hu) * 5)
    if 2.55 < t < 2.85: burst(ctx, L3X, GY - 380 * LS, 1 - (t - 2.55) / 0.3, 90)
    bubble_ml(ctx, 620, 870, ["One colour.", "One wash."], 46, ramp(t, 0.9, 1.1) * (1 - ramp(t, 2.25, 2.4)), (W3X - 30, 1030))
    bubble_ml(ctx, 620, 870, ["Welcome to", "Team Pink."], 46, ramp(t, 2.7, 2.85), (W3X - 30, 1030))
    header(ctx, ease(t / 0.2), "WREN'S TRAVEL HACK", "Her suitcase? All pink.", "On purpose.", 0.8, t, main_size=56)
    meter(ctx, "LAUNDRY DISASTERS", "0 since 1974", col=GREEN); wm(ctx)

def s4(ctx, t, d):
    mv.vgrad(ctx, '#fff3e0', '#ffd6a5')
    pop = ease(t / 0.4)
    wren(ctx, 540, 1640, 1.0 * (0.92 + 0.08 * pop), t, "wave")
    tee(ctx, 850, 1250 + 8 * math.sin(t * 3), 1.3, PINKS[0], 0.15 * math.sin(t * 2))
    sock(ctx, 230, 1300 + 8 * math.sin(t * 3 + 1), 1.3, RED, -0.3)
    a = ease(t / 0.3)
    ctext(ctx, "Wren: “Always pack pink.”", 205 - (1 - a) * 20, 60, hexc('#22223b', a), maxw=940)
    ctext(ctx, "Leo: “Now I have to.”", 290, 60, hexc(RED, ease((t - 0.5) / 0.3)), maxw=940)
    a2 = ease((t - 1.0) / 0.3)
    mv.font(ctx, 54); s_ = "@wrentrips"; e = ctx.text_extents(s_)
    rrect(ctx, (W - e.x_advance) / 2 - 40, 400, e.x_advance + 80, 100, 50); ctx.set_source_rgba(*hexc(RED, a2)); ctx.fill()
    ctx.move_to((W - e.x_advance) / 2, 468); ctx.set_source_rgba(1, 1, 1, a2); ctx.show_text(s_)
    ctext(ctx, "Follow for more Leo & Wren", 560, 44, hexc('#5c2a1e', ease((t - 1.4) / 0.3)), bold=False)
    ctext(ctx, "Tag someone who turned their whites pink", 625, 38, hexc('#5c2a1e', ease((t - 1.8) / 0.3)), bold=False, maxw=980)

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
        picks = [(s0, 0.0), (s0, 1.2), (s0, 3.4), (s1, 0.6), (s1, 2.4), (s1, 3.9), (s2, 0.8), (s2, 1.8), (s2, 3.8), (s3, 1.5), (s3, 2.4), (s3, 3.5), (s4, 2.6), (s0, 2.5)]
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

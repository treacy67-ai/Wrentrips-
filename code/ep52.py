"""ep52 - Christmas Day kitchen, 35°C: Leo bakes his first pavlova. 18 cm tall... for 2 seconds, then it sighs flat. Plan A: hide the crater under cream: 2.4 litres, the tower leans, FLOMP on the floor. Plan B: move it to the good plate with two spatulas: CRACK, CRACK, 37 pieces. Wren tips every piece into a glass bowl with cream and berries: 'It's not broken. It's Eton mess.'"""
import cairo, math, random, subprocess, os, sys
import make_video as mv
from make_video import W, H, hexc, circle, rrect, ctext, ease, wren
import ep4 as e4
from ep5 import kid
from ep7 import wm, header
from ep9 import bubble_ml, burst

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep52"))
os.makedirs(OUT, exist_ok=True)
RED = '#e63946'; YEL = '#ffd166'; LGREEN = '#8be9a8'; NAVY = '#22223b'
MER = '#fbf1de'; MER2 = '#eedcbc'; CRUST = '#e9cf9e'; CREAM = '#ffffff'
STRAW = '#e5383b'; BLUE = '#3a4fb8'; KIWI = '#7cc243'
def clamp01(x): return max(0.0, min(1.0, x))
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return ease(clamp01((t - a) / (b - a)))
def pop(t, t0, t1): return ramp(t, t0, t0 + 0.12) * (1 - ramp(t, t1 - 0.1, t1))

GY = 1700
LX, LS = 820, 1.0
WX, WS = 420, 1.0
HOLD = (-150, -160)
def kbob(t): return math.sin(t * 2 * math.pi * 1.6) * 3
def wbob(t): return math.sin(t * 2 * math.pi * 1.1) * 5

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

# ------------------------------------------------------------ kitchen set
def kitchen(ctx, t):
    mv.vgrad(ctx, '#e6f5ee', '#cfeadf')
    # tiles
    ctx.set_line_width(2); ctx.set_source_rgba(1, 1, 1, 0.55)
    for y in range(980, 1190, 52): ctx.move_to(0, y); ctx.line_to(W, y); ctx.stroke()
    for row, y in enumerate(range(980, 1190, 52)):
        for x in range(-40 + (row % 2) * 52, W, 104): ctx.move_to(x, y); ctx.line_to(x, min(y + 52, 1190)); ctx.stroke()
    # summer window
    wx0, wy0, ww, wh = 560, 660, 430, 300
    g = cairo.LinearGradient(0, wy0, 0, wy0 + wh); g.add_color_stop_rgb(0, *hexc('#4cc3ff')[:3]); g.add_color_stop_rgb(1, *hexc('#bfeaff')[:3])
    rrect(ctx, wx0, wy0, ww, wh, 18); ctx.set_source(g); ctx.fill()
    for k in range(10):
        a = k * math.pi / 5 + t * 0.5
        ctx.set_line_width(7); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgba(*hexc('#ffb703', 0.85))
        ctx.move_to(890 + math.cos(a) * 52, 740 + math.sin(a) * 52); ctx.line_to(890 + math.cos(a) * 74, 740 + math.sin(a) * 74); ctx.stroke()
    circle(ctx, 890, 740, 44, hexc('#ffd60a'))
    for cx, r in ((600, 90), (720, 110), (850, 80), (960, 100)): circle(ctx, cx, wy0 + wh + 20, r, hexc('#6cc56a'))
    ctx.set_line_width(12); ctx.set_source_rgba(1, 1, 1, 1); rrect(ctx, wx0, wy0, ww, wh, 18); ctx.stroke()
    ctx.move_to(wx0 + ww / 2, wy0); ctx.line_to(wx0 + ww / 2, wy0 + wh); ctx.stroke()
    rrect(ctx, wx0 - 20, wy0 + wh - 4, ww + 40, 22, 8); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    # bauble garland
    ctx.set_line_width(6); ctx.set_source_rgba(*hexc('#1f8a4c'))
    pts = [(x, 650 + 34 * math.sin(math.pi * ((x % 270) / 270.0))) for x in range(0, W + 10, 10)]
    ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.stroke()
    for k, x in enumerate(range(45, W, 90)):
        y = 650 + 34 * math.sin(math.pi * ((x % 270) / 270.0))
        sw = 4 * math.sin(t * 3 + k)
        ctx.set_line_width(3); ctx.set_source_rgba(*hexc('#c9a227')); ctx.move_to(x, y); ctx.line_to(x + sw, y + 22); ctx.stroke()
        circle(ctx, x + sw, y + 38, 17, hexc(('#e63946', '#ffd166', '#2a9d8f', '#4361ee')[k % 4])); circle(ctx, x + sw - 6, y + 32, 5, (1, 1, 1, 0.6))
    # wall oven
    rrect(ctx, 40, 720, 290, 460, 18); ctx.set_source_rgba(*hexc('#d9dde3')); ctx.fill()
    rrect(ctx, 60, 740, 250, 70, 10); ctx.set_source_rgba(*hexc('#2b2d42')); ctx.fill()
    txt(ctx, "160°", 120, 790, 34, hexc('#ff9f1c'))
    for k in range(3): circle(ctx, 210 + k * 34, 775, 12, hexc('#9aa3ad'))
    rrect(ctx, 70, 840, 230, 26, 13); ctx.set_source_rgba(*hexc('#9aa3ad')); ctx.fill()
    rrect(ctx, 70, 890, 230, 250, 16); ctx.set_source_rgba(*hexc('#3a2a20')); ctx.fill()
    glow = 0.55 + 0.15 * math.sin(t * 4)
    rrect(ctx, 86, 906, 198, 218, 10); ctx.set_source_rgba(*hexc('#ff9f1c', glow)); ctx.fill()
    ctx.set_line_width(5); ctx.set_source_rgba(*hexc('#ffd166', 0.8)); ctx.move_to(100, 1040); ctx.line_to(270, 1040); ctx.stroke()
    # bench
    rrect(ctx, -20, 1180, W + 40, 44, 10); ctx.set_source_rgba(*hexc('#8a5a3b')); ctx.fill()
    ctx.rectangle(-20, 1222, W + 40, 200); ctx.set_source_rgba(*hexc('#f3efe6')); ctx.fill()
    for k in range(5):
        x = k * 220 + 10
        rrect(ctx, x, 1236, 200, 172, 10); ctx.set_source_rgba(*hexc('#e4ded0')); ctx.fill()
        rrect(ctx, x + 70, 1250, 60, 10, 5); ctx.set_source_rgba(*hexc('#9aa3ad')); ctx.fill()
    # bench props: mixing bowl, whisk, egg box
    ctx.arc(1010, 1150, 52, 0, math.pi); ctx.close_path(); ctx.set_source_rgba(*hexc('#4361ee')); ctx.fill()
    e4.ell(ctx, 1010, 1150, 52, 12, hexc('#3550c9')); e4.ell(ctx, 1010, 1152, 40, 8, (1, 1, 1, 1))
    ctx.set_line_width(5); ctx.set_source_rgba(*hexc('#9aa3ad')); ctx.move_to(1000, 1145); ctx.line_to(960, 1080); ctx.stroke()
    for k in range(3): e4.ell(ctx, 950 + k * 8, 1072, 8, 18, (0.6, 0.64, 0.68, 0) )
    rrect(ctx, 380, 1140, 130, 40, 8); ctx.set_source_rgba(*hexc('#c7a27a')); ctx.fill()
    for k in range(4): e4.ell(ctx, 398 + k * 31, 1140, 13, 17, hexc('#f6ead8'))
    # floor
    ctx.rectangle(0, 1420, W, H - 1420); ctx.set_source_rgba(*hexc('#f2e6d0')); ctx.fill()
    for r_ in range(6):
        for c_ in range(9):
            if (r_ + c_) % 2: ctx.rectangle(c_ * 120, 1420 + r_ * 90, 120, 90); ctx.set_source_rgba(*hexc('#e2cfae')); ctx.fill()

# ------------------------------------------------------------ desserts
def plate(ctx, x, y, w=150, fancy=False):
    e4.ell(ctx, x, y, w, 26, (1, 1, 1, 1)); e4.ell(ctx, x, y - 2, w * 0.74, 17, hexc('#e8edf2'))
    if fancy:
        ctx.set_line_width(5); ctx.set_source_rgba(*hexc('#c9a227')); ctx.save(); ctx.translate(x, y); ctx.scale(1, 26 / w); ctx.arc(0, 0, w - 10, 0, 2 * math.pi); ctx.restore(); ctx.stroke()
        for k in range(8):
            a = k * math.pi / 4; circle(ctx, x + math.cos(a) * (w - 10), y + math.sin(a) * 16, 5, hexc('#2a9d8f'))

def pav(ctx, x, y, h, w=115, crack=0.0, berries=0.0, seed=3):
    """meringue disc sitting on (x, y), height h"""
    r = random.Random(seed)
    tw = w * 0.86
    ctx.move_to(x - w, y)
    for k in range(1, 7):
        f = k / 6; ctx.line_to(x - lerp(w, tw, f) + 5 * math.sin(k * 2.1), y - h * f)
    for k in range(0, 13):
        xx = x - tw + 2 * tw * k / 12; ctx.line_to(xx, y - h - 8 * abs(math.sin(k * 1.7)) * min(1, h / 60))
    for k in range(6, -1, -1):
        f = k / 6; ctx.line_to(x + lerp(w, tw, f) - 5 * math.sin(k * 2.3), y - h * f)
    ctx.close_path(); ctx.set_source_rgba(*hexc(MER)); ctx.fill()
    ctx.set_line_width(4); ctx.set_source_rgba(*hexc(MER2))
    for k in range(-4, 5):
        xx = x + k * w * 0.2
        ctx.move_to(xx, y - 4); ctx.curve_to(xx + 6, y - h * 0.4, xx - 6, y - h * 0.7, xx * 0.96 + x * 0.04, y - h + 4); ctx.stroke()
    e4.ell(ctx, x, y - h, tw, max(8, 22 * min(1, h / 80)), hexc(CRUST))
    if crack > 0:
        ctx.set_line_width(5); ctx.set_source_rgba(*hexc('#b98f5a'))
        for c in range(int(1 + 5 * crack)):
            x0 = x + r.uniform(-tw * 0.7, tw * 0.7); y0 = y - h
            ctx.move_to(x0, y0 - 4)
            for j in range(4): x0 += r.uniform(-18, 18); y0 += r.uniform(4, 10) * (1 + h / 60); ctx.line_to(x0, y0)
            ctx.stroke()
    if berries > 0:
        e4.ell(ctx, x, y - h - 8, tw * 0.85 * berries, 26 * berries, (1, 1, 1, 1))
        for k in range(int(7 * berries)):
            bx = x - tw * 0.6 + k * tw * 0.2; by = y - h - 16 - 10 * math.sin(k * 1.3)
            circle(ctx, bx, by, 13, hexc((STRAW, BLUE, KIWI)[k % 3]))

def cream_blob(ctx, x, y, r, a=1.0):
    for dx, dy, rr in ((-0.55, 0.15, 0.6), (0.55, 0.15, 0.6), (0, -0.05, 0.75), (0, -0.55, 0.45)):
        circle(ctx, x + dx * r, y + dy * r, rr * r, hexc(CREAM, a))
    ctx.set_line_width(3); ctx.set_source_rgba(*hexc('#e7eaee', a)); ctx.arc(x, y - 0.1 * r, 0.5 * r, 0.3, 2.6); ctx.stroke()
    circle(ctx, x - 0.3 * r, y - 0.6 * r, 0.12 * r, (1, 1, 1, a))

def tower(ctx, x, y, n, lean, t):
    """n cream blobs stacked on (x, y) leaning by angle `lean` (pivot at base)"""
    ctx.save(); ctx.translate(x, y); ctx.rotate(lean)
    for i in range(n):
        wob = math.sin(t * 6 + i) * i * 0.8
        cream_blob(ctx, wob, -20 - i * 52, 70 - i * 1.5)
    if n > 4: circle(ctx, math.sin(t * 6 + n) * n * 0.8, -20 - n * 52 + 8, 16, hexc(STRAW))
    ctx.restore()

def shard(ctx, x, y, s, ang, seed):
    r = random.Random(seed)
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    n = 5; pts = [(math.cos(2 * math.pi * k / n) * s * r.uniform(0.6, 1.1), math.sin(2 * math.pi * k / n) * s * r.uniform(0.5, 0.9)) for k in range(n)]
    ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path(); ctx.set_source_rgba(*hexc(MER)); ctx.fill_preserve()
    ctx.set_line_width(3); ctx.set_source_rgba(*hexc(CRUST)); ctx.stroke()
    ctx.restore()

def spatula(ctx, hx, hy, ang, s=1.0):
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(ang)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(12 * s); ctx.set_source_rgba(*hexc('#2b2d42')); ctx.move_to(0, 0); ctx.line_to(0, -70 * s); ctx.stroke()
    rrect(ctx, -26 * s, -140 * s, 52 * s, 76 * s, 10 * s); ctx.set_source_rgba(*hexc('#b8c0c8')); ctx.fill()
    ctx.restore()

def trifle(ctx, x, y, s, t, fill=1.0, flag=1.0):
    """glass bowl on a foot, base at (x, y)"""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -46, -14, 92, 14, 6); ctx.set_source_rgba(*hexc('#cfe9f7', 0.95)); ctx.fill()
    ctx.rectangle(-12, -48, 24, 36); ctx.fill()
    # contents (clipped to the bowl)
    ctx.move_to(-120, -200); ctx.line_to(120, -200); ctx.curve_to(120, -100, 70, -48, 0, -48); ctx.curve_to(-70, -48, -120, -100, -120, -200); ctx.close_path()
    ctx.save(); ctx.clip()
    top = lerp(-48, -195, fill)
    layers = [(MER, 0.0), (CREAM, 0.25), (STRAW, 0.42), (MER, 0.55), (CREAM, 0.75), (BLUE, 0.88)]
    for i, (c, f) in enumerate(layers):
        y0 = lerp(-48, -200, f); y1 = lerp(-48, -200, layers[i + 1][1]) if i + 1 < len(layers) else -205
        y1 = max(y1, top)
        if y0 <= top: break
        ctx.move_to(-130, y0)
        for k in range(14): ctx.line_to(-130 + k * 20, y1 + 6 * math.sin(k * 1.9 + i))
        ctx.line_to(130, y0); ctx.close_path(); ctx.set_source_rgba(*hexc(c)); ctx.fill()
        if c == MER and y0 > top:
            for k in range(4): shard(ctx, -80 + k * 52, (y0 + y1) / 2, 18, k * 0.9, 70 + k + i)
    ctx.restore()
    # glass
    ctx.move_to(-122, -202); ctx.line_to(122, -202); ctx.curve_to(122, -100, 72, -46, 0, -46); ctx.curve_to(-72, -46, -122, -100, -122, -202); ctx.close_path()
    ctx.set_source_rgba(*hexc('#d8f0ff', 0.28)); ctx.fill_preserve(); ctx.set_line_width(5); ctx.set_source_rgba(*hexc('#a8d8f0', 0.9)); ctx.stroke()
    ctx.set_line_width(8); ctx.set_source_rgba(1, 1, 1, 0.6); ctx.move_to(-98, -180); ctx.curve_to(-98, -120, -70, -86, -48, -74); ctx.stroke()
    # heaped topping
    if fill > 0.95:
        for k, (dx, dy, r) in enumerate(((-70, -206, 40), (0, -222, 52), (70, -206, 40), (-30, -244, 34), (34, -246, 34))):
            cream_blob(ctx, dx, dy, r)
        for k, (dx, dy) in enumerate(((-80, -232), (-36, -270), (10, -282), (52, -262), (88, -228), (-8, -240), (30, -224))):
            if k % 3 == 0:
                ctx.move_to(dx - 14, dy - 4); ctx.curve_to(dx - 14, dy + 18, dx + 14, dy + 18, dx + 14, dy - 4); ctx.close_path(); ctx.set_source_rgba(*hexc(STRAW)); ctx.fill()
                e4.ell(ctx, dx, dy - 6, 12, 5, hexc('#2a9d4b'))
            else: circle(ctx, dx, dy, 11, hexc(BLUE if k % 3 == 1 else STRAW))
        for k in range(3): shard(ctx, -56 + k * 50, -262 + (k % 2) * 16, 20, k * 1.2, 90 + k)
        e4.ell(ctx, 6, -300, 16, 8, hexc('#2a9d4b'))
    if flag > 0:
        ctx.set_line_width(4); ctx.set_source_rgba(*hexc('#c9a227')); ctx.move_to(64, -230); ctx.line_to(84, -340); ctx.stroke()
        ctx.save(); ctx.translate(84, -340); ctx.rotate(-0.06 + 0.05 * math.sin(t * 4)); ctx.scale(flag, flag)
        rrect(ctx, 0, -6, 180, 56, 10); ctx.set_source_rgba(*hexc(RED)); ctx.fill()
        txt(ctx, "ETON MESS", 90, 32, 26, (1, 1, 1, 1)); ctx.restore()
    ctx.restore()

def leo(ctx, t, expr, hands=HOLD, x=LX, s=LS):
    kid(ctx, x, GY, s, t, expr, hands)
    return x + hands[0] * s, GY + (hands[1] + kbob(t)) * s

# ------------------------------------------------------------ scenes
T_SIGH = 2.2
def s0(ctx, t, d):
    kitchen(ctx, t)
    wren(ctx, WX, GY, WS, t, "point", expr="shock" if t > T_SIGH + 0.3 else "happy", hand=(110, -200))
    k = ramp(t, T_SIGH, T_SIGH + 0.6)
    expr = "smug" if t < T_SIGH + 0.2 else "shock"
    gx, gy = leo(ctx, t, expr)
    plate(ctx, gx, gy - 8)
    h = lerp(180, 24, k) + (4 * math.sin(t * 30) * (1 - k) if T_SIGH - 0.4 < t < T_SIGH else 0)
    pav(ctx, gx, gy - 14, h, lerp(95, 125, k), crack=k, seed=5)
    if t < T_SIGH:
        for i in range(3):
            ph = (t * 0.6 + i / 3) % 1; ctx.set_line_width(5); ctx.set_source_rgba(1, 1, 1, 0.6 * math.sin(math.pi * ph))
            sx = gx - 40 + i * 40; ctx.move_to(sx, gy - 220 - ph * 80); ctx.curve_to(sx + 14, gy - 240 - ph * 80, sx - 14, gy - 260 - ph * 80, sx, gy - 280 - ph * 80); ctx.stroke()
    sfx(ctx, "pfffffff...", gx - 10, gy - 260, pop(t, T_SIGH + 0.05, T_SIGH + 1.0), '#8d99ae', 42, -0.08)
    bubble_ml(ctx, 800, 1080, ["Look at her.", "PERFECT."], 46, ramp(t, 0.25, 0.4) * (1 - ramp(t, T_SIGH - 0.1, T_SIGH)), (LX - 10, GY - 385 * LS))
    bubble_ml(ctx, 810, 1080, ["It was 18 cm", "a second ago!"], 42, ramp(t, 2.9, 3.05), (LX - 10, GY - 385 * LS))
    header(ctx, ease(t / 0.2 + 1), "CHRISTMAS DAY, 35°C", "Leo bakes his first pavlova.", "It lasts 2 seconds.", 1.2, t, main_size=54)
    meter(ctx, "PAVLOVA HEIGHT", "%d cm" % int(round(lerp(18, 2, k))), col=YEL if k < 0.5 else RED); wm(ctx)

def s1(ctx, t, d):
    kitchen(ctx, t)
    wren(ctx, WX, GY, WS, t, "point", expr="shock" if t > 3.0 else "happy", hand=(110, -200))
    T_TIP = 2.9
    n = min(11, int(1 + 10 * ramp(t, 0.2, 2.5)))
    squeezing = 0.2 < t < 2.6
    hands = (-150, -260 + (14 * math.sin(t * 14) if squeezing else 0))
    gx, gy = leo(ctx, t, "smug" if t < T_TIP else "shock", hands=HOLD)
    plate(ctx, gx, gy - 8)
    pav(ctx, gx, gy - 14, 24, 125, crack=1.0, seed=5)
    lean = 0.02 * n * math.sin(t * 3) + (0 if t < T_TIP else -1.6 * ramp(t, T_TIP, T_TIP + 0.35) ** 2)
    if t < T_TIP + 0.35:
        tower(ctx, gx, gy - 30, n, lean, t)
    else:
        fx, fy = gx - 260, GY - 20
        e4.ell(ctx, fx, fy, 150, 30, (1, 1, 1, 1))
        for k in range(5): cream_blob(ctx, fx - 110 + k * 55, fy - 16 - 10 * (k % 2), 36)
        circle(ctx, fx + 40, fy - 30, 15, hexc(STRAW))
        sfx(ctx, "FLOMP!", fx + 30, fy - 150, ramp(t, T_TIP + 0.35, T_TIP + 0.5), RED, 52, -0.12)
        burst(ctx, fx, fy - 40, 1 - clamp01((t - T_TIP - 0.35) / 0.35), 150)
    # piping bag in Leo's other hand (comes in from right)
    if t < T_TIP:
        bx, by = gx + 60, gy - 120 - n * 30 + 10 * math.sin(t * 14)
        ctx.move_to(bx - 14, by + 40); ctx.line_to(bx + 70, by - 40); ctx.line_to(bx + 30, by - 70); ctx.close_path(); ctx.set_source_rgba(*hexc('#f8f9fa')); ctx.fill()
        ctx.set_line_width(3); ctx.set_source_rgba(*hexc('#cfd6de')); ctx.stroke()
        circle(ctx, bx - 14, by + 40, 8, hexc('#9aa3ad'))
    bubble_ml(ctx, 860, 1060, ["Nobody will", "notice."], 44, ramp(t, 0.5, 0.65) * (1 - ramp(t, 2.4, 2.5)), (LX + 10, GY - 385 * LS))
    bubble_ml(ctx, 330, 900, ["I noticed."], 46, ramp(t, 3.45, 3.6), (WX - 30, GY - 640 * WS))
    header(ctx, ease(t / 0.2), "PLAN A: MORE CREAM", "Hide the crater.", "2.4 litres later...", 1.4, t, main_size=58)
    meter(ctx, "CREAM USED", "%.1f L" % (0.2 + 2.2 * ramp(t, 0.2, 2.5)), col=YEL if t < T_TIP else RED); wm(ctx)

CRACKS = [1.2, 1.75, 2.25]
def pieces_at(t): return 1 if t < CRACKS[0] else (4 if t < CRACKS[1] else (13 if t < CRACKS[2] else 37))
def s2(ctx, t, d):
    kitchen(ctx, t)
    plate(ctx, 600, 1175, 120, fancy=True)          # the good plate on the bench
    wren(ctx, 330 if False else WX, GY, WS, t, "point", expr="shock" if t > 2.3 else "happy", hand=(110, -200))
    lift = ramp(t, 0.3, 1.1)
    hands = (lerp(-150, -200, lift), lerp(-160, -230, lift) + (4 * math.sin(t * 25) if 0.3 < t < 2.4 else 0))
    gx, gy = leo(ctx, t, "flat" if t < CRACKS[0] else "shock", hands=hands)
    # old plate stays put, meringue lifts on spatulas
    px, py = LX + HOLD[0], GY + HOLD[1] + kbob(t)
    plate(ctx, px, py - 8)
    my = gy - 105
    for sg in (-1, 1): spatula(ctx, gx + sg * 34, gy + 10, sg * 0.2)
    n = pieces_at(t)
    if n == 1:
        pav(ctx, gx, my, 24, 125, crack=1.0, seed=5)
    else:
        r = random.Random(52)
        for i in range(n):
            ang0 = r.uniform(0, 2 * math.pi); sp = r.uniform(120, 520); born = CRACKS[0] if i < 4 else (CRACKS[1] if i < 13 else CRACKS[2])
            age = t - born
            sx0, sy0 = gx + r.uniform(-120, 120), my - r.uniform(0, 30)
            x = sx0 + math.cos(ang0) * sp * min(age, 0.8) * 0.9
            y = sy0 - abs(math.sin(ang0)) * 520 * min(age, 0.8) + 0.5 * 2400 * min(age, 0.8) ** 2
            y = min(y, GY - 10 - r.uniform(0, 40))
            if age > 0.8: y = GY - 10 - r.uniform(0, 40)
            shard(ctx, x, y, r.uniform(14, 30), r.uniform(0, 6) + age * 3 * (age < 0.8), 200 + i)
    for i, tc in enumerate(CRACKS):
        sfx(ctx, "CRACK!", (gx - 260, gx + 120, gx - 110)[i], (1180, 1110, 1000)[i], pop(t, tc, tc + 0.5), RED, 44 + i * 4, (-0.12, 0.1, -0.05)[i])
    bubble_ml(ctx, 760, 1010, ["Very...", "gently..."], 44, ramp(t, 0.3, 0.45) * (1 - ramp(t, 1.1, 1.2)), (LX + 10, GY - 385 * LS))
    bubble_ml(ctx, 790, 1000, ["It's a jigsaw", "now."], 44, ramp(t, 3.0, 3.15), (LX + 10, GY - 385 * LS))
    header(ctx, ease(t / 0.2), "PLAN B: THE GOOD PLATE", "Two spatulas. Very gently.", "Not gently enough.", 1.3, t, main_size=54)
    meter(ctx, "PIECES", "%d" % n, col=YEL if n < 13 else RED); wm(ctx)

CUP = (200, -330)
def s3(ctx, t, d):
    kitchen(ctx, t)
    r = random.Random(53)
    for i in range(10):
        shard(ctx, 520 + r.uniform(-40, 520), GY - 10 - r.uniform(0, 40), r.uniform(12, 24), r.uniform(0, 6), 300 + i)
    wren(ctx, WX, GY, WS, t, "point", expr="happy", hand=CUP)
    bx, by = WX + CUP[0] * WS, GY + (CUP[1] + wbob(t)) * WS
    fill = ramp(t, 0.2, 1.0)
    trifle(ctx, bx + 10, by + 30, 0.95, t, fill=fill, flag=ramp(t, 1.2, 1.5))
    # pieces tumble in
    if t < 1.0:
        rr = random.Random(7)
        for i in range(8):
            tt0 = 0.1 + i * 0.1; k = clamp01((t - tt0) / 0.35)
            if 0 < k < 1: shard(ctx, lerp(bx + 240, bx + 10, k), lerp(by - 420, by - 120, k) - 80 * math.sin(math.pi * k), 18, k * 5, 400 + i)
    burst(ctx, bx + 10, by - 230, 1 - clamp01((t - 1.2) / 0.4) if t > 1.2 else 0, 190)
    if t > 1.3:
        for k in range(6):
            ph = (t * 0.9 + k / 6) % 1; a = math.sin(math.pi * ph)
            if a < 0.02: continue
            sx, sy = bx + 10 + math.cos(k * 1.05) * 200, by - 200 + math.sin(k * 1.05) * 120 - ph * 30
            ctx.save(); ctx.translate(sx, sy); ctx.rotate(ph); ctx.scale(a, a)
            ctx.move_to(0, -18); ctx.line_to(5, -5); ctx.line_to(18, 0); ctx.line_to(5, 5); ctx.line_to(0, 18); ctx.line_to(-5, 5); ctx.line_to(-18, 0); ctx.line_to(-5, -5); ctx.close_path()
            ctx.set_source_rgba(*hexc('#ffd60a')); ctx.fill(); ctx.restore()
    leo(ctx, t, "shock" if t < 2.6 else "smug", hands=(-60, -170))
    bubble_ml(ctx, 330, 820, ["It's not broken.", "It's Eton mess."], 42, ramp(t, 1.3, 1.45) * (1 - ramp(t, 2.6, 2.7)), (WX - 30, GY - 640 * WS))
    bubble_ml(ctx, 820, 1080, ["That's a", "real dessert?!"], 44, ramp(t, 2.7, 2.85), (LX - 10, GY - 385 * LS))
    header(ctx, ease(t / 0.2), "WREN STEPS IN", "One bowl. Some berries.", "A brand-new dessert.", 0.9, t, main_size=58)
    meter(ctx, "FAMILY RATING", "10/10" if t > 1.3 else "...", col=LGREEN); wm(ctx)

def s4(ctx, t, d):
    mv.vgrad(ctx, '#fff3e0', '#ffd6a5')
    pp = ease(t / 0.4)
    wren(ctx, 540, 1640, 1.0 * (0.92 + 0.08 * pp), t, "wave")
    ctx.save(); ctx.translate(760, 1640); ctx.rotate(0.06 * math.sin(t * 3)); trifle(ctx, 0, 0, 1.0, t, fill=1.0, flag=1.0); ctx.restore()
    plate(ctx, 200, 1600, 120); pav(ctx, 200, 1594, 22, 120, crack=1.0, seed=9)
    a = ease(t / 0.3)
    ctext(ctx, "Wren: “It's Eton mess now.”", 205 - (1 - a) * 20, 58, hexc('#22223b', a), maxw=1000)
    ctext(ctx, "Leo: “I'm a chef now.”", 290, 58, hexc(RED, ease((t - 0.5) / 0.3)), maxw=1000)
    a2 = ease((t - 1.0) / 0.3)
    mv.font(ctx, 54); s_ = "@wrentrips"; e = ctx.text_extents(s_)
    rrect(ctx, (W - e.x_advance) / 2 - 40, 400, e.x_advance + 80, 100, 50); ctx.set_source_rgba(*hexc(RED, a2)); ctx.fill()
    ctx.move_to((W - e.x_advance) / 2, 468); ctx.set_source_rgba(1, 1, 1, a2); ctx.show_text(s_)
    ctext(ctx, "Follow for more Leo & Wren", 560, 44, hexc('#5c2a1e', ease((t - 1.4) / 0.3)), bold=False)
    ctext(ctx, "Tag your family's pavlova maker", 625, 38, hexc('#5c2a1e', ease((t - 1.8) / 0.3)), bold=False, maxw=1000)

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
        picks = [(s0, 0.0), (s0, 1.2), (s0, 3.3), (s1, 1.2), (s1, 2.6), (s1, 3.8), (s2, 0.9), (s2, 1.9), (s2, 3.4), (s3, 0.6), (s3, 2.0), (s3, 3.4), (s4, 2.6)]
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

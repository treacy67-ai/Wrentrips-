"""ep51 - Beach ice-cream kiosk, 38°C: Leo buys a triple scoop and plans to 'savour it slowly'. First drip in 2 seconds. Plan A: lick faster: lick, lick, lick... 47 drips, shirt now strawberry-vanilla-choc. Plan B: sprint to the shade of Wren's umbrella: the top scoop flies off, PLOP, then the second, PLOP. 'Made it! Still got one!' ...SPLAT, on his shoe. Wren ordered the same three flavours: blended, in a cup, with a straw. 'Pre-melted, love.'"""
import cairo, math, random, subprocess, os, sys
import make_video as mv
from make_video import W, H, hexc, circle, rrect, ctext, ease, wren
import ep4 as e4
from ep5 import kid
from ep7 import wm, header
from ep9 import bubble_ml, burst

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep51"))
os.makedirs(OUT, exist_ok=True)
RED = '#e63946'; YEL = '#ffd166'; GREEN = '#2a9d4b'; LGREEN = '#8be9a8'; NAVY = '#22223b'
PINKS = '#ff8fab'; VAN = '#fff1c9'; CHOC = '#7b4a2e'; CONE = '#e0a458'
SCOOPS = [PINKS, VAN, CHOC]          # bottom -> top
def clamp01(x): return max(0.0, min(1.0, x))
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return ease(clamp01((t - a) / (b - a)))

GY = 1700
LX, LS = 420, 1.0
WX, WS = 860, 1.0
HOLD = (95, -215)

def wbob(t): return math.sin(t * 2 * math.pi * 1.1) * 5
def kbob(t): return math.sin(t * 2 * math.pi * 1.6) * 3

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

def pop(t, t0, t1):
    return ramp(t, t0, t0 + 0.12) * (1 - ramp(t, t1 - 0.1, t1))

# ------------------------------------------------------------ beach set
def beach(ctx, t, shade=True):
    g = cairo.LinearGradient(0, 0, 0, 1010); g.add_color_stop_rgb(0, *hexc('#5ec8ff')[:3]); g.add_color_stop_rgb(1, *hexc('#bfeaff')[:3])
    ctx.set_source(g); ctx.rectangle(0, 0, W, 1010); ctx.fill()
    # blazing sun
    sx, sy = 930, 700
    for k in range(12):
        a = k * math.pi / 6 + t * 0.4
        ctx.set_line_width(10); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgba(*hexc('#ffb703', 0.8))
        r0 = 86 + 6 * math.sin(t * 6 + k)
        ctx.move_to(sx + math.cos(a) * r0, sy + math.sin(a) * r0); ctx.line_to(sx + math.cos(a) * (r0 + 40), sy + math.sin(a) * (r0 + 40)); ctx.stroke()
    circle(ctx, sx, sy, 92, hexc('#ffd60a', 0.35)); circle(ctx, sx, sy, 70, hexc('#ffd60a'))
    mv.cloud(ctx, 200 + 10 * math.sin(t * 0.5), 690, 0.9, 0.9)
    # sea
    ctx.rectangle(0, 1010, W, 150); ctx.set_source_rgba(*hexc('#1d8fd1')); ctx.fill()
    ctx.rectangle(0, 1010, W, 30); ctx.set_source_rgba(*hexc('#136aa3')); ctx.fill()
    ctx.set_line_width(5); ctx.set_source_rgba(1, 1, 1, 0.7)
    for row, yy in enumerate((1065, 1110, 1150)):
        for k in range(8):
            x0 = (k * 170 + t * (40 + row * 25) + row * 60) % (W + 200) - 100
            ctx.move_to(x0, yy); ctx.curve_to(x0 + 20, yy - 12, x0 + 50, yy - 12, x0 + 70, yy); ctx.stroke()
    # sand
    g = cairo.LinearGradient(0, 1150, 0, H); g.add_color_stop_rgb(0, *hexc('#f6dca5')[:3]); g.add_color_stop_rgb(1, *hexc('#eec27a')[:3])
    ctx.set_source(g); ctx.rectangle(0, 1150, W, H - 1150); ctx.fill()
    ctx.move_to(0, 1160)
    for k in range(13): ctx.line_to(k * 90, 1150 + 14 * math.sin(k * 1.3 + t * 2))
    ctx.line_to(W, 1150); ctx.line_to(W, 1150); ctx.line_to(0, 1150); ctx.close_path(); ctx.set_source_rgba(1, 1, 1, 0.6); ctx.fill()
    r = random.Random(51)
    for _ in range(70):
        circle(ctx, r.uniform(0, W), r.uniform(1190, H), r.uniform(2, 4), hexc('#c99a55', 0.5))
    kiosk(ctx, t)
    if shade: umbrella(ctx, t)
    # heat shimmer
    ctx.set_line_width(4)
    for k in range(6):
        x0 = 120 + k * 170; y0 = 1230 + (k % 2) * 60
        ph = (t * 0.8 + k * 0.3) % 1
        ctx.set_source_rgba(1, 1, 1, 0.35 * math.sin(math.pi * ph))
        ctx.move_to(x0, y0 - ph * 60)
        for j in range(1, 6): ctx.line_to(x0 + 8 * math.sin(j * 1.6 + t * 8), y0 - ph * 60 - j * 14)
        ctx.stroke()

def kiosk(ctx, t):
    # body
    rrect(ctx, 30, 940, 300, 420, 14); ctx.set_source_rgba(*hexc('#fff6e8')); ctx.fill()
    ctx.rectangle(30, 1290, 300, 70); ctx.set_source_rgba(*hexc('#ff8fab')); ctx.fill()
    rrect(ctx, 60, 1010, 240, 150, 10); ctx.set_source_rgba(*hexc('#3d2c4e')); ctx.fill()
    # tubs in the window
    for k, c in enumerate((PINKS, VAN, CHOC, '#a7e8bd')):
        e4.ell(ctx, 95 + k * 57, 1140, 24, 12, hexc(c))
    ctx.rectangle(50, 1160, 260, 22); ctx.set_source_rgba(*hexc('#f4a3b9')); ctx.fill()
    # striped awning
    for k in range(6):
        ctx.rectangle(20 + k * 53.3, 920, 53.3, 70); ctx.set_source_rgba(*hexc('#ff4f7b' if k % 2 == 0 else '#ffffff')); ctx.fill()
        ctx.arc(20 + k * 53.3 + 26.6, 990, 26.6, 0, math.pi); ctx.set_source_rgba(*hexc('#ff4f7b' if k % 2 == 0 else '#ffffff')); ctx.fill()
    # roof sign + giant cone
    rrect(ctx, 50, 840, 210, 70, 20); ctx.set_source_rgba(*hexc('#ff4f7b')); ctx.fill()
    txt(ctx, "GELATO", 155, 890, 40, (1, 1, 1, 1))
    ctx.save(); ctx.translate(292, 880); ctx.rotate(0.12 * math.sin(t * 2)); ctx.scale(0.9, 0.9)
    ctx.move_to(-30, -10); ctx.line_to(30, -10); ctx.line_to(0, 70); ctx.close_path(); ctx.set_source_rgba(*hexc(CONE)); ctx.fill()
    circle(ctx, 0, -30, 34, hexc(PINKS)); circle(ctx, -10, -40, 9, (1, 1, 1, 0.6))
    ctx.restore()
    # price board on the side
    rrect(ctx, 70, 1200, 220, 76, 10); ctx.set_source_rgba(*hexc('#2b2d42')); ctx.fill()
    txt(ctx, "3 SCOOPS", 180, 1234, 26, (1, 1, 1, 1)); txt(ctx, "$9", 180, 1266, 28, hexc(YEL))

def umbrella(ctx, t):
    e4.ell(ctx, 860, 1712, 280, 46, hexc('#b8894a', 0.45))           # shade on the sand
    ctx.set_line_width(14); ctx.set_source_rgba(*hexc('#ffffff')); ctx.move_to(1010, 930); ctx.line_to(1020, 1720); ctx.stroke()
    cx, cy, R = 860, 960, 280
    for k in range(6):
        a0 = math.pi + k * math.pi / 6; a1 = a0 + math.pi / 6
        ctx.move_to(cx, cy - 120); ctx.line_to(cx + math.cos(a0) * R, cy); ctx.line_to(cx + math.cos(a1) * R, cy); ctx.close_path()
        ctx.set_source_rgba(*hexc('#ffd166' if k % 2 else '#2ec4b6')); ctx.fill()
    for k in range(6):
        xa = cx + math.cos(math.pi + k * math.pi / 6) * R; xb = cx + math.cos(math.pi + (k + 1) * math.pi / 6) * R
        ctx.move_to(xa, cy); ctx.curve_to(xa, cy + 22, xb, cy + 22, xb, cy); ctx.set_source_rgba(*hexc('#ffd166' if k % 2 else '#2ec4b6')); ctx.fill()
    circle(ctx, cx, cy - 124, 12, hexc('#ffffff'))

# ------------------------------------------------------------ ice cream
def scoop(ctx, x, y, r, col, sag=0.0):
    e4.ell(ctx, x, y, r * (1 + 0.2 * sag), r * (1 - 0.18 * sag), hexc(col))
    for k in range(5):
        circle(ctx, x + (k - 2) * r * 0.42 * (1 + 0.2 * sag), y + r * 0.62 * (1 - 0.18 * sag), r * 0.3, hexc(col))
    e4.ell(ctx, x - r * 0.35, y - r * 0.4, r * 0.25, r * 0.15, (1, 1, 1, 0.55))
    if col == CHOC:
        for k in range(4): rrect(ctx, x - r * 0.5 + k * r * 0.3, y - r * 0.2 + (k % 2) * 8, 6, 14, 3); ctx.set_source_rgba(*hexc('#ffd6e0')); ctx.fill()

def cone(ctx, x, y, s, n, melt, t, seed=0, hands=True):
    """grip at (x, y); n scoops stacked; melt 0..1 grows drips"""
    ctx.move_to(x - 34 * s, y - 22 * s); ctx.line_to(x + 34 * s, y - 22 * s); ctx.line_to(x, y + 80 * s); ctx.close_path()
    ctx.set_source_rgba(*hexc(CONE)); ctx.fill_preserve(); ctx.save(); ctx.clip()
    ctx.set_line_width(3 * s); ctx.set_source_rgba(*hexc('#b07a3a'))
    for k in range(-4, 5):
        ctx.move_to(x + k * 18 * s - 60 * s, y - 30 * s); ctx.line_to(x + k * 18 * s + 60 * s, y + 90 * s); ctx.stroke()
        ctx.move_to(x + k * 18 * s + 60 * s, y - 30 * s); ctx.line_to(x + k * 18 * s - 60 * s, y + 90 * s); ctx.stroke()
    ctx.restore()
    for i in range(n):
        scoop(ctx, x, y - 34 * s - i * 46 * s, 36 * s, SCOOPS[i], melt)
    if n > 0 and melt > 0:
        r = random.Random(seed)
        for k in range(7):
            dx = (-30 + k * 10 + r.uniform(-3, 3)) * s
            L = clamp01(melt * 1.4 - k * 0.07) * r.uniform(50, 120) * s
            if L <= 1: continue
            col = hexc(SCOOPS[k % n] if k % 3 else SCOOPS[0])
            ctx.set_line_width(10 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgba(*col)
            ctx.move_to(x + dx, y - 14 * s); ctx.line_to(x + dx, y - 14 * s + L); ctx.stroke()
            circle(ctx, x + dx, y - 14 * s + L, 8 * s, col)
    if hands:
        for sg in (-1, 1): circle(ctx, x + sg * 30 * s, y + 4 * s, 17 * s, hexc('#c68642'))

def drops(ctx, x, y0, ground, t, t_start, rate, seed, a=1.0):
    """drops fall from (x, y0) to the sand"""
    if t < t_start or rate <= 0: return
    r = random.Random(seed)
    j = 0; tj = t_start
    while tj < t and j < 200:
        age = t - tj; y = y0 + 0.5 * 2600 * age * age
        dx = r.uniform(-24, 24)
        if y < ground:
            col = hexc(SCOOPS[j % 3], a)
            circle(ctx, x + dx, y, 8, col)
            ctx.move_to(x + dx - 7, y - 2); ctx.line_to(x + dx, y - 20); ctx.line_to(x + dx + 7, y - 2); ctx.close_path(); ctx.set_source_rgba(*col); ctx.fill()
        tj += 1.0 / rate * r.uniform(0.6, 1.4); j += 1

def puddle(ctx, x, y, size):
    if size <= 0: return
    e4.ell(ctx, x, y, 14 + 70 * size, (14 + 70 * size) * 0.24, hexc('#ffb3c6', 0.9))
    e4.ell(ctx, x + 12 * size, y + 2, 10 + 34 * size, (10 + 34 * size) * 0.22, hexc('#c4916c', 0.9))

STAINS = [(-22, -205, 13, PINKS), (24, -160, 11, CHOC), (-30, -128, 10, VAN), (12, -228, 9, PINKS), (34, -118, 12, CHOC), (-4, -150, 14, VAN), (-38, -175, 9, CHOC)]
def stains(ctx, x, s, t, n):
    for k in range(min(n, len(STAINS))):
        dx, dy, r, c = STAINS[k]
        cx, cy = x + dx * s, GY + (dy + kbob(t)) * s
        circle(ctx, cx, cy, r * s, hexc(c)); circle(ctx, cx + r * 0.5 * s, cy + r * 0.8 * s, r * 0.45 * s, hexc(c))
        ctx.set_line_width(6 * s); ctx.set_source_rgba(*hexc(c)); ctx.move_to(cx, cy); ctx.line_to(cx - 2 * s, cy + r * 1.8 * s); ctx.stroke()

def leo_cone(ctx, t, x, expr, hands, n, melt, nstain=0, s=LS, seed=1):
    kid(ctx, x, GY, s, t, expr, hands)
    stains(ctx, x, s, t, nstain)
    gx, gy = x + hands[0] * s, GY + (hands[1] + kbob(t)) * s
    cone(ctx, gx, gy, s, n, melt, t, seed)
    return gx, gy

def fan(ctx, x, y, t, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(-0.5 + 0.35 * math.sin(t * 9))
    for k in range(8):
        a0 = -math.pi / 2 - 1.0 + k * 0.25
        ctx.move_to(0, 0); ctx.arc(0, 0, 86, a0, a0 + 0.25); ctx.close_path()
        ctx.set_source_rgba(*hexc('#ff4f7b' if k % 2 else '#ffe5ec', a)); ctx.fill()
    circle(ctx, 0, 0, 8, hexc('#7a3e2b', a))
    ctx.restore()

def wren_fan(ctx, t, expr="happy", x=WX, s=WS):
    hand = (150, -330)
    wren(ctx, x, GY, s, t, "point", expr=expr, hand=hand)
    fan(ctx, x + hand[0] * s, GY + (hand[1] + wbob(t)) * s - 6, t)

def shake_cup(ctx, x, y, s, level, t):
    """takeaway milkshake held at (x, y): three flavours blended into stripes"""
    top, bot = y - 110 * s, y + 70 * s
    ctx.move_to(x - 44 * s, top); ctx.line_to(x + 44 * s, top); ctx.line_to(x + 34 * s, bot); ctx.line_to(x - 34 * s, bot); ctx.close_path()
    ctx.set_source_rgba(1, 1, 1, 0.9); ctx.fill_preserve(); ctx.save(); ctx.clip()
    lv = lerp(bot, top + 14 * s, level)
    for k, c in enumerate((CHOC, VAN, PINKS)):
        y0 = lerp(lv, bot, k / 3.0); y1 = lerp(lv, bot, (k + 1) / 3.0)
        ctx.move_to(x - 60 * s, y0)
        for j in range(7): ctx.line_to(x - 60 * s + j * 20 * s, y0 + 5 * s * math.sin(j * 1.4 + t * 3 + k))
        ctx.line_to(x + 60 * s, y1 + 2); ctx.line_to(x - 60 * s, y1 + 2); ctx.close_path(); ctx.set_source_rgba(*hexc(c)); ctx.fill()
    ctx.restore()
    rrect(ctx, x - 48 * s, top - 16 * s, 96 * s, 20 * s, 8 * s); ctx.set_source_rgba(*hexc('#ff4f7b')); ctx.fill()
    e4.ell(ctx, x, top - 16 * s, 40 * s, 16 * s, (1, 1, 1, 0.7))
    rrect(ctx, x - 36 * s, y - 30 * s, 72 * s, 40 * s, 10 * s); ctx.set_source_rgba(*hexc('#ff4f7b')); ctx.fill()
    mv.font(ctx, int(22 * s)); e = ctx.text_extents("SHAKE"); ctx.move_to(x - e.x_advance / 2, y - 2 * s); ctx.set_source_rgba(1, 1, 1, 1); ctx.show_text("SHAKE")

# ------------------------------------------------------------ scenes
def s0(ctx, t, d):
    beach(ctx, t)
    wren_fan(ctx, t)
    melt = 0.35 * ramp(t, 1.6, 3.8)
    expr = "smug" if t < 2.6 else "shock"
    gx, gy = leo_cone(ctx, t, LX, expr, HOLD, 3, melt, seed=10)
    drops(ctx, gx, gy + 80, GY - 10, t, 2.4, 2.5, 3)
    puddle(ctx, gx, GY - 8, 0.25 * ramp(t, 2.6, 3.8))
    sfx(ctx, "drip.", gx + 110, gy + 40, ramp(t, 2.0, 2.15), RED, 40, 0.1)
    bubble_ml(ctx, 330, 760, ["I'll savour it.", "Slowly."], 44, ramp(t, 0.5, 0.65) * (1 - ramp(t, 2.3, 2.4)), (LX - 20, GY - 385 * LS))
    bubble_ml(ctx, 360, 790, ["...uh oh."], 46, ramp(t, 2.75, 2.9), (LX - 20, GY - 385 * LS))
    header(ctx, ease(t / 0.2 + 1), "38°C AT THE BEACH", "Leo buys a triple scoop.", "First drip: 2 seconds.", -0.3, t, main_size=58)
    meter(ctx, "TEMPERATURE", "38°C", col=RED); wm(ctx)

LICK = (68, -252)
def s1(ctx, t, d):
    beach(ctx, t)
    wren_fan(ctx, t)
    # lick cycle
    act = 0.3 <= t <= 3.7
    ph = ((t - 0.3) / 0.42) % 1 if act else 0.0
    k = math.sin(math.pi * ph) if act else 0.0
    hands = (lerp(HOLD[0], LICK[0], k), lerp(HOLD[1], LICK[1], k))
    melt = 0.35 + 0.6 * ramp(t, 0.0, 4.0)
    nst = sum(1 for tt in (0.9, 1.5, 2.0, 2.5, 2.9, 3.3, 3.7) if t >= tt)
    expr = "shock" if t > 1.3 else "smug"
    gx, gy = leo_cone(ctx, t, LX, expr, hands, 3, melt, nst, seed=11)
    if k > 0.75:      # tongue
        e4.ell(ctx, LX + 26, GY - 288 + kbob(t), 16, 9, hexc('#ff6f91'))
    drops(ctx, gx, gy + 80, GY - 10, t, 0.0, 3 + 4 * t, 4)
    puddle(ctx, LX + HOLD[0], GY - 8, 0.25 + 0.6 * ramp(t, 0, 4.4))
    for i, tt in enumerate((0.45, 1.3, 2.15, 3.0)):
        sfx(ctx, "LICK!", LX + 190, 1240 - (i % 2) * 60, pop(t, tt, tt + 0.45), '#ff4f7b', 38, 0.12 if i % 2 else -0.1)
    bubble_ml(ctx, 330, 760, ["It's melting", "faster than I lick!"], 42, ramp(t, 1.4, 1.55) * (1 - ramp(t, 2.6, 2.7)), (LX - 20, GY - 385 * LS))
    bubble_ml(ctx, 640, 800, ["You've got some on", "your... everything."], 42, ramp(t, 2.85, 3.0), (WX - 60, GY - 640 * WS))
    header(ctx, ease(t / 0.2), "PLAN A: LICK FASTER", "Lick. Lick. Lick. Lick.", "It drips faster.", 1.2, t, main_size=56)
    meter(ctx, "DRIPS", "%d" % int(3 + 44 * ramp(t, 0.2, 4.0)), col=RED); wm(ctx)

# s2: sprint to the shade
RUN0, RUN1 = 0.35, 2.55
X0, X1 = 330, 600
FLY = [(1.0, 2), (1.8, 1)]           # (time, index of scoop that flies)
T_SLIDE, T_SPLAT = 3.55, 3.85
def leo_x2(t): return lerp(X0, X1, ramp(t, RUN0, RUN1))
def s2(ctx, t, d):
    beach(ctx, t)
    puddle(ctx, LX + HOLD[0] - 60, GY - 8, 0.85)
    n = 3 - sum(1 for tf, _ in FLY if t >= tf)
    if t >= T_SLIDE: n = 0
    # landed scoops (behind Leo)
    for i, (tf, si) in enumerate(FLY):
        if t >= tf:
            sx0, sy0 = leo_x2(tf) + HOLD[0], GY + HOLD[1] - 34 - si * 46
            land = (260 + i * 120, 1590)
            k = clamp01((t - tf) / 0.55)
            if k < 1:
                x = lerp(sx0, land[0], k); y = lerp(sy0, land[1], k) - 260 * math.sin(math.pi * k)
                scoop(ctx, x, y, 34, SCOOPS[si])
            else:
                e4.ell(ctx, land[0], land[1] + 10, 52, 16, hexc(SCOOPS[si]))
                scoop(ctx, land[0], land[1] - 4, 26, SCOOPS[si], 1.0)
            sfx(ctx, "PLOP!", land[0] + 10, land[1] - 90, pop(t, tf + 0.55, tf + 1.3), '#ff4f7b', 40, -0.1)
    running = RUN0 <= t <= RUN1
    x = leo_x2(t)
    lean = 0.13 * (ramp(t, RUN0, RUN0 + 0.2) - ramp(t, RUN1 - 0.2, RUN1))
    ctx.save(); ctx.translate(x, GY); ctx.rotate(lean); ctx.translate(-x, -GY)
    hop = 18 * abs(math.sin(t * 12)) if running else 0
    ctx.translate(0, -hop)
    expr = "shock" if t < 2.7 else ("smug" if t < T_SLIDE else "flat")
    gx, gy = leo_cone(ctx, t, x, expr, HOLD, n, 0.95, 7, seed=12)
    ctx.restore()
    if running:
        ctx.set_line_width(6); ctx.set_source_rgba(1, 1, 1, 0.8)
        for k in range(3):
            yy = GY - 120 - k * 90; ctx.move_to(x - 120 - k * 20, yy); ctx.line_to(x - 220 - k * 30, yy); ctx.stroke()
        for k in range(3):
            ph = (t * 3 + k / 3) % 1
            circle(ctx, x - 60 - ph * 90, GY - 10 - ph * 30, 14 + ph * 16, hexc('#f6dca5', 0.8 * (1 - ph)))
    # last scoop slides off onto his shoe
    if T_SLIDE <= t:
        k = clamp01((t - T_SLIDE) / (T_SPLAT - T_SLIDE))
        sx, sy = X1 + HOLD[0], GY + HOLD[1] - 34
        fx, fy = X1 + 30, GY - 30
        if k < 1: scoop(ctx, lerp(sx, fx, k), lerp(sy, fy, k * k), 34, SCOOPS[0], 0.5)
        else:
            e4.ell(ctx, fx, fy + 6, 50, 20, hexc(SCOOPS[0])); scoop(ctx, fx, fy - 6, 24, SCOOPS[0], 1.0)
        sfx(ctx, "SPLAT!", X1 + 220, GY - 150, ramp(t, T_SPLAT, T_SPLAT + 0.12), RED, 46, 0.1)
    wren_fan(ctx, t, "shock" if t > T_SPLAT else "happy")
    bubble_ml(ctx, 400, 790, ["Made it!", "Still got one!"], 44, ramp(t, 2.7, 2.85) * (1 - ramp(t, T_SPLAT - 0.05, T_SPLAT + 0.05)), (X1 - 20, GY - 385 * LS))
    header(ctx, ease(t / 0.2), "PLAN B: RUN FOR THE SHADE", "Sprint to Wren's umbrella.", "The scoops can't keep up.", 1.0, t, main_size=54)
    meter(ctx, "SCOOPS LEFT", "%d" % n, col=YEL if n >= 2 else RED); wm(ctx)

# s3: Wren's order
S3X = 720; L3X = 330
CUP = (150, -400)
def s3(ctx, t, d):
    beach(ctx, t)
    puddle(ctx, 240, GY - 8, 0.6)
    e4.ell(ctx, L3X + 30, GY - 24, 50, 20, hexc(SCOOPS[0]))
    # Leo: empty cone, sticky shirt
    gx, gy = leo_cone(ctx, t, L3X, "shock" if 0.9 < t < 2.6 else "flat", HOLD, 0, 0.0, 7, seed=13)
    # Wren sips
    level = 1.0 - 0.45 * ramp(t, 0.5, 2.2)
    wren(ctx, S3X, GY, 1.0, t, "point", expr="happy", hand=CUP)
    cx, cy = S3X + CUP[0], GY + CUP[1] + wbob(t)
    shake_cup(ctx, cx, cy, 1.0, level, t)
    # bendy straw to her mouth
    mx, my = S3X + 30, GY - 505 + wbob(t)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for w_, c in ((16, '#ffffff'), (10, '#2ec4b6')):
        ctx.set_line_width(w_); ctx.set_source_rgba(*hexc(c))
        ctx.move_to(cx + 10, cy - 60); ctx.line_to(cx + 14, cy - 160); ctx.curve_to(cx + 14, cy - 200, mx + 40, my - 10, mx, my); ctx.stroke()
    sfx(ctx, "SLUUURP", S3X + 200, 1045, pop(t, 0.5, 1.6), '#2ec4b6', 40, 0.1)
    bubble_ml(ctx, 300, 820, ["Is that...", "a MILKSHAKE?!"], 44, ramp(t, 1.1, 1.25) * (1 - ramp(t, 2.4, 2.5)), (L3X - 20, GY - 385))
    bubble_ml(ctx, 640, 840, ["Pre-melted,", "love."], 48, ramp(t, 2.6, 2.75), (S3X - 50, GY - 650))
    header(ctx, ease(t / 0.2), "WREN'S ORDER", "Same three flavours.", "Blended. In a cup.", 0.8, t, main_size=58)
    meter(ctx, "WREN'S DRIPS", "0", col=LGREEN); wm(ctx)

def s4(ctx, t, d):
    mv.vgrad(ctx, '#fff3e0', '#ffd6a5')
    pp = ease(t / 0.4)
    wren(ctx, 540, 1640, 1.0 * (0.92 + 0.08 * pp), t, "wave")
    shake_cup(ctx, 860, 1520, 1.2, 0.8, t)
    ctx.save(); ctx.translate(220, 1520); ctx.rotate(0.15 * math.sin(t * 3)); cone(ctx, 0, 0, 1.2, 2, 0.8, t, seed=4, hands=False); ctx.restore()
    a = ease(t / 0.3)
    ctext(ctx, "Wren: “Pre-melted, love.”", 205 - (1 - a) * 20, 58, hexc('#22223b', a), maxw=1000)
    ctext(ctx, "Leo: “I'm wearing mine.”", 290, 58, hexc(RED, ease((t - 0.5) / 0.3)), maxw=1000)
    a2 = ease((t - 1.0) / 0.3)
    mv.font(ctx, 54); s_ = "@wrentrips"; e = ctx.text_extents(s_)
    rrect(ctx, (W - e.x_advance) / 2 - 40, 400, e.x_advance + 80, 100, 50); ctx.set_source_rgba(*hexc(RED, a2)); ctx.fill()
    ctx.move_to((W - e.x_advance) / 2, 468); ctx.set_source_rgba(1, 1, 1, a2); ctx.show_text(s_)
    ctext(ctx, "Follow for more Leo & Wren", 560, 44, hexc('#5c2a1e', ease((t - 1.4) / 0.3)), bold=False)
    ctext(ctx, "Tag a friend who wears their ice cream", 625, 38, hexc('#5c2a1e', ease((t - 1.8) / 0.3)), bold=False, maxw=1000)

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
        picks = [(s0, 0.0), (s0, 1.2), (s0, 3.2), (s1, 1.0), (s1, 2.2), (s1, 3.6), (s2, 0.9), (s2, 1.6), (s2, 3.0), (s2, 4.1), (s3, 0.8), (s3, 1.9), (s3, 3.3), (s4, 2.6)]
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

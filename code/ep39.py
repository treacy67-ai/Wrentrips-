"""ep39 - Christmas lights on the house at dusk: Leo 'packed them neatly' last year. Out comes one giant knot. He untangles for 2 hrs 47 min and ends up wrapped in it. 300 bulbs up on the gutter: nothing. He checks every single bulb. Wren flicks the switch at the wall. The roof lights up, and so does Leo."""
import cairo, math, random, subprocess, os, sys
import make_video as mv
from make_video import W, H, hexc, circle, rrect, ctext, ease, wren
import ep4 as e4
from ep5 import kid
from ep7 import wm, header
from ep9 import bubble_ml, burst

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep39"))
os.makedirs(OUT, exist_ok=True)
RED = '#e63946'; YEL = '#ffd166'; GREEN = '#2ecc71'; BLUE = '#4cc9f0'; NAVY = '#141a40'
BULB = [RED, GREEN, YEL, BLUE]
def clamp01(x): return max(0.0, min(1.0, x))
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return ease(clamp01((t - a) / (b - a)))
GY = 1700
FLOOR = 1460
LX, LS = 470, 0.95                              # Leo
WX, WS = 935, 0.92                              # Wren
PPX, PPY = 700, 1330                            # power point (outdoor socket with switch)
GUT = 742                                        # gutter line
LADX = 545                                       # ladder centre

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
def bulb(ctx, x, y, col, lit, ang=0.0, s=1.0):
    if lit > 0:
        g = cairo.RadialGradient(x, y, 2, x, y, 46 * s); c = hexc(col)
        g.add_color_stop_rgba(0, c[0], c[1], c[2], 0.55 * lit); g.add_color_stop_rgba(1, c[0], c[1], c[2], 0)
        ctx.set_source(g); ctx.arc(x, y, 46 * s, 0, 2 * math.pi); ctx.fill()
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    rrect(ctx, -5, -16, 10, 9, 3); ctx.set_source_rgba(*hexc('#1f3d2b')); ctx.fill()
    c0 = hexc(col); k = 0.45 + 0.55 * lit
    ctx.save(); ctx.scale(8, 12); circle(ctx, 0, 0.1, 1, (c0[0] * k + (1 - k) * 0.35, c0[1] * k + (1 - k) * 0.35, c0[2] * k + (1 - k) * 0.4, 1)); ctx.restore()
    if lit > 0.3: circle(ctx, -2, -2, 3, (1, 1, 1, 0.8 * lit))
    ctx.restore()

def knot(ctx, x, y, r, t, lit=0.0, seed=7):
    if r <= 1: return
    rnd = random.Random(seed)
    ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgba(*hexc('#1f3d2b'))
    for k in range(16):
        a0 = rnd.uniform(0, 6.283); a1 = a0 + rnd.uniform(1.5, 3.5)
        p = lambda a, f: (x + math.cos(a) * r * f, y + math.sin(a) * r * f)
        x0, y0 = p(a0, rnd.uniform(0.3, 1.0)); x3, y3 = p(a1, rnd.uniform(0.3, 1.0))
        x1, y1 = p(a0 + 1.2, rnd.uniform(0.6, 1.3)); x2, y2 = p(a1 - 1.2, rnd.uniform(0.6, 1.3))
        w = 3 * math.sin(t * 9 + k)
        ctx.move_to(x0, y0); ctx.curve_to(x1 + w, y1, x2, y2 - w, x3, y3); ctx.stroke()
    for k in range(26):
        a = rnd.uniform(0, 6.283); f = math.sqrt(rnd.uniform(0.05, 1.0)) * 0.95
        tw = 1.0 if lit <= 0 else lit * (0.7 + 0.3 * math.sin(t * 7 + k))
        bulb(ctx, x + math.cos(a) * r * f, y + math.sin(a) * r * f, BULB[k % 4], tw if lit > 0 else 0, rnd.uniform(-1, 1), clamp01(r / 110) * 0.5 + 0.5)

def box(ctx, x, y, lid=0.0):
    rrect(ctx, x - 80, y - 60, 160, 110, 10); ctx.set_source_rgba(*hexc('#c8102e')); ctx.fill()
    ctx.rectangle(x - 10, y - 60, 20, 110); ctx.set_source_rgba(*hexc(YEL)); ctx.fill()
    txt(ctx, "LIGHTS", x, y + 24, 26, (1, 1, 1, 1))
    ctx.save(); ctx.translate(x + 84, y - 60); ctx.rotate(1.9 * lid)
    rrect(ctx, -168, -18, 168, 20, 6); ctx.set_source_rgba(*hexc('#a50d25')); ctx.fill(); ctx.restore()

def mug(ctx, x, y):
    rrect(ctx, x - 26, y - 46, 52, 56, 10); ctx.set_source_rgba(*hexc('#ffffff')); ctx.fill()
    ctx.set_line_width(7); ctx.set_source_rgba(1, 1, 1, 1); ctx.arc(x + 28, y - 18, 13, -1.4, 1.4); ctx.stroke()
    ctx.rectangle(x - 26, y - 30, 52, 10); ctx.set_source_rgba(*hexc(RED)); ctx.fill()

def wrap_loops(ctx, x, gy, s, t, n, lit=0.0):
    by = math.sin(t * 2 * math.pi * 1.6) * 3
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(int(n)):
        yy = gy + (-118 - i * 27 + by) * s; dy = (8 if i % 2 else -8) * s
        ctx.set_line_width(6); ctx.set_source_rgba(*hexc('#1f3d2b'))
        ctx.move_to(x - 66 * s, yy + dy); ctx.curve_to(x - 20 * s, yy + 14 * s, x + 20 * s, yy + 14 * s, x + 66 * s, yy - dy); ctx.stroke()
        for j, fx in enumerate((-0.6, 0.0, 0.6)):
            tw = lit * (0.75 + 0.25 * math.sin(t * 8 + i + j)) if lit > 0 else 0
            bulb(ctx, x + fx * 62 * s, yy + 14 * s + (8 * s if fx == 0 else 0), BULB[(i + j) % 4], tw, 0.0, 0.9 * s)

def gutter_x(): return list(range(96, 1000, 40))
def gutter_y(x): return GUT + 14 + 20 * abs(math.sin(math.pi * (x - 80) / 120))

def gutter_lights(ctx, t, n_up=999, lit=0.0, checked=-1):
    xs = gutter_x()[:n_up]
    if not xs: return
    ctx.set_line_width(4); ctx.set_source_rgba(*hexc('#1f3d2b'))
    for i, x in enumerate(range(80, xs[-1] + 20, 4)):
        y = gutter_y(x); ctx.line_to(x, y) if i else ctx.move_to(x, y)
    ctx.stroke()
    for k, x in enumerate(xs):
        tw = lit * (0.75 + 0.25 * math.sin(t * 6 + k * 1.3)) if lit > 0 else 0
        bulb(ctx, x, gutter_y(x) + 14, BULB[k % 4], tw)
        if k == checked:
            ctx.set_line_width(5); ctx.set_source_rgba(*hexc(YEL)); ctx.arc(x, gutter_y(x) + 14, 24, 0, 6.283); ctx.stroke()

def power_point(ctx, on=False, cable_up=True):
    if cable_up:
        ctx.set_line_width(6); ctx.set_source_rgba(*hexc('#1f3d2b')); ctx.move_to(PPX + 16, PPY + 40); ctx.curve_to(PPX + 60, PPY + 10, PPX + 40, PPY - 120, PPX + 44, PPY - 200); ctx.line_to(PPX + 44, GUT + 30); ctx.stroke()
    rrect(ctx, PPX - 40, PPY - 6, 80, 108, 12); ctx.set_source_rgba(*hexc('#f8f8f4')); ctx.fill()
    ctx.set_line_width(3); ctx.set_source_rgba(*hexc('#b9b4a5')); rrect(ctx, PPX - 40, PPY - 6, 80, 108, 12); ctx.stroke()
    rrect(ctx, PPX - 12, PPY + 2, 24, 30, 5); ctx.set_source_rgba(*hexc('#dcd8cc')); ctx.fill()        # rocker switch
    rrect(ctx, PPX - 9, PPY + (17 if on else 5), 18, 12, 3); ctx.set_source_rgba(*hexc(RED if on else '#9a917d')); ctx.fill()
    rrect(ctx, PPX - 22, PPY + 40, 44, 44, 8); ctx.set_source_rgba(*hexc('#2b2d42')); ctx.fill()       # plug

def ladder(ctx):
    ctx.set_line_width(12); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgba(*hexc('#c0c6cf'))
    b0, b1, tp0, tp1 = (LADX - 75, FLOOR + 10), (LADX + 75, FLOOR + 10), (LADX - 40, GUT + 30), (LADX + 40, GUT + 30)
    ctx.move_to(*b0); ctx.line_to(*tp0); ctx.stroke(); ctx.move_to(*b1); ctx.line_to(*tp1); ctx.stroke()
    ctx.set_line_width(8)
    for k in range(1, 10):
        f = k / 10; ctx.move_to(lerp(b0[0], tp0[0], f), lerp(b0[1], tp0[1], f)); ctx.line_to(lerp(b1[0], tp1[0], f), lerp(b1[1], tp1[1], f)); ctx.stroke()

def house(ctx, t, lights_on=0.0):
    g = cairo.LinearGradient(0, 0, 0, 620); g.add_color_stop_rgb(0, *hexc('#2b2f6b')[:3]); g.add_color_stop_rgb(1, *hexc('#e07a5f')[:3]); ctx.set_source(g); ctx.rectangle(0, 0, W, 620); ctx.fill()
    random.seed(3)
    for k in range(30): circle(ctx, random.uniform(0, W), random.uniform(0, 130), 2, (1, 1, 1, 0.5 + 0.4 * math.sin(t * 3 + k)))
    circle(ctx, 1000, 70, 40, hexc('#fff3c4'))
    # roof
    ctx.rectangle(0, 590, W, GUT - 590); ctx.set_source_rgba(*hexc('#a4483a')); ctx.fill()
    ctx.set_line_width(4); ctx.set_source_rgba(*hexc('#86372c'))
    for y in range(612, GUT, 34): ctx.move_to(0, y); ctx.line_to(W, y); ctx.stroke()
    for r, y in enumerate(range(590, GUT, 34)):
        for x in range(-40 + (30 if r % 2 else 0), W + 40, 60): ctx.move_to(x, y); ctx.line_to(x, y + 34); ctx.stroke()
    rrect(ctx, -10, GUT - 6, W + 20, 24, 6); ctx.set_source_rgba(*hexc('#e9ecef')); ctx.fill()          # gutter
    # wall
    ctx.rectangle(0, GUT + 18, W, FLOOR - GUT - 18); ctx.set_source_rgba(*hexc('#ecd8bb')); ctx.fill()
    ctx.set_line_width(2); ctx.set_source_rgba(1, 1, 1, 0.25)
    for y in range(GUT + 60, FLOOR, 48): ctx.move_to(0, y); ctx.line_to(W, y); ctx.stroke()
    # front door + wreath
    rrect(ctx, 70, 1030, 200, 430, 14); ctx.set_source_rgba(*hexc('#2a6f5a')); ctx.fill()
    circle(ctx, 240, 1250, 10, hexc(YEL))
    ctx.set_line_width(22); ctx.set_source_rgba(*hexc('#2f8f46')); ctx.arc(170, 1130, 46, 0, 6.283); ctx.stroke()
    circle(ctx, 170, 1084, 12, hexc(RED))
    # windows (warm inside)
    for wx0, wy0, ww, wh in ((340, 900, 260, 250), (790, 880, 230, 240)):
        rrect(ctx, wx0, wy0, ww, wh, 10); ctx.set_source_rgba(*hexc('#ffe3a3')); ctx.fill()
        ctx.set_line_width(10); ctx.set_source_rgba(1, 1, 1, 1); rrect(ctx, wx0, wy0, ww, wh, 10); ctx.stroke()
        ctx.move_to(wx0 + ww / 2, wy0); ctx.line_to(wx0 + ww / 2, wy0 + wh); ctx.stroke(); ctx.move_to(wx0, wy0 + wh / 2); ctx.line_to(wx0 + ww, wy0 + wh / 2); ctx.stroke()
    # lawn + path
    ctx.rectangle(0, FLOOR, W, H - FLOOR); ctx.set_source_rgba(*hexc('#5f9149')); ctx.fill()
    ctx.move_to(90, FLOOR); ctx.line_to(250, FLOOR); ctx.line_to(330, H); ctx.line_to(-20, H); ctx.close_path(); ctx.set_source_rgba(*hexc('#c9b89a')); ctx.fill()
    for k in range(14): ctx.rectangle(k * 80 + 20, FLOOR + 40 + (k % 3) * 120, 6, 24); ctx.set_source_rgba(*hexc('#4c7a3a')); ctx.fill()
    # dusk tint (background only)
    ctx.set_source_rgba(*hexc(NAVY, 0.30 * (1 - 0.5 * lights_on))); ctx.paint()

def glow_over(ctx, lit):
    if lit <= 0: return
    g = cairo.LinearGradient(0, GUT, 0, GUT + 500); g.add_color_stop_rgba(0, 1, 0.85, 0.5, 0.28 * lit); g.add_color_stop_rgba(1, 1, 0.85, 0.5, 0)
    ctx.set_source(g); ctx.rectangle(0, GUT, W, 500); ctx.fill()

def wren_bob(t): return math.sin(t * 2 * math.pi * 1.1) * 5
def wren_hand(t, hl, x=WX): return x + hl[0] * WS, GY + (hl[1] + wren_bob(t)) * WS
MUG_HAND = (-40, -250)

def wren_with_mug(ctx, t, expr="happy"):
    wren(ctx, WX, GY, WS, t, "point", expr=expr, hand=MUG_HAND)
    mx, my = wren_hand(t, MUG_HAND); mug(ctx, mx - 6, my + 6)
    if int(t * 10) % 1 == 0:
        for k in range(2):
            ph = (t * 0.8 + k * 0.5) % 1; circle(ctx, mx - 10 + 10 * k + 6 * math.sin(t * 4 + k), my - 50 - ph * 70, 8 + 8 * ph, (1, 1, 1, 0.5 * (1 - ph)))

# ------------------------------------------------------------ scenes
def s0(ctx, t, d):
    house(ctx, t)
    power_point(ctx, on=False, cable_up=False)
    lid = ramp(t, 0.45, 0.65)
    hands = (95, -200)
    kid(ctx, LX, GY, LS, t, "smug" if t < 0.6 else "shock", hands)
    bx, by = LX + 95 * LS, GY - 200 * LS + 30
    pop = clamp01((t - 0.55) / 0.45)
    if pop > 0:
        sc = 1 + 0.25 * math.sin(math.pi * pop) if pop < 1 else 1 + 0.03 * math.sin(t * 9)
        kx, ky = bx + 40 * pop, lerp(by - 40, by - 250, ease(pop))
        knot(ctx, kx, ky, 120 * pop * sc, t)
        if 0 < t - 0.55 < 0.35: burst(ctx, bx, by - 70, 1 - (t - 0.55) / 0.35, 150)
    box(ctx, bx, by, lid)
    wren_with_mug(ctx, t, "happy" if t < 0.7 else ("shock" if t < 1.6 else "happy"))
    sfx(ctx, "BOING!", 820, 860, ramp(t, 0.55, 0.65) * (1 - ramp(t, 1.2, 1.35)), RED, 50, 0.08)
    bubble_ml(ctx, 330, 1110, ["I packed it", "neatly!"], 44, ramp(t, 1.3, 1.45) * (1 - ramp(t, 2.45, 2.55)), (LX - 10, 1340))
    bubble_ml(ctx, 760, 870, ["Everyone", "says that."], 44, ramp(t, 2.6, 2.75), (WX - 40, 1040))
    header(ctx, ease(t / 0.2 + 1), "CHRISTMAS LIGHTS", "Leo packed them neatly.", "This came out of the box.", 0.6, t, main_size=56)
    meter(ctx, "KNOTS", "1 (ENORMOUS)" if pop > 0.5 else "0", col=RED if pop > 0.5 else YEL); wm(ctx)

def s1(ctx, t, d):
    house(ctx, t)
    power_point(ctx, on=False, cable_up=False)
    u = ramp(t, 0.2, 3.3)
    loops = 5 * u
    sway = 18 * math.sin(t * 7) * (1 if t < 3.3 else 0)
    x = LX + sway
    kid(ctx, x, GY, LS, t, "shock", (0, -170 + 20 * math.sin(t * 9)) if t < 3.3 else (0, -150))
    wrap_loops(ctx, x, GY, LS, t, loops)
    kr = lerp(110, 46, u)
    kx, ky = 730 - 40 * u, 1560
    # strand from knot to Leo
    ctx.set_line_width(5); ctx.set_source_rgba(*hexc('#1f3d2b')); ctx.move_to(kx - kr * 0.6, ky); ctx.curve_to(kx - 120, ky - 120 + 30 * math.sin(t * 8), x + 100, GY - 200, x + 60 * LS, GY - 150 * LS); ctx.stroke()
    knot(ctx, kx, ky, kr, t)
    wren_with_mug(ctx, t, "happy")
    bubble_ml(ctx, 330, 1110, ["It's eating", "me!"], 46, ramp(t, 1.8, 1.95) * (1 - ramp(t, 3.05, 3.2)), (LX - 10, 1340))
    bubble_ml(ctx, 760, 870, ["Very festive,", "dear."], 44, ramp(t, 3.3, 3.45), (WX - 40, 1040))
    header(ctx, ease(t / 0.2), "UNTANGLING", "Pull one end. Easy.", "The knot pulls back.", 0.9, t, main_size=56)
    mins = int(167 * u)
    meter(ctx, "TIME UNTANGLING", "%d HR %02d MIN" % (mins // 60, mins % 60), col=YEL if u < 1 else RED); wm(ctx)

L2GY = 1170
def s2(ctx, t, d):
    house(ctx, t)
    n = int(lerp(0, 300, ramp(t, 0.5, 3.4)))
    checked = (int(t * 7) % len(gutter_x())) if 0.5 < t < 3.4 else -1
    gutter_lights(ctx, t, checked=checked)
    power_point(ctx, on=False)
    ladder(ctx)
    lx = LADX + 20
    hy = -330 + 14 * math.sin(t * 12) if 0.5 < t < 3.4 else -260
    kid(ctx, lx, L2GY, LS, t, "flat" if t < 3.4 else "shock", (60, hy))
    wrap_loops(ctx, lx, L2GY, LS, t, 2)
    # magnifying glass
    mx, my = lx + 60 * LS + 34, L2GY + hy * LS - 36
    ctx.set_line_width(10); ctx.set_source_rgba(*hexc('#6b4423')); ctx.move_to(mx - 22, my + 22); ctx.line_to(mx - 52, my + 52); ctx.stroke()
    ctx.set_line_width(7); ctx.set_source_rgba(*hexc('#c0c6cf')); ctx.arc(mx, my, 26, 0, 6.283); ctx.stroke(); circle(ctx, mx, my, 22, (0.8, 0.95, 1, 0.35))
    wren_with_mug(ctx, t, "happy")
    sfx(ctx, "...nothing.", 820, 1000, ramp(t, 0.2, 0.3) * (1 - ramp(t, 0.9, 1.05)), '#10132b', 44, 0.06)
    sfx(ctx, "still dark", 820, 1000, ramp(t, 3.4, 3.5), RED, 44, 0.06)
    bubble_ml(ctx, 300, 1010, ["Every. Single.", "Bulb."], 44, ramp(t, 1.6, 1.75) * (1 - ramp(t, 3.2, 3.35)), (lx - 40, 860))
    header(ctx, ease(t / 0.2), "8 PM. PLUG IN.", "300 bulbs on the roof.", "Zero lights.", 0.6, t, main_size=56)
    meter(ctx, "BULBS CHECKED", "%d / 300" % n, col=YEL if n < 300 else RED); wm(ctx)

def s3(ctx, t, d):
    on = t > 0.75
    lit = ramp(t, 0.75, 1.0)
    house(ctx, t, lit)
    glow_over(ctx, lit)
    gutter_lights(ctx, t, lit=lit)
    power_point(ctx, on=on)
    ladder(ctx)
    lx = LADX + 20
    kid(ctx, lx, L2GY, LS, t, "flat" if t < 0.8 else ("shock" if t < 2.6 else "smile"), (0, -170))
    wrap_loops(ctx, lx, L2GY, LS, t, 2, lit)
    if lit > 0:
        g = cairo.RadialGradient(lx, L2GY - 180, 20, lx, L2GY - 180, 260)
        g.add_color_stop_rgba(0, 1, 0.9, 0.5, 0.35 * lit); g.add_color_stop_rgba(1, 1, 0.9, 0.5, 0); ctx.set_source(g); ctx.paint()
    hl = (-255, -330) if 0.3 < t < 1.2 else MUG_HAND
    wren(ctx, WX, GY, WS, t, "point" if t < 2.4 else "cheer", expr="happy", hand=hl)
    if hl == MUG_HAND and t < 2.4:
        mx, my = wren_hand(t, MUG_HAND); mug(ctx, mx - 6, my + 6)
    if 0.75 < t < 1.1: burst(ctx, PPX, PPY + 20, 1 - (t - 0.75) / 0.35, 110)
    sfx(ctx, "click.", PPX - 120, PPY - 40, ramp(t, 0.75, 0.85) * (1 - ramp(t, 1.4, 1.55)), '#10132b', 40, -0.08)
    bubble_ml(ctx, 860, 880, ["Switch at the", "wall, dear."], 44, ramp(t, 1.2, 1.35) * (1 - ramp(t, 2.5, 2.65)), (WX + 10, 1040))
    bubble_ml(ctx, 300, 1010, ["...300", "bulbs."], 46, ramp(t, 1.7, 1.85) * (1 - ramp(t, 2.9, 3.0)), (lx - 40, 860))
    bubble_ml(ctx, 860, 880, ["And a bonus", "elf!"], 46, ramp(t, 2.7, 2.85), (WX + 10, 1040))
    header(ctx, ease(t / 0.2), "WREN'S FIX", "Flip the switch at the wall.", "Leo lights up too.", 1.1, t, main_size=56)
    meter(ctx, "LIGHTS ON", "300 + LEO" if on else "0", col=GREEN if on else RED); wm(ctx)

def s4(ctx, t, d):
    mv.vgrad(ctx, '#fff3e0', '#ffd6a5')
    pop = ease(t / 0.4)
    wren(ctx, 540, 1640, 1.0 * (0.92 + 0.08 * pop), t, "wave")
    knot(ctx, 860, 1480 + 8 * math.sin(t * 2), 90, t, lit=1.0)
    a = ease(t / 0.3)
    ctext(ctx, "Wren: “Try the switch.”", 205 - (1 - a) * 20, 60, hexc('#22223b', a), maxw=940)
    ctext(ctx, "Leo: “I checked 300 bulbs!”", 290, 60, hexc(RED, ease((t - 0.5) / 0.3)), maxw=940)
    a2 = ease((t - 1.0) / 0.3)
    mv.font(ctx, 54); s_ = "@wrentrips"; e = ctx.text_extents(s_)
    rrect(ctx, (W - e.x_advance) / 2 - 40, 400, e.x_advance + 80, 100, 50); ctx.set_source_rgba(*hexc(RED, a2)); ctx.fill()
    ctx.move_to((W - e.x_advance) / 2, 468); ctx.set_source_rgba(1, 1, 1, a2); ctx.show_text(s_)
    ctext(ctx, "Follow for more Leo & Wren", 560, 44, hexc('#5c2a1e', ease((t - 1.4) / 0.3)), bold=False)
    ctext(ctx, "Tag the one who untangles yours", 625, 38, hexc('#5c2a1e', ease((t - 1.8) / 0.3)), bold=False, maxw=980)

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
        picks = [(s0, 0.0), (s0, 1.0), (s0, 3.0), (s1, 1.0), (s1, 2.4), (s1, 3.8), (s2, 1.0), (s2, 2.0), (s2, 3.8), (s3, 0.5), (s3, 1.5), (s3, 2.2), (s3, 3.5), (s4, 2.6)]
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

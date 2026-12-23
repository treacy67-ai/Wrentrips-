"""ep58 - Kite day on a windy headland: Leo: 'Up in 5 seconds.' He throws the kite up: it flops straight back down. Plan A: run faster: 4 km of sprinting, the kite eats grass the whole way, then finally lifts... and nosedives onto his head. Plan B: launch from higher: he climbs a tree, the kite snags, he shakes the branch, the kite floats down into Wren's hands. Leo stays in the tree. Wren turns her back to the wind, holds the kite up, lets it go and lets out the string: 60 m, no running. 'Let the wind do the running, love.' 'Can the wind get ME down?'"""
import cairo, math, random, subprocess, os, sys
import make_video as mv
from make_video import W, H, hexc, circle, rrect, ctext, ease, wren
import ep4 as e4
from ep5 import kid
from ep7 import wm, header
from ep9 import bubble_ml, burst

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep58"))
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
def kite(ctx, x, y, s=1.0, ang=0.0, t=0.0, tail=True, flat=1.0):
    """diamond kite centred on (x, y); ang rotates it, flat squashes it (lying on the grass)"""
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s * flat)
    T_, R_, B_, L_ = (0, -95), (66, -22), (0, 100), (-66, -22)
    C_ = (0, -22)
    for (p, q), col in (((T_, R_), RED), ((R_, B_), YEL), ((B_, L_), RED), ((L_, T_), YEL)):
        ctx.move_to(*C_); ctx.line_to(*p); ctx.line_to(*q); ctx.close_path(); ctx.set_source_rgba(*hexc(col)); ctx.fill()
    ctx.set_line_width(5); ctx.set_source_rgba(*hexc('#6b4423'))
    ctx.move_to(*T_); ctx.line_to(*B_); ctx.stroke(); ctx.move_to(*L_); ctx.line_to(*R_); ctx.stroke()
    circle(ctx, 0, -22, 16, hexc('#ffffff')); circle(ctx, -5, -24, 5, hexc(NAVY)); circle(ctx, 5, -24, 5, hexc(NAVY))   # little face
    if tail:
        ctx.set_line_width(4); ctx.set_source_rgba(*hexc(NAVY))
        pts = [(math.sin(t * 7 + k * 0.9) * 18 * k / 6, 100 + k * 32) for k in range(7)]
        ctx.move_to(*pts[0])
        for p in pts[1:]: ctx.line_to(*p)
        ctx.stroke()
        for k in (2, 4, 6):
            px, py = pts[k]
            for sg in (-1, 1):
                ctx.move_to(px, py); ctx.line_to(px + sg * 18, py - 10); ctx.line_to(px + sg * 18, py + 10); ctx.close_path()
                ctx.set_source_rgba(*hexc(GREEN if k != 4 else RED)); ctx.fill()
    ctx.restore()

def string(ctx, x0, y0, x1, y1, sag=40):
    ctx.set_line_width(3); ctx.set_source_rgba(1, 1, 1, 0.95)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2 + sag
    ctx.move_to(x0, y0); ctx.curve_to(mx, my, mx, my, x1, y1); ctx.stroke()

def teacup(ctx, x, y):
    rrect(ctx, x - 30, y - 50, 60, 50, 12); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill(); e4.ell(ctx, x, y + 4, 50, 9, (1, 1, 1, 1))
    ctx.set_line_width(7); ctx.set_source_rgba(1, 1, 1, 1); ctx.arc(x + 32, y - 28, 14, -1.3, 1.3); ctx.stroke()

def wind_lines(ctx, t, speed=520, a=0.75, ys=(700, 820, 960, 1110, 1250, 1380)):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(7)
    for k, y in enumerate(ys):
        x = ((t * speed + k * 263) % 1500) - 250
        ctx.set_source_rgba(1, 1, 1, a)
        ctx.move_to(x, y); ctx.curve_to(x + 70, y - 14, x + 130, y + 14, x + 200, y); ctx.stroke()
        ctx.arc(x + 214, y - 12, 13, math.pi / 2, math.pi * 2.2); ctx.stroke()

def headland(ctx, t, scroll=0.0, sea=True):
    g = cairo.LinearGradient(0, 600, 0, 1460); g.add_color_stop_rgb(0, *hexc('#7cc8f7')[:3]); g.add_color_stop_rgb(1, *hexc('#e4f5ff')[:3])
    ctx.set_source(g); ctx.paint()
    for cx, cy, s in ((180, 760, 0.9), (720, 690, 0.7), (1020, 880, 0.6)):
        mv.cloud(ctx, ((cx + t * 25 + scroll * 0.1) % 1400) - 150, cy, s)
    if sea:
        ctx.rectangle(0, 1300, W, 160); ctx.set_source_rgba(*hexc('#3d9ad1')); ctx.fill()
        for k in range(6):
            sx = ((k * 210 + t * 30) % 1200) - 60; ctx.set_line_width(4); ctx.set_source_rgba(1, 1, 1, 0.6)
            ctx.move_to(sx, 1340 + (k % 3) * 30); ctx.line_to(sx + 60, 1340 + (k % 3) * 30); ctx.stroke()
        # far headland with lighthouse
        lx = (930 + scroll * 0.25) % 1500 - 200
        ctx.move_to(lx - 260, 1320); ctx.curve_to(lx - 160, 1230, lx + 80, 1220, lx + 220, 1320); ctx.close_path(); ctx.set_source_rgba(*hexc('#6bb36a')); ctx.fill()
        ctx.move_to(lx - 18, 1245); ctx.line_to(lx + 18, 1245); ctx.line_to(lx + 12, 1140); ctx.line_to(lx - 12, 1140); ctx.close_path(); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
        ctx.rectangle(lx - 14, 1180, 28, 14); ctx.set_source_rgba(*hexc(RED)); ctx.fill()
        ctx.rectangle(lx - 14, 1120, 28, 22); ctx.set_source_rgba(*hexc(YEL)); ctx.fill()
        ctx.move_to(lx - 18, 1122); ctx.line_to(lx, 1100); ctx.line_to(lx + 18, 1122); ctx.close_path(); ctx.set_source_rgba(*hexc(RED)); ctx.fill()
    # grassy hilltop
    ctx.move_to(0, 1470); ctx.curve_to(300, 1400, 700, 1400, W, 1460); ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path()
    ctx.set_source_rgba(*hexc('#86c96b')); ctx.fill()
    ctx.rectangle(0, 1620, W, H - 1620); ctx.set_source_rgba(*hexc('#79bd5f')); ctx.fill()
    for k in range(16):                                                          # grass tufts and daisies
        gx = ((k * 97 + scroll) % (W + 120)) - 60; gy = 1500 + (k * 53) % 380
        ctx.set_line_width(5); ctx.set_source_rgba(*hexc('#5ea64a'))
        for dx in (-10, 0, 10): ctx.move_to(gx, gy); ctx.line_to(gx + dx * 1.4, gy - 24); ctx.stroke()
        if k % 3 == 0: circle(ctx, gx + 20, gy - 6, 9, (1, 1, 1, 1)); circle(ctx, gx + 20, gy - 6, 4, hexc(YEL))

def tree(ctx, t, shake=0.0):
    sx = 6 * math.sin(t * 40) * shake
    ctx.save(); ctx.translate(sx, 0)
    ctx.move_to(800, GY); ctx.line_to(870, GY); ctx.line_to(858, 1060); ctx.line_to(812, 1060); ctx.close_path(); ctx.set_source_rgba(*hexc('#7a4a2b')); ctx.fill()
    for cx, cy, r in ((700, 1010, 130), (960, 1010, 130), (830, 920, 170), (720, 860, 120), (950, 850, 120), (830, 1080, 140)):
        circle(ctx, cx, cy, r, hexc('#3f8f4a'))
    for cx, cy, r in ((780, 880, 60), (900, 960, 50), (700, 990, 40)): circle(ctx, cx, cy, r, hexc('#56a85c'))
    ctx.restore()

def branch(ctx, t, shake=0.0):
    sx = 6 * math.sin(t * 40) * shake
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(26); ctx.set_source_rgba(*hexc('#7a4a2b'))
    ctx.move_to(830 + sx, 1060); ctx.curve_to(760 + sx, 960, 700 + sx, 930, 640 + sx, 925); ctx.stroke()

def leaves(ctx, t, t0, n=8):
    if t < t0: return
    for k in range(n):
        ph = (t - t0) * 0.7 + k * 0.05
        x = 650 + k * 45 + 40 * math.sin(ph * 6 + k); y = 900 + ph * 500 + k * 12
        if y > GY: continue
        e4.ell(ctx, x, y, 14, 7, hexc('#56a85c'), ph * 5 + k)

LEO_TREE = (700, 1290, 0.8)          # hanging from the branch: x, feet y, scale
def leo_hanging(ctx, t, expr):
    x, y, s = LEO_TREE
    kid(ctx, x, y + 6 * math.sin(t * 2.5), s, t, expr, (-60, -470))

def dust(ctx, x, y, t):
    for k in range(4):
        ph = (t * 3 + k / 4) % 1
        circle(ctx, x + 60 + ph * 140, y - 10 - ph * 30, 14 + 20 * ph, (1, 1, 1, 0.55 * (1 - ph)))

def speed_lines(ctx, x, y, t):
    ctx.set_line_width(6); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(4):
        yy = y - 120 - k * 60; ph = (t * 4 + k * 0.3) % 1
        ctx.set_source_rgba(*hexc(NAVY, 0.35 * (1 - ph)))
        ctx.move_to(x + 80 + ph * 40, yy); ctx.line_to(x + 180 + ph * 40, yy); ctx.stroke()

WREN_X = 480
WHAND = (150, -330)
def wren_hand(x=WREN_X, s=1.0): return x + WHAND[0] * s, GY + WHAND[1] * s

# ------------------------------------------------------------ scenes
def s0(ctx, t, d):
    headland(ctx, t)
    wind_lines(ctx, t, ys=(700, 840, 980))
    wren(ctx, WREN_X, GY, 1.0, t, "point", expr="happy" if t < 2.0 else "happy", hand=WHAND)
    hx, hy = wren_hand(); teacup(ctx, hx + 4, hy - 2)
    LX = 850
    # kite path: held overhead, thrown up, flops down onto the grass
    thr = clamp01((t - 1.1) / 0.45); fall = clamp01((t - 1.55) / 0.4)
    held = (LX, GY - 0.95 * 430 - 90)
    top = (LX + 20, 860); ground = (LX + 30, GY - 40)
    if t < 1.1: kx, ky, ang, fl = held[0], held[1], 0.0, 1.0
    elif t < 1.55: kx, ky, ang, fl = lerp(held[0], top[0], thr), lerp(held[1], top[1], ease(thr)), 0.2 * thr, 1.0
    else: kx, ky, ang, fl = lerp(top[0], ground[0], fall), lerp(top[1], ground[1], fall * fall), 0.2 + 1.37 * fall, lerp(1.0, 0.45, fall)
    hands = (0, -430) if t < 1.1 else ((0, -430 + 230 * ramp(t, 1.1, 1.4)) if t < 1.6 else (-40, -200))
    if t >= 1.1: string(ctx, LX + hands[0] * 0.95 - 18, GY + hands[1] * 0.95, kx, ky, 30)
    if t < 1.1: kite(ctx, kx, ky, 1.0, ang, t, tail=True, flat=fl)
    kid(ctx, LX, GY, 0.95, t, "smile" if t < 1.6 else ("shock" if t < 2.8 else "flat"), hands)
    if t >= 1.1: kite(ctx, kx, ky, 1.0, ang, t, tail=True, flat=fl)
    sfx(ctx, "FLOP.", LX - 20, GY - 120, pop(t, 1.95, 2.8), RED, 50, 0.08)
    bubble_ml(ctx, 790, 940, ["5 seconds,", "Gran!"], 44, pop(t, 0.25, 1.15), (LX, 1320))
    bubble_ml(ctx, 380, 860, ["Is it meant to", "lie down, love?"], 38, ramp(t, 2.6, 2.8), (WREN_X - 10, 1000))
    alt = 0.0 if t < 1.1 else (6.0 * ease(thr) if t < 1.55 else 6.0 * (1 - fall))
    header(ctx, ease(t / 0.2 + 1), "KITE DAY ON THE HEADLAND", "Leo: “Up in 5 seconds.”", "The kite disagrees.", -0.3, t, main_size=56)
    meter(ctx, "KITE ALTITUDE", "%.0f m" % alt); wm(ctx)

def s1(ctx, t, d):
    scroll = t * 900
    headland(ctx, t, scroll=scroll)
    wind_lines(ctx, t, speed=300, ys=(720, 880, 1020))
    LX = 470
    crash = 3.45
    run = t < crash
    bob = abs(math.sin(t * 14)) * 22 if run else 0
    # kite bounces along the grass behind him, lifts at 2.6, then nosedives onto his head
    if t < 2.6:
        kx = 860 + 30 * math.sin(t * 5); ky = GY - 50 - abs(math.sin(t * 9)) * 70; ang = 1.2 + 0.4 * math.sin(t * 9); fl = 0.6
    elif t < crash:
        k = (t - 2.6) / (crash - 2.6)
        kx = lerp(860, LX + 10, k); ky = GY - 50 - 600 * math.sin(math.pi * min(1, k * 1.25)) * (1 - k) - k * (GY - 50 - (GY - 0.95 * 390)); ang = lerp(0.2, 3.1, k * k); fl = 1.0
    else:
        kx, ky, ang, fl = LX + 10, GY - 0.95 * 360 - bob, 3.14, 1.0
    hands = (-60, -210) if run else (-60, -230)
    hxw, hyw = LX + hands[0] * 0.95, GY - bob + hands[1] * 0.95
    if t < crash: string(ctx, hxw, hyw, kx, ky, 20)
    if run: dust(ctx, LX, GY, t); speed_lines(ctx, LX, GY - bob, t)
    kid(ctx, LX, GY - bob, 0.95, t * 2, "flat" if t < 2.6 else ("smile" if t < crash else "shock"), hands)
    kite(ctx, kx, ky, 1.0, ang, t, tail=True, flat=fl)
    if crash < t < crash + 0.4: burst(ctx, LX + 10, GY - 0.95 * 420, 1 - (t - crash) / 0.4, 150)
    sfx(ctx, "THWACK!", 250, 1160, pop(t, crash, crash + 0.8), RED, 54, -0.1)
    bubble_ml(ctx, 520, 1060, ["It's flying!", "IT'S FLYI–"], 40, pop(t, 2.75, crash), (LX, 1340))
    bubble_ml(ctx, 760, 1110, ["The wind", "is BROKEN."], 42, ramp(t, 3.85, 4.0), (LX + 60, 1330))
    header(ctx, ease(t / 0.2), "PLAN A: RUN FASTER", "Leo sprints the whole headland.", "The kite eats grass.", 1.2, t, main_size=48)
    meter(ctx, "DISTANCE RUN", "%.1f km" % (4.0 * clamp01(t / crash))); wm(ctx)

def s2(ctx, t, d):
    headland(ctx, t)
    wind_lines(ctx, t, ys=(700, 1180, 1300))
    shake = ramp(t, 1.9, 2.0) * (1 - ramp(t, 2.6, 2.7))
    tree(ctx, t, shake)
    # Leo climbs (0-1.0), throws (1.1), kite snags (1.6), he shakes (1.9-2.7), kite drifts down to Wren (2.7-3.5)
    climb = ramp(t, 0.0, 1.0)
    x0, y0, s_ = LEO_TREE
    lx, ly = lerp(860, x0, climb), lerp(GY, y0, climb)
    snag = (960, 800)
    whx, why = wren_hand()
    catch = (whx + 10, why - 70)
    if t < 1.1: kx, ky, ang = lx - 60 * s_ + 70, ly - 520 * s_, 0.0
    elif t < 1.6:
        k = (t - 1.1) / 0.5; kx, ky, ang = lerp(lx + 20, snag[0], k), lerp(ly - 420, snag[1], ease(k)) - 120 * math.sin(math.pi * k), 0.5 * k
    elif t < 2.7: kx, ky, ang = snag[0] + 6 * math.sin(t * 40) * shake, snag[1], 0.5 + 0.2 * shake * math.sin(t * 30)
    else:
        k = clamp01((t - 2.7) / 0.8); kx, ky = lerp(snag[0], catch[0], ease(k)) + 50 * math.sin(k * 9) * (1 - k), lerp(snag[1], catch[1], k); ang = 0.5 * (1 - k) + 0.3 * math.sin(k * 9) * (1 - k)
    wren(ctx, WREN_X, GY, 1.0, t, "point", expr="shock" if 2.8 < t < 3.4 else "happy", hand=WHAND)
    kite_front = t >= 2.7
    if not kite_front: kite(ctx, kx, ky, 0.9, ang, t, tail=True)
    branch(ctx, t, shake)
    if t < 1.0: kid(ctx, lx, ly, s_, t, "smile", (-50, -470))
    else: leo_hanging(ctx, t, "smile" if t < 1.6 else ("shock" if t < 2.0 or t > 2.7 else "flat"))
    if kite_front: kite(ctx, kx, ky, 0.9, ang, t, tail=True)
    leaves(ctx, t, 1.95)
    sfx(ctx, "SNAG!", 760, 700, pop(t, 1.6, 2.2), RED, 48, 0.08)
    sfx(ctx, "SHAKE SHAKE", 380, 980, pop(t, 2.0, 2.7), GREEN, 42, -0.08)
    bubble_ml(ctx, 360, 860, ["Oh! Thank", "you, love."], 40, ramp(t, 3.45, 3.6), (WREN_X - 10, 1000))
    header(ctx, ease(t / 0.2), "PLAN B: LAUNCH FROM HIGHER", "Leo climbs a tree.", "Kite comes down. Leo doesn't.", 2.6, t, main_size=56)
    meter(ctx, "ALTITUDE", "Kite %s · Leo 4 m" % ("4 m" if t < 2.7 else "%.0f m" % (4 * (1 - clamp01((t - 2.7) / 0.8))))); wm(ctx)

def s3(ctx, t, d):
    headland(ctx, t)
    wind_lines(ctx, t, speed=650, ys=(680, 760, 1180, 1300, 1420))
    tree(ctx, t)
    rise = ramp(t, 0.7, 3.2)
    whx, why = wren_hand()
    start = (whx + 10, why - 70)
    end = (470, 700)
    kx = lerp(start[0], end[0], rise) + 30 * math.sin(t * 2.2) * rise
    ky = lerp(start[1], end[1], rise) - 160 * math.sin(math.pi * rise) * 0.5
    branch(ctx, t)
    leo_hanging(ctx, t, "shock" if t < 2.9 else "flat")
    wren(ctx, WREN_X, GY, 1.0, t, "point", expr="happy", hand=(WHAND[0], WHAND[1] - 60 * (1 - rise)))
    hx2, hy2 = WREN_X + WHAND[0], GY + WHAND[1] - 60 * (1 - rise)
    if t > 0.7: string(ctx, hx2, hy2, kx, ky + 10, 60 * rise)
    kite(ctx, kx, ky, 0.9 - 0.25 * rise, -0.15 * rise + 0.08 * math.sin(t * 3), t, tail=True)
    sfx(ctx, "WHOOSH", 300, 1180, pop(t, 0.7, 1.5), GREEN, 44, -0.12)
    bubble_ml(ctx, 300, 900, ["Let the wind do", "the running, love."], 38, pop(t, 1.5, 3.05), (WREN_X - 10, 1000))
    bubble_ml(ctx, 840, 760, ["Can the wind", "get ME down?"], 40, ramp(t, 3.05, 3.2), (690, 975))
    header(ctx, ease(t / 0.2), "WREN'S TURN", "Back to the wind. Let it go.", "No running required.", 1.0, t, main_size=54)
    meter(ctx, "KITE ALTITUDE", "%.0f m" % (60 * rise)); wm(ctx)

def s4(ctx, t, d):
    mv.vgrad(ctx, '#fff3e0', '#ffd6a5')
    pp = ease(t / 0.4)
    wren(ctx, 540, 1640, 1.0 * (0.92 + 0.08 * pp), t, "wave")
    kite(ctx, 870, 1180 + 20 * math.sin(t * 2), 1.15, 0.15 * math.sin(t * 1.7), t, tail=True)
    a = ease(t / 0.3)
    ctext(ctx, "Wren: “Let the wind do the running, love.”", 205 - (1 - a) * 20, 46, hexc('#22223b', a), maxw=1020)
    ctext(ctx, "Leo: “Can the wind get ME down?”", 290, 54, hexc(RED, ease((t - 0.5) / 0.3)), maxw=1000)
    a2 = ease((t - 1.0) / 0.3)
    mv.font(ctx, 54); s_ = "@wrentrips"; e = ctx.text_extents(s_)
    rrect(ctx, (W - e.x_advance) / 2 - 40, 400, e.x_advance + 80, 100, 50); ctx.set_source_rgba(*hexc(RED, a2)); ctx.fill()
    ctx.move_to((W - e.x_advance) / 2, 468); ctx.set_source_rgba(1, 1, 1, a2); ctx.show_text(s_)
    ctext(ctx, "Follow for more Leo & Wren", 560, 44, hexc('#5c2a1e', ease((t - 1.4) / 0.3)), bold=False)
    ctext(ctx, "Tag someone who runs with their kite", 625, 38, hexc('#5c2a1e', ease((t - 1.8) / 0.3)), bold=False, maxw=1000)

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
        picks = [(s0, 0.0), (s0, 1.4), (s0, 3.2), (s1, 1.5), (s1, 3.0), (s1, 4.1), (s2, 0.6), (s2, 2.3), (s2, 3.1), (s2, 4.0), (s3, 1.0), (s3, 2.4), (s3, 3.7), (s4, 2.6)]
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

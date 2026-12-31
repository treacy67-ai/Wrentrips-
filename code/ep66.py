"""ep66 - Island resort garden, 2 PM, one hammock between two palms. Leo: 'Nap in 3 seconds.' Plan A: big run-up, dive in: the hammock flips him twice and drops him face-first on the lawn. FLOMP. Plan B: climb in slowly, one leg at a time: it spins him up like a burrito, 7 twists, only his cap and his shoes poking out. 'Gran? ...Help?' Wren's way: sit in the middle first, then swing your legs in, then sip your tea. Zero drops spilled. 'Sit first, then swing, love.' 'Tell me BEFORE I'm a burrito.'"""
import cairo, math, random, subprocess, os, sys
import make_video as mv
from make_video import W, H, hexc, circle, rrect, ctext, ease, wren
import ep4 as e4
from ep3 import star
from ep5 import kid
from ep7 import header
from ep9 import bubble_ml, burst

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep66"))
os.makedirs(OUT, exist_ok=True)
RED = '#e63946'; YEL = '#ffd166'; NAVY = '#22223b'; GREEN = '#06d6a0'
def clamp01(x): return max(0.0, min(1.0, x))
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return ease(clamp01((t - a) / (b - a)))
def pop(t, t0, t1): return ramp(t, t0, t0 + 0.15) * (1 - ramp(t, t1 - 0.12, t1))
GY = 1720
AL, AR = (94, 1170), (986, 1170)          # rope anchors on the palm trunks
BL, BR, Y0 = 190, 890, 1250               # hammock bed ends
STRIPES = ['#ff6b6b', '#ffd166', '#06d6a0', '#4cc9f0', '#fff4e0']

def meter(ctx, label, val, a=1.0, col=YEL):
    rrect(ctx, 90, 524, 900, 60, 30); ctx.set_source_rgba(*hexc('#10132b', 0.92 * a)); ctx.fill()
    mv.font(ctx, 26); ctx.move_to(122, 564); ctx.set_source_rgba(1, 1, 1, a); ctx.show_text(label)
    mv.font(ctx, 34); e = ctx.text_extents(val); ctx.move_to(960 - e.x_advance, 566); ctx.set_source_rgba(*hexc(col, a)); ctx.show_text(val)

def wm(ctx):                 # bottom-left on the lawn, below everyone's feet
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

# ------------------------------------------------------------ the resort garden
def palm(ctx, x0, y0, x1, y1, t, ph=0.0):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(52); ctx.set_source_rgba(*hexc('#9c6b3c')); ctx.move_to(x0, y0); ctx.curve_to(x0, y0 - 300, x1, y1 + 300, x1, y1); ctx.stroke()
    ctx.set_line_width(5); ctx.set_source_rgba(*hexc('#7a4f2a'))
    for k in range(1, 16):
        u = k / 16.0; xx = (1 - u) ** 3 * x0 + 3 * (1 - u) ** 2 * u * x0 + 3 * (1 - u) * u * u * x1 + u ** 3 * x1
        yy = lerp(y0, y1, u); ctx.move_to(xx - 24, yy); ctx.line_to(xx + 24, yy + 8); ctx.stroke()
    for k in range(7):
        a = math.radians(-170 + k * 27) + 0.06 * math.sin(t * 1.5 + k + ph)
        ex, ey = x1 + math.cos(a) * 250, y1 + math.sin(a) * 120 + 150
        ctx.move_to(x1, y1); ctx.curve_to(x1 + math.cos(a) * 120, y1 + math.sin(a) * 160 - 30, ex - 10, ey - 50, ex, ey)
        ctx.curve_to(ex - 20, ey - 20, x1 + math.cos(a) * 120, y1 + math.sin(a) * 160 + 20, x1, y1)
        ctx.set_source_rgba(*hexc('#2f9e44' if k % 2 else '#40b85a')); ctx.fill()
    for dx in (-16, 14): circle(ctx, x1 + dx, y1 + 22, 17, hexc('#7a4f2a'))

_r = random.Random(66)
TUFTS = [(_r.uniform(0, W), _r.uniform(1300, 1900)) for _ in range(40)]
def garden(ctx, t):
    g = cairo.LinearGradient(0, 0, 0, 1180); g.add_color_stop_rgb(0, *hexc('#7fd3f0')[:3]); g.add_color_stop_rgb(1, *hexc('#e4f8ff')[:3])
    ctx.rectangle(0, 0, W, 1180); ctx.set_source(g); ctx.fill()
    circle(ctx, 860, 740, 120, hexc('#fff6c7', 0.35)); circle(ctx, 860, 740, 72, hexc('#fff0a6'))
    mv.cloud(ctx, (200 + t * 12) % (W + 300) - 150, 700, 0.55); mv.cloud(ctx, (640 + t * 8) % (W + 300) - 150, 820, 0.4)
    # lagoon + sandbar
    g = cairo.LinearGradient(0, 1140, 0, 1235); g.add_color_stop_rgb(0, *hexc('#2ec4d6')[:3]); g.add_color_stop_rgb(1, *hexc('#8ff0e6')[:3])
    ctx.rectangle(0, 1140, W, 100); ctx.set_source(g); ctx.fill()
    ctx.set_line_width(3); ctx.set_source_rgba(1, 1, 1, 0.5)
    for k in range(6):
        x0 = (k * 197 + t * 20) % (W + 100) - 50; ctx.move_to(x0, 1160 + k * 12); ctx.line_to(x0 + 50, 1160 + k * 12); ctx.stroke()
    bx = 620 + 10 * math.sin(t * 0.6)                                   # little sailboat
    ctx.move_to(bx - 40, 1170); ctx.line_to(bx + 40, 1170); ctx.line_to(bx + 28, 1186); ctx.line_to(bx - 28, 1186); ctx.close_path(); ctx.set_source_rgba(*hexc('#ffffff')); ctx.fill()
    ctx.move_to(bx, 1166); ctx.line_to(bx, 1090); ctx.line_to(bx + 40, 1160); ctx.close_path(); ctx.set_source_rgba(*hexc('#ff8fa3')); ctx.fill()
    ctx.rectangle(0, 1232, W, 22); ctx.set_source_rgba(*hexc('#f6e3b4')); ctx.fill()
    # lawn
    g = cairo.LinearGradient(0, 1250, 0, H); g.add_color_stop_rgb(0, *hexc('#8fd679')[:3]); g.add_color_stop_rgb(1, *hexc('#5cb85c')[:3])
    ctx.rectangle(0, 1250, W, H - 1250); ctx.set_source(g); ctx.fill()
    # hibiscus hedge along the back
    for k in range(9):
        hx = k * 135 - 20
        circle(ctx, hx, 1275, 70, hexc('#2f8f46')); circle(ctx, hx + 60, 1260, 56, hexc('#3aa255'))
        for j in range(2):
            fx, fy = hx + 20 + j * 50, 1250 + 18 * ((k + j) % 2)
            for p in range(5):
                a = p * 2 * math.pi / 5; circle(ctx, fx + math.cos(a) * 11, fy + math.sin(a) * 11, 10, hexc('#ff4d6d' if (k + j) % 3 else '#ff9f1c'))
            circle(ctx, fx, fy, 5, hexc(YEL))
    ctx.set_line_width(4); ctx.set_source_rgba(*hexc('#4a9e47'))
    for x, y in TUFTS:
        ctx.move_to(x - 8, y); ctx.line_to(x - 12, y - 16); ctx.move_to(x, y); ctx.line_to(x, y - 20); ctx.move_to(x + 8, y); ctx.line_to(x + 12, y - 16); ctx.stroke()
    palm(ctx, 60, 1780, 120, 720, t); palm(ctx, 1020, 1780, 960, 720, t, 1.0)
    for ax, ay in (AL, AR):                                               # rope wraps on the trunks
        rrect(ctx, ax - 30, ay - 14, 60, 22, 8); ctx.set_source_rgba(*hexc('#e9d8a6')); ctx.fill()

# ------------------------------------------------------------ hammock
def qcurve(ctx, p0, p1, p2, start=True):
    c1 = (p0[0] + 2 / 3 * (p1[0] - p0[0]), p0[1] + 2 / 3 * (p1[1] - p0[1]))
    c2 = (p2[0] + 2 / 3 * (p1[0] - p2[0]), p2[1] + 2 / 3 * (p1[1] - p2[1]))
    if start: ctx.move_to(*p0)
    ctx.curve_to(c1[0], c1[1], c2[0], c2[1], p2[0], p2[1])

def band(ctx, top, bot):
    """path between two sagging curves (sags measured at mid-span)"""
    qcurve(ctx, (BL, Y0), (540, Y0 + 2 * top), (BR, Y0))
    qcurve(ctx, (BR, Y0), (540, Y0 + 2 * bot), (BL, Y0), start=False); ctx.close_path()

def rim_y(x, sag):
    u = (x - BL) / (BR - BL); return Y0 + 4 * u * (1 - u) * sag

def ropes(ctx, ends=((BL, Y0), (BR, Y0))):
    ctx.set_line_width(4); ctx.set_source_rgba(*hexc('#d9c28a'))
    for (ax, ay), (ex, ey) in zip((AL, AR), ends):
        for k in range(5): ctx.move_to(ax, ay); ctx.line_to(ex, ey - 24 + k * 12); ctx.stroke()
        circle(ctx, ex, ey, 14, hexc('#c9ae6e'))

def fabric(ctx, top, bot, dark=0.0):
    ctx.save(); band(ctx, top, bot); ctx.clip()
    for i, x in enumerate(range(BL - 40, BR + 40, 52)):
        ctx.rectangle(x, 0, 52, H); ctx.set_source_rgba(*hexc(STRIPES[i % len(STRIPES)])); ctx.fill()
    if dark > 0: ctx.rectangle(0, 0, W, H); ctx.set_source_rgba(0.1, 0.05, 0.15, dark); ctx.fill()
    ctx.restore()
    band(ctx, top, bot); ctx.set_line_width(4); ctx.set_source_rgba(*hexc('#b07d3a')); ctx.stroke()

def hammock(ctx, sag, depth=None):
    ropes(ctx)
    if depth is None: depth = 0.26 * sag
    fabric(ctx, sag, sag + depth)

def hammock_back(ctx, sag, depth):
    ropes(ctx); fabric(ctx, sag, sag + depth, dark=0.32)

def hammock_front(ctx, sag, depth, lip):
    fabric(ctx, sag + lip, sag + depth)

def clip_above_bottom(ctx, bot):
    ctx.move_to(0, 0); ctx.line_to(W, 0); ctx.line_to(W, Y0); ctx.line_to(BR, Y0)
    qcurve(ctx, (BR, Y0), (540, Y0 + 2 * bot), (BL, Y0), start=False); ctx.line_to(0, Y0); ctx.close_path(); ctx.clip()

# ------------------------------------------------------------ props / Leo bits
def teacup(ctx, x, y, s=1.0, steam=True):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -26, -44, 52, 44, 10); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill(); e4.ell(ctx, 0, 4, 44, 8, (1, 1, 1, 1))
    ctx.set_line_width(6); ctx.set_source_rgba(1, 1, 1, 1); ctx.arc(30, -24, 12, -1.4, 1.4); ctx.stroke()
    e4.ell(ctx, 0, -42, 22, 5, hexc('#b5733b'))
    if steam:
        for k in range(2):
            ctx.set_line_width(4); ctx.set_source_rgba(1, 1, 1, 0.7); ctx.move_to(-8 + 16 * k, -56); ctx.curve_to(-18 + 16 * k, -76, 2 + 16 * k, -86, -8 + 16 * k, -104); ctx.stroke()
    ctx.restore()

def leo_body(ctx, X, Y, t, rot=0.0, sy=1.0, expr="smile", hands=(0, -200), s=1.0):
    """Leo with his body centre at (X, Y); rot +pi/2 = lying with head to the right"""
    ctx.save(); ctx.translate(X, Y); ctx.scale(1, sy); ctx.rotate(rot)
    kid(ctx, 0, 190 * s, s, t, expr, hands); ctx.restore()

def leo_head(ctx, x, y, s, t, expr="flat", rot=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    circle(ctx, 0, 0, 56, hexc('#c68642'))
    ctx.arc(0, -14, 60, math.pi, 2 * math.pi); ctx.close_path(); ctx.set_source_rgba(*hexc('#2a9d8f')); ctx.fill()
    rrect(ctx, -2, -26, 78, 16, 8); ctx.set_source_rgba(*hexc('#1f7a70')); ctx.fill()
    circle(ctx, -34, 22, 10, hexc('#f28b82', 0.45)); circle(ctx, 34, 22, 10, hexc('#f28b82', 0.45))
    ctx.set_line_width(4); ctx.set_source_rgba(*hexc('#2b2d42'))
    if expr == "dizzy":
        for ex in (-20, 20):
            ctx.arc(ex, 6, 9, 0, 1.5 * math.pi); ctx.stroke()
    else:
        for ex in (-20, 20): circle(ctx, ex, 6, 6, hexc('#2b2d42'))
    ctx.set_line_width(5); ctx.set_source_rgba(*hexc('#7a3e2b'))
    if expr == "worry": ctx.arc(0, 40, 14, math.pi + 0.3, 2 * math.pi - 0.3); ctx.stroke()
    else: ctx.move_to(-12, 34); ctx.line_to(12, 34); ctx.stroke()
    ctx.restore()

def dizzy(ctx, x, y, t, r=70):
    for k in range(3):
        a = t * 4 + k * 2 * math.pi / 3
        star(ctx, x + math.cos(a) * r, y + math.sin(a) * r * 0.35, 16, 1.0, a)

def burrito(ctx, cx, cy, s, t, twist, tilt=0.0, expr="worry"):
    """Leo wrapped up in the hammock: shoes poke out on the left, head on the right"""
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(tilt); ctx.scale(s, s)
    for dy in (-18, 18): e4.ell(ctx, -222, dy, 30, 17, hexc('#f8f9fa'))       # shoes
    rrect(ctx, -205, -72, 410, 144, 72)
    ctx.save(); ctx.clip_preserve(); ctx.new_path()
    per = 60
    for i in range(-8, 12):
        x = i * per + (twist * per * 3) % (2 * per) - per
        ctx.move_to(x - 260, 80); ctx.line_to(x - 200, 80); ctx.line_to(x - 140, -80); ctx.line_to(x - 200, -80); ctx.close_path()
        ctx.set_source_rgba(*hexc(STRIPES[i % len(STRIPES)])); ctx.fill()
    g = cairo.LinearGradient(0, -72, 0, 72); g.add_color_stop_rgba(0, 1, 1, 1, 0.25); g.add_color_stop_rgba(0.5, 1, 1, 1, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.25)
    ctx.rectangle(-210, -80, 420, 160); ctx.set_source(g); ctx.fill()
    ctx.restore()
    rrect(ctx, -205, -72, 410, 144, 72); ctx.set_line_width(4); ctx.set_source_rgba(*hexc('#b07d3a')); ctx.stroke()
    leo_head(ctx, 222, -6, 0.9, t, expr)
    ctx.restore()

def spin_cloud(ctx, x, y, t, a):
    if a <= 0: return
    rnd = random.Random(int(t * 30))
    for k in range(14):
        ang = k / 14 * 2 * math.pi + t * 9
        circle(ctx, x + math.cos(ang) * 150 * rnd.uniform(0.7, 1.1), y + math.sin(ang) * 80 * rnd.uniform(0.7, 1.1), rnd.uniform(40, 70), (0.98, 0.98, 0.98, 0.9 * a))
    ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(4):
        ang = t * 12 + k * math.pi / 2; ctx.set_source_rgba(*hexc(NAVY, 0.6 * a))
        ctx.save(); ctx.translate(x, y); ctx.scale(1, 0.55); ctx.arc(0, 0, 200, ang, ang + 0.9); ctx.restore(); ctx.stroke()
    for k in range(3): star(ctx, x - 120 + k * 120, y - 60 + 40 * math.sin(t * 20 + k), 18, a, t * 5)

def swirl(ctx, x, y, t, a):
    if a <= 0: return
    ctx.set_line_width(9); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(3):
        ang = t * 14 + k * 2 * math.pi / 3
        ctx.save(); ctx.translate(x, y); ctx.scale(1, 0.6); ctx.arc(0, 0, 330, ang, ang + 1.0); ctx.restore()
        ctx.set_source_rgba(1, 1, 1, 0.85 * a); ctx.stroke()

# ------------------------------------------------------------ scenes
LX0 = 330
WX, WS = 940, 0.9
def s0(ctx, t, d):
    garden(ctx, t); hammock(ctx, 170 + 6 * math.sin(t * 1.6))
    stretch = 0.6 < t < 1.8
    kid(ctx, LX0, GY, 1.0, t, "smug" if t > 1.8 else "smile", (0, -450) if stretch else (40, -200))
    wren(ctx, WX, GY, WS, t, "point", expr="happy", hand=(150, -330))
    teacup(ctx, WX + 150 * WS + 4, GY - 330 * WS + 6)
    bubble_ml(ctx, 720, 960, ["Want a tip, love?"], 40, pop(t, 0.5, 1.9), (WX - 40, GY - 690 * WS))
    bubble_ml(ctx, 360, 1060, ["Nah. I'm", "a natural."], 44, ramp(t, 2.0, 2.2), (LX0 + 10, GY - 400))
    header(ctx, ease(t / 0.2 + 1), "RESORT HAMMOCK, 2 PM", "Leo: “Nap in 3 seconds.”", "How hard can a hammock be?", -0.3, t, main_size=54)
    meter(ctx, "LEO'S NAP", "0 min"); wm(ctx)

R0, R1, REL, SETTLE = 1.3, 2.3, 2.3, 2.9
def theta1(t):
    if t < R1: return 3 * math.pi * ramp(t, R0, R1)
    return 3 * math.pi + math.pi * ramp(t, REL, SETTLE)

def s1(ctx, t, d):
    garden(ctx, t)
    th = theta1(t)
    sag = 170 * math.cos(th) if t < SETTLE else 170 + 14 * math.sin((t - SETTLE) * 9) * math.exp(-(t - SETTLE) * 3)
    sag = sag if abs(sag) > 8 else math.copysign(8, sag if sag else 1)
    if t < R0:
        hammock(ctx, sag)
        if t < 0.4:   x, y, rot, hands = lerp(LX0, 200, ramp(t, 0, 0.4)), GY - 190, 0.0, (40, -200)
        elif t < 0.95:
            k = ramp(t, 0.4, 0.95); x, y, rot, hands = lerp(200, 430, k), GY - 190 - abs(math.sin(k * 3 * math.pi)) * 20, 0.25 * k, (0, -440)
        else:
            k = clamp01((t - 0.95) / (R0 - 0.95)); x = lerp(430, 540, k); y = lerp(GY - 190, Y0 + 130, k) - 260 * math.sin(math.pi * k); rot, hands = lerp(0.25, math.pi / 2, k), (0, -440)
        leo_body(ctx, x, y, t, rot, 1.0, "smug", hands)
        if 0.95 < t < 1.25: sfx(ctx, "BOING!", 300, 1150, pop(t, 0.95, 1.3), NAVY, 46, -0.12)
    elif t < REL:
        c = math.cos(th); sy = math.copysign(max(0.15, abs(c)), c)
        hands = (0, -440) if int(t * 10) % 2 else (60, -380)
        if c > 0:
            hammock_back(ctx, sag, 0.26 * sag + 20)
            leo_body(ctx, 540, Y0 + 130 * c, t, math.pi / 2, sy, "smile", hands)
            hammock_front(ctx, sag, 0.26 * sag + 20, max(10, 0.26 * sag - 10))
        else:
            hammock(ctx, sag)
            leo_body(ctx, 540, Y0 + 130 * c, t, math.pi / 2, sy, "smile", hands)
        swirl(ctx, 540, Y0 + 40, t, 1.0)
    else:
        hammock(ctx, sag)
        k = clamp01((t - REL) / 0.4); y = lerp(Y0 - 130, GY - 50, k * k)
        sq = -1.0 if k < 1 else -lerp(0.78, 1.0, ramp(t, REL + 0.4, REL + 0.8))
        leo_body(ctx, 540, y, t, math.pi / 2, sq, "flat", (0, -170))
        if k >= 1:
            for j in range(6):
                ph = clamp01((t - REL - 0.4) / 0.6)
                circle(ctx, 540 + (j - 2.5) * 80 * (1 + ph), GY - 20 - 30 * ph, 30 * (1 - ph) + 6, (1, 1, 1, 0.8 * (1 - ph)))
        sfx(ctx, "FLOMP!", 400, 1540, ramp(t, REL + 0.4, REL + 0.5), RED, 64, -0.08)
    wren(ctx, WX, GY, WS, t, "point", expr="shock" if 1.3 < t < 2.9 else "happy", hand=(150, -330))
    teacup(ctx, WX + 150 * WS + 4, GY - 330 * WS + 6)
    meter(ctx, "HAMMOCK FLIPS", "%g" % (round(th / math.pi) / 2.0))
    bubble_ml(ctx, 690, 960, ["Still a natural,", "love?"], 40, ramp(t, 3.3, 3.45), (WX - 40, GY - 690 * WS))
    header(ctx, ease(t / 0.2), "PLAN A: DIVE IN", "Big run-up. Big jump.", "The hammock flips him.", 1.5, t, main_size=56)
    wm(ctx)

BX, BY = 520, 1300
def s2(ctx, t, d):
    garden(ctx, t)
    wx = 960
    if t < 1.15:
        sw = 26 * math.sin(t * 7) * ramp(t, 0.1, 0.6)
        ctx.save(); ctx.translate(sw, 0); hammock(ctx, 170 + 10 * math.sin(t * 9)); ctx.restore()
        tip = 12 * abs(math.sin(t * 5))
        kid(ctx, 540, GY - tip, 1.0, t, "flat", (sw * 0.6, -330))
        wren(ctx, wx, GY, WS, t, "point", expr="shock" if 1.2 < t < 2.0 else "happy", hand=(150, -330))
        teacup(ctx, wx + 150 * WS + 4, GY - 330 * WS + 6)

        bubble_ml(ctx, 360, 1060, ["Slowly...", "slowly..."], 44, pop(t, 0.15, 1.1), (520, GY - 400))
    else:
        tw = 7 * (1 - math.exp(-max(0, t - 1.3) * 1.6)) / (1 - math.exp(-1.6 * 1.3))
        tilt = 0.05 * math.sin(t * 2.4)
        lx, rx = BX - 205 * math.cos(tilt), BX + 205 * math.cos(tilt)
        ropes(ctx, ((lx, BY - 205 * math.sin(tilt)), (rx, BY + 205 * math.sin(tilt))))
        burrito(ctx, BX, BY, 1.0, t, tw, tilt, "dizzy" if 1.5 < t < 2.9 else "worry")
        spin_cloud(ctx, BX, BY, t, 1 - ramp(t, 1.35, 1.6))
        wren(ctx, wx, GY, WS, t, "point", expr="shock" if 1.2 < t < 2.0 else "happy", hand=(150, -330))
        teacup(ctx, wx + 150 * WS + 4, GY - 330 * WS + 6)

        sfx(ctx, "WHOOSH!", 540, 1080, pop(t, 1.1, 1.8), NAVY, 52, -0.06)
        sfx(ctx, "TWIST TWIST TWIST", 540, 1560, pop(t, 1.6, 2.6), RED, 40, 0.05)
        bubble_ml(ctx, 720, 960, ["Oh, love."], 42, pop(t, 2.2, 3.0), (wx - 40, GY - 690 * WS))
        bubble_ml(ctx, 560, 1060, ["Gran?", "...Help?"], 44, ramp(t, 3.05, 3.2), (BX + 240, BY - 60))
    tw_n = 0 if t < 1.3 else int(round(7 * clamp01((t - 1.3) / 1.2)))
    meter(ctx, "TWISTS", "%d" % tw_n, col=RED if tw_n else YEL)
    header(ctx, ease(t / 0.2), "PLAN B: CLIMB IN SLOWLY", "One leg... then the other...", "Leo is now a burrito.", 1.6, t, main_size=52)
    wm(ctx)

HIP_SIT, HIP_LIE = (640, GY - 190 * 0.85), (731, 1488)
def s3(ctx, t, d):
    garden(ctx, t)
    ws = 0.85
    # Leo, unrolled and dizzy, on the right
    kid(ctx, 920, GY, 0.9, t, "flat", (0, -160))
    dizzy(ctx, 920, GY - 340 * 0.9 - 20, t)
    # Wren: walk in, SIT, SWING, SIP
    sit = ramp(t, 0.75, 1.0); k = ramp(t, 1.5, 2.3)
    sag = lerp(lerp(170, 316, sit) + 18 * math.sin(t * 10) * math.exp(-max(0, t - 0.9) * 4) * sit, 200, k)
    depth = lerp(lerp(44, 60, sit), 140, k); lip = lerp(25, 40, k)
    if t < 0.75:
        hammock(ctx, 170)
        x = lerp(780, 640, ramp(t, 0.0, 0.7))
        wren(ctx, x, GY, ws, t, "point", expr="happy", hand=(110, -330))
        teacup(ctx, x + 110 * ws + 4, GY - 330 * ws + 6)
    else:
        hammock_back(ctx, sag, depth)
        hx, hy = lerp(HIP_SIT[0], HIP_LIE[0], k), lerp(HIP_SIT[1], HIP_LIE[1], k); r = lerp(0, -1.2, k)
        ctx.save()
        if k > 0.35: clip_above_bottom(ctx, sag + depth)
        ctx.translate(hx, hy); ctx.rotate(r)
        wren(ctx, 0, 190 * ws, ws, t, "point", expr="happy", hand=(110, -330))
        ctx.restore()
        hammock_front(ctx, sag, depth, lip)
        lx, ly = 114 * ws, -140 * ws                                 # cup, relative to the hips
        cx_, cy_ = hx + lx * math.cos(r) - ly * math.sin(r), hy + lx * math.sin(r) + ly * math.cos(r)
        sip = pop(t, 2.55, 3.2)
        teacup(ctx, cx_ + 4 - 30 * sip, cy_ + 6 - 40 * sip)
        if 0.85 < t < 1.2: burst(ctx, 640, 1600, 1 - (t - 0.85) / 0.35, 70)
    for i, (lab, t0) in enumerate((("1. SIT", 0.85), ("2. SWING", 1.6), ("3. SIP", 2.5))):
        a = ramp(t, t0, t0 + 0.2)
        if a > 0: sfx(ctx, lab, 210 + i * 330, 1110 if i != 1 else 1080, a, (GREEN if i == 2 else NAVY), 46, (-0.06, 0.04, -0.03)[i])
    bubble_ml(ctx, 470, 850, ["Sit first.", "Then swing, love."], 40, ramp(t, 2.9, 3.05), (330, 1240))
    bubble_ml(ctx, 860, 1200, ["Show-off."], 40, ramp(t, 3.4, 3.55), (900, 1340))
    header(ctx, ease(t / 0.2), "WREN'S WAY", "Sit. Swing. Sip.", "Zero drops spilled.", 2.6, t, main_size=58)
    meter(ctx, "TEA SPILLED", "0 drops", col=GREEN); wm(ctx)

def s4(ctx, t, d):
    mv.vgrad(ctx, '#fff3e0', '#ffd6a5')
    pp = ease(t / 0.4)
    burrito(ctx, 220, 1500, 0.42, t, t * 0.6, 0.08 * math.sin(t * 2), "worry")
    wren(ctx, 540, 1640, 1.0 * (0.92 + 0.08 * pp), t, "wave")
    teacup(ctx, 830, 1620, 1.4)
    a = ease(t / 0.3)
    ctext(ctx, "Wren: “Sit first, then swing, love.”", 205 - (1 - a) * 20, 52, hexc('#22223b', a), maxw=1000)
    ctext(ctx, "Leo: “Tell me BEFORE I'm a burrito.”", 290, 52, hexc(RED, ease((t - 0.5) / 0.3)), maxw=1000)
    a2 = ease((t - 1.0) / 0.3)
    mv.font(ctx, 54); s_ = "@wrentrips"; e = ctx.text_extents(s_)
    rrect(ctx, (W - e.x_advance) / 2 - 40, 400, e.x_advance + 80, 100, 50); ctx.set_source_rgba(*hexc(RED, a2)); ctx.fill()
    ctx.move_to((W - e.x_advance) / 2, 468); ctx.set_source_rgba(1, 1, 1, a2); ctx.show_text(s_)
    ctext(ctx, "Follow for more Leo & Wren", 560, 44, hexc('#5c2a1e', ease((t - 1.4) / 0.3)), bold=False)
    ctext(ctx, "Hammock pro or burrito? Comment below", 625, 38, hexc('#5c2a1e', ease((t - 1.8) / 0.3)), bold=False, maxw=1000)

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
        picks = [(s0, 0.0), (s0, 1.2), (s0, 3.0), (s1, 0.7), (s1, 1.6), (s1, 2.1), (s1, 3.6), (s2, 0.6), (s2, 1.4), (s2, 2.2), (s2, 3.6), (s3, 1.1), (s3, 2.8), (s3, 3.7)]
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

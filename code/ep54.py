"""ep54 - Rainforest waterfall lookout: Leo wants ONE photo of him and Wren. He props the phone on a post and sets the 10-second timer. Photo 1: Wren smiling, Leo a blur. Plan A: run faster: he trips on a loose plank, photo 2 is Wren and his shoes. Plan B: the 30-second timer, calm walk, perfect pose... a cockatoo lands on the post, photo 3 is one giant cockatoo. Wren picks up the phone, flips it round, holds it out: one tap, perfect selfie (cockatoo included). 'Flip it round, love.' 'There's a FRONT camera?!'"""
import cairo, math, random, subprocess, os, sys
import make_video as mv
from make_video import W, H, hexc, circle, rrect, ctext, ease, wren
import ep4 as e4
from ep5 import kid
from ep7 import wm, header
from ep9 import bubble_ml, burst

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep54"))
os.makedirs(OUT, exist_ok=True)
RED = '#e63946'; YEL = '#ffd166'; LGREEN = '#8be9a8'; NAVY = '#22223b'
def clamp01(x): return max(0.0, min(1.0, x))
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return ease(clamp01((t - a) / (b - a)))
def pop(t, t0, t1): return ramp(t, t0, t0 + 0.12) * (1 - ramp(t, t1 - 0.1, t1))

GY = 1700
WX, WS = 400, 0.95
LS = 0.9
LX0, LX1 = 1000, 700          # Leo at the phone / Leo next to Wren
PX, PY = 880, 1452            # phone on top of the post
WREN_HEAD = (WX - 20, GY - 640 * WS)
def leo_head(x, gy=GY): return (x - 10, gy - 375 * LS)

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

# ------------------------------------------------------------ the lookout set
def waterfall(ctx, t, x0, x1, ytop, ybot, sc=1.0):
    g = cairo.LinearGradient(0, ytop, 0, ybot); g.add_color_stop_rgb(0, *hexc('#bfe9ff')[:3]); g.add_color_stop_rgb(1, *hexc('#e8f7ff')[:3])
    ctx.move_to(x0, ytop); ctx.line_to(x1, ytop); ctx.line_to(x1 + 20 * sc, ybot); ctx.line_to(x0 - 20 * sc, ybot); ctx.close_path(); ctx.set_source(g); ctx.fill()
    ctx.set_line_width(5 * sc); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    r = random.Random(3)
    for k in range(9):
        xx = lerp(x0 + 8 * sc, x1 - 8 * sc, k / 8); L = r.uniform(60, 140) * sc; sp = r.uniform(500, 800) * sc
        for j in range(3):
            y = ytop + ((t * sp + r.uniform(0, 600) + j * 260 * sc) % (ybot - ytop))
            ctx.move_to(xx, y); ctx.line_to(xx, min(ybot, y + L)); ctx.set_source_rgba(1, 1, 1, 0.8); ctx.stroke()

def lookout(ctx, t):
    mv.vgrad(ctx, '#9fd8ef', '#d9f2e6')
    # far cliffs
    ctx.move_to(0, 720); ctx.curve_to(200, 640, 320, 610, 430, 600); ctx.line_to(430, 1300); ctx.line_to(0, 1300); ctx.close_path(); ctx.set_source_rgba(*hexc('#4f7f66')); ctx.fill()
    ctx.move_to(600, 600); ctx.curve_to(760, 620, 900, 660, W, 700); ctx.line_to(W, 1300); ctx.line_to(600, 1300); ctx.close_path(); ctx.set_source_rgba(*hexc('#4f7f66')); ctx.fill()
    ctx.rectangle(400, 590, 230, 40); ctx.set_source_rgba(*hexc('#3d6b55')); ctx.fill()
    waterfall(ctx, t, 440, 590, 600, 1240)
    # pool mist
    for k in range(7):
        ph = (t * 0.4 + k / 7) % 1
        circle(ctx, 420 + k * 30 + 20 * math.sin(t + k), 1230 - ph * 60, 50 + 20 * ph, (1, 1, 1, 0.5 * (1 - ph)))
    # rainforest canopy clumps
    r = random.Random(8)
    for k in range(26):
        side = k % 2
        x = r.uniform(-40, 380) if side == 0 else r.uniform(660, W + 40); y = r.uniform(760, 1250); rad = r.uniform(50, 95)
        circle(ctx, x, y, rad, hexc(['#2d6a4f', '#40916c', '#1b4332', '#52b788'][k % 4]))
    # ferns
    for fx, sg in ((60, 1), (1020, -1), (200, 1), (900, -1)):
        ctx.set_line_width(6); ctx.set_source_rgba(*hexc('#74c69d'))
        for j in range(4):
            ang = -1.9 + j * 0.25 if sg > 0 else -1.2 - j * 0.25
            sw = 0.04 * math.sin(t * 2 + j + fx)
            ctx.move_to(fx, 1300); ctx.curve_to(fx + math.cos(ang + sw) * 80, 1300 + math.sin(ang + sw) * 80, fx + math.cos(ang + sw) * 150, 1300 + math.sin(ang + sw) * 150 + 40, fx + math.cos(ang + sw) * 200, 1300 + math.sin(ang + sw) * 200 + 90)
            ctx.stroke()
    # railing behind the characters
    ctx.set_source_rgba(*hexc('#8a5a3b'))
    for px in range(20, W, 150): rrect(ctx, px, 1250, 26, 200, 8); ctx.fill()
    for ry in (1262, 1340): rrect(ctx, -10, ry, W + 20, 22, 10); ctx.set_source_rgba(*hexc('#a0693f')); ctx.fill()
    # sign
    ctx.save(); ctx.translate(180, 1150); ctx.rotate(-0.03)
    rrect(ctx, -110, -40, 220, 70, 10); ctx.set_source_rgba(*hexc('#6b4226')); ctx.fill()
    txt(ctx, "LOOKOUT", 0, 8, 32, (1, 0.95, 0.8, 1)); ctx.restore()
    ctx.rectangle(176, 1180, 10, 80); ctx.set_source_rgba(*hexc('#6b4226')); ctx.fill()
    # platform deck
    ctx.rectangle(0, 1440, W, H - 1440); ctx.set_source_rgba(*hexc('#c8925e')); ctx.fill()
    for k in range(10):
        y = 1440 + k * 50 + k * k * 2
        ctx.rectangle(0, y, W, 4); ctx.set_source_rgba(*hexc('#a8743f')); ctx.fill()

def post(ctx):
    rrect(ctx, PX - 26, PY + 40, 52, H - PY, 8); ctx.set_source_rgba(*hexc('#7a4b2a')); ctx.fill()
    rrect(ctx, PX - 32, PY + 34, 64, 18, 6); ctx.set_source_rgba(*hexc('#5e3a20')); ctx.fill()

def phone(ctx, x, y, ang=0.0, s=1.0, lens_side=-1):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    rrect(ctx, -26, -48, 52, 92, 10); ctx.set_source_rgba(*hexc('#22223b')); ctx.fill()
    rrect(ctx, -20, -42, 40, 80, 6); ctx.set_source_rgba(*hexc('#4361ee')); ctx.fill()
    circle(ctx, lens_side * 10, -30, 7, hexc('#10132b')); circle(ctx, lens_side * 10, -30, 3, hexc('#8ecae6'))
    ctx.restore()

def timer_bubble(ctx, n, a=1.0, x=PX, y=PY - 230):
    if a <= 0: return
    circle(ctx, x, y, 48, hexc('#10132b', 0.92 * a))
    ctx.set_line_width(6); ctx.set_source_rgba(*hexc(YEL, a)); ctx.arc(x, y, 48, 0, 2 * math.pi); ctx.stroke()
    txt(ctx, str(n), x, y + 17, 46, hexc(YEL, a))

def flash(ctx, t, t0):
    a = 1 - clamp01((t - t0) / 0.25) if t >= t0 else 0
    if a > 0: ctx.set_source_rgba(1, 1, 1, 0.85 * a); ctx.paint()

def cockatoo(ctx, x, y, s=1.0, t=0.0, flap=0.0, face=-1):
    ctx.save(); ctx.translate(x, y); ctx.scale(s * (1 if face > 0 else -1), s)
    # tail
    ctx.move_to(-30, 10); ctx.line_to(-95, 55); ctx.line_to(-80, 70); ctx.line_to(-20, 30); ctx.close_path(); ctx.set_source_rgba(0.95, 0.95, 0.95, 1); ctx.fill()
    e4.ell(ctx, 0, 0, 52, 40, (1, 1, 1, 1), -0.3)
    # wing
    wa = -0.2 - 1.2 * flap
    ctx.save(); ctx.translate(-5, -10); ctx.rotate(wa)
    e4.ell(ctx, -30, 0, 48, 20, hexc('#f1f3f5')); ctx.restore()
    # head
    circle(ctx, 40, -42, 32, (1, 1, 1, 1))
    # crest
    ctx.set_source_rgba(*hexc('#ffd60a'))
    for k in range(4):
        a = -2.4 + k * 0.28 + 0.06 * math.sin(t * 6 + k)
        ctx.move_to(26 + k * 6, -66); ctx.curve_to(26 + math.cos(a) * 40, -66 + math.sin(a) * 40, 26 + math.cos(a) * 70, -66 + math.sin(a) * 75, 20 + math.cos(a) * 80, -60 + math.sin(a) * 80)
        ctx.line_to(30 + k * 6, -62); ctx.close_path(); ctx.fill()
    # beak + eye
    ctx.move_to(64, -48); ctx.curve_to(90, -46, 88, -22, 72, -20); ctx.line_to(62, -30); ctx.close_path(); ctx.set_source_rgba(*hexc('#3d405b')); ctx.fill()
    circle(ctx, 50, -48, 6, hexc('#10132b')); circle(ctx, 52, -50, 2, (1, 1, 1, 1))
    # feet
    ctx.set_line_width(5); ctx.set_source_rgba(*hexc('#6c757d'))
    for fx in (-8, 12): ctx.move_to(fx, 36); ctx.line_to(fx, 48); ctx.stroke()
    ctx.restore()

# ------------------------------------------------------------ polaroid results
def mini_bg(ctx, t):
    ctx.rectangle(0, 0, 300, 300); g = cairo.LinearGradient(0, 0, 0, 300)
    g.add_color_stop_rgb(0, *hexc('#4f7f66')[:3]); g.add_color_stop_rgb(1, *hexc('#2d6a4f')[:3]); ctx.set_source(g); ctx.fill()
    waterfall(ctx, t, 110, 170, 0, 230, 0.4)
    for k, (x, y, r_) in enumerate(((20, 120, 40), (280, 100, 45), (60, 200, 35), (250, 190, 40))): circle(ctx, x, y, r_, hexc(['#40916c', '#1b4332'][k % 2]))
    rrect(ctx, -5, 225, 310, 10, 4); ctx.set_source_rgba(*hexc('#a0693f')); ctx.fill()

def polaroid(ctx, kind, a, t, cx=720, cy=800, rot=0.05):
    if a <= 0: return
    ctx.save(); ctx.translate(cx, cy + (1 - a) * 60); ctx.rotate(rot * a); s = 0.6 + 0.4 * a; ctx.scale(s, s)
    ctx.push_group()
    rrect(ctx, -170, -190, 340, 400, 10); ctx.set_source_rgba(0, 0, 0, 0.25); ctx.fill()
    rrect(ctx, -176, -200, 340, 400, 10); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    ctx.save(); ctx.translate(-156, -180); ctx.rectangle(0, 0, 300, 300); ctx.clip()
    mini_bg(ctx, t)
    if kind == "bird":
        cockatoo(ctx, 120, 210, 2.6, t, 0, face=-1)
    else:
        wren(ctx, 95, 340, 0.36, t, "wave" if kind == "good" else "point", expr="happy", hand=(120, -280))
        if kind == "blur":
            for k in range(7):
                ctx.push_group(); kid(ctx, 190 + k * 16, 345, 0.42, t, "shock", (-60, -230)); ctx.pop_group_to_source(); ctx.paint_with_alpha(0.24)
        elif kind == "shoes":
            for k, sx in enumerate((205, 245)):
                ctx.set_line_width(14); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgba(*hexc('#3d405b'))
                ctx.move_to(sx, 310); ctx.line_to(sx + 6 * k, 262); ctx.stroke()
                e4.ell(ctx, sx + 6 * k, 252, 16, 9, hexc('#f8f9fa'), 0.4 if k else -0.4)
        elif kind == "good":
            kid(ctx, 210, 345, 0.45, t, "smile", (-70, -240))
            cockatoo(ctx, 214, 175, 0.45, t, 0, face=-1)
    ctx.restore()
    label = {"blur": "#1  blur", "shoes": "#2  shoes", "bird": "#3  ???", "good": "#4  perfect"}[kind]
    txt(ctx, label, -6, 172, 34, hexc('#22223b'), bold=False)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    ctx.restore()

# ------------------------------------------------------------ characters
def leo(ctx, t, expr, x, hands=(-60, -230), gy=GY, hop=0.0):
    kid(ctx, x, gy - hop, LS, t, expr, hands)

def speed_lines(ctx, x, y, a):
    if a <= 0: return
    ctx.set_line_width(6); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(4):
        ctx.move_to(x + 40, y - 300 + k * 70); ctx.line_to(x + 140 + 20 * (k % 2), y - 300 + k * 70); ctx.set_source_rgba(1, 1, 1, 0.8 * a); ctx.stroke()

def run_x(t, t0, t1, xa=LX0, xb=LX1): return lerp(xa, xb, ramp(t, t0, t1))

def countdown(t, t0, t1, n0):
    """integer countdown from n0 to 1 between t0 and t1 (fast-forwarded)"""
    if t < t0 or t >= t1: return None
    return max(1, n0 - int((t - t0) / (t1 - t0) * n0))

# ------------------------------------------------------------ scenes
T_F0 = 1.9
def s0(ctx, t, d):
    lookout(ctx, t)
    wren(ctx, WX, GY, WS, t, "wave" if t < T_F0 + 0.4 else "point", expr="happy", hand=(150, -300))
    x = run_x(t, 0.6, 2.4)
    running = 0.6 < t < 2.4
    leo(ctx, t, "smug" if t < 0.6 else ("shock" if running else "flat"), x,
        hands=(-130, -280) if t < 0.6 else (-60 + 30 * math.sin(t * 30), -230), hop=abs(math.sin(t * 14)) * 30 if running else 0)
    speed_lines(ctx, x, GY, 1.0 if running else 0)
    post(ctx); phone(ctx, PX, PY)
    n = countdown(t, 0.5, T_F0, 10)
    if n: timer_bubble(ctx, n)
    flash(ctx, t, T_F0)
    polaroid(ctx, "blur", ramp(t, T_F0 + 0.15, T_F0 + 0.45), t)
    bubble_ml(ctx, 760, 1040, ["10-second timer.", "Easy."], 44, ramp(t, 0.1, 0.25) * (1 - ramp(t, 1.5, 1.6)), leo_head(LX0))
    bubble_ml(ctx, 330, 800, ["You look...", "fast."], 44, ramp(t, 2.7, 2.85), WREN_HEAD)
    header(ctx, ease(t / 0.2 + 1), "WATERFALL LOOKOUT", "Leo wants ONE photo of them both.", "10-second timer. GO!", 0.6, t, main_size=46)
    if t < T_F0: meter(ctx, "SELF-TIMER", "%ds" % (n or 10))
    else: meter(ctx, "PHOTO #1", "BLURRY", col=RED)
    wm(ctx)

T_TRIP = 1.05; T_F1 = 2.2
def s1(ctx, t, d):
    lookout(ctx, t)
    wren(ctx, WX, GY, WS, t, "point", expr="shock" if 1.1 < t < 2.0 else "happy", hand=(150, -300))
    # loose plank
    ctx.save(); ctx.translate(800, GY - 6); ctx.rotate(-0.18); rrect(ctx, -60, -10, 120, 20, 4); ctx.set_source_rgba(*hexc('#a8743f')); ctx.fill(); ctx.restore()
    if t < T_TRIP:
        x = run_x(t, 0.4, T_TRIP + 0.2, LX0, 760)
        run = t > 0.4
        leo(ctx, t, "smug" if not run else "shock", x, hands=(-130, -280) if not run else (-60 + 30 * math.sin(t * 34), -230), hop=abs(math.sin(t * 16)) * 30 if run else 0)
        speed_lines(ctx, x, GY, 1.0 if run else 0)
    else:
        k = clamp01((t - T_TRIP) / 0.45)
        fx = lerp(800, 760, k)
        ctx.save(); ctx.translate(fx, GY); ctx.rotate(-math.pi / 2 * ease(k)); ctx.translate(-fx, -GY)
        leo(ctx, t, "shock" if k < 1 else "flat", fx, hands=(-20, -420), gy=GY - 30 * math.sin(math.pi * k))
        ctx.restore()
        sfx(ctx, "THUD!", 520, 1520, pop(t, T_TRIP + 0.4, T_TRIP + 1.2), RED, 50, -0.12)
    post(ctx); phone(ctx, PX, PY)
    n = countdown(t, 0.3, T_F1, 10)
    if n: timer_bubble(ctx, n)
    flash(ctx, t, T_F1)
    polaroid(ctx, "shoes", ramp(t, T_F1 + 0.15, T_F1 + 0.45), t, rot=-0.05)
    bubble_ml(ctx, 760, 1400, ["Was I in it?"], 44, ramp(t, 2.9, 3.05), (560, 1640))
    bubble_ml(ctx, 300, 800, ["Your shoes", "were, love."], 42, ramp(t, 3.45, 3.6), WREN_HEAD)
    header(ctx, ease(t / 0.2), "PLAN A: RUN FASTER", "Same timer. Full sprint.", "One loose plank.", 0.9, t, main_size=52)
    if t < T_F1: meter(ctx, "SELF-TIMER", "%ds" % (n or 10))
    else: meter(ctx, "PHOTO #2", "SHOES ONLY", col=RED)
    wm(ctx)

T_BIRD = 1.7; T_LAND = 2.3; T_F2 = 3.0
def bird_path(t):
    k = clamp01((t - T_BIRD) / (T_LAND - T_BIRD))
    x = lerp(1180, PX + 10, ease(k)); y = lerp(820, PY - 96, ease(k)) - 120 * math.sin(math.pi * k)
    return x, y, k
def s2(ctx, t, d):
    lookout(ctx, t)
    wren(ctx, WX, GY, WS, t, "point", expr="shock" if t > T_LAND else "happy", hand=(150, -300))
    x = run_x(t, 0.5, 1.5)
    walking = 0.5 < t < 1.5
    posing = t >= 1.5
    leo(ctx, t, "smug" if not (t > T_LAND) else "flat", x,
        hands=(-130, -280) if t < 0.5 else ((-10, -440) if posing else (-40, -220)), hop=abs(math.sin(t * 8)) * 10 if walking else 0)
    post(ctx); phone(ctx, PX, PY)
    n = countdown(t, 0.25, T_F2, 30)
    if n and t < T_LAND - 0.1: timer_bubble(ctx, n)
    elif n: timer_bubble(ctx, n, x=PX + 110, y=PY - 300)
    if t > T_BIRD:
        bx, by, k = bird_path(t)
        lean = 0.0 if k < 1 else -0.25 - 0.08 * math.sin(t * 9)
        ctx.save(); ctx.translate(bx, by); ctx.rotate(lean); ctx.translate(-bx, -by)
        cockatoo(ctx, bx, by, 0.9, t, abs(math.sin(t * 22)) if k < 1 else 0, face=-1); ctx.restore()
    flash(ctx, t, T_F2)
    polaroid(ctx, "bird", ramp(t, T_F2 + 0.15, T_F2 + 0.45), t)
    bubble_ml(ctx, 760, 1080, ["30 seconds.", "Plenty."], 44, ramp(t, 0.3, 0.45) * (1 - ramp(t, 1.4, 1.5)), leo_head(LX0))
    bubble_ml(ctx, 720, 1090, ["Who invited", "HIM?!"], 44, ramp(t, 2.4, 2.55) * (1 - ramp(t, 3.35, 3.45)), leo_head(LX1))
    bubble_ml(ctx, 300, 800, ["Ooh, he's", "photogenic."], 42, ramp(t, 3.55, 3.7), WREN_HEAD)
    header(ctx, ease(t / 0.2), "PLAN B: 30-SECOND TIMER", "Calm walk. Perfect pose.", "Then a guest lands.", 1.8, t, main_size=52)
    if t < T_F2: meter(ctx, "SELF-TIMER", "%ds" % (n or 30))
    else: meter(ctx, "PHOTO #3", "COCKATOO", col=RED)
    wm(ctx)

T_F3 = 1.8
def s3(ctx, t, d):
    lookout(ctx, t)
    up = ramp(t, 0.2, 0.7) * (1 - ramp(t, 2.3, 2.6))
    hand = (lerp(150, 200, up), lerp(-300, -660, up))
    wren(ctx, WX, GY, WS, t, "point", expr="happy", hand=hand)
    hx, hy = WX + hand[0] * WS, GY + hand[1] * WS
    # phone travels from the post to Wren's hand
    if t > 0.25: phone(ctx, hx + 4, hy - 30, -0.15, 1.1, lens_side=1)
    else: phone(ctx, PX, PY)
    lx = LX1
    leo(ctx, t, "flat" if t < T_F3 + 0.4 else ("shock" if t < 2.8 else "smile"), lx, hands=(-40, -220) if t < T_F3 + 0.4 else (-10, -440))
    # cockatoo hops from post onto Leo's cap
    k = ramp(t, 0.1, 0.6)
    bx = lerp(PX + 10, lx + 10, k); by = lerp(PY - 96, GY - 375 * LS - 70, k) - 160 * math.sin(math.pi * k)
    cockatoo(ctx, bx, by, 0.75, t, abs(math.sin(t * 22)) if 0.1 < t < 0.6 else 0, face=-1)
    post(ctx)
    if t > T_F3:
        burst(ctx, hx + 4, hy - 60, 1 - clamp01((t - T_F3) / 0.35), 110)
        sfx(ctx, "click!", hx + 120, hy - 100, pop(t, T_F3, T_F3 + 0.8), '#2a9d8f', 42, 0.08)
    flash(ctx, t, T_F3)
    polaroid(ctx, "good", ramp(t, T_F3 + 0.15, T_F3 + 0.45), t, rot=-0.04)
    bubble_ml(ctx, 300, 800, ["Flip it round,", "love."], 42, ramp(t, 0.6, 0.75) * (1 - ramp(t, 1.7, 1.8)), WREN_HEAD)
    bubble_ml(ctx, 760, 1110, ["There's a FRONT", "camera?!"], 44, ramp(t, 2.55, 2.7), (lx - 40, GY - 470 * LS))
    header(ctx, ease(t / 0.2), "WREN STEPS IN", "Takes the phone. Flips it round.", "One tap. Selfie.", 1.2, t, main_size=46)
    meter(ctx, "PHOTO #4", "PERFECT" if t > T_F3 else "...", col=LGREEN); wm(ctx)

def s4(ctx, t, d):
    mv.vgrad(ctx, '#fff3e0', '#ffd6a5')
    pp = ease(t / 0.4)
    wren(ctx, 540, 1640, 1.0 * (0.92 + 0.08 * pp), t, "wave")
    cockatoo(ctx, 860, 1500, 1.1, t, 0.3 + 0.3 * math.sin(t * 6), face=-1)
    phone(ctx, 200, 1560, -0.25 + 0.05 * math.sin(t * 3), 1.6)
    a = ease(t / 0.3)
    ctext(ctx, "Wren: “Flip it round, love.”", 205 - (1 - a) * 20, 60, hexc('#22223b', a), maxw=1000)
    ctext(ctx, "Leo: “There's a FRONT camera?!”", 290, 54, hexc(RED, ease((t - 0.5) / 0.3)), maxw=1000)
    a2 = ease((t - 1.0) / 0.3)
    mv.font(ctx, 54); s_ = "@wrentrips"; e = ctx.text_extents(s_)
    rrect(ctx, (W - e.x_advance) / 2 - 40, 400, e.x_advance + 80, 100, 50); ctx.set_source_rgba(*hexc(RED, a2)); ctx.fill()
    ctx.move_to((W - e.x_advance) / 2, 468); ctx.set_source_rgba(1, 1, 1, a2); ctx.show_text(s_)
    ctext(ctx, "Follow for more Leo & Wren", 560, 44, hexc('#5c2a1e', ease((t - 1.4) / 0.3)), bold=False)
    ctext(ctx, "Who takes your family photos? Comment below", 625, 38, hexc('#5c2a1e', ease((t - 1.8) / 0.3)), bold=False, maxw=1000)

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
        picks = [(s0, 0.0), (s0, 1.2), (s0, 3.0), (s1, 0.8), (s1, 1.6), (s1, 3.0), (s1, 4.0), (s2, 1.0), (s2, 2.5), (s2, 4.0), (s3, 1.0), (s3, 2.0), (s3, 3.4), (s4, 2.6)]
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

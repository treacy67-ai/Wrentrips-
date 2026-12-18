"""ep53 - Packing night, 11:58 PM, flight at 6 AM: Leo packs 'just the essentials' (and a toaster). The lid won't close: 147% full. Plan A: jump on it: zip 94%... BOING, the case spits him out and socks rain down. Plan B: six straps (incl. a belt, a scarf and Dad's tie): the case starts breathing... SNAP. Wren tips it all out, rolls every item into a tight little roll, and the lid shuts with one finger: CLICK. 40% space left. 'Roll, don't fold, love.' 'Do mine for the way home!'"""
import cairo, math, random, subprocess, os, sys
import make_video as mv
from make_video import W, H, hexc, circle, rrect, ctext, ease, wren
import ep4 as e4
from ep5 import kid
from ep7 import wm, header
from ep9 import bubble_ml, burst

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep53"))
os.makedirs(OUT, exist_ok=True)
RED = '#e63946'; YEL = '#ffd166'; LGREEN = '#8be9a8'; NAVY = '#22223b'
CASE = '#2a9d8f'; CASE2 = '#1f7a70'; CASE3 = '#45b8a9'
CLOTH = ['#ffd166', '#e63946', '#4361ee', '#f4a261', '#9b5de5', '#06d6a0', '#ff8fab', '#3a86ff', '#f8f9fa', '#8d99ae']
def clamp01(x): return max(0.0, min(1.0, x))
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return ease(clamp01((t - a) / (b - a)))
def pop(t, t0, t1): return ramp(t, t0, t0 + 0.12) * (1 - ramp(t, t1 - 0.1, t1))

GY = 1700
WX, WS = 400, 0.95
LX, LS = 990, 0.9
CUP = (110, -200)
# suitcase geometry (3/4 view): back edge (hinge) and front edge of the opening
BK = (600, 900, 1505); FR = (580, 880, 1560); BOT = 1700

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

# ------------------------------------------------------------ bedroom set
def bedroom(ctx, t, clock="11:58"):
    mv.vgrad(ctx, '#c9d3f2', '#aebde8')
    ctx.set_line_width(3); ctx.set_source_rgba(1, 1, 1, 0.18)               # wallpaper stripes
    for x in range(-20, W + 40, 64): ctx.move_to(x, 600); ctx.line_to(x, 1420); ctx.stroke()
    # night window
    wx0, wy0, ww, wh = 620, 640, 380, 330
    g = cairo.LinearGradient(0, wy0, 0, wy0 + wh); g.add_color_stop_rgb(0, *hexc('#14183a')[:3]); g.add_color_stop_rgb(1, *hexc('#2d3570')[:3])
    rrect(ctx, wx0, wy0, ww, wh, 18); ctx.set_source(g); ctx.fill()
    r = random.Random(11)
    for k in range(14):
        sx, sy = wx0 + r.uniform(20, ww - 20), wy0 + r.uniform(20, wh - 60)
        tw = 0.5 + 0.5 * math.sin(t * 3 + k * 1.7); circle(ctx, sx, sy, 3 + 2 * tw, (1, 1, 0.85, 0.5 + 0.5 * tw))
    circle(ctx, 920, 720, 44, hexc('#fff3b0')); circle(ctx, 942, 706, 40, hexc('#1a1f48'))            # crescent moon
    for bx, bw, bh in ((630, 70, 90), (700, 60, 140), (760, 80, 70), (840, 60, 120), (900, 90, 80)):
        ctx.rectangle(bx, wy0 + wh - bh, bw, bh); ctx.set_source_rgba(*hexc('#0e1130')); ctx.fill()
        for j in range(int(bh / 34)):
            if (j + bx) % 3: ctx.rectangle(bx + 14, wy0 + wh - bh + 14 + j * 34, 14, 12); ctx.set_source_rgba(*hexc('#ffd166', 0.8)); ctx.fill()
    ctx.set_line_width(12); ctx.set_source_rgba(1, 1, 1, 1); rrect(ctx, wx0, wy0, ww, wh, 18); ctx.stroke()
    ctx.move_to(wx0 + ww / 2, wy0); ctx.line_to(wx0 + ww / 2, wy0 + wh); ctx.stroke()
    for cx_, sg in ((wx0 - 10, -1), (wx0 + ww + 10, 1)):                     # curtains
        ctx.move_to(cx_, wy0 - 30); ctx.curve_to(cx_ + sg * 20, wy0 + 120, cx_ - sg * 30, wy0 + 260, cx_ + sg * 40, wy0 + wh + 40)
        ctx.line_to(cx_ + sg * 90, wy0 + wh + 40); ctx.line_to(cx_ + sg * 90, wy0 - 30); ctx.close_path(); ctx.set_source_rgba(*hexc('#f4a261')); ctx.fill()
    rrect(ctx, wx0 - 110, wy0 - 44, ww + 220, 18, 9); ctx.set_source_rgba(*hexc('#8a5a3b')); ctx.fill()
    # rocket poster
    ctx.save(); ctx.translate(250, 780); ctx.rotate(-0.04)
    rrect(ctx, -110, -130, 220, 270, 10); ctx.set_source_rgba(*hexc('#ffe8cc')); ctx.fill()
    ctx.move_to(0, -95); ctx.curve_to(40, -50, 40, 30, 28, 60); ctx.line_to(-28, 60); ctx.curve_to(-40, 30, -40, -50, 0, -95); ctx.close_path(); ctx.set_source_rgba(*hexc(RED)); ctx.fill()
    circle(ctx, 0, -20, 16, hexc('#8ecae6'))
    for sg in (-1, 1): ctx.move_to(sg * 28, 20); ctx.line_to(sg * 56, 70); ctx.line_to(sg * 28, 60); ctx.close_path(); ctx.set_source_rgba(*hexc('#3a4fb8')); ctx.fill()
    fl = 1 + 0.2 * math.sin(t * 20)
    ctx.move_to(-18, 62); ctx.line_to(0, 62 + 50 * fl); ctx.line_to(18, 62); ctx.close_path(); ctx.set_source_rgba(*hexc('#ffb703')); ctx.fill()
    ctx.restore()
    # wall clock (digital)
    rrect(ctx, 400, 670, 170, 74, 14); ctx.set_source_rgba(*hexc('#1a1c2e')); ctx.fill()
    txt(ctx, clock, 485, 723, 40, hexc('#ff5d5d'))
    # bed (left, behind Wren)
    rrect(ctx, -40, 1020, 300, 260, 30); ctx.set_source_rgba(*hexc('#8a5a3b')); ctx.fill()                 # headboard
    rrect(ctx, -40, 1230, 520, 190, 24); ctx.set_source_rgba(*hexc('#f1faee')); ctx.fill()                  # mattress
    rrect(ctx, -40, 1260, 530, 160, 30); ctx.set_source_rgba(*hexc('#4361ee')); ctx.fill()                  # duvet
    for k in range(5): circle(ctx, 40 + k * 100, 1330, 14, hexc('#ffd166', 0.8))
    e4.ell(ctx, 90, 1220, 90, 36, (1, 1, 1, 1))                                                             # pillow
    # floor + rug
    ctx.rectangle(0, 1420, W, H - 1420); ctx.set_source_rgba(*hexc('#c99a6b')); ctx.fill()
    for k in range(9): ctx.rectangle(k * 130 - 10, 1420, 5, H - 1420); ctx.set_source_rgba(*hexc('#b5865a')); ctx.fill()
    e4.ell(ctx, 700, 1720, 420, 90, hexc('#e9c46a')); e4.ell(ctx, 700, 1720, 360, 70, hexc('#f4d58d'))

# ------------------------------------------------------------ props
def sock(ctx, x, y, ang, col, s=1.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_width(26); ctx.set_source_rgba(*hexc(col))
    ctx.move_to(0, -40); ctx.line_to(0, 10); ctx.line_to(30, 22); ctx.stroke()
    ctx.set_line_width(28); ctx.set_source_rgba(1, 1, 1, 1); ctx.move_to(0, -46); ctx.line_to(0, -36); ctx.stroke()
    ctx.restore()

def toaster(ctx, x, y, ang=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    rrect(ctx, -50, -40, 100, 72, 20); ctx.set_source_rgba(*hexc('#cfd6de')); ctx.fill()
    for dx in (-20, 20): rrect(ctx, dx - 9, -46, 18, 12, 4); ctx.set_source_rgba(*hexc('#6c757d')); ctx.fill()
    rrect(ctx, -6, -70, 12 + 40, 30, 6); ctx.set_source_rgba(*hexc('#e9b96e')); ctx.fill()                 # toast popping out
    circle(ctx, -32, 10, 6, hexc('#495057')); ctx.set_source_rgba(1, 1, 1, 0.6); rrect(ctx, -40, -30, 30, 8, 4); ctx.fill()
    ctx.restore()

def lid_edge(theta):
    """offset of the free (front) edge of the lid from the hinge, theta in degrees (90 = straight up, 0 = shut)"""
    th = math.radians(theta)
    return (-20 * math.cos(th), 55 * math.cos(th) - 300 * math.sin(th))

def case_base(ctx, bulge=0.0):
    x0, x1, yb = BK; f0, f1, yf = FR
    # top opening (interior)
    ctx.move_to(x0, yb); ctx.line_to(x1, yb); ctx.line_to(f1, yf); ctx.line_to(f0, yf); ctx.close_path(); ctx.set_source_rgba(*hexc('#0f4c45')); ctx.fill()
    # right side face
    ctx.move_to(f1, yf); ctx.line_to(x1, yb); ctx.line_to(x1, BOT - 55); ctx.line_to(f1, BOT); ctx.close_path(); ctx.set_source_rgba(*hexc(CASE2)); ctx.fill()

def case_front(ctx, bulge=0.0):
    f0, f1, yf = FR
    b = 26 * bulge
    ctx.move_to(f0, yf); ctx.line_to(f1, yf); ctx.curve_to(f1 + b, yf + 40, f1 + b, BOT - 40, f1, BOT)
    ctx.line_to(f0, BOT); ctx.curve_to(f0 - b, BOT - 40, f0 - b, yf + 40, f0, yf); ctx.close_path(); ctx.set_source_rgba(*hexc(CASE)); ctx.fill()
    ctx.set_line_width(4); ctx.set_source_rgba(*hexc(CASE2))
    for k in range(1, 5): xx = f0 + k * (f1 - f0) / 5; ctx.move_to(xx, yf + 18); ctx.line_to(xx, BOT - 12); ctx.stroke()
    rrect(ctx, (f0 + f1) / 2 - 50, yf + 50, 100, 22, 11); ctx.set_source_rgba(*hexc('#264653')); ctx.fill()       # handle
    # luggage tag
    ctx.set_line_width(3); ctx.set_source_rgba(*hexc('#264653')); ctx.move_to(f0 + 70, yf + 60); ctx.line_to(f0 + 56, yf + 96); ctx.stroke()
    ctx.save(); ctx.translate(f0 + 50, yf + 108); ctx.rotate(0.15); rrect(ctx, -26, -14, 52, 34, 6); ctx.set_source_rgba(*hexc(YEL)); ctx.fill(); ctx.restore()
    for xx in (f0 + 30, f1 - 30): e4.ell(ctx, xx, BOT + 4, 16, 8, hexc('#1a1c2e'))                  # wheels

def case_lid(ctx, theta, shake=0.0):
    x0, x1, yb = BK
    dx, dy = lid_edge(theta); dy += shake
    ctx.move_to(x0, yb); ctx.line_to(x1, yb); ctx.line_to(x1 + dx, yb + dy); ctx.line_to(x0 + dx, yb + dy); ctx.close_path()
    ctx.set_source_rgba(*hexc(CASE3 if theta < 60 else CASE)); ctx.fill_preserve(); ctx.set_line_width(5); ctx.set_source_rgba(*hexc(CASE2)); ctx.stroke()
    # lid thickness strip at the free edge
    ctx.move_to(x0 + dx, yb + dy); ctx.line_to(x1 + dx, yb + dy); ctx.line_to(x1 + dx, yb + dy + 16); ctx.line_to(x0 + dx, yb + dy + 16); ctx.close_path()
    ctx.set_source_rgba(*hexc(CASE2)); ctx.fill()
    return yb + dy

def lid_y(theta): return BK[2] + lid_edge(theta)[1]

def pile(ctx, top, t, seed=4, extra=0.0, toast=True):
    """heap of clothes rising from the opening up to y=top"""
    r = random.Random(seed)
    f0, f1, yf = FR
    n = 22
    for i in range(n):
        f = i / (n - 1)
        y = lerp(yf + 10, top + 30, f) + r.uniform(-14, 14)
        half = lerp(150, 70, f ** 1.3) + r.uniform(-20, 20) + extra * 20
        cx = 735 + r.uniform(-30, 30) + 3 * math.sin(t * 4 + i)
        ctx.save(); ctx.translate(cx, y); ctx.rotate(r.uniform(-0.25, 0.25))
        rrect(ctx, -half, -22, 2 * half, 44, 20); ctx.set_source_rgba(*hexc(CLOTH[i % len(CLOTH)])); ctx.fill()
        ctx.set_line_width(3); ctx.set_source_rgba(0, 0, 0, 0.12); ctx.move_to(-half + 20, 0); ctx.line_to(half - 20, 4); ctx.stroke()
        ctx.restore()
    if toast: toaster(ctx, 800, lerp(yf, top, 0.55), 0.35)
    # dangling sleeves over the front
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(30)
    for k, (sx, col, L) in enumerate(((620, '#e63946', 90), (700, '#ffd166', 60), (845, '#4361ee', 110))):
        sw = 6 * math.sin(t * 3 + k)
        ctx.set_source_rgba(*hexc(col)); ctx.move_to(sx, yf - 6); ctx.curve_to(sx - 10, yf + 30, sx + sw, yf + L - 20, sx + sw, yf + L); ctx.stroke()
    sock(ctx, 885, yf + 40, -0.4, '#9b5de5', 0.9)

def roll(ctx, x, y, rad, col):
    circle(ctx, x, y, rad, hexc(col))
    ctx.set_line_width(3.5); ctx.set_source_rgba(0, 0, 0, 0.22)
    ctx.move_to(x, y)
    for k in range(1, 30):
        a = k * 0.45; rr = rad * 0.85 * k / 29; ctx.line_to(x + math.cos(a) * rr, y + math.sin(a) * rr)
    ctx.stroke()

def strap(ctx, x, top, col, w=22, a=1.0):
    ctx.set_source_rgba(*hexc(col, a)); ctx.rectangle(x - w / 2, top, w, BOT - top); ctx.fill()

def leo(ctx, t, expr, hands=(-150, -200), x=LX, gy=GY, s=LS):
    kid(ctx, x, gy, s, t, expr, hands)
    return x + hands[0] * s, gy + hands[1] * s

def wren_cup(ctx, t, expr="happy"):
    wren(ctx, WX, GY, WS, t, "point", expr=expr, hand=CUP)
    bob = math.sin(t * 2 * math.pi * 1.1) * 5
    cx, cy = WX + CUP[0] * WS + 6, GY + (CUP[1] + bob) * WS
    rrect(ctx, cx - 28, cy - 48, 56, 48, 12); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill(); e4.ell(ctx, cx, cy + 4, 46, 8, (1, 1, 1, 1))
    if int(t * 4) % 2 == 0: pass
    for k in range(2):
        ph = (t * 0.7 + k / 2) % 1; ctx.set_line_width(4); ctx.set_source_rgba(1, 1, 1, 0.7 * math.sin(math.pi * ph))
        sx = cx - 8 + k * 16; ctx.move_to(sx, cy - 56 - ph * 50); ctx.curve_to(sx + 10, cy - 66 - ph * 50, sx - 10, cy - 80 - ph * 50, sx, cy - 92 - ph * 50); ctx.stroke()

WREN_HEAD = (WX - 20, GY - 640 * WS)
def leo_head(x=LX, gy=GY): return (x - 10, gy - 375 * LS)

# ------------------------------------------------------------ scenes
T_SPRING = 1.7
def s0(ctx, t, d):
    bedroom(ctx, t, "11:58")
    wren_cup(ctx, t, "shock" if t > 2.3 else "happy")
    push = ramp(t, 0.4, 1.5)
    spring = ramp(t, T_SPRING, T_SPRING + 0.15)
    theta = lerp(lerp(62, 30, push), 70, spring) + (3 * math.sin(t * 40) if 1.0 < t < T_SPRING else 0)
    top = lid_y(theta)
    case_base(ctx)
    case_lid(ctx, theta)
    pile(ctx, top + 8, t, extra=spring)
    case_front(ctx, 0.4 + 0.6 * spring)
    ex = BK[1] + lid_edge(theta)[0]
    leo(ctx, t, "flat" if t < T_SPRING else "shock", hands=((ex - 10 - LX) / LS, (top - GY) / LS))
    burst(ctx, 735, top - 20, 1 - clamp01((t - T_SPRING) / 0.35) if t > T_SPRING else 0, 120)
    sfx(ctx, "BOING!", 600, 990, pop(t, T_SPRING, T_SPRING + 0.8), RED, 46, -0.12)
    bubble_ml(ctx, 790, 790, ["Just the", "essentials."], 46, ramp(t, 0.25, 0.4) * (1 - ramp(t, 2.0, 2.1)), leo_head())
    bubble_ml(ctx, 330, 800, ["Is that", "a toaster?"], 44, ramp(t, 2.3, 2.45), WREN_HEAD)
    header(ctx, ease(t / 0.2 + 1), "PACKING NIGHT, FLIGHT AT 6 AM", "Leo packs “just the essentials”.", "The lid won't close.", 0.9, t, main_size=48)
    meter(ctx, "SUITCASE", "%d%% FULL" % int(lerp(100, 147, ramp(t, 0.2, T_SPRING + 0.2))), col=YEL if t < T_SPRING else RED); wm(ctx)

JUMPS = [0.3, 0.9, 1.5, 2.1]; T_BOING = 2.85
def s1(ctx, t, d):
    bedroom(ctx, t, "12:21")
    wren_cup(ctx, t, "shock" if t > T_BOING else "happy")
    landed = sum(1 for j in JUMPS if t > j + 0.3)
    theta = lerp(40, 6, landed / 4) if t < T_BOING else lerp(6, 78, ramp(t, T_BOING, T_BOING + 0.15))
    if t < T_BOING:
        ph = [(t - j) / 0.6 for j in JUMPS if 0 <= t - j < 0.6]
        hop = 120 * math.sin(math.pi * ph[0]) if ph else 0
        squash = 4 * math.sin(t * 50) if any(0 <= t - j - 0.3 < 0.12 for j in JUMPS) else 0
    case_base(ctx)
    top = lid_y(theta)
    case_lid(ctx, theta, squash if t < T_BOING else 0)
    pile(ctx, top + 8, t, seed=4, extra=ramp(t, T_BOING, T_BOING + 0.2))
    case_front(ctx, 0.5 + 0.1 * landed)
    # zip line along the front edge
    zp = 0.94 * ramp(t, 0.3, 2.6) if t < T_BOING else 0
    if zp > 0 and t < T_BOING:
        f0, f1, yf = FR; ctx.set_line_width(6); ctx.set_source_rgba(*hexc(YEL)); ctx.move_to(f0, top + 18); ctx.line_to(f0 + (f1 - f0) * zp, top + 18); ctx.stroke()
        circle(ctx, f0 + (f1 - f0) * zp, top + 18, 10, hexc('#ffb703'))
    # socks rain after the boing
    if t > T_BOING:
        r = random.Random(9)
        for i in range(9):
            age = t - T_BOING - i * 0.03
            if age <= 0: continue
            vx, vy = r.uniform(-500, 500), r.uniform(-1500, -1100)
            x = 735 + vx * age; y = top + vy * age + 0.5 * 2600 * age * age
            if y > GY - 10 - (i % 3) * 20: y = GY - 10 - (i % 3) * 20; x = 735 + vx * (age if age < 1.2 else 1.2) * 0.9
            sock(ctx, x, y, age * 8 * (1 if i % 2 else -1) if y < GY - 40 else 1.4, CLOTH[i % len(CLOTH)], 0.9)
    # Leo: on the lid, then launched
    if t < T_BOING:
        lx, lg = 745, top + 40 - hop
        leo(ctx, t, "smug" if landed < 4 else "flat", hands=(-70, -330), x=lx, gy=lg)
    else:
        k = clamp01((t - T_BOING) / 0.6)
        lx = lerp(745, LX, k); lg = lerp(top + 40, GY, k) - 520 * math.sin(math.pi * k)
        ctx.save(); ctx.translate(lx, lg - 150); ctx.rotate(2 * math.pi * k); ctx.translate(-lx, -(lg - 150))
        leo(ctx, t, "shock", hands=(-90, -330), x=lx, gy=lg); ctx.restore()
    sfx(ctx, "BOING!!", 600, 990, pop(t, T_BOING, T_BOING + 0.9), RED, 56, -0.12)
    bubble_ml(ctx, 760, 760, ["Almost...", "almost..."], 46, ramp(t, 0.6, 0.75) * (1 - ramp(t, 2.6, 2.7)), (745, 1080))
    bubble_ml(ctx, 760, 1040, ["It spat", "me out!"], 46, ramp(t, 3.55, 3.7), leo_head())
    header(ctx, ease(t / 0.2), "PLAN A: JUMP ON IT", "Four bounces. Zip at 94%...", "...and it fights back.", 2.0, t, main_size=50)
    meter(ctx, "ZIP CLOSED", ("%d%%" % int(100 * zp)) if t < T_BOING else "0%", col=YEL if t < T_BOING else RED); wm(ctx)

STRAPS = [(615, '#e63946', 'STRAP'), (675, '#264653', 'BELT'), (735, '#ffd166', 'SCARF'), (790, '#9b5de5', "DAD'S TIE"), (845, '#ff8fab', 'GOWN CORD'), (705, '#f8f9fa', 'TAPE')]
T_SNAP = 3.0
def s2(ctx, t, d):
    bedroom(ctx, t, "12:47")
    wren_cup(ctx, t, "shock" if t > T_SNAP else "happy")
    n = sum(1 for k in range(6) if t > 0.3 + k * 0.32)
    breathe = 0.5 + 0.5 * math.sin(t * 7) if 2.2 < t < T_SNAP else 0
    theta = lerp(40, 10, n / 6) + 3 * breathe if t < T_SNAP else lerp(8, 80, ramp(t, T_SNAP, T_SNAP + 0.15))
    case_base(ctx)
    top = lid_y(theta)
    case_lid(ctx, theta)
    pile(ctx, top + 8, t, seed=4, extra=1.0 if t > T_SNAP else 0)
    case_front(ctx, 0.6 + 0.6 * breathe + (0 if t < T_SNAP else 0.4))
    if t < T_SNAP:
        for k in range(n):
            x, col, _ = STRAPS[k]
            w = 44 if col == '#f8f9fa' else (18 if col == '#9b5de5' else 24)
            strap(ctx, x, top - 4, col, w, 0.95)
        if n >= 2: rrect(ctx, 663, 1620, 24, 30, 4); ctx.set_source_rgba(*hexc('#c9a227')); ctx.fill()      # belt buckle
    else:
        r = random.Random(5)
        for k in range(6):
            age = t - T_SNAP; x0, col, _ = STRAPS[k]
            ang = r.uniform(-2.5, -0.6); sp = r.uniform(700, 1100)
            x = x0 + math.cos(ang) * sp * age; y = top + 60 + math.sin(ang) * sp * age + 1300 * age * age
            ctx.save(); ctx.translate(x, y); ctx.rotate(age * 10 + k); ctx.set_line_width(16); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgba(*hexc(col))
            ctx.move_to(-60, 0); ctx.curve_to(-20, -30, 20, 30, 60, 0); ctx.stroke(); ctx.restore()
    # sock lands on Leo's head
    hx, hy = leo_head()
    if t > T_SNAP:
        k = clamp01((t - T_SNAP) / 0.45)
        sx = lerp(735, hx + 10, k); sy = lerp(top, hy - 70, k) - 320 * math.sin(math.pi * k)
    lab = STRAPS[n - 1][2] if 0 < n and t < T_SNAP else ""
    pulling = 0.3 < t < 0.3 + 6 * 0.32
    leo(ctx, t, "smug" if t < T_SNAP else "flat", hands=(-150 + (12 * math.sin(t * 20) if pulling else 0), -170))
    if t > T_SNAP: sock(ctx, sx, sy, 1.5 + (1 - k) * 6, '#06d6a0', 1.0)
    if lab: sfx(ctx, "+ " + lab, 735, 1360, 1.0, NAVY, 34, -0.06)
    if 2.2 < t < T_SNAP: sfx(ctx, "*creak*", 880, 1300, 1.0, '#8d99ae', 34, 0.1)
    sfx(ctx, "SNAP!", 720, 980, pop(t, T_SNAP, T_SNAP + 0.8), RED, 58, -0.1)
    bubble_ml(ctx, 760, 790, ["Nothing's getting", "out of THAT."], 42, ramp(t, 0.5, 0.65) * (1 - ramp(t, 2.6, 2.7)), (hx, hy - 60))
    bubble_ml(ctx, 760, 1010, ["Okay.", "It won."], 46, ramp(t, 3.6, 3.75), (hx, hy - 60))
    header(ctx, ease(t / 0.2), "PLAN B: STRAPS", "Six straps. And Dad's tie.", "The suitcase starts breathing.", 1.9, t, main_size=54)
    meter(ctx, "STRAPS HOLDING", "%d" % n if t < T_SNAP else "0", col=YEL if t < T_SNAP else RED); wm(ctx)

N_ROLLS = 14
def roll_slots():
    """positions of tidy rolls inside the opening (perspective rows), filling ~60%"""
    out = []
    f0, f1, yf = FR; x0, x1, yb = BK
    for row in range(2):
        for c in range(7):
            if len(out) >= N_ROLLS: break
            fr = 0.62 - row * 0.44                 # depth (0 back .. 1 front)
            xa = lerp(x0, f0, fr); xb = lerp(x1, f1, fr) - 120
            out.append((lerp(xa + 24, xb - 4, c / 6), lerp(yb, yf, fr) - 2, 22))
    return out

T_CLOSE = 2.0
def s3(ctx, t, d):
    bedroom(ctx, t, "12:49")
    hand = (175 + 10 * math.sin(t * 18) if t < 1.6 else 175, -300) if t < T_CLOSE - 0.2 else (190, -230)
    wren(ctx, WX, GY, WS, t, "point", expr="happy", hand=hand)
    hx, hy = WX + hand[0] * WS, GY + hand[1] * WS
    theta = 88 if t < T_CLOSE else lerp(88, 0, ramp(t, T_CLOSE, T_CLOSE + 0.3))
    case_base(ctx)
    slots = roll_slots(); r = random.Random(3)
    lid_first = theta > 40
    if not lid_first: case_lid_drawn = False
    if lid_first: case_lid(ctx, theta)
    for i, (sx, sy, rad) in enumerate(slots):
        t0 = 0.25 + i * 0.09; k = clamp01((t - t0) / 0.3)
        if k <= 0: continue
        col = CLOTH[i % len(CLOTH)]
        if k < 1:
            x = lerp(hx, sx, k); y = lerp(hy, sy, k) - 200 * math.sin(math.pi * k)
            roll(ctx, x, y, rad * 1.2, col)
        else:
            roll(ctx, sx, sy, rad, col)
    if theta <= 0.01: pass
    case_front(ctx, 0.0)
    if not lid_first: case_lid(ctx, theta)
    if t > T_CLOSE + 0.3:
        burst(ctx, 880, 1540, 1 - clamp01((t - T_CLOSE - 0.3) / 0.35), 120)
        sfx(ctx, "click.", 690, 1420, pop(t, T_CLOSE + 0.3, T_CLOSE + 1.2), '#2a9d8f', 46, 0.08)
    leo(ctx, t, "flat" if t < T_CLOSE + 0.3 else "smug", hands=(-60, -170))
    bubble_ml(ctx, 330, 800, ["Roll, don't fold,", "love."], 42, ramp(t, 0.7, 0.85) * (1 - ramp(t, 2.5, 2.6)), WREN_HEAD)
    bubble_ml(ctx, 760, 1000, ["There's SPACE", "left?!"], 44, ramp(t, 2.6, 2.75), leo_head())
    header(ctx, ease(t / 0.2), "WREN STEPS IN", "Everything out. Every item rolled.", "One finger. Click.", 1.6, t, main_size=46)
    meter(ctx, "SPACE LEFT", "40%" if t > 1.6 else "...", col=LGREEN); wm(ctx)

def closed_case(ctx, x, y, s, t):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -110, -300, 220, 290, 30); ctx.set_source_rgba(*hexc(CASE)); ctx.fill()
    ctx.set_line_width(4); ctx.set_source_rgba(*hexc(CASE2))
    for k in range(1, 4): ctx.move_to(-110 + k * 55, -280); ctx.line_to(-110 + k * 55, -30); ctx.stroke()
    ctx.set_line_width(12); ctx.set_source_rgba(*hexc('#264653')); ctx.move_to(-40, -300); ctx.line_to(-40, -370); ctx.line_to(40, -370); ctx.line_to(40, -300); ctx.stroke()
    for xx in (-70, 70): e4.ell(ctx, xx, -4, 16, 8, hexc('#1a1c2e'))
    ctx.save(); ctx.translate(-60, -160); ctx.rotate(-0.2); rrect(ctx, -40, -24, 80, 48, 10); ctx.set_source_rgba(*hexc(YEL)); ctx.fill(); ctx.restore()
    circle(ctx, 50, -110, 28, hexc(RED)); circle(ctx, 50, -110, 18, hexc('#fff3e0'))
    ctx.restore()

def s4(ctx, t, d):
    mv.vgrad(ctx, '#fff3e0', '#ffd6a5')
    pp = ease(t / 0.4)
    wren(ctx, 540, 1640, 1.0 * (0.92 + 0.08 * pp), t, "wave")
    closed_case(ctx, 850, 1650, 0.9 + 0.03 * math.sin(t * 3), t)
    for i in range(3): roll(ctx, 150 + i * 70, 1620 - (i % 2) * 40, 30, CLOTH[i * 2])
    a = ease(t / 0.3)
    ctext(ctx, "Wren: “Roll, don't fold.”", 205 - (1 - a) * 20, 60, hexc('#22223b', a), maxw=1000)
    ctext(ctx, "Leo: “Do mine for the way home!”", 290, 54, hexc(RED, ease((t - 0.5) / 0.3)), maxw=1000)
    a2 = ease((t - 1.0) / 0.3)
    mv.font(ctx, 54); s_ = "@wrentrips"; e = ctx.text_extents(s_)
    rrect(ctx, (W - e.x_advance) / 2 - 40, 400, e.x_advance + 80, 100, 50); ctx.set_source_rgba(*hexc(RED, a2)); ctx.fill()
    ctx.move_to((W - e.x_advance) / 2, 468); ctx.set_source_rgba(1, 1, 1, a2); ctx.show_text(s_)
    ctext(ctx, "Follow for more Leo & Wren", 560, 44, hexc('#5c2a1e', ease((t - 1.4) / 0.3)), bold=False)
    ctext(ctx, "Team roll or team fold? Comment below", 625, 38, hexc('#5c2a1e', ease((t - 1.8) / 0.3)), bold=False, maxw=1000)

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
        picks = [(s0, 0.0), (s0, 1.2), (s0, 3.0), (s1, 1.0), (s1, 2.4), (s1, 3.2), (s1, 4.0), (s2, 1.5), (s2, 2.6), (s2, 3.9), (s3, 0.9), (s3, 1.8), (s3, 3.4), (s4, 2.6)]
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

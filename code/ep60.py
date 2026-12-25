"""ep60 - Christmas morning in the backyard: Leo unwraps a remote-control race car. 'BATTERIES NOT INCLUDED.' Every shop is shut. Plan A: raid the house: TV remote, the shed clock, the torch: 3 of 4. Plan B: steal from the dancing Santa: 4 of 4! VROOM... the car goes 40 cm and dies: every battery was flat. Wren opens her handbag: a 48-pack of AAs. 'I buy them in October, love.' 'You're the real Santa.'"""
import cairo, math, random, subprocess, os, sys
import make_video as mv
from make_video import W, H, hexc, circle, rrect, ctext, ease, wren
import ep4 as e4
from ep5 import kid
from ep7 import header
from ep9 import bubble_ml, burst

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep60"))
os.makedirs(OUT, exist_ok=True)
RED = '#e63946'; YEL = '#ffd166'; NAVY = '#22223b'; GREEN = '#2a9d8f'
def clamp01(x): return max(0.0, min(1.0, x))
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return ease(clamp01((t - a) / (b - a)))
def pop(t, t0, t1): return ramp(t, t0, t0 + 0.15) * (1 - ramp(t, t1 - 0.12, t1))
GY = 1700
WX, WS = 230, 1.05           # Wren
LX, LS = 840, 0.95           # Leo
LH = (-60, -200)             # Leo's hands (controller)
CTRL = (LX + LH[0] * LS, GY + LH[1] * LS)
TABLE = (420, 720, 1440)
REMOTE = (490, 1418); TORCH = (590, 1416); SANTA = (675, 1440); CLOCK = (915, 1110)
CARY = 1790

def meter(ctx, label, val, a=1.0, col=YEL):
    rrect(ctx, 90, 524, 900, 60, 30); ctx.set_source_rgba(*hexc('#10132b', 0.92 * a)); ctx.fill()
    mv.font(ctx, 26); ctx.move_to(122, 564); ctx.set_source_rgba(1, 1, 1, a); ctx.show_text(label)
    mv.font(ctx, 34); e = ctx.text_extents(val); ctx.move_to(960 - e.x_advance, 566); ctx.set_source_rgba(*hexc(col, a)); ctx.show_text(val)

def wm(ctx):                 # bottom-left, below everyone's feet and clear of the car's path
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

def teacup(ctx, x, y):
    rrect(ctx, x - 30, y - 50, 60, 50, 12); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill(); e4.ell(ctx, x, y + 4, 50, 9, (1, 1, 1, 1))
    ctx.set_line_width(7); ctx.set_source_rgba(1, 1, 1, 1); ctx.arc(x + 32, y - 28, 14, -1.3, 1.3); ctx.stroke()

def leo_face(ctx, x, gy, s, t, mood):
    """overlay a frown ('sad') or open mouth ('gasp') on Leo"""
    ctx.save(); ctx.translate(x, gy); ctx.scale(s, s); ctx.translate(0, math.sin(t * 2 * math.pi * 1.6) * 3)
    e4.ell(ctx, 0, -275, 24, 12, hexc('#c68642'))
    if mood == "gasp":
        e4.ell(ctx, 0, -276, 10, 13, hexc('#7a3e2b'))
    else:
        ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgba(*hexc('#7a3e2b'))
        ctx.arc(0, -260, 17, math.radians(222), math.radians(318)); ctx.stroke()
    ctx.restore()

def leo(ctx, t, mood="smile", hands=LH, x=LX):
    base = {"smile": "smile", "smug": "smug", "flat": "flat", "sad": "flat", "gasp": "flat"}[mood]
    kid(ctx, x, GY, LS, t, base, hands)
    if mood in ("sad", "gasp"): leo_face(ctx, x, GY, LS, t, mood)

# ------------------------------------------------------------ props
def battery(ctx, x, y, s=1.0, ang=0.0, flat=False):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    rrect(ctx, -30, -12, 60, 24, 6); ctx.set_source_rgba(*hexc('#8d99ae' if flat else '#2b2d42')); ctx.fill()
    rrect(ctx, -30, -12, 22, 24, 6); ctx.set_source_rgba(*hexc('#ffb703')); ctx.fill()
    rrect(ctx, 28, -6, 8, 12, 3); ctx.set_source_rgba(*hexc('#c0c6cc')); ctx.fill()
    ctx.restore()

def controller(ctx, x, y, glow=0.0):
    ctx.set_line_width(5); ctx.set_source_rgba(*hexc('#2b2d42')); ctx.move_to(x - 36, y - 24); ctx.line_to(x - 66, y - 96); ctx.stroke()
    circle(ctx, x - 67, y - 98, 7, hexc(RED))
    rrect(ctx, -50 + x, -30 + y, 100, 56, 14); ctx.set_source_rgba(*hexc('#4a4e69')); ctx.fill()
    for dx in (-24, 24): circle(ctx, x + dx, y - 2, 12, hexc('#22223b')); circle(ctx, x + dx, y - 6, 6, hexc('#9a8c98'))
    circle(ctx, x, y - 18, 5, hexc('#06d6a0', 0.3 + 0.7 * glow))

def rc_car(ctx, x, y, s=1.0, d=1, t=0.0, moving=False, dead=False):
    ctx.save(); ctx.translate(x, y); ctx.scale(s * d, s)
    jig = 3 * math.sin(t * 50) if moving else 0
    ctx.translate(0, jig * 0.4)
    e4.ell(ctx, 0, 4, 100, 12, (0, 0, 0, 0.18))
    ctx.move_to(-90, -20); ctx.line_to(-80, -48); ctx.line_to(-20, -52); ctx.line_to(10, -86); ctx.line_to(56, -86); ctx.line_to(78, -50)
    ctx.line_to(96, -44); ctx.line_to(96, -18); ctx.close_path(); ctx.set_source_rgba(*hexc('#8d99ae' if dead else RED)); ctx.fill()
    ctx.move_to(18, -80); ctx.line_to(52, -80); ctx.line_to(68, -52); ctx.line_to(4, -52); ctx.close_path(); ctx.set_source_rgba(*hexc('#bde0fe')); ctx.fill()
    rrect(ctx, -100, -68, 30, 12, 4); ctx.set_source_rgba(*hexc('#22223b')); ctx.fill()           # spoiler
    ctx.rectangle(-60, -42, 60, 8); ctx.set_source_rgba(1, 1, 1, 0.9); ctx.fill()
    txt(ctx, "7", -30, -24, 20, (1, 1, 1, 1))
    for wx in (-56, 60):
        circle(ctx, wx, -14, 24, hexc('#22223b')); circle(ctx, wx, -14, 10, hexc('#c0c6cc'))
        if moving:
            ctx.set_line_width(3); ctx.set_source_rgba(1, 1, 1, 0.8); a = t * 40
            ctx.move_to(wx + 18 * math.cos(a), -14 + 18 * math.sin(a)); ctx.line_to(wx - 18 * math.cos(a), -14 - 18 * math.sin(a)); ctx.stroke()
    ctx.set_line_width(4); ctx.set_source_rgba(*hexc('#22223b')); ctx.move_to(-70, -50); ctx.line_to(-90 - (14 if moving else 0), -104); ctx.stroke()
    ctx.restore()
    if moving:
        for k in range(3):
            ctx.set_line_width(5); ctx.set_source_rgba(1, 1, 1, 0.8 - 0.2 * k)
            ctx.move_to(x - d * (120 + k * 30) * s, y - 30 - k * 16); ctx.line_to(x - d * (170 + k * 40) * s, y - 30 - k * 16); ctx.stroke()

def car_box(ctx, x, y, flash=0.0):
    """open gift box standing on the grass, (x, y) = bottom centre"""
    rrect(ctx, x - 110, y - 130, 220, 130, 10); ctx.set_source_rgba(*hexc('#4361ee')); ctx.fill()
    ctx.rectangle(x - 12, y - 130, 24, 130); ctx.set_source_rgba(*hexc(YEL)); ctx.fill()
    ctx.save(); ctx.translate(x - 120, y - 130); ctx.rotate(-0.35); rrect(ctx, -10, -24, 150, 26, 6); ctx.set_source_rgba(*hexc('#3651d4')); ctx.fill(); ctx.restore()
    rrect(ctx, x - 98, y - 104, 196, 56, 8); ctx.set_source_rgba(*hexc('#ffffff' if flash < 0.5 else '#ffe066')); ctx.fill()
    txt(ctx, "BATTERIES", x, y - 80, 22, hexc(RED)); txt(ctx, "NOT INCLUDED", x, y - 56, 22, hexc(RED))

def remote(ctx, x, y, open_=False):
    rrect(ctx, x - 40, y - 14, 80, 24, 8); ctx.set_source_rgba(*hexc('#2b2d42')); ctx.fill()
    for k in range(4): circle(ctx, x - 22 + k * 15, y - 2, 4, hexc(RED if k == 0 else '#8d99ae'))
    if open_: rrect(ctx, x + 10, y - 30, 30, 14, 4); ctx.set_source_rgba(*hexc('#2b2d42')); ctx.fill()

def torch(ctx, x, y, on=True):
    rrect(ctx, x - 40, y - 12, 64, 26, 8); ctx.set_source_rgba(*hexc('#ffb703')); ctx.fill()
    rrect(ctx, x + 20, y - 18, 26, 38, 6); ctx.set_source_rgba(*hexc('#fb8500')); ctx.fill()
    if on:
        ctx.move_to(x + 46, y - 14); ctx.line_to(x + 110, y - 40); ctx.line_to(x + 110, y + 36); ctx.line_to(x + 46, y + 16); ctx.close_path()
        ctx.set_source_rgba(1, 0.95, 0.6, 0.45); ctx.fill()

def santa(ctx, x, y, t, dancing=True, droop=0.0):
    """dancing Santa figure on the table, (x, y) = base centre"""
    rrect(ctx, x - 36, y - 18, 72, 18, 6); ctx.set_source_rgba(*hexc('#2b2d42')); ctx.fill()
    sw = 0.25 * math.sin(t * 10) if dancing else 0.0
    ctx.save(); ctx.translate(x, y - 18); ctx.rotate(sw + droop * 0.5)
    rrect(ctx, -28, -80, 56, 80, 20); ctx.set_source_rgba(*hexc(RED)); ctx.fill()
    ctx.rectangle(-28, -36, 56, 10); ctx.set_source_rgba(*hexc('#22223b')); ctx.fill()
    ctx.translate(0, -80); ctx.rotate(droop * 0.5)
    circle(ctx, 0, -22, 22, hexc('#f1c27d'))
    ctx.move_to(-22, -18); ctx.curve_to(-22, 18, 22, 18, 22, -18); ctx.close_path(); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    ctx.move_to(-24, -32); ctx.line_to(24, -32); ctx.line_to(18 + 10 * (sw + droop), -68); ctx.close_path(); ctx.set_source_rgba(*hexc(RED)); ctx.fill()
    circle(ctx, 18 + 10 * (sw + droop), -70, 7, (1, 1, 1, 1)); rrect(ctx, -26, -36, 52, 10, 5); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    for ex in (-8, 8):
        if droop > 0.5: ctx.set_line_width(3); ctx.set_source_rgba(*hexc('#22223b')); ctx.move_to(x * 0 + ex - 4, -24); ctx.line_to(ex + 4, -24); ctx.stroke()
        else: circle(ctx, ex, -24, 3, hexc('#22223b'))
    ctx.restore()
    if dancing:
        for k in range(2):
            ph = (t * 0.9 + k * 0.5) % 1; nx, ny = x + 40 + 30 * ph, y - 140 - 70 * ph
            e4.ell(ctx, nx, ny, 10, 8, hexc(NAVY, 1 - ph)); ctx.set_line_width(4); ctx.set_source_rgba(*hexc(NAVY, 1 - ph))
            ctx.move_to(nx + 9, ny); ctx.line_to(nx + 9, ny - 36); ctx.line_to(nx + 24, ny - 28); ctx.stroke()

def handbag(ctx, x, y, s=1.0, open_=0.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.set_line_width(12); ctx.set_source_rgba(*hexc('#5a2d1a')); ctx.arc(0, -120, 56, math.pi, 0); ctx.stroke()
    ctx.move_to(-80, -120); ctx.curve_to(-120, -70, -116, 0, -90, 0); ctx.line_to(90, 0); ctx.curve_to(116, 0, 120, -70, 80, -120); ctx.close_path()
    ctx.set_source_rgba(*hexc('#8a4b2a')); ctx.fill()
    e4.ell(ctx, 0, -120, 80, 6 + 14 * open_, hexc('#2e150b'))
    rrect(ctx, -18, -84, 36, 28, 7); ctx.set_source_rgba(*hexc(YEL)); ctx.fill()
    ctx.restore()

def battery_pack(ctx, x, y, s=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -90, -120, 180, 120, 14); ctx.set_source_rgba(*hexc('#ffb703')); ctx.fill()
    rrect(ctx, -80, -110, 160, 36, 8); ctx.set_source_rgba(*hexc(NAVY)); ctx.fill()
    txt(ctx, "AA x48", 0, -82, 26, hexc(YEL))
    for k in range(6): battery(ctx, -62 + k * 25, -36, 0.55, -math.pi / 2)
    ctx.restore()

def puff(ctx, x, y, a):
    if a <= 0: return
    for k, (dx, dy, r) in enumerate(((-10, 0, 22), (14, -14, 26), (34, -4, 20))):
        circle(ctx, x + dx - 30 * (1 - a), y + dy - 40 * (1 - a), r * (1.6 - 0.6 * a), (0.55, 0.55, 0.6, 0.7 * a))

# ------------------------------------------------------------ backyard
def hoist(ctx, x, y, t):
    ctx.set_line_width(12); ctx.set_source_rgba(*hexc('#adb5bd')); ctx.move_to(x, y); ctx.line_to(x, 860); ctx.stroke()
    ctx.set_line_width(7)
    for dx in (-260, -130, 130, 260):
        ctx.move_to(x, 870); ctx.line_to(x + dx, 900 + abs(dx) * 0.05); ctx.stroke()
    ctx.set_line_width(2); ctx.set_source_rgba(*hexc('#ced4da'))
    for k in (0.4, 0.7, 1.0): ctx.move_to(x - 260 * k, 900 + 13 * k); ctx.line_to(x + 260 * k, 900 + 13 * k); ctx.stroke()
    for k, (dx, c) in enumerate(((-200, '#e63946'), (-90, '#4cc9f0'), (40, '#ffd166'), (170, '#06d6a0'))):
        sw = 4 * math.sin(t * 2 + k)
        rrect(ctx, x + dx - 30 + sw, 908, 60, 70 if k % 2 else 52, 6); ctx.set_source_rgba(*hexc(c)); ctx.fill()

def gum(ctx, x, y):
    ctx.set_line_width(30); ctx.set_source_rgba(*hexc('#e9e3d5')); ctx.move_to(x, y); ctx.curve_to(x + 10, y - 200, x - 30, y - 330, x - 10, y - 480); ctx.stroke()
    ctx.set_line_width(14); ctx.move_to(x - 6, y - 300); ctx.line_to(x + 70, y - 420); ctx.stroke()
    for dx, dy, r in ((-60, -500, 90), (30, -560, 100), (100, -470, 80), (-120, -430, 70), (60, -440, 70)):
        circle(ctx, x + dx, y + dy, r, hexc('#6a994e', 0.95))
    for dx, dy, r in ((-30, -540, 50), (80, -500, 40)): circle(ctx, x + dx, y + dy, r, hexc('#7fb069'))

def shed(ctx, t, clock_run=True):
    ctx.move_to(750, 1020); ctx.line_to(910, 960); ctx.line_to(1080, 1020); ctx.close_path(); ctx.set_source_rgba(*hexc('#8d99ae')); ctx.fill()
    ctx.rectangle(770, 1020, 300, 430); ctx.set_source_rgba(*hexc('#cdd5c0')); ctx.fill()
    ctx.set_line_width(3); ctx.set_source_rgba(*hexc('#b1bba1'))
    for x in range(790, 1070, 40): ctx.move_to(x, 1020); ctx.line_to(x, 1450); ctx.stroke()
    cx, cy = CLOCK
    circle(ctx, cx, cy, 54, hexc('#2b2d42')); circle(ctx, cx, cy, 46, (1, 1, 1, 1))
    ctx.set_line_width(6); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgba(*hexc(NAVY))
    ctx.move_to(cx, cy); ctx.line_to(cx + 22 * math.cos(-1.0), cy + 22 * math.sin(-1.0)); ctx.stroke()
    a = (-math.pi / 2 + (int(t * 2) * 0.35 if clock_run else 0.7))
    ctx.set_line_width(4); ctx.set_source_rgba(*hexc(RED)); ctx.move_to(cx, cy); ctx.line_to(cx + 38 * math.cos(a), cy + 38 * math.sin(a)); ctx.stroke()
    circle(ctx, cx, cy, 5, hexc(NAVY))

def backyard(ctx, t, clock_run=True, table=True):
    g = cairo.LinearGradient(0, 560, 0, 1450); g.add_color_stop_rgb(0, *hexc('#4cc9f0')[:3]); g.add_color_stop_rgb(1, *hexc('#d7f3ff')[:3])
    ctx.set_source(g); ctx.paint()
    circle(ctx, 960, 700, 60, hexc('#fff3b0')); circle(ctx, 960, 700, 84, hexc('#fff3b0', 0.3))
    mv.cloud(ctx, 300 + t * 8, 720, 0.5)
    # back fence
    for x in range(-20, W + 40, 64):
        rrect(ctx, x, 1180, 58, 280, 6); ctx.set_source_rgba(*hexc('#c08552')); ctx.fill()
    ctx.rectangle(0, 1230, W, 14); ctx.set_source_rgba(*hexc('#8c5a32')); ctx.fill(); ctx.rectangle(0, 1380, W, 14); ctx.fill()
    gum(ctx, 120, 1460)
    hoist(ctx, 520, 1460, t)
    shed(ctx, t, clock_run)
    # tinsel bunting
    ctx.set_line_width(4); ctx.set_source_rgba(*hexc('#c9ada7')); ctx.move_to(0, 640); ctx.curve_to(300, 700, 700, 700, W, 640); ctx.stroke()
    for k in range(12):
        u = (k + 0.5) / 12; bx = W * u; by = 640 + 60 * 4 * u * (1 - u) * 0.8
        ctx.move_to(bx - 20, by); ctx.line_to(bx + 20, by); ctx.line_to(bx, by + 40); ctx.close_path(); ctx.set_source_rgba(*hexc([RED, '#06d6a0', YEL][k % 3])); ctx.fill()
    # lawn
    ctx.rectangle(0, 1450, W, H - 1450); ctx.set_source_rgba(*hexc('#90be6d')); ctx.fill()
    ctx.set_line_width(4); ctx.set_source_rgba(*hexc('#7aa95c'))
    rnd = random.Random(7)
    for _ in range(60):
        x = rnd.uniform(0, W); y = rnd.uniform(1470, H - 20); ctx.move_to(x, y); ctx.line_to(x + 6, y - 18); ctx.stroke()
    if table:
        x0, x1, ty = TABLE
        ctx.set_source_rgba(*hexc('#e9ecef'))
        for lx in (x0 + 30, x1 - 40): ctx.rectangle(lx, ty, 12, GY - 40 - ty); ctx.fill()
        rrect(ctx, x0, ty, x1 - x0, 24, 8); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
        for k in range(6): ctx.rectangle(x0 + k * 50, ty, 25, 24); ctx.set_source_rgba(*hexc(RED, 0.8)); ctx.fill()

def wren_tea(ctx, t, expr="happy"):
    wren(ctx, WX, GY, WS, t, "point", expr=expr, hand=(150, -330))
    teacup(ctx, WX + 150 * WS + 4, GY - 330 * WS - 2)

def fly(ctx, t, t0, src, dst, dur=0.5, flat=False):
    """battery flying in an arc from src to dst starting at t0; returns True once landed"""
    if t < t0: return False
    k = clamp01((t - t0) / dur)
    if k >= 1: return True
    x = lerp(src[0], dst[0], k); y = lerp(src[1], dst[1], k) - 220 * math.sin(math.pi * k)
    battery(ctx, x, y, 1.1, k * 9, flat)
    return False

# ------------------------------------------------------------ scenes
def s0(ctx, t, d):
    backyard(ctx, t)
    remote(ctx, *REMOTE); torch(ctx, *TORCH, on=False); santa(ctx, *SANTA, t)
    car_box(ctx, 600, 1830, flash=(t * 3) % 1 if t > 1.2 else 0)
    wren_tea(ctx, t)
    leo(ctx, t, "smile" if t < 1.0 else ("gasp" if t < 2.0 else "sad"))
    controller(ctx, *CTRL, glow=0)
    rc_car(ctx, 860, 1880, 0.75, -1, t)
    sfx(ctx, "click... click...", 760, 1560, pop(t, 0.9, 2.0), NAVY, 34, 0.06)
    bubble_ml(ctx, 760, 1080, ["And every shop", "is shut!"], 42, ramp(t, 2.2, 2.4), (LX, GY - 360 * LS))
    header(ctx, ease(t / 0.2 + 1), "CHRISTMAS MORNING", "Leo's new race car...", "Batteries not included.", -0.3, t, main_size=58)
    meter(ctx, "BATTERIES", "0 / 4", col=RED); wm(ctx)

S1 = [(0.5, REMOTE, "TV REMOTE"), (1.5, CLOCK, "SHED CLOCK"), (2.5, TORCH, "TORCH")]
def s1(ctx, t, d):
    backyard(ctx, t, clock_run=t < 1.5)
    remote(ctx, *REMOTE, open_=t > 0.5); torch(ctx, *TORCH, on=t < 2.5); santa(ctx, *SANTA, t)
    car_box(ctx, 600, 1830)
    wren_tea(ctx, t, "shock" if 1.6 < t < 2.6 else "happy")
    n = 0
    for t0, src, lab in S1:
        if fly(ctx, t, t0, src, CTRL): n += 1
        sfx(ctx, lab, src[0], src[1] - 70, pop(t, t0 - 0.05, t0 + 0.7), GREEN, 30, -0.05)
    leo(ctx, t, "smug" if n else "flat")
    controller(ctx, *CTRL)
    rc_car(ctx, 860, 1880, 0.75, -1, t)
    bubble_ml(ctx, 360, 860, ["That clock was", "timing the turkey."], 38, ramp(t, 3.0, 3.2), (WX + 30, GY - 650 * WS))
    header(ctx, ease(t / 0.2), "PLAN A: RAID THE HOUSE", "Remote. Clock. Torch.", "Three down. One to go.", 2.6, t, main_size=58)
    meter(ctx, "BATTERIES", "%d / 4" % n); wm(ctx)

GO, DIE = 1.3, 2.0
def s2(ctx, t, d):
    backyard(ctx, t, clock_run=False)
    remote(ctx, *REMOTE, open_=True); torch(ctx, *TORCH, on=False)
    took = t > 0.4
    santa(ctx, *SANTA, t, dancing=not took, droop=ramp(t, 0.4, 0.8))
    wren_tea(ctx, t, "shock" if 2.1 < t < 3.0 else "happy")
    landed = fly(ctx, t, 0.4, (SANTA[0], SANTA[1] - 80), CTRL)
    # the car: 40 cm of glory
    run = clamp01((t - GO) / (DIE - GO))
    cx = lerp(860, 680, run)
    moving = GO < t < DIE
    rc_car(ctx, cx, 1880, 0.75, -1, t, moving=moving, dead=t > DIE + 0.3)
    puff(ctx, cx + 60, 1830, pop(t, DIE, DIE + 1.0))
    sfx(ctx, "VROOM!", 560, 1660, pop(t, GO, DIE), RED, 50, -0.08)
    sfx(ctx, "pfft.", 640, 1700, pop(t, DIE + 0.05, DIE + 1.2), '#6c757d', 40, 0.08)
    leo(ctx, t, "smug" if t < DIE else ("gasp" if t < DIE + 0.4 else "sad"))
    controller(ctx, *CTRL, glow=1.0 if landed and t < DIE else 0.0)
    bubble_ml(ctx, 740, 1080, ["They were", "ALL flat!"], 44, ramp(t, 2.6, 2.8), (LX, GY - 360 * LS))
    dist = "%d cm" % int(40 * run) if t > GO else "-"
    header(ctx, ease(t / 0.2), "PLAN B: ROB THE SANTA", "4 of 4! VROOM...", "...for 40 centimetres.", 2.0, t, main_size=58)
    meter(ctx, "BATTERIES" if t < GO else "DISTANCE", "4 / 4" if (t < GO and landed) else ("3 / 4" if t < GO else dist), col=YEL if t < DIE else RED); wm(ctx)

def s3(ctx, t, d):
    backyard(ctx, t, clock_run=False)
    remote(ctx, *REMOTE, open_=True); torch(ctx, *TORCH, on=False); santa(ctx, *SANTA, t, dancing=False, droop=1.0)
    HB = (440, 1440)
    reach = ramp(t, 0.1, 0.5) * (1 - ramp(t, 1.3, 1.6))
    wren(ctx, WX, GY, WS, t, "point" if t < 2.6 else "cheer", expr="happy",
         hand=(lerp(150, (HB[0] + 10 - WX) / WS, reach), lerp(-330, (HB[1] - 150 - GY) / WS, reach)))
    handbag(ctx, *HB, 0.95, open_=ramp(t, 0.3, 0.6))
    rise = ramp(t, 0.6, 1.1) * (1 - ramp(t, 2.6, 2.9))
    if rise > 0: battery_pack(ctx, HB[0] + 10, HB[1] - 110 - 110 * rise, 0.9 * rise + 0.1)
    if 1.05 < t < 1.45: burst(ctx, HB[0] + 10, HB[1] - 280, 1 - (t - 1.05) / 0.4, 150)
    for k in range(4): fly(ctx, t, 1.4 + k * 0.12, (HB[0] + 10, HB[1] - 260), CTRL, 0.45)
    ok = t > 2.0
    # car zooms a lap of the lawn
    if ok:
        u = (t - 2.0) * 0.55; ang = 2 * math.pi * u
        cx = 720 + 250 * math.cos(ang); cy = 1820 + 50 * math.sin(ang); dr = -1 if math.sin(ang) > 0 else 1
        rc_car(ctx, cx, cy + 30, 0.75, dr, t, moving=True)
    else:
        rc_car(ctx, 680, 1880, 0.75, -1, t, dead=t < 1.9)
    leo(ctx, t, "gasp" if 0.9 < t < 2.0 else ("smile" if t > 2.0 else "flat"))
    controller(ctx, *CTRL, glow=1.0 if ok else 0.0)
    sfx(ctx, "ZOOM!", 900, 1640, pop(t, 2.0, 2.9), RED, 46, 0.08)
    bubble_ml(ctx, 360, 860, ["I buy them in", "October, love."], 42, pop(t, 1.0, 2.8), (WX + 30, GY - 650 * WS))
    bubble_ml(ctx, 760, 1060, ["You're the", "real Santa."], 44, ramp(t, 2.85, 3.0), (LX, GY - 360 * LS))
    header(ctx, ease(t / 0.2), "WREN'S HANDBAG", "Every grandma carries...", "...a Christmas battery stash.", 0.6, t, main_size=58)
    meter(ctx, "SPARE BATTERIES", "48" if t < 1.4 else "%d" % (48 - min(4, int((t - 1.4) / 0.12) + 1)), col='#06d6a0'); wm(ctx)

def s4(ctx, t, d):
    mv.vgrad(ctx, '#fff3e0', '#ffd6a5')
    pp = ease(t / 0.4)
    wren(ctx, 540, 1640, 1.0 * (0.92 + 0.08 * pp), t, "wave")
    rc_car(ctx, 860 + 12 * math.sin(t * 4), 1700, 0.8, -1, t, moving=True)
    battery_pack(ctx, 220, 1700, 0.8)
    a = ease(t / 0.3)
    ctext(ctx, "Wren: “Batteries are never included.”", 205 - (1 - a) * 20, 50, hexc('#22223b', a), maxw=1020)
    ctext(ctx, "Leo: “Grandma always is.”", 290, 56, hexc(RED, ease((t - 0.5) / 0.3)), maxw=1000)
    a2 = ease((t - 1.0) / 0.3)
    mv.font(ctx, 54); s_ = "@wrentrips"; e = ctx.text_extents(s_)
    rrect(ctx, (W - e.x_advance) / 2 - 40, 400, e.x_advance + 80, 100, 50); ctx.set_source_rgba(*hexc(RED, a2)); ctx.fill()
    ctx.move_to((W - e.x_advance) / 2, 468); ctx.set_source_rgba(1, 1, 1, a2); ctx.show_text(s_)
    ctext(ctx, "Follow for more Leo & Wren", 560, 44, hexc('#5c2a1e', ease((t - 1.4) / 0.3)), bold=False)
    ctext(ctx, "Tag who always has spare batteries", 625, 38, hexc('#5c2a1e', ease((t - 1.8) / 0.3)), bold=False, maxw=1000)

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
        picks = [(s0, 0.0), (s0, 1.4), (s0, 3.2), (s1, 0.8), (s1, 1.8), (s1, 3.6), (s2, 0.6), (s2, 1.6), (s2, 3.2), (s3, 0.9), (s3, 1.5), (s3, 2.4), (s3, 3.6), (s4, 2.6)]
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

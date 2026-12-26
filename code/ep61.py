"""ep61 - Automatic car wash: Rule #1, windows up. Leo's window: down. 'All up, Gran!' Stage 1 SOAP: the brushes fling foam straight in, and the window button is stuck. Stage 2 RINSE: the foam rises to Leo's chin. 'GRAN! Do something!' Wren tosses back an umbrella from her handbag and Leo opens it INSIDE the car. Every splash bounces off. 'Why do you have an umbrella?!' 'For car washes, love.'"""
import cairo, math, random, subprocess, os, sys
import make_video as mv
from make_video import W, H, hexc, circle, rrect, ctext, ease, wren
import ep4 as e4
from ep5 import kid
from ep7 import header
from ep9 import bubble_ml, burst

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep61"))
os.makedirs(OUT, exist_ok=True)
RED = '#e63946'; YEL = '#ffd166'; NAVY = '#22223b'; GREEN = '#06d6a0'
def clamp01(x): return max(0.0, min(1.0, x))
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return ease(clamp01((t - a) / (b - a)))
def pop(t, t0, t1): return ramp(t, t0, t0 + 0.15) * (1 - ramp(t, t1 - 0.12, t1))

WX, WGY, WS = 670, 1622, 0.72        # Wren, front seat
LX, LGY, LS = 370, 1515, 0.85        # Leo, back seat by the open window
WHEEL = (800, 1318)
WHAND = ((WHEEL[0] - 18 - WX) / WS, (WHEEL[1] - 10 - WGY) / WS)
LHEAD = (LX, LGY - 312 * LS)
WHEAD = (WX, WGY - 545 * WS)
REAR_WIN = [(262, 1090), (505, 1090), (505, 1370), (190, 1370)]
FRONT_WIN = [(535, 1090), (760, 1090), (862, 1370), (535, 1370)]
FLOOR = 1735
UMB_HAND = (448, 1336)               # Leo's hands holding the umbrella shaft

def meter(ctx, label, val, a=1.0, col=YEL):
    rrect(ctx, 90, 524, 900, 60, 30); ctx.set_source_rgba(*hexc('#10132b', 0.92 * a)); ctx.fill()
    mv.font(ctx, 26); ctx.move_to(122, 564); ctx.set_source_rgba(1, 1, 1, a); ctx.show_text(label)
    mv.font(ctx, 34); e = ctx.text_extents(val); ctx.move_to(960 - e.x_advance, 566); ctx.set_source_rgba(*hexc(col, a)); ctx.show_text(val)

def wm(ctx):                 # bottom-left on the wet floor, below the car and everyone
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

def poly(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path()

def leo_face(ctx, mood):
    """overlay a frown ('sad') or open mouth ('gasp') on Leo"""
    ctx.save(); ctx.translate(LX, LGY); ctx.scale(LS, LS)
    e4.ell(ctx, 0, -275, 24, 12, hexc('#c68642'))
    if mood == "gasp":
        e4.ell(ctx, 0, -276, 10, 13, hexc('#7a3e2b'))
    else:
        ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgba(*hexc('#7a3e2b'))
        ctx.arc(0, -260, 17, math.radians(222), math.radians(318)); ctx.stroke()
    ctx.restore()

def leo(ctx, t, mood="smile", hands=(60, -215)):
    base = {"smile": "smile", "smug": "smug", "flat": "flat", "sad": "flat", "gasp": "flat"}[mood]
    kid(ctx, LX, LGY, LS, 0.0, base, hands)          # seated: no walking bob
    if mood in ("sad", "gasp"): leo_face(ctx, mood)

# ------------------------------------------------------------ props
def foam_blob(ctx, x, y, r, a=1.0):
    for dx, dy, k in ((0, 0, 1.0), (-0.7, 0.25, 0.7), (0.7, 0.2, 0.75), (0.2, -0.45, 0.65)):
        circle(ctx, x + dx * r, y + dy * r, r * k, (1, 1, 1, 0.96 * a))
    circle(ctx, x - 0.3 * r, y - 0.2 * r, 0.22 * r, hexc('#bde0fe', 0.9 * a))

def ftop(lvl): return lerp(1372, 1318, lvl / 0.85)     # 85% foam = just under Leo's chin

def foam_fill(ctx, top, t):
    """foam inside the car, from window bottom up to y=top, clipped to the rear window"""
    if top >= 1370: return
    ctx.save(); poly(ctx, REAR_WIN); ctx.clip()
    ctx.rectangle(150, top, 400, 1400 - top); ctx.set_source_rgba(*hexc('#f1f8ff')); ctx.fill()
    for k in range(10):
        x = 180 + k * 38; circle(ctx, x, top + 6 + 3 * math.sin(t * 4 + k), 14 + 3 * math.sin(k * 1.7), hexc('#f1f8ff'))
    rnd = random.Random(3)
    for _ in range(14):
        x = rnd.uniform(190, 500); y = rnd.uniform(top + 20, 1380); circle(ctx, x, y, rnd.uniform(6, 14), hexc('#cfe6ff', 0.9))
    ctx.restore()

def umbrella(ctx, x, y, open_=1.0, ang=0.0, clip=True):
    """(x, y) = hand position; shaft goes up from the hand"""
    ctx.save()
    if clip and open_ > 0.01: poly(ctx, REAR_WIN); ctx.clip()
    ctx.translate(x, y); ctx.rotate(ang)
    ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgba(*hexc('#5a2d1a'))
    ctx.move_to(0, 10); ctx.line_to(0, -210); ctx.stroke()
    ctx.arc(-14, 12, 14, 0, math.pi); ctx.stroke()                                # crook handle
    if open_ > 0.01:
        r = 175 * open_; cy = -205
        ctx.move_to(-r, cy + 18)
        for k in range(6):                                                      # scalloped edge
            x0 = -r + 2 * r * k / 6; x1 = -r + 2 * r * (k + 1) / 6
            ctx.curve_to(x0 + 8, cy + 34, x1 - 8, cy + 34, x1, cy + 18)
        ctx.curve_to(r, cy - 70 * open_, r * 0.5, cy - 110 * open_, 0, cy - 112 * open_)
        ctx.curve_to(-r * 0.5, cy - 110 * open_, -r, cy - 70 * open_, -r, cy + 18); ctx.close_path()
        ctx.set_source_rgba(*hexc(RED)); ctx.fill()
        for k in (1, 3, 5):
            xa = -r + 2 * r * k / 6; xb = -r + 2 * r * (k + 1) / 6
            ctx.move_to(0, cy - 112 * open_); ctx.line_to(xa, cy + 18); ctx.line_to(xb, cy + 18); ctx.close_path()
            ctx.set_source_rgba(1, 1, 1, 0.9); ctx.fill()
        circle(ctx, 0, cy - 116 * open_, 8, hexc('#5a2d1a'))
    else:
        ctx.move_to(-14, -200); ctx.line_to(0, -60); ctx.line_to(14, -200); ctx.close_path(); ctx.set_source_rgba(*hexc(RED)); ctx.fill()
    ctx.restore()

def handbag(ctx, x, y, s=1.0, open_=0.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.set_line_width(12); ctx.set_source_rgba(*hexc('#5a2d1a')); ctx.arc(0, -120, 56, math.pi, 0); ctx.stroke()
    ctx.move_to(-80, -120); ctx.curve_to(-120, -70, -116, 0, -90, 0); ctx.line_to(90, 0); ctx.curve_to(116, 0, 120, -70, 80, -120); ctx.close_path()
    ctx.set_source_rgba(*hexc('#8a4b2a')); ctx.fill()
    e4.ell(ctx, 0, -120, 80, 6 + 14 * open_, hexc('#2e150b'))
    rrect(ctx, -18, -84, 36, 28, 7); ctx.set_source_rgba(*hexc(YEL)); ctx.fill()
    ctx.restore()

def brush(ctx, x, t, spin=True, h=(980, 1720)):
    """tall rotating car-wash brush, x = centre"""
    y0, y1 = h
    ctx.set_line_width(14); ctx.set_source_rgba(*hexc('#adb5bd')); ctx.move_to(x, 940); ctx.line_to(x, y1); ctx.stroke()
    cols = ['#4361ee', '#4cc9f0', '#f72585', '#ffd166']
    ph = (t * 6 if spin else 0) % 1
    for k in range(-1, 9):
        u = (k + ph) / 8
        if not 0 <= u <= 1: continue
        xx = x + 110 * math.sin(math.pi * (u - 0.5))
        w = 34 * math.cos(math.pi * (u - 0.5)) + 6
        rrect(ctx, xx - w / 2, y0, w, y1 - y0 - 30, w / 2); ctx.set_source_rgba(*hexc(cols[k % 4], 0.92)); ctx.fill()
    for yy in range(y0 + 60, y1 - 40, 140): foam_blob(ctx, x + 30 * math.sin(yy + t * 3), yy, 26, 0.8)

def lamps(ctx, lit):
    for i, lab in enumerate(("SOAP", "RINSE", "WAX")):
        x = 300 + i * 240; on = (lab == lit)
        rrect(ctx, x - 95, 960, 190, 58, 14); ctx.set_source_rgba(*hexc('#ffd166' if on else '#2b3a55')); ctx.fill()
        if on: rrect(ctx, x - 103, 952, 206, 74, 18); ctx.set_source_rgba(*hexc('#ffd166', 0.25)); ctx.fill()
        txt(ctx, lab, x, 1001, 30, hexc(NAVY) if on else hexc('#8d99ae'))

def tunnel(ctx, t, lit=None, spray=0.0):
    mv.vgrad(ctx, '#1d3557', '#457b9d')
    off = (t * 90) % 220
    for k in range(-1, 7):                                                     # scrolling wall panels
        x = k * 220 - off
        rrect(ctx, x + 10, 640, 200, 1060, 16); ctx.set_source_rgba(*hexc('#2c4f77')); ctx.fill()
        rrect(ctx, x + 40, 680, 140, 40, 10); ctx.set_source_rgba(*hexc('#a8dadc', 0.35)); ctx.fill()
    ctx.rectangle(0, 600, W, 34); ctx.set_source_rgba(*hexc('#adb5bd')); ctx.fill()       # spray gantry
    for k in range(12): circle(ctx, 45 + k * 90, 640, 10, hexc('#6c757d'))
    if spray > 0:
        rnd = random.Random(int(t * 30))
        for k in range(70):
            x = rnd.uniform(0, W); y0 = 650 + ((rnd.random() + t * 2.2) % 1) * 1080
            ctx.set_line_width(5); ctx.set_source_rgba(*hexc('#caf0f8', 0.55 * spray))
            ctx.move_to(x, y0); ctx.line_to(x - 14, y0 + 46); ctx.stroke()
    lamps(ctx, lit)
    ctx.rectangle(0, FLOOR - 10, W, H - FLOOR + 10); ctx.set_source_rgba(*hexc('#5c677d')); ctx.fill()
    for k in range(-1, 14):                                                    # conveyor rollers
        x = k * 90 - (t * 90) % 90; circle(ctx, x, FLOOR + 6, 14, hexc('#343a40'))
    ctx.rectangle(0, FLOOR + 30, W, 8); ctx.set_source_rgba(*hexc('#ffd166', 0.8)); ctx.fill()
    for k in range(6): e4.ell(ctx, 120 + k * 180 + 30 * math.sin(k), 1800 + 25 * (k % 3), 70, 10, hexc('#a8dadc', 0.25))

BODY = '#f4a261'; DARK = '#e76f51'
def car_interior(ctx):
    for p in (REAR_WIN, FRONT_WIN): poly(ctx, p); ctx.set_source_rgba(*hexc('#3a3f55')); ctx.fill()
    rrect(ctx, 290, 1215, 180, 170, 30); ctx.set_source_rgba(*hexc('#5c5f77')); ctx.fill()      # seats
    rrect(ctx, 575, 1170, 170, 210, 30); ctx.fill()
    ctx.set_line_width(14); ctx.set_source_rgba(*hexc('#22223b')); e4.ell(ctx, WHEEL[0], WHEEL[1], 16, 60, hexc('#22223b'))
    ctx.set_line_width(10); ctx.move_to(WHEEL[0] + 5, WHEEL[1]); ctx.line_to(WHEEL[0] + 60, WHEEL[1] + 50); ctx.stroke()

def car_body(ctx, t, foam=0.0, glass_rear=0.0, shine=0.0):
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    ctx.move_to(60, 1630); ctx.line_to(60, 1420); ctx.curve_to(60, 1395, 80, 1385, 150, 1380)
    ctx.line_to(250, 1062); ctx.curve_to(255, 1050, 265, 1046, 280, 1046); ctx.line_to(740, 1046); ctx.curve_to(760, 1046, 768, 1052, 772, 1062)
    ctx.line_to(880, 1380); ctx.curve_to(960, 1390, 1010, 1410, 1016, 1460); ctx.line_to(1016, 1620)
    ctx.curve_to(1016, 1640, 1000, 1650, 980, 1650); ctx.line_to(90, 1650); ctx.curve_to(70, 1650, 60, 1642, 60, 1630); ctx.close_path()
    poly(ctx, REAR_WIN); poly(ctx, FRONT_WIN)
    ctx.set_source_rgba(*hexc(BODY)); ctx.fill(); ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
    ctx.rectangle(60, 1500, 956, 18); ctx.set_source_rgba(*hexc(DARK)); ctx.fill()            # trim line
    ctx.set_line_width(4); ctx.set_source_rgba(*hexc(DARK))
    ctx.move_to(520, 1080); ctx.line_to(520, 1640); ctx.stroke()                               # door seam
    for hx in (400, 680): rrect(ctx, hx, 1415, 60, 16, 8); ctx.set_source_rgba(*hexc('#8d5a3b')); ctx.fill()
    e4.ell(ctx, 1000, 1450, 16, 22, hexc('#fff3b0')); rrect(ctx, 60, 1430, 20, 50, 6); ctx.set_source_rgba(*hexc(RED)); ctx.fill()
    # front glass (closed) + rear glass stub (down)
    poly(ctx, FRONT_WIN); ctx.set_source_rgba(*hexc('#bde0fe', 0.28)); ctx.fill()
    ctx.set_line_width(6); ctx.set_source_rgba(1, 1, 1, 0.5); ctx.move_to(600, 1110); ctx.line_to(560, 1200); ctx.stroke()
    if glass_rear > 0:
        top = lerp(1370, 1090, glass_rear)
        ctx.save(); poly(ctx, REAR_WIN); ctx.clip(); ctx.rectangle(150, top, 400, 1400 - top); ctx.set_source_rgba(*hexc('#bde0fe', 0.28)); ctx.fill(); ctx.restore()
    else:
        rrect(ctx, 205, 1358, 296, 12, 4); ctx.set_source_rgba(*hexc('#bde0fe', 0.7)); ctx.fill()
    for wx in (250, 830):
        circle(ctx, wx, 1650, 86, hexc('#22223b')); circle(ctx, wx, 1650, 40, hexc('#ced4da'))
        a = t * 5
        for k in range(5):
            ctx.set_line_width(6); ctx.set_source_rgba(*hexc('#8d99ae'))
            ctx.move_to(wx, 1650); ctx.line_to(wx + 36 * math.cos(a + k * 1.256), 1650 + 36 * math.sin(a + k * 1.256)); ctx.stroke()
    if foam > 0:
        rnd = random.Random(11)
        for k in range(26):
            x = rnd.uniform(80, 1000); y = rnd.uniform(1390, 1630); r = rnd.uniform(18, 34)
            if k / 26 < foam: foam_blob(ctx, x, y, r)
        rnd = random.Random(5)
        for k in range(8):
            x = rnd.uniform(300, 720)
            if k / 8 < foam: foam_blob(ctx, x, 1040, rnd.uniform(18, 28))
    if shine > 0:
        for k, (x, y) in enumerate(((180, 1450), (700, 1470), (930, 1560), (420, 1600))):
            s = shine * (0.6 + 0.4 * math.sin(t * 8 + k)) * 26
            ctx.move_to(x, y - s); ctx.line_to(x + s * 0.25, y); ctx.line_to(x, y + s); ctx.line_to(x - s * 0.25, y); ctx.close_path()
            ctx.move_to(x - s, y); ctx.line_to(x, y + s * 0.25); ctx.line_to(x + s, y); ctx.line_to(x, y - s * 0.25); ctx.close_path()
            ctx.set_source_rgba(1, 1, 1, 0.95); ctx.fill()

def hat_foam(ctx, a):
    if a > 0: foam_blob(ctx, LX - 6, LHEAD[1] - 58, 30, a)

def fling(ctx, t, t0, src, dst, dur=0.45, r=26):
    """foam blob flying from src to dst; returns True when landed"""
    if t < t0: return False
    k = clamp01((t - t0) / dur)
    if k >= 1: return True
    foam_blob(ctx, lerp(src[0], dst[0], k), lerp(src[1], dst[1], k) - 120 * math.sin(math.pi * k), r)
    return False

def wren_drive(ctx, t, expr="happy"):
    wren(ctx, WX, WGY, WS, 0.0 if expr == "happy" else 0.0, "point", expr=expr, hand=WHAND, blink_seed=t)

def scene_car(ctx, t, lit, spray=0.0, brushes=0.0, foam_out=0.0, leo_mood="smile", hands=(60, -215), foam_in=1370, hatf=0.0,
              umb=None, wexpr="happy", shine=0.0):
    tunnel(ctx, t, lit, spray)
    if brushes > 0:
        brush(ctx, lerp(-200, 40, brushes), t)
    car_interior(ctx)
    wren_drive(ctx, t, wexpr)
    leo(ctx, t, leo_mood, hands)
    hat_foam(ctx, hatf)
    foam_fill(ctx, foam_in, t)
    if umb is not None: umbrella(ctx, *UMB_HAND, open_=umb, ang=-0.12)
    car_body(ctx, t, foam=foam_out, shine=shine)
    if brushes > 0:
        brush(ctx, lerp(1300, 1050, brushes), t)

# ------------------------------------------------------------ scenes
def s0(ctx, t, d):
    br = ramp(t, 2.7, 3.6)
    scene_car(ctx, t, "SOAP" if t > 2.8 else None, brushes=br, leo_mood="smile", hands=(55, -215))
    sfx(ctx, "WHIRRR...", 860, 1140, pop(t, 2.9, 4.0), '#4361ee', 40, 0.08)
    bubble_ml(ctx, 770, 830, ["Windows up,", "love?"], 44, pop(t, 0.4, 1.9), (WHEAD[0] + 20, WHEAD[1] - 90))
    bubble_ml(ctx, 330, 860, ["All up,", "Gran!"], 46, ramp(t, 1.9, 2.1), (LHEAD[0], LHEAD[1] - 75))
    header(ctx, ease(t / 0.2 + 1), "AUTOMATIC CAR WASH", "Rule #1: windows up.", "Leo's window: down.", -0.3, t, main_size=58)
    meter(ctx, "WINDOWS UP", "1 / 2", col=RED); wm(ctx)

SPLATS = (0.5, 1.1, 1.7)
def s1(ctx, t, d):
    lvl = ramp(t, 0.7, 3.4) * 0.35
    top = ftop(lvl)
    mood = "smile" if t < 0.85 else ("gasp" if t < 2.4 else "sad")
    hands = (55, -215) if t < 2.0 else (-10 if int(t * 8) % 2 else 10, -200)     # jabbing the button
    scene_car(ctx, t, "SOAP", brushes=1.0, foam_out=ramp(t, 0.0, 3.0) * 0.8, leo_mood=mood, hands=hands, foam_in=top, hatf=ramp(t, 1.15, 1.3))
    for k, t0 in enumerate(SPLATS):
        fling(ctx, t, t0, (140, 1250 - 40 * k), (LX - 10 + 40 * k, 1300 - 60 * (k == 1)) if k != 1 else (LX - 6, LHEAD[1] - 58))
    sfx(ctx, "SPLOOSH!", 190, 1250, pop(t, 0.9, 2.0), '#4361ee', 46, -0.08)
    sfx(ctx, "click click click", 760, 1180, pop(t, 2.1, 3.3), NAVY, 30, 0.06)
    bubble_ml(ctx, 360, 860, ["The button's", "STUCK!"], 44, ramp(t, 2.5, 2.7), (LHEAD[0], LHEAD[1] - 95))
    header(ctx, ease(t / 0.2), "STAGE 1: SOAP", "The brushes arrive.", "The window won't go up.", 2.2, t, main_size=58)
    meter(ctx, "FOAM INSIDE CAR", "%d%%" % int(round(lvl * 100)), col=YEL); wm(ctx)

def s2(ctx, t, d):
    lvl = 0.35 + ramp(t, 0.2, 3.8) * 0.5
    top = ftop(lvl)
    mood = "gasp" if (t < 1.3 or t > 3.4) else "sad"
    scene_car(ctx, t, "RINSE", spray=ramp(t, 0.0, 0.4), brushes=1.0 - ramp(t, 0.0, 0.8), foam_out=0.8, leo_mood=mood, hands=(0, -150), foam_in=top, hatf=1.0)
    for k in range(3): fling(ctx, t, 0.6 + k * 0.9, (60, 1100), (LX + 60 - 30 * k, top - 10), 0.5, 22)
    sfx(ctx, "SPLASH!", 190, 1250, pop(t, 0.9, 1.9), '#0096c7', 44, 0.08)
    bubble_ml(ctx, 330, 850, ["GRAN!", "Do something!"], 44, ramp(t, 1.3, 1.5), (LHEAD[0], LHEAD[1] - 95))
    bubble_ml(ctx, 790, 870, ["One moment,", "love."], 42, ramp(t, 2.8, 3.0), (WHEAD[0] + 20, WHEAD[1] - 90))
    header(ctx, ease(t / 0.2), "STAGE 2: RINSE", "The foam keeps rising.", "So does Leo's voice.", 1.5, t, main_size=58)
    meter(ctx, "FOAM INSIDE CAR", "%d%%" % int(round(lvl * 100)), col=RED); wm(ctx)

FLY0, FLY1, OPEN = 0.35, 0.85, 0.95
def s3(ctx, t, d):
    lvl = 0.85 - ramp(t, 2.2, 3.8) * 0.25
    top = ftop(lvl)
    op = ramp(t, OPEN, OPEN + 0.2)
    mood = "gasp" if t < 1.3 else "smile"
    hands = ((UMB_HAND[0] - LX) / LS, (UMB_HAND[1] - LGY) / LS) if t > FLY1 else (0, -150)
    scene_car(ctx, t, "RINSE" if t < 2.4 else "WAX", spray=1 - ramp(t, 2.4, 3.0), foam_out=0.8 - 0.6 * ramp(t, 2.4, 3.4), leo_mood=mood, hands=hands,
              foam_in=top, hatf=1.0 - ramp(t, 1.4, 1.8), umb=op if t > FLY1 else None, shine=ramp(t, 2.6, 3.2))
    # Wren's handbag on the dash, the umbrella flies over to Leo
    handbag(ctx, 822, 1366, 0.34, open_=ramp(t, 0.05, 0.3))
    if FLY0 < t < FLY1:
        k = (t - FLY0) / (FLY1 - FLY0)
        umbrella(ctx, lerp(822, UMB_HAND[0], k), lerp(1300, UMB_HAND[1], k) - 480 * math.sin(math.pi * k), 0.0, k * 6.28, clip=False)
    if OPEN < t < OPEN + 0.4: burst(ctx, UMB_HAND[0] - 20, UMB_HAND[1] - 260, 1 - (t - OPEN) / 0.4, 150)
    # splashes that now bounce off the umbrella
    if t > 1.2 and t < 2.6:
        for k in range(3):
            ph = ((t - 1.2) * 1.4 + k / 3) % 1
            x = 300 + 110 * k + 40 * ph; y = 1080 - 120 * math.sin(math.pi * ph)
            circle(ctx, x, y, 9, hexc('#caf0f8', 1 - ph)); circle(ctx, x + 18, y + 10, 6, hexc('#caf0f8', 1 - ph))
    sfx(ctx, "FWUMP!", 700, 965, pop(t, OPEN, OPEN + 0.8), RED, 46, 0.08)
    sfx(ctx, "sparkle!", 860, 1700, pop(t, 2.8, 4.0), '#4361ee', 34, -0.06)
    bubble_ml(ctx, 330, 830, ["Why do you have", "an umbrella?!"], 40, pop(t, 1.3, 2.5), (LHEAD[0] - 60, 1050))
    bubble_ml(ctx, 780, 840, ["For car washes,", "love."], 42, ramp(t, 2.5, 2.7), (WHEAD[0] + 20, WHEAD[1] - 90))
    header(ctx, ease(t / 0.2), "WREN'S HANDBAG", "One indoor umbrella...", "...and Leo stays dry(ish).", 1.0, t, main_size=58)
    meter(ctx, "LEO'S HEAD", "SOAKED" if t < OPEN else "DRY", col=RED if t < OPEN else GREEN); wm(ctx)

def s4(ctx, t, d):
    mv.vgrad(ctx, '#fff3e0', '#ffd6a5')
    pp = ease(t / 0.4)
    wren(ctx, 540, 1640, 1.0 * (0.92 + 0.08 * pp), t, "wave")
    ctx.save(); ctx.translate(0, 0)
    umbrella(ctx, 860, 1640, 0.8, 0.12 * math.sin(t * 2), clip=False); ctx.restore()
    for k, (x, y, r) in enumerate(((180, 1620, 44), (250, 1650, 32), (130, 1660, 30))): foam_blob(ctx, x, y + 6 * math.sin(t * 3 + k), r)
    a = ease(t / 0.3)
    ctext(ctx, "Wren: “Always pack an umbrella.”", 205 - (1 - a) * 20, 56, hexc('#22223b', a), maxw=1000)
    ctext(ctx, "Leo: “Even for INSIDE the car?”", 290, 54, hexc(RED, ease((t - 0.5) / 0.3)), maxw=1000)
    a2 = ease((t - 1.0) / 0.3)
    mv.font(ctx, 54); s_ = "@wrentrips"; e = ctx.text_extents(s_)
    rrect(ctx, (W - e.x_advance) / 2 - 40, 400, e.x_advance + 80, 100, 50); ctx.set_source_rgba(*hexc(RED, a2)); ctx.fill()
    ctx.move_to((W - e.x_advance) / 2, 468); ctx.set_source_rgba(1, 1, 1, a2); ctx.show_text(s_)
    ctext(ctx, "Follow for more Leo & Wren", 560, 44, hexc('#5c2a1e', ease((t - 1.4) / 0.3)), bold=False)
    ctext(ctx, "Tag who'd forget the window", 625, 38, hexc('#5c2a1e', ease((t - 1.8) / 0.3)), bold=False, maxw=1000)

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
        picks = [(s0, 0.0), (s0, 1.2), (s0, 3.2), (s1, 0.8), (s1, 1.8), (s1, 3.6), (s2, 0.6), (s2, 2.0), (s2, 3.6), (s3, 0.6), (s3, 1.5), (s3, 2.4), (s3, 3.6), (s4, 2.6)]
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

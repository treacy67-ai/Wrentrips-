"""ep41 - Shopping-centre car park: 'Where did we park?' Every car is silver. Leo beeps the fob on every level: nothing. Plan B: level 6, the roof, fob to the sky, 11,000 steps: still nothing. Wren holds up her bus ticket. They came by BUS. Leo has been beeping his house keys."""
import cairo, math, random, subprocess, os, sys
import make_video as mv
from make_video import W, H, hexc, circle, rrect, ctext, ease, wren
import ep4 as e4
from ep5 import kid
from ep7 import wm, header
from ep9 import bubble_ml, burst

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep41"))
os.makedirs(OUT, exist_ok=True)
RED = '#e63946'; YEL = '#ffd166'; NAVY = '#141a40'
def clamp01(x): return max(0.0, min(1.0, x))
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return ease(clamp01((t - a) / (b - a)))
GY = 1700
LX, LS = 420, 0.95                               # Leo
WX, WS = 800, 0.95                               # Wren
FLOOR = 1420
LEVEL_COL = {1: '#ffd166', 2: '#2ecc71', 3: '#4ea8de', 4: '#b388eb', 5: '#ff8c42', 6: '#e63946'}
SILVERS = ['#c3c9cf', '#b5bcc3', '#cfd4d9', '#aeb5bc', '#c8ced4']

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
def car(ctx, cx, base, s=1.0, col='#c3c9cf', face=1):
    ctx.save(); ctx.translate(cx, base); ctx.scale(s * face, s)
    e4.ell(ctx, 0, -4, 150, 14, (0, 0, 0, 0.18))
    ctx.move_to(-82, -92); ctx.line_to(-52, -150); ctx.line_to(58, -150); ctx.line_to(98, -92); ctx.close_path(); ctx.set_source_rgba(*hexc(col)); ctx.fill()
    ctx.move_to(-66, -96); ctx.line_to(-44, -138); ctx.line_to(2, -138); ctx.line_to(2, -96); ctx.close_path(); ctx.set_source_rgba(*hexc('#5d7184')); ctx.fill()
    ctx.move_to(12, -96); ctx.line_to(12, -138); ctx.line_to(52, -138); ctx.line_to(80, -96); ctx.close_path(); ctx.fill()
    rrect(ctx, -135, -100, 270, 76, 24); ctx.set_source_rgba(*hexc(col)); ctx.fill()
    ctx.rectangle(-130, -66, 260, 6); ctx.set_source_rgba(0, 0, 0, 0.08); ctx.fill()
    rrect(ctx, 112, -88, 22, 16, 6); ctx.set_source_rgba(*hexc('#fff3b0')); ctx.fill()
    rrect(ctx, -134, -88, 16, 18, 5); ctx.set_source_rgba(*hexc('#d64545')); ctx.fill()
    for wx in (-80, 80):
        circle(ctx, wx, -26, 30, hexc('#22252b')); circle(ctx, wx, -26, 13, hexc('#9aa1a8'))
    ctx.restore()

def shopping_bag(ctx, x, y, col, s=1.0, logo=None):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.new_path();     ctx.set_line_width(7); ctx.set_source_rgba(*hexc('#6b4a2b')); ctx.arc(0, 26, 24, math.pi, 0); ctx.stroke()
    rrect(ctx, -54, 24, 108, 128, 10); ctx.set_source_rgba(*hexc(col)); ctx.fill()
    ctx.rectangle(-54, 24, 108, 14); ctx.set_source_rgba(0, 0, 0, 0.12); ctx.fill()
    if logo: txt(ctx, logo, 0, 108, 40, (1, 1, 1, 0.95))
    ctx.restore()

def keys(ctx, x, y, s=1.0, ang=0.0):
    """Key ring: black fob with a red button and two keys."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    ctx.set_line_width(5); ctx.set_source_rgba(*hexc('#9aa1a8')); ctx.arc(0, -30, 13, 0, 2 * math.pi); ctx.stroke()
    for k, a in enumerate((0.5, 0.9)):
        ctx.save(); ctx.translate(0, -30); ctx.rotate(a)
        rrect(ctx, 8, -6, 56, 12, 4); ctx.set_source_rgba(*hexc('#e8c35a' if k == 0 else '#c9ced3')); ctx.fill()
        circle(ctx, 10, 0, 12, hexc('#e8c35a' if k == 0 else '#c9ced3')); ctx.restore()
    rrect(ctx, -24, -22, 48, 70, 18); ctx.set_source_rgba(*hexc('#1d1f27')); ctx.fill()
    circle(ctx, 0, 0, 10, hexc(RED)); circle(ctx, 0, 26, 7, hexc('#5c6370'))
    ctx.restore()

def bus_ticket(ctx, x, y, s=1.0, ang=-0.12):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    rrect(ctx, -110, -66, 220, 132, 14); ctx.set_source_rgba(*hexc('#ffe066')); ctx.fill()
    ctx.set_line_width(4); ctx.set_source_rgba(*hexc('#c99a00')); rrect(ctx, -110, -66, 220, 132, 14); ctx.stroke()
    rrect(ctx, -110, -66, 220, 40, 14); ctx.set_source_rgba(*hexc('#2a9d8f')); ctx.fill()
    ctx.rectangle(-110, -40, 220, 14); ctx.fill()
    txt(ctx, "BUS TICKET", 0, -36, 24, (1, 1, 1, 1))
    txt(ctx, "ROUTE 42", 0, 14, 32, hexc('#22223b'))
    txt(ctx, "2 ADULTS", 0, 50, 26, hexc('#22223b'), bold=False)
    ctx.restore()

def bus(ctx, x, base, s=1.0):
    ctx.save(); ctx.translate(x, base); ctx.scale(s, s)
    e4.ell(ctx, 0, -4, 330, 18, (0, 0, 0, 0.2))
    rrect(ctx, -320, -360, 640, 320, 36); ctx.set_source_rgba(*hexc('#2a9d8f')); ctx.fill()
    ctx.rectangle(-320, -130, 640, 40); ctx.set_source_rgba(*hexc('#ffd166')); ctx.fill()
    for k in range(5):
        rrect(ctx, -290 + k * 112, -320, 96, 110, 12); ctx.set_source_rgba(*hexc('#bfe3ff')); ctx.fill()
    rrect(ctx, -300, -350, 160, 28, 8); ctx.set_source_rgba(*hexc('#10132b')); ctx.fill()
    txt(ctx, "42 SHOPS", -220, -328, 22, hexc('#ffb703'))
    rrect(ctx, 250, -320, 54, 250, 8); ctx.set_source_rgba(*hexc('#1f7a70')); ctx.fill()     # door
    for wx in (-210, 210):
        circle(ctx, wx, -40, 44, hexc('#22252b')); circle(ctx, wx, -40, 18, hexc('#9aa1a8'))
    ctx.restore()

def pillar(ctx, x, level):
    ctx.rectangle(x - 46, 600, 92, FLOOR - 600); ctx.set_source_rgba(*hexc('#b9bec4')); ctx.fill()
    ctx.rectangle(x - 46, 1240, 92, 26); ctx.set_source_rgba(*hexc('#ffd166')); ctx.fill()
    for k in range(4): ctx.rectangle(x - 46 + k * 26, 1240, 13, 26); ctx.set_source_rgba(*hexc('#22223b')); ctx.fill()
    circle(ctx, x, 740, 58, hexc(LEVEL_COL[level])); circle(ctx, x, 740, 46, (1, 1, 1, 1))
    txt(ctx, "L%d" % level, x, 756, 44, hexc('#22223b'))

def carpark(ctx, t, level=1, scroll=0.0):
    mv.vgrad(ctx, '#7b8189', '#5f646b')
    ctx.rectangle(0, 600, W, 60); ctx.set_source_rgba(*hexc('#6a7078')); ctx.fill()          # ceiling beam
    for k in range(3):
        rrect(ctx, 90 + k * 340, 664, 220, 18, 9); ctx.set_source_rgba(*hexc('#f4fbff', 0.9 + 0.1 * math.sin(t * 40 + k))); ctx.fill()
    ctx.rectangle(0, 700, W, FLOOR - 700); ctx.set_source_rgba(*hexc('#a3a9b0')); ctx.fill()  # back wall
    ctx.rectangle(0, 960, W, 50); ctx.set_source_rgba(*hexc(LEVEL_COL[level])); ctx.fill()      # level stripe
    sp = 580
    for k in range(-1, 3):
        px = 250 + k * sp - (scroll % sp)
        pillar(ctx, px, level)
    ctx.rectangle(0, FLOOR, W, H - FLOOR); ctx.set_source_rgba(*hexc('#4f545b')); ctx.fill()
    csp = 300
    for k in range(-1, 5):
        cx = 120 + k * csp - (scroll % csp)
        ctx.set_line_width(6); ctx.set_source_rgba(1, 1, 1, 0.75)
        ctx.move_to(cx - 150, FLOOR + 10); ctx.line_to(cx - 190, H); ctx.stroke()
        car(ctx, cx, FLOOR + 10, 0.95, SILVERS[(k + int(scroll // csp)) % len(SILVERS)])
    ctx.set_source_rgba(*hexc('#ffd166', 0.8))                                                # painted arrow
    ax = 540 - (scroll * 1.3 % 700) + 350
    ctx.move_to(ax - 120, 1810); ctx.line_to(ax + 40, 1810); ctx.line_to(ax + 40, 1785); ctx.line_to(ax + 110, 1830); ctx.line_to(ax + 40, 1875); ctx.line_to(ax + 40, 1850); ctx.line_to(ax - 120, 1850); ctx.close_path(); ctx.fill()

def roof(ctx, t):
    g = cairo.LinearGradient(0, 0, 0, FLOOR); g.add_color_stop_rgb(0, *hexc('#3d3b7a')[:3]); g.add_color_stop_rgb(0.55, *hexc('#ff8c69')[:3]); g.add_color_stop_rgb(1, *hexc('#ffd6a5')[:3])
    ctx.set_source(g); ctx.rectangle(0, 0, W, FLOOR); ctx.fill()
    circle(ctx, 860, 980, 70, hexc('#fff1c1'))
    for bx, bw, bh in ((0, 160, 300), (150, 120, 420), (300, 180, 260), (560, 140, 380), (720, 200, 300), (940, 160, 440)):
        ctx.rectangle(bx, 1250 - bh, bw, bh); ctx.set_source_rgba(*hexc('#4b3f72', 0.85)); ctx.fill()
    ctx.rectangle(0, 1160, W, 100); ctx.set_source_rgba(*hexc('#9aa0a7')); ctx.fill()               # parapet
    ctx.rectangle(0, 1160, W, 14); ctx.set_source_rgba(*hexc('#c3c8ce')); ctx.fill()
    rrect(ctx, 80, 640, 300, 110, 18); ctx.set_source_rgba(*hexc(RED)); ctx.fill()                 # sign
    txt(ctx, "LEVEL 6", 230, 690, 40, (1, 1, 1, 1)); txt(ctx, "ROOF", 230, 736, 34, hexc('#ffd166'))
    ctx.rectangle(222, 750, 16, 410); ctx.set_source_rgba(*hexc('#6a7078')); ctx.fill()
    ctx.rectangle(0, 1260, W, H - 1260); ctx.set_source_rgba(*hexc('#5a5f66')); ctx.fill()
    car(ctx, 150, 1420, 0.9, SILVERS[1]); car(ctx, 1000, 1420, 0.9, SILVERS[3], -1)

def street(ctx, t):
    mv.vgrad(ctx, '#9fd8ff', '#e3f6ff')
    ctx.rectangle(0, 640, W, 820); ctx.set_source_rgba(*hexc('#b3b8be')); ctx.fill()                # car park building
    for row in range(4):
        ctx.rectangle(0, 700 + row * 190, W, 34); ctx.set_source_rgba(*hexc('#8c9198')); ctx.fill()
        for k in range(6): car(ctx, 90 + k * 190, 690 + row * 190 + 150, 0.42, SILVERS[(row + k) % 5])
    rrect(ctx, 820, 660, 140, 140, 20); ctx.set_source_rgba(*hexc('#1d5fbf')); ctx.fill(); txt(ctx, "P", 890, 770, 110, (1, 1, 1, 1))
    ctx.rectangle(0, 1440, W, 70); ctx.set_source_rgba(*hexc('#d9d4cc')); ctx.fill()                # footpath
    ctx.rectangle(0, 1500, W, H - 1500); ctx.set_source_rgba(*hexc('#c9c3ba')); ctx.fill()
    ctx.rectangle(0, 1500, W, 12); ctx.set_source_rgba(*hexc('#a59e94')); ctx.fill()

def bus_stop(ctx, x):
    ctx.rectangle(x - 7, 1040, 14, 470); ctx.set_source_rgba(*hexc('#6a7078')); ctx.fill()
    rrect(ctx, x - 70, 1000, 140, 120, 18); ctx.set_source_rgba(*hexc('#2a9d8f')); ctx.fill()
    txt(ctx, "BUS", x, 1050, 32, (1, 1, 1, 1)); txt(ctx, "42", x, 1100, 44, hexc('#ffd166'))

# ------------------------------------------------------------ character helpers
def kid_bob(t): return math.sin(t * 2 * math.pi * 1.6) * 3
def kid_pt(x, gy, s, t, lx, ly): return x + lx * s, gy + (ly + kid_bob(t)) * s
def wren_bob(t): return math.sin(t * 2 * math.pi * 1.1) * 5
def wren_pt(t, lx, ly, x=WX, s=WS, gy=GY): return x + lx * s, gy + (ly + wren_bob(t)) * s

def wren_bags(ctx, t, hand=(150, -200), right_bag=True, x=WX, gy=GY):
    """Wren in 'point' pose with a shopping bag on each hand."""
    wren(ctx, x, gy, WS, t, "point", expr="happy", hand=hand)
    lx, ly = wren_pt(t, -138, -235, x, WS, gy)
    shopping_bag(ctx, lx, ly - 26, '#ff8fab', 0.9, "S")
    if right_bag:
        rx, ry = wren_pt(t, hand[0], hand[1], x, WS, gy)
        shopping_bag(ctx, rx, ry - 26, '#4ea8de', 0.9, "%")

def leo_with_keys(ctx, t, expr, hands=(40, -230), gy=GY, x=LX, ang=0.0):
    kid(ctx, x, gy, LS, t, expr, hands)
    fx, fy = kid_pt(x, gy, LS, t, hands[0] + 18, hands[1])
    keys(ctx, fx + 6, fy - 22, 0.9, ang)
    return fx, fy

def sweat(ctx, x, y, t, a=1.0):
    for k in range(2):
        ph = (t * 1.5 + k * 0.5) % 1
        ctx.save(); ctx.translate(x + k * 120 - 60, y + ph * 70); ctx.scale(8, 12); circle(ctx, 0, 0, 1, hexc('#5ec8ff', a * (1 - ph))); ctx.restore()

# ------------------------------------------------------------ scenes
def s0(ctx, t, d):
    carpark(ctx, t, 1)
    n = int(lerp(14, 2347, ramp(t, 0.3, 2.2)))
    fx, fy = leo_with_keys(ctx, t, "smile" if t < 2.0 else "smug")
    wren_bags(ctx, t)
    bubble_ml(ctx, 400, 900, ["Easy. I'll just", "beep it."], 44, ramp(t, 2.1, 2.3), (LX, 1330))
    header(ctx, ease(t / 0.2 + 1), "SHOPPING CENTRE CAR PARK", "“Where did we park?”", "Every car is silver.", -0.3, t, main_size=56)
    meter(ctx, "SILVER CARS", "{:,}".format(n)); wm(ctx)

PRESS1 = [0.4 + 0.55 * k for k in range(7)]
def s1(ctx, t, d):
    lvl = min(5, 1 + int(t / 0.95))
    carpark(ctx, t, lvl, scroll=t * 320)
    walk = math.sin(t * 2 * math.pi * 2.2) * 6
    press = any(0 <= t - p < 0.18 for p in PRESS1)
    fx, fy = leo_with_keys(ctx, t, "flat" if t > 2.6 else "smile", hands=(40, -230 - (14 if press else 0)), gy=GY + walk)
    wren_bags(ctx, t, gy=GY - walk * 0.6)
    for p in PRESS1:
        a = 1 - clamp01((t - p) / 0.4) if t >= p else 0
        if a > 0: sfx(ctx, "BEEP!", fx - 130, fy - 130 - 40 * (1 - a), a, RED, 44, -0.12)
    bubble_ml(ctx, 400, 900, ["Must be", "upstairs."], 46, ramp(t, 3.0, 3.2), (LX, 1330))
    header(ctx, ease(t / 0.2), "PLAN A: BEEP IT", "Beep on every level.", "Nothing beeps back.", 1.6, t, main_size=56)
    meter(ctx, "LEVELS SEARCHED", "%d / 6" % lvl); wm(ctx)

def s2(ctx, t, d):
    roof(ctx, t)
    jumping = t < 2.8
    ph = t * 2.2
    jy = -abs(math.sin(math.pi * ph)) * 60 if jumping else 0
    rrect(ctx, LX - 90, GY - 40, 180, 50, 12); ctx.set_source_rgba(*hexc('#ffd166')); ctx.fill()   # wheel stop he stands on
    for k in range(3): ctx.rectangle(LX - 70 + k * 60, GY - 40, 26, 50); ctx.set_source_rgba(*hexc('#22223b')); ctx.fill()
    fx, fy = leo_with_keys(ctx, t, "shock" if t < 2.9 else "flat", hands=(0, -440), gy=GY - 40 + jy, ang=0.2 * math.sin(t * 9))
    sweat(ctx, LX, GY - 440 + jy, t)
    for k in range(7):
        p = (k + 0.5) / 2.2
        if p > 2.8: break
        a = 1 - clamp01((t - p) / 0.35) if t >= p else 0
        if a > 0: sfx(ctx, "BEEP!", fx + (170 if k % 2 else -170), fy - 30 - 40 * (1 - a), a, RED, 42, 0.12 if k % 2 else -0.12)
    wren_bags(ctx, t)
    bubble_ml(ctx, 420, 830, ["Somebody", "stole it!"], 46, ramp(t, 1.4, 1.6) * (1 - ramp(t, 2.7, 2.85)), (LX + 40, 1150))
    bubble_ml(ctx, 700, 860, ["Leo, love…"], 46, ramp(t, 3.0, 3.2), (WX - 30, 1040))
    header(ctx, ease(t / 0.2), "PLAN B: THE ROOF", "Fob to the sky.", "Still nothing.", 1.5, t, main_size=56)
    meter(ctx, "STEPS TODAY", "{:,}".format(int(lerp(6120, 11480, ramp(t, 0.1, 3.0))))); wm(ctx)

def s3(ctx, t, d):
    street(ctx, t)
    bx = lerp(1500, 560, ramp(t, 1.3, 2.2))
    bus(ctx, bx, 1480, 1.0)
    if 2.2 < t < 2.8:                                                            # air-brake puff
        for k in range(3):
            ph = (t - 2.2) / 0.6; circle(ctx, bx - 330 - k * 40 - ph * 60, 1440 - k * 20, 26 + ph * 30, (1, 1, 1, 0.7 * (1 - ph)))
    bus_stop(ctx, 140)
    look = t > 2.4
    kid(ctx, LX, GY, LS, t, "shock" if t < 2.4 else "flat", (40, -200) if look else (40, -230))
    fx, fy = kid_pt(LX, GY, LS, t, 58, -200 if look else -230)
    keys(ctx, fx + 6, fy - 22, 0.9 if not look else 1.15, 0.0)
    hand = (190, -640)
    wren(ctx, WX, GY, WS, t, "point", expr="happy", hand=hand)
    lx, ly = wren_pt(t, -138, -235); shopping_bag(ctx, lx, ly - 26, '#ff8fab', 0.9, "S")
    tx, ty = wren_pt(t, hand[0], hand[1])
    pop = ramp(t, 0.15, 0.45)
    bus_ticket(ctx, tx + 10, ty - 80, 0.55 + 0.45 * pop)
    if 0.35 < t < 0.75: burst(ctx, tx + 10, ty - 80, 1 - (t - 0.35) / 0.4, 190)
    bubble_ml(ctx, 400, 860, ["We came", "by bus, love."], 46, ramp(t, 0.6, 0.8) * (1 - ramp(t, 2.3, 2.45)), (WX - 120, 1120))
    bubble_ml(ctx, 400, 880, ["So I've been beeping…", "my house keys?"], 40, ramp(t, 2.5, 2.7), (LX, 1330))
    header(ctx, ease(t / 0.2), "THE TWIST", "They didn't drive.", "They came by BUS.", 0.9, t, main_size=56)
    meter(ctx, "CARS THEY OWN HERE", "0"); wm(ctx)

def s4(ctx, t, d):
    mv.vgrad(ctx, '#fff3e0', '#ffd6a5')
    pop = ease(t / 0.4)
    wren(ctx, 540, 1640, 1.0 * (0.92 + 0.08 * pop), t, "wave")
    bus(ctx, 900 + 4 * math.sin(t * 3), 1560, 0.36)
    keys(ctx, 200, 1480 + 8 * math.sin(t * 2.5), 1.3, 0.25 * math.sin(t * 2))
    a = ease(t / 0.3)
    ctext(ctx, "Wren: “We came by bus, love.”", 205 - (1 - a) * 20, 60, hexc('#22223b', a), maxw=980)
    ctext(ctx, "Leo: “I beeped my house keys.”", 290, 60, hexc(RED, ease((t - 0.5) / 0.3)), maxw=980)
    a2 = ease((t - 1.0) / 0.3)
    mv.font(ctx, 54); s_ = "@wrentrips"; e = ctx.text_extents(s_)
    rrect(ctx, (W - e.x_advance) / 2 - 40, 400, e.x_advance + 80, 100, 50); ctx.set_source_rgba(*hexc(RED, a2)); ctx.fill()
    ctx.move_to((W - e.x_advance) / 2, 468); ctx.set_source_rgba(1, 1, 1, a2); ctx.show_text(s_)
    ctext(ctx, "Follow for more Leo & Wren", 560, 44, hexc('#5c2a1e', ease((t - 1.4) / 0.3)), bold=False)
    ctext(ctx, "Tag someone who forgets where they parked", 625, 38, hexc('#5c2a1e', ease((t - 1.8) / 0.3)), bold=False, maxw=1000)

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
        picks = [(s0, 0.0), (s0, 1.5), (s0, 3.2), (s1, 0.45), (s1, 2.0), (s1, 3.6), (s2, 0.25), (s2, 2.0), (s2, 3.6), (s3, 0.5), (s3, 1.8), (s3, 3.6), (s4, 0.1), (s4, 2.6)]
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

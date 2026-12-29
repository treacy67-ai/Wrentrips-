"""ep64 - Reef lagoon snorkelling: the sign says 'Turtles seen here daily!'. Leo: 'Easy. Watch.' Plan A: wipe the mask: wipe, dive, FOG, 27 wipes, and a turtle swims past as a blurry green blob. Plan B: no mask: eyes open in salt water, SALT!, then a wave fills his snorkel: GLUG, and he spouts like a whale (a small fish rides the spout). Meanwhile Wren glides past in a glass-bottom boat with a cup of tea: 7 turtles, one waves at her. 'THAT'S CHEATING!'"""
import cairo, math, random, subprocess, os, sys
import make_video as mv
from make_video import W, H, hexc, circle, rrect, ctext, ease, wren
import ep4 as e4
from ep5 import kid
from ep7 import header
from ep9 import bubble_ml, burst

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep64"))
os.makedirs(OUT, exist_ok=True)
RED = '#e63946'; YEL = '#ffd166'; NAVY = '#22223b'; GREEN = '#06d6a0'
SEA_T, SEA_B = '#36c2d9', '#0a4f7a'
TURT, TURT_D, TURT_S = '#5fae5a', '#3d7d3a', '#a8d672'
def clamp01(x): return max(0.0, min(1.0, x))
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return ease(clamp01((t - a) / (b - a)))
def pop(t, t0, t1): return ramp(t, t0, t0 + 0.15) * (1 - ramp(t, t1 - 0.12, t1))
WL = 1240                    # water line (cut-away edge)
HZ = 1060                    # horizon
BED = 1760                   # seabed
LX, LS, LGY = 300, 0.95, 1400   # Leo treading water, chest at the water line
WX, WS = 860, 0.85              # Wren

def meter(ctx, label, val, a=1.0, col=YEL):
    rrect(ctx, 90, 524, 900, 60, 30); ctx.set_source_rgba(*hexc('#10132b', 0.92 * a)); ctx.fill()
    mv.font(ctx, 26); ctx.move_to(122, 564); ctx.set_source_rgba(1, 1, 1, a); ctx.show_text(label)
    mv.font(ctx, 34); e = ctx.text_extents(val); ctx.move_to(960 - e.x_advance, 566); ctx.set_source_rgba(*hexc(col, a)); ctx.show_text(val)

def wm(ctx):                 # bottom-left on the seabed, well below everyone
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

def kbob(t): return math.sin(t * 2 * math.pi * 1.6) * 3

# ------------------------------------------------------------ Leo + snorkel gear
def gear(ctx, mask, fog):
    """mask + snorkel in kid() local coords. mask: 'on' over the eyes or 'up' on the cap"""
    my = -310 if mask == "on" else -372
    ctx.set_line_width(9); ctx.set_source_rgba(*hexc('#1d3557'))
    ctx.move_to(-58, my - 6); ctx.line_to(-46, my - 6); ctx.stroke(); ctx.move_to(46, my - 6); ctx.line_to(58, my - 6); ctx.stroke()
    rrect(ctx, -50, my - 30, 100, 52, 20); ctx.set_source_rgba(*hexc('#bdeefb', 0.55)); ctx.fill()
    if fog > 0:
        rrect(ctx, -50, my - 30, 100, 52, 20); ctx.set_source_rgba(1, 1, 1, 0.92 * fog); ctx.fill()
    ctx.set_line_width(7); rrect(ctx, -50, my - 30, 100, 52, 20); ctx.set_source_rgba(*hexc('#1d3557')); ctx.stroke()
    ctx.set_line_width(4); ctx.set_source_rgba(1, 1, 1, 0.8); ctx.move_to(-36, my - 18); ctx.line_to(-24, my - 18); ctx.stroke()
    # snorkel up the right side
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(13); ctx.set_source_rgba(*hexc(YEL))
    ctx.move_to(14, -276); ctx.curve_to(60, -276, 66, -300, 66, -330); ctx.line_to(72, -432); ctx.stroke()
    rrect(ctx, 62, -446, 22, 20, 6); ctx.set_source_rgba(*hexc(RED)); ctx.fill()
    e4.ell(ctx, 10, -276, 13, 9, hexc('#1d3557'))

def leo(ctx, x, gy, t, mood="smile", hands=(0, -200), mask="on", fog=0.0, squint=False, puff=0.0):
    base = {"smile": "smile", "smug": "smug", "flat": "flat", "gasp": "flat"}[mood]
    kid(ctx, x, gy, LS, t, base, hands)
    ctx.save(); ctx.translate(x, gy); ctx.scale(LS, LS); ctx.translate(0, kbob(t))
    if squint:               # stinging salt-water eyes
        for ex in (-20, 20):
            circle(ctx, ex, -306, 12, hexc('#c68642')); circle(ctx, ex, -306, 12, hexc(RED, 0.35))
            ctx.set_line_width(5); ctx.set_source_rgba(*hexc('#2b2d42')); sg = 1 if ex < 0 else -1
            ctx.move_to(ex - 9 * sg, -314); ctx.line_to(ex + 7 * sg, -306); ctx.line_to(ex - 9 * sg, -298); ctx.stroke()
    if puff > 0:             # cheeks full of seawater
        for sg in (-1, 1): circle(ctx, sg * 40, -284, 10 + 14 * puff, hexc('#d9955a'))
        e4.ell(ctx, 0, -280, 8, 5, hexc('#7a3e2b'))
    if mood == "gasp" and puff <= 0:
        e4.ell(ctx, 0, -282, 22, 12, hexc('#c68642')); e4.ell(ctx, 0, -280, 11, 14, hexc('#7a3e2b'))
    if mask: gear(ctx, mask, fog)
    ctx.restore()

def snorkel_top(x, gy, t): return (x + LS * 78, gy + LS * (-446 + kbob(t)))

# ------------------------------------------------------------ sea life
def turtle(ctx, x, y, s=1.0, t=0.0, face=1, wave=False, seed=0.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s * face, s)
    sw = math.sin(t * 4 + seed)
    for fx, fy, base in ((40, -40, -0.6), (40, 40, 0.6), (-50, -36, -2.4), (-50, 36, 2.4)):
        rot = base + (0.35 * sw if fx > 0 else -0.25 * sw)
        if wave and fx > 0 and fy < 0: rot = -1.5 + 0.5 * math.sin(t * 12)
        e4.ell(ctx, fx + 30 * math.cos(rot), fy + 30 * math.sin(rot), 38 if fx > 0 else 22, 13, hexc(TURT), rot)
    e4.ell(ctx, 92, 0, 30, 24, hexc(TURT))
    circle(ctx, 104, -8, 7, hexc('#2b2d42')); circle(ctx, 106, -10, 2.5, (1, 1, 1, 1))
    ctx.set_line_width(3); ctx.set_source_rgba(*hexc('#2b2d42')); ctx.arc(104, 6, 9, 0.3, 1.6); ctx.stroke()
    e4.ell(ctx, 0, 0, 76, 56, hexc(TURT_D)); e4.ell(ctx, 0, -4, 66, 46, hexc('#8a6a3a'))
    ctx.set_line_width(3); ctx.set_source_rgba(*hexc('#5e4626'))
    for hx, hy in ((0, -4), (-36, -24), (36, -24), (-36, 18), (36, 18)):
        ctx.save(); ctx.translate(hx, hy); ctx.scale(1, 0.72)
        for k in range(6):
            a = k * math.pi / 3; px, py = 17 * math.cos(a), 17 * math.sin(a)
            (ctx.move_to if k == 0 else ctx.line_to)(px, py)
        ctx.close_path(); ctx.restore(); ctx.stroke()
    ctx.restore()

def fish(ctx, x, y, s=1.0, col='#ff9f1c', face=1, t=0.0, rot=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s * face, s)
    wag = 0.25 * math.sin(t * 14 + x * 0.01)
    ctx.save(); ctx.rotate(wag)
    ctx.move_to(-30, 0); ctx.line_to(-62, -22); ctx.line_to(-62, 22); ctx.close_path(); ctx.set_source_rgba(*hexc(col)); ctx.fill(); ctx.restore()
    e4.ell(ctx, 0, 0, 40, 24, hexc(col))
    ctx.rectangle(-6, -22, 10, 44); ctx.set_source_rgba(1, 1, 1, 0.8); ctx.fill()
    circle(ctx, 22, -5, 6, (1, 1, 1, 1)); circle(ctx, 23, -5, 3, hexc('#2b2d42'))
    ctx.restore()

_r = random.Random(64)
FISH = [(_r.uniform(0, 1), _r.uniform(0, 1), _r.choice(['#ff9f1c', '#ffd166', '#f72585', '#4cc9f0', '#ff6b6b']), _r.choice((-1, 1)), _r.uniform(0.5, 0.8)) for _ in range(9)]
CORAL = [(70, '#ff6b9a'), (210, '#ffb347'), (420, '#c77dff'), (640, '#ff6b6b'), (830, '#ffb347'), (1000, '#ff6b9a')]
BUB = [(_r.uniform(0, W), _r.uniform(0, 1), _r.uniform(4, 11)) for _ in range(30)]

def coral(ctx, x, y, col, s=1.0, t=0.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgba(*hexc(col))
    for k, (ang, ln) in enumerate(((-1.9, 120), (-1.4, 160), (-1.0, 110), (-1.6, 90))):
        sw = 0.05 * math.sin(t * 1.5 + k)
        ctx.set_line_width(22); ex, ey = ln * math.cos(ang + sw), ln * math.sin(ang + sw)
        ctx.move_to(0, 0); ctx.line_to(ex, ey); ctx.stroke(); circle(ctx, ex, ey, 16, hexc(col))
    for dx, r in ((-40, 34), (36, 28), (0, 40)): circle(ctx, dx, 6, r, hexc(col))
    ctx.restore()

def weed(ctx, x, y, h, t, seed):
    ctx.set_line_width(14); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgba(*hexc('#2d6a4f', 0.9))
    ctx.move_to(x, y)
    for k in range(1, 7): ctx.line_to(x + 16 * math.sin(t * 2 + k * 0.8 + seed), y - h * k / 6)
    ctx.stroke()

def reef(ctx, t, top, bed, fish_on=True, scale=1.0):
    g = cairo.LinearGradient(0, top, 0, H); g.add_color_stop_rgb(0, *hexc(SEA_T)[:3]); g.add_color_stop_rgb(1, *hexc(SEA_B)[:3])
    ctx.rectangle(0, top, W, H - top); ctx.set_source(g); ctx.fill()
    for k in range(5):                                    # light rays
        x0 = 100 + k * 230 + 30 * math.sin(t * 0.8 + k)
        ctx.move_to(x0, top); ctx.line_to(x0 + 90, top); ctx.line_to(x0 + 260, H); ctx.line_to(x0 + 120, H); ctx.close_path()
        ctx.set_source_rgba(1, 1, 1, 0.07); ctx.fill()
    ctx.move_to(0, bed)
    for k in range(13): ctx.line_to(k * 95, bed + 18 * math.sin(k * 1.3))
    ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path(); ctx.set_source_rgba(*hexc('#e9d8a6')); ctx.fill()
    for k, (cx, col) in enumerate(CORAL):
        weed(ctx, cx + 60, bed + 20, 150 * scale, t, k); coral(ctx, cx, bed + 30, col, 0.8 * scale, t)
    if fish_on:
        for fx, fy, col, fc, fs in FISH:
            x = (fx * (W + 300) + fc * t * 70) % (W + 300) - 150
            fish(ctx, x, lerp(top + 120, bed - 120, fy) + 12 * math.sin(t * 2 + fx * 9), fs * scale, col, fc, t)
    for bx, by, br in BUB:
        y = bed - ((by * (bed - top) + t * 120) % (bed - top))
        ctx.set_line_width(2.5); ctx.set_source_rgba(1, 1, 1, 0.6); ctx.arc(bx + 6 * math.sin(t * 3 + by * 9), y, br, 0, 2 * math.pi); ctx.stroke()

def sky(ctx, t):
    g = cairo.LinearGradient(0, 560, 0, HZ); g.add_color_stop_rgb(0, *hexc('#6fd1ff')[:3]); g.add_color_stop_rgb(1, *hexc('#dff6ff')[:3])
    ctx.rectangle(0, 0, W, HZ); ctx.set_source(g); ctx.fill()
    circle(ctx, 180, 720, 70, hexc('#fff1a8')); circle(ctx, 180, 720, 100, hexc('#fff1a8', 0.3))
    for cx, cy, s in ((560 + (t * 12) % 200, 700, 0.9), (900 + (t * 8) % 120, 860, 0.6)):
        for dx, dy, r in ((-60, 10, 44), (0, -14, 60), (64, 8, 46)): circle(ctx, cx + dx * s, cy + dy * s, r * s, (1, 1, 1, 0.92))
    # distant island with palms
    e4.ell(ctx, 560, HZ, 150, 34, hexc('#4f9d69'))
    for px in (520, 600):
        ctx.set_line_width(8); ctx.set_source_rgba(*hexc('#6b4423')); ctx.move_to(px, HZ - 20); ctx.curve_to(px + 6, HZ - 60, px + 14, HZ - 80, px + 10, HZ - 100); ctx.stroke()
        for a in (-2.6, -2.0, -1.1, -0.5): e4.ell(ctx, px + 10 + 30 * math.cos(a), HZ - 100 + 14 * math.sin(a), 32, 8, hexc('#2d6a4f'), a + math.pi / 2 - 1.57)
    # sea surface seen from above the cut-away
    g = cairo.LinearGradient(0, HZ, 0, WL); g.add_color_stop_rgb(0, *hexc('#2bb3d1')[:3]); g.add_color_stop_rgb(1, *hexc('#7fe3f0')[:3])
    ctx.rectangle(0, HZ, W, WL - HZ); ctx.set_source(g); ctx.fill()
    ctx.set_line_width(4); ctx.set_source_rgba(1, 1, 1, 0.5)
    for k in range(9):
        y = HZ + 20 + k * 20; x0 = (k * 173 + t * 40 * (1 if k % 2 else -1)) % (W + 200) - 100
        ctx.move_to(x0, y); ctx.line_to(x0 + 70 + k * 6, y); ctx.stroke()

def water_front(ctx, t):
    """tints everything below the water line and draws the rippled surface edge"""
    ctx.move_to(0, WL)
    for k in range(25): ctx.line_to(k * 45, WL + 6 * math.sin(t * 3 + k * 0.9))
    ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path(); ctx.set_source_rgba(*hexc('#0a6fa0', 0.28)); ctx.fill()
    ctx.set_line_width(6); ctx.set_source_rgba(1, 1, 1, 0.75)
    for k in range(25):
        ctx.line_to(k * 45, WL + 6 * math.sin(t * 3 + k * 0.9))
    ctx.stroke()

def beach(ctx):
    ctx.move_to(860, H); ctx.curve_to(820, BED - 40, 760, WL + 160, 700, WL + 30); ctx.curve_to(740, WL - 4, 800, WL - 10, W + 10, WL - 30)
    ctx.line_to(W + 10, H); ctx.close_path(); ctx.set_source_rgba(*hexc('#f1dca7')); ctx.fill()


def sign(ctx, x, y):
    ctx.rectangle(x - 8, y, 16, 170); ctx.set_source_rgba(*hexc('#6b4423')); ctx.fill()
    rrect(ctx, x - 120, y - 70, 240, 110, 14); ctx.set_source_rgba(*hexc('#fff3c4')); ctx.fill()
    ctx.set_line_width(5); rrect(ctx, x - 120, y - 70, 240, 110, 14); ctx.set_source_rgba(*hexc('#c9822f')); ctx.stroke()
    txt(ctx, "TURTLES", x, y - 22, 34, hexc(TURT_D)); txt(ctx, "seen daily!", x, y + 20, 28, hexc(RED), bold=False)

def boat_ticket(ctx, x, y, s=1.0, rot=-0.1):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    rrect(ctx, -80, -46, 160, 92, 10); ctx.set_source_rgba(*hexc('#fff3c4')); ctx.fill()
    ctx.set_line_width(3); ctx.set_source_rgba(*hexc('#c9822f')); rrect(ctx, -74, -40, 148, 80, 8); ctx.stroke()
    txt(ctx, "GLASS", 0, -6, 24, hexc('#1d3557')); txt(ctx, "BOTTOM BOAT", 0, 22, 18, hexc(RED))
    ctx.restore()

def teacup(ctx, x, y):
    rrect(ctx, x - 26, y - 44, 52, 44, 10); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill(); e4.ell(ctx, x, y + 4, 44, 8, (1, 1, 1, 1))
    ctx.set_line_width(6); ctx.set_source_rgba(1, 1, 1, 1); ctx.arc(x + 30, y - 24, 12, -1.4, 1.4); ctx.stroke()
    e4.ell(ctx, x, y - 42, 22, 5, hexc('#b5733b'))
    for k in range(2):
        ctx.set_line_width(4); ctx.set_source_rgba(1, 1, 1, 0.6); ctx.move_to(x - 8 + 16 * k, y - 56); ctx.curve_to(x - 18 + 16 * k, y - 76, x + 2 + 16 * k, y - 86, x - 8 + 16 * k, y - 104); ctx.stroke()

def boat(ctx, x, t):
    """glass-bottom boat hull; (x) = centre; floats at the water line"""
    y = WL + 4 * math.sin(t * 2.2)
    ctx.move_to(x - 260, y - 90); ctx.line_to(x + 260, y - 90); ctx.curve_to(x + 250, y + 10, x + 200, y + 60, x + 150, y + 70)
    ctx.line_to(x - 150, y + 70); ctx.curve_to(x - 200, y + 60, x - 250, y + 10, x - 260, y - 90); ctx.close_path()
    ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    ctx.rectangle(x - 260, y - 90, 520, 22); ctx.set_source_rgba(*hexc('#1d3557')); ctx.fill()
    ctx.rectangle(x - 240, y - 40, 480, 10); ctx.set_source_rgba(*hexc(RED)); ctx.fill()
    txt(ctx, "GLASS BOTTOM TOURS", x, y - 2, 28, hexc('#1d3557'))
    rrect(ctx, x - 120, y + 40, 240, 34, 12); ctx.set_source_rgba(*hexc('#bdeefb', 0.95)); ctx.fill()
    ctx.move_to(x - 120, y + 74); ctx.line_to(x + 120, y + 74); ctx.line_to(x + 230, BED - 60); ctx.line_to(x - 230, BED - 60); ctx.close_path()
    ctx.set_source_rgba(1, 1, 1, 0.08); ctx.fill()
    # little flag
    ctx.set_line_width(5); ctx.set_source_rgba(*hexc('#6b4423')); ctx.move_to(x + 230, y - 90); ctx.line_to(x + 230, y - 230); ctx.stroke()
    fl = 10 * math.sin(t * 6)
    ctx.move_to(x + 230, y - 230); ctx.line_to(x + 300, y - 212 + fl); ctx.line_to(x + 230, y - 194); ctx.close_path(); ctx.set_source_rgba(*hexc(YEL)); ctx.fill()

def bubbles_from(ctx, x, y, t, t0, n=6):
    for k in range(n):
        ph = ((t - t0) * 1.2 + k / n) % 1
        circle(ctx, x + 12 * math.sin(ph * 9 + k), y - ph * 220, 6 + 6 * (k % 3), (1, 1, 1, 0.55 * (1 - ph)))

# ------------------------------------------------------------ scenes
def s0(ctx, t, d):
    sky(ctx, t); reef(ctx, t, WL, BED); beach(ctx)
    turtle(ctx, lerp(-200, 520, t / d), 1600, 0.85, t, 1)          # the turtle he could be seeing
    leo(ctx, LX, LGY, t, "smug" if t > 2.0 else "smile", (40, -340) if 0.3 < t < 1.9 else (0, -190), "on", 0.0)
    wren(ctx, WX, WL - 14, WS, t, "point", expr="happy", hand=(150, -330))
    boat_ticket(ctx, WX + 150 * WS + 20, WL - 14 + (-330 - 30) * WS, 0.9)
    water_front(ctx, t)
    bubble_ml(ctx, 520, 790, ["Mask on, love?"], 42, pop(t, 0.5, 1.9), (WX - 70, WL - 14 - 470 * WS))
    bubble_ml(ctx, 360, 880, ["Turtle, here", "I come!"], 44, ramp(t, 2.0, 2.2), (LX, LGY - 400))
    header(ctx, ease(t / 0.2 + 1), "SNORKELLING THE REEF", "“Turtles seen here daily!”", "Leo: “Easy. Watch.”", -0.3, t, main_size=54)
    meter(ctx, "TURTLES LEO HAS SEEN", "0"); wm(ctx)

LENS = (110, 640, 970, 1440)
def lens_path(ctx):
    x0, y0, x1, y1 = LENS; r = 170; cx = (x0 + x1) / 2
    ctx.new_path(); ctx.move_to(x0 + r, y0); ctx.line_to(x1 - r, y0); ctx.arc(x1 - r, y0 + r, r, -math.pi / 2, 0)
    ctx.line_to(x1, y1 - r); ctx.arc(x1 - r, y1 - r, r, 0, math.pi / 2)
    ctx.line_to(cx + 120, y1); ctx.curve_to(cx + 80, y1, cx + 70, y1 - 150, cx, y1 - 150); ctx.curve_to(cx - 70, y1 - 150, cx - 80, y1, cx - 120, y1)
    ctx.line_to(x0 + r, y1); ctx.arc(x0 + r, y1 - r, r, math.pi / 2, math.pi); ctx.line_to(x0, y0 + r); ctx.arc(x0 + r, y0 + r, r, math.pi, 1.5 * math.pi); ctx.close_path()

WIPES = ((0.3, 0.65), (1.5, 1.85), (2.7, 3.05))
FOGMAX = 0.93
_fr = random.Random(7)
FOGB = [(_fr.uniform(110, 970), _fr.uniform(640, 1440), _fr.uniform(40, 110)) for _ in range(40)]
def s1(ctx, t, d):
    ctx.set_source_rgba(*hexc('#0d1b2a')); ctx.paint()
    ctx.save(); lens_path(ctx); ctx.clip()
    reef(ctx, t, 560, 1360, scale=1.3)
    if t > 3.0:                                              # the turtle swims right past him
        turtle(ctx, lerp(1250, -250, (t - 3.0) / 1.4), 1050, 2.0, t, -1)
    fog, fx = FOGMAX, None
    for a, b in WIPES:
        if a <= t < b: fx = lerp(40, 1060, (t - a) / (b - a))
        if t >= b: fog = FOGMAX * ramp(t, b + 0.2, b + 0.8)
    if fx is not None:
        ctx.save(); ctx.rectangle(fx, 0, W, H); ctx.clip()
    if fog > 0 or fx is not None:
        f = FOGMAX if fx is not None else fog
        ctx.set_source_rgba(0.93, 0.97, 1.0, 0.78 * f); ctx.paint()
        for bx, by, br in FOGB: circle(ctx, bx, by, br, (1, 1, 1, 0.35 * f))
    if fx is not None: ctx.restore()
    ctx.restore()
    ctx.set_line_width(36); lens_path(ctx); ctx.set_source_rgba(*hexc('#1d3557')); ctx.stroke()
    ctx.set_line_width(5); lens_path(ctx); ctx.set_source_rgba(1, 1, 1, 0.25); ctx.stroke()
    txt(ctx, "LEO'S VIEW", 540, 1540, 30, (1, 1, 1, 0.55))
    if fx is not None:                                       # his finger squeaking across the glass
        rrect(ctx, fx - 45, 980, 90, 700, 45); ctx.set_source_rgba(*hexc('#c68642')); ctx.fill()
        rrect(ctx, fx - 30, 994, 60, 50, 22); ctx.set_source_rgba(*hexc('#e8b48a')); ctx.fill()
    for i, (a, b) in enumerate(WIPES):
        sfx(ctx, "SQUEAK!", 790, 1620, pop(t, a, b + 0.15), '#1d3557', 44, 0.08)
        if i < 2: sfx(ctx, "FOG.", 540, 1060, pop(t, b + 0.65, b + 1.15), '#1d3557', 70, -0.06)
    bubble_ml(ctx, 540, 1680, ["Was that a", "TURTLE?!"], 46, ramp(t, 3.7, 3.9), (540, 1900))
    header(ctx, ease(t / 0.2), "PLAN A: WIPE THE MASK", "Wipe. Dive. Fog.", "Wipe. Dive. Fog. Again.", 1.5, t, main_size=58)
    meter(ctx, "MASK WIPES", "%d" % int(round(lerp(1, 27, ramp(t, 0.3, 3.4))))); wm(ctx)

DUCK0, DUCK1 = 0.3, 1.4
WAVE0, WAVE1 = 1.9, 2.7
SPOUT = 2.95
def s2(ctx, t, d):
    sky(ctx, t); reef(ctx, t, WL, BED)
    x = 420
    dy = 300 * (ramp(t, DUCK0, DUCK0 + 0.3) - ramp(t, DUCK1, DUCK1 + 0.3))
    under = DUCK0 + 0.2 < t < DUCK1 + 0.2
    mask = "up" if t < 1.75 else "on"
    puff = ramp(t, 2.45, 2.6) * (1 - ramp(t, SPOUT, SPOUT + 0.15))
    mood = "smile" if t < DUCK0 else ("gasp" if t > SPOUT + 0.9 else "flat")
    leo(ctx, x, LGY + dy, t, mood, (0, -190) if t < 1.7 else (40, -340) if t < 1.9 else (0, -190), mask,
        0.0, squint=DUCK0 + 0.4 < t < 2.0, puff=puff)
    if under: bubbles_from(ctx, x + 20, LGY + dy - 300, t, DUCK0)
    water_front(ctx, t)
    # the wave rolls in from the right
    if WAVE0 <= t < WAVE1 + 0.4:
        k = (t - WAVE0) / (WAVE1 - WAVE0); cx = lerp(W + 300, -420, k)
        ctx.move_to(cx - 420, WL + 10); ctx.curve_to(cx - 260, WL - 30, cx - 120, WL - 330, cx + 40, WL - 340)
        ctx.curve_to(cx + 150, WL - 345, cx + 200, WL - 280, cx + 160, WL - 230); ctx.curve_to(cx + 120, WL - 200, cx + 120, WL - 250, cx + 160, WL - 230)
        ctx.curve_to(cx + 260, WL - 120, cx + 380, WL - 20, cx + 520, WL + 10); ctx.close_path()
        ctx.set_source_rgba(*hexc('#2bb3d1', 0.94)); ctx.fill()
        for j in range(7): circle(ctx, cx - 60 + j * 40, WL - 330 + 12 * math.sin(j * 1.7), 24, (1, 1, 1, 0.95))
    if t >= SPOUT:                                           # thar she blows
        sx, sy = snorkel_top(x, LGY, t); k = clamp01((t - SPOUT) / 0.35); fade = 1 - ramp(t, SPOUT + 0.8, SPOUT + 1.2)
        top = sy - 250 * k
        for j in range(12):
            u = j / 11; circle(ctx, sx + 8 * math.sin(t * 20 + j), lerp(sy, top, u), 18 + 16 * u, hexc('#7fe3f0', 0.9 * fade))
        for j in range(8):
            a = -math.pi / 2 + (j - 3.5) * 0.35; ph = clamp01((t - SPOUT - 0.3) / 0.9)
            circle(ctx, sx + math.cos(a) * 160 * ph, top + math.sin(a) * 100 * ph + 260 * ph * ph, 10, hexc('#7fe3f0', 0.9 * (1 - ph)))
        fy = top - 30 - 40 * math.sin(math.pi * clamp01((t - SPOUT - 0.2) / 1.3))
        fish(ctx, sx + 30 * ramp(t, SPOUT + 0.4, SPOUT + 1.4), fy, 0.8, '#ff9f1c', 1, t, rot=t * 6)
    sfx(ctx, "SALT!", 760, 1520, pop(t, DUCK0 + 0.45, DUCK1 + 0.1), RED, 66, -0.08)
    sfx(ctx, "GLUG!", 760, 900, pop(t, 2.35, 2.95), '#1d3557', 60, 0.08)
    sfx(ctx, "PFFSHH!", 790, 820, pop(t, SPOUT + 0.05, SPOUT + 0.85), RED, 60, -0.06)
    bubble_ml(ctx, 770, 990, ["Totally pro."], 44, ramp(t, 3.9, 4.05), (x + 40, LGY - 360))
    header(ctx, ease(t / 0.2), "PLAN B: NO MASK", "Eyes open. In salt water.", "Then a wave.", WAVE0, t, main_size=54)
    ml = 0.2 * ramp(t, DUCK0, DUCK1) + 1.2 * ramp(t, 2.3, 2.9)
    meter(ctx, "SEAWATER SWALLOWED", "%.1f L" % ml, col=RED if ml > 1 else YEL); wm(ctx)

BOAT_IN = 1.0
TURTLES = [(560, 1470, 0.7, 1, 1.2), (900, 1520, 0.75, -1, 1.35), (700, 1600, 0.9, 1, 1.5), (1010, 1660, 0.6, -1, 1.6),
           (470, 1640, 0.6, 1, 1.75), (820, 1700, 0.65, 1, 1.85), (640, 1420, 0.8, -1, 2.0)]
def s3(ctx, t, d):
    sky(ctx, t); reef(ctx, t, WL, BED)
    bx = lerp(1400, 760, ramp(t, 0.0, BOAT_IN))
    for i, (tx, ty, ts, tf, t0) in enumerate(TURTLES):
        a = ramp(t, t0, t0 + 0.4)
        if a > 0: turtle(ctx, tx + (1 - a) * 300 * tf * -1, ty, ts, t, tf, wave=(i == 6 and t > 2.2), seed=i)
    leo(ctx, 250, LGY, t, "gasp" if t > 2.9 else "flat", (0, -190), "on", 0.9)
    hx, hy = 150, -330; wgy = WL + 30
    wren(ctx, bx, wgy, WS, t, "point", expr="happy", hand=(hx, hy))
    teacup(ctx, bx + hx * WS + 6, wgy + hy * WS + 6)
    boat(ctx, bx, t)
    water_front(ctx, t)
    bubble_ml(ctx, 420, 770, ["Lovely turtles,", "love."], 42, pop(t, 1.3, 2.8), (bx - 70, wgy - 470 * WS))
    bubble_ml(ctx, 380, 860, ["THAT'S", "CHEATING!"], 50, ramp(t, 2.95, 3.15), (250, LGY - 400))
    if t > 2.0: burst(ctx, 640, 1420, 1 - clamp01((t - 2.0) / 0.4), 140)
    header(ctx, ease(t / 0.2), "MEANWHILE...", "Wren took the glass-bottom boat.", "With a cuppa.", 1.0, t, main_size=50)
    if t < 2.0: meter(ctx, "TURTLES LEO HAS SEEN", "0", col=RED)
    else: meter(ctx, "TURTLES WREN HAS SEEN", "%d" % min(7, 1 + int((t - 2.0) * 12)), col=GREEN)
    wm(ctx)

def mask_prop(ctx, x, y, s=1.0, rot=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    ctx.set_line_width(14); ctx.set_source_rgba(*hexc('#1d3557')); ctx.arc(0, 30, 120, math.pi * 1.05, math.pi * 1.95); ctx.stroke()
    rrect(ctx, -100, -40, 200, 100, 36); ctx.set_source_rgba(*hexc('#bdeefb', 0.9)); ctx.fill()
    rrect(ctx, -100, -40, 200, 100, 36); ctx.set_source_rgba(1, 1, 1, 0.6); ctx.fill()
    ctx.set_line_width(12); rrect(ctx, -100, -40, 200, 100, 36); ctx.set_source_rgba(*hexc('#1d3557')); ctx.stroke()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(22); ctx.set_source_rgba(*hexc(YEL))
    ctx.move_to(110, 40); ctx.curve_to(150, 40, 150, 0, 150, -40); ctx.line_to(150, -200); ctx.stroke()
    ctx.restore()

def s4(ctx, t, d):
    mv.vgrad(ctx, '#fff3e0', '#ffd6a5')
    pp = ease(t / 0.4)
    wren(ctx, 540, 1640, 1.0 * (0.92 + 0.08 * pp), t, "wave")
    turtle(ctx, 880, 1580, 0.9, t, -1, wave=True)
    mask_prop(ctx, 190, 1560, 0.7, -0.15 + 0.05 * math.sin(t * 2))
    a = ease(t / 0.3)
    ctext(ctx, "Wren: “Why get wet, love?”", 205 - (1 - a) * 20, 58, hexc('#22223b', a), maxw=1000)
    ctext(ctx, "Leo: “The turtle waved at HER.”", 290, 56, hexc(RED, ease((t - 0.5) / 0.3)), maxw=1000)
    a2 = ease((t - 1.0) / 0.3)
    mv.font(ctx, 54); s_ = "@wrentrips"; e = ctx.text_extents(s_)
    rrect(ctx, (W - e.x_advance) / 2 - 40, 400, e.x_advance + 80, 100, 50); ctx.set_source_rgba(*hexc(RED, a2)); ctx.fill()
    ctx.move_to((W - e.x_advance) / 2, 468); ctx.set_source_rgba(1, 1, 1, a2); ctx.show_text(s_)
    ctext(ctx, "Follow for more Leo & Wren", 560, 44, hexc('#5c2a1e', ease((t - 1.4) / 0.3)), bold=False)
    ctext(ctx, "Tag your snorkel buddy", 625, 38, hexc('#5c2a1e', ease((t - 1.8) / 0.3)), bold=False, maxw=1000)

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
        picks = [(s0, 0.0), (s0, 1.2), (s0, 3.2), (s1, 0.45), (s1, 1.2), (s1, 3.2), (s1, 4.0), (s2, 1.0), (s2, 2.2), (s2, 3.3), (s2, 4.2), (s3, 1.8), (s3, 3.5), (s4, 2.6)]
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

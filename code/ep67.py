"""ep67 - Caravan park, Site 7: Leo: 'I'll reverse the campervan in. Easy.' Plan A: just reverse: BEEP BEEP CLONK, into the power post, forward, back, CLONK, 14-point turn, still not in. Plan B: the reversing camera: the whole screen is one duck. QUACK. He honks: now there are 9 ducks. Wren points at the sign above the site: DRIVE-THROUGH SITE. One lap later Leo rolls in forwards, first go. 'It's a drive-through, love.' '14 point turns. 9 ducks.'"""
import cairo, math, random, subprocess, os, sys
import make_video as mv
from make_video import W, H, hexc, circle, rrect, ctext, ease, wren
import ep4 as e4
from ep7 import header
from ep9 import bubble_ml, burst

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep67"))
os.makedirs(OUT, exist_ok=True)
RED = '#e63946'; YEL = '#ffd166'; NAVY = '#22223b'; GREEN = '#06d6a0'
def clamp01(x): return max(0.0, min(1.0, x))
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return ease(clamp01((t - a) / (b - a)))
def pop(t, t0, t1): return ramp(t, t0, t0 + 0.15) * (1 - ramp(t, t1 - 0.12, t1))
GY = 1720
WX, WS = 125, 0.75              # Wren, far left
POSTX = 300                     # powered-site post
SITE_X = 625                    # van centre when parked properly

def meter(ctx, label, val, a=1.0, col=YEL):
    rrect(ctx, 90, 524, 900, 60, 30); ctx.set_source_rgba(*hexc('#10132b', 0.92 * a)); ctx.fill()
    mv.font(ctx, 26); ctx.move_to(122, 564); ctx.set_source_rgba(1, 1, 1, a); ctx.show_text(label)
    mv.font(ctx, 34); e = ctx.text_extents(val); ctx.move_to(960 - e.x_advance, 566); ctx.set_source_rgba(*hexc(col, a)); ctx.show_text(val)

def wm(ctx):                 # bottom-left on the grass, below Wren's feet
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

# ------------------------------------------------------------ caravan park
_r = random.Random(67)
TUFTS = [(_r.uniform(0, W), _r.uniform(1300, 1900)) for _ in range(38)]
GRAVEL = [(_r.uniform(330, 930), _r.uniform(1668, 1752), _r.uniform(3, 7)) for _ in range(70)]

def gum(ctx, x, y, s, t, ph=0.0):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(26 * s); ctx.set_source_rgba(*hexc('#e8dccb'))
    ctx.move_to(x, y); ctx.curve_to(x - 10 * s, y - 120 * s, x + 20 * s, y - 200 * s, x + 5 * s, y - 300 * s); ctx.stroke()
    sw = 6 * math.sin(t * 1.3 + ph)
    for dx, dy, r in ((-70, -330, 80), (40, -360, 90), (0, -430, 80), (90, -300, 60), (-100, -270, 55)):
        circle(ctx, x + (dx + sw) * s, y + dy * s, r * s, hexc('#6a9f6a' if dx % 20 else '#5b8f5e'))

def park(ctx, t, sign_hi=0.0):
    g = cairo.LinearGradient(0, 0, 0, 1250); g.add_color_stop_rgb(0, *hexc('#8fd3f4')[:3]); g.add_color_stop_rgb(1, *hexc('#fdf1d8')[:3])
    ctx.rectangle(0, 0, W, 1260); ctx.set_source(g); ctx.fill()
    circle(ctx, 200, 760, 110, hexc('#fff6c7', 0.4)); circle(ctx, 200, 760, 66, hexc('#fff0a6'))
    mv.cloud(ctx, (560 + t * 10) % (W + 300) - 150, 720, 0.5); mv.cloud(ctx, (980 + t * 7) % (W + 300) - 150, 860, 0.38)
    # far hills
    ctx.move_to(0, 1130); ctx.curve_to(220, 1020, 420, 1080, 600, 1110); ctx.curve_to(780, 1040, 950, 1010, W, 1090); ctx.line_to(W, 1260); ctx.line_to(0, 1260); ctx.close_path()
    ctx.set_source_rgba(*hexc('#a8cf8e')); ctx.fill()
    gum(ctx, 70, 1260, 0.9, t); gum(ctx, 1010, 1250, 1.0, t, 1.2)
    # neighbours' caravan in the distance
    rrect(ctx, 820, 1140, 170, 95, 30); ctx.set_source_rgba(*hexc('#fff8ec')); ctx.fill()
    ctx.rectangle(820, 1190, 170, 14); ctx.set_source_rgba(*hexc('#f4a261')); ctx.fill()
    rrect(ctx, 845, 1158, 50, 28, 6); ctx.set_source_rgba(*hexc('#a8dadc')); ctx.fill()
    circle(ctx, 880, 1238, 14, hexc('#333344'))
    # bunting
    ctx.set_line_width(3); ctx.set_source_rgba(*hexc('#8a6a4a')); ctx.move_to(0, 960); ctx.curve_to(300, 1010, 700, 1010, W, 950); ctx.stroke()
    for k in range(13):
        u = (k + 0.5) / 13; bx = u * W; by = 960 + 50 * 4 * u * (1 - u) * 1.0 - 8 * u
        ctx.move_to(bx - 18, by); ctx.line_to(bx + 18, by); ctx.line_to(bx, by + 34 + 3 * math.sin(t * 3 + k)); ctx.close_path()
        ctx.set_source_rgba(*hexc(('#e63946', '#ffd166', '#06d6a0', '#4cc9f0')[k % 4])); ctx.fill()
    # lawn
    g = cairo.LinearGradient(0, 1250, 0, H); g.add_color_stop_rgb(0, *hexc('#9ad87f')[:3]); g.add_color_stop_rgb(1, *hexc('#62b85e')[:3])
    ctx.rectangle(0, 1250, W, H - 1250); ctx.set_source(g); ctx.fill()
    for k in range(10):                                                  # low hedge along the back
        circle(ctx, k * 120 - 10, 1272, 48, hexc('#4f9a52')); circle(ctx, k * 120 + 50, 1262, 40, hexc('#5aab5c'))
    ctx.set_line_width(4); ctx.set_source_rgba(*hexc('#4a9e47'))
    for x, y in TUFTS:
        ctx.move_to(x - 8, y); ctx.line_to(x - 12, y - 16); ctx.move_to(x, y); ctx.line_to(x, y - 20); ctx.move_to(x + 8, y); ctx.line_to(x + 12, y - 16); ctx.stroke()
    # gravel pad for site 7
    rrect(ctx, 320, 1660, 620, 100, 20); ctx.set_source_rgba(*hexc('#d8c8a8')); ctx.fill()
    for x, y, r in GRAVEL: circle(ctx, x, y, r, hexc('#bfae8c'))
    # the sign nobody reads
    for px in (420, 700): ctx.rectangle(px - 7, 1200, 14, 470); ctx.set_source_rgba(*hexc('#7a5230')); ctx.fill()
    rrect(ctx, 350, 1105, 420, 110, 16); ctx.set_source_rgba(*hexc('#1f6f50')); ctx.fill()
    ctx.set_line_width(5); ctx.set_source_rgba(1, 1, 1, 0.9); rrect(ctx, 358, 1113, 404, 94, 12); ctx.stroke()
    txt(ctx, "SITE 7", 560, 1150, 30, hexc(YEL))
    txt(ctx, "DRIVE-THROUGH", 525, 1195, 34, (1, 1, 1, 1))
    ctx.move_to(690, 1172); ctx.line_to(716, 1172); ctx.line_to(716, 1160); ctx.line_to(740, 1181); ctx.line_to(716, 1202); ctx.line_to(716, 1190); ctx.line_to(690, 1190); ctx.close_path()
    ctx.set_source_rgba(*hexc(YEL)); ctx.fill()
    if sign_hi > 0:
        r = 1 + 0.06 * math.sin(t * 14)
        ctx.save(); ctx.translate(560, 1160); ctx.scale(r, r)
        ctx.new_path(); ctx.save(); ctx.scale(250, 95); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
        ctx.set_line_width(10); ctx.set_source_rgba(*hexc(RED, sign_hi)); ctx.stroke(); ctx.restore()

def power_post(ctx, tilt=0.0, t=0.0):
    ctx.save(); ctx.translate(POSTX, GY - 20); ctx.rotate(tilt)
    ctx.rectangle(-9, -200, 18, 200); ctx.set_source_rgba(*hexc('#8a9199')); ctx.fill()
    rrect(ctx, -34, -290, 68, 110, 12); ctx.set_source_rgba(*hexc('#2a9d8f')); ctx.fill()
    ctx.move_to(4, -270); ctx.line_to(-12, -232); ctx.line_to(2, -232); ctx.line_to(-6, -200); ctx.line_to(14, -242); ctx.line_to(0, -242); ctx.close_path(); ctx.set_source_rgba(*hexc(YEL)); ctx.fill()
    ctx.restore()

# ------------------------------------------------------------ campervan (front faces right)
def leo_head(ctx, x, y, s, t, expr="flat"):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    circle(ctx, 0, 0, 56, hexc('#c68642'))
    ctx.arc(0, -14, 60, math.pi, 2 * math.pi); ctx.close_path(); ctx.set_source_rgba(*hexc('#2a9d8f')); ctx.fill()
    rrect(ctx, -2, -26, 78, 16, 8); ctx.set_source_rgba(*hexc('#1f7a70')); ctx.fill()
    circle(ctx, -34, 22, 10, hexc('#f28b82', 0.45)); circle(ctx, 34, 22, 10, hexc('#f28b82', 0.45))
    ph = (t + 1.3) % 3.0; sy = 0.12 if ph < 0.12 else 1.0
    if expr == "shock":
        for ex in (-20, 20): circle(ctx, ex, 6, 11, (1, 1, 1, 1)); circle(ctx, ex, 6, 5, hexc('#2b2d42'))
    else:
        for ex in (-20, 20):
            ctx.save(); ctx.translate(ex, 6); ctx.scale(1, sy); circle(ctx, 0, 0, 6, hexc('#2b2d42')); ctx.restore()
    ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgba(*hexc('#7a3e2b'))
    if expr == "smile": ctx.arc(0, 22, 18, math.radians(20), math.radians(160)); ctx.stroke()
    elif expr == "smug":
        ctx.move_to(-16, 30); ctx.curve_to(-4, 38, 10, 36, 20, 24); ctx.stroke()
        ctx.set_source_rgba(*hexc('#2b2d42')); ctx.move_to(8, -12); ctx.line_to(30, -18); ctx.stroke()
    elif expr == "worry": ctx.arc(0, 44, 14, math.pi + 0.3, 2 * math.pi - 0.3); ctx.stroke()
    elif expr == "shock":
        ctx.save(); ctx.translate(0, 36); ctx.scale(10, 13); circle(ctx, 0, 0, 1, hexc('#7a1f2b')); ctx.restore()
    else: ctx.move_to(-12, 34); ctx.line_to(12, 34); ctx.stroke()
    ctx.restore()

def wheel(ctx, x, y, ang):
    circle(ctx, x, y, 56, hexc('#23232f')); circle(ctx, x, y, 30, hexc('#d9dde3'))
    ctx.set_line_width(6); ctx.set_source_rgba(*hexc('#9aa1ab'))
    for k in range(3):
        a = ang + k * math.pi / 3; ctx.move_to(x - math.cos(a) * 26, y - math.sin(a) * 26); ctx.line_to(x + math.cos(a) * 26, y + math.sin(a) * 26); ctx.stroke()
    circle(ctx, x, y, 8, hexc('#6c757d'))

def van(ctx, x, t, tilt=0.0, expr="flat", rev=False, moving=False):
    bob = 2.5 * math.sin(t * 30) if moving else 1.2 * math.sin(t * 18)
    ctx.save(); ctx.translate(0, 0)
    e4.ell(ctx, x, GY - 2, 320, 20, (0, 0, 0, 0.16))
    ctx.translate(x, GY - 50); ctx.rotate(tilt); ctx.translate(-x, -(GY - 50))
    ang = -x / 56.0
    y0 = GY + bob
    # body: rear box + cab
    ctx.move_to(x - 300, y0 - 110); ctx.line_to(x - 300, y0 - 440); ctx.curve_to(x - 300, y0 - 470, x - 290, y0 - 480, x - 260, y0 - 480)
    ctx.line_to(x + 110, y0 - 480); ctx.curve_to(x + 140, y0 - 480, x + 150, y0 - 470, x + 150, y0 - 430)
    ctx.line_to(x + 240, y0 - 430); ctx.line_to(x + 305, y0 - 290); ctx.line_to(x + 312, y0 - 110); ctx.close_path()
    ctx.set_source_rgba(*hexc('#fff4e0')); ctx.fill()
    ctx.save()
    ctx.rectangle(x - 300, y0 - 480, 620, 200); ctx.clip()
    ctx.move_to(x - 300, y0 - 110); ctx.line_to(x - 300, y0 - 440); ctx.curve_to(x - 300, y0 - 470, x - 290, y0 - 480, x - 260, y0 - 480)
    ctx.line_to(x + 110, y0 - 480); ctx.curve_to(x + 140, y0 - 480, x + 150, y0 - 470, x + 150, y0 - 430)
    ctx.line_to(x + 240, y0 - 430); ctx.line_to(x + 305, y0 - 290); ctx.line_to(x + 312, y0 - 110); ctx.close_path()
    ctx.set_source_rgba(*hexc('#7fd1c1')); ctx.fill(); ctx.restore()
    ctx.rectangle(x - 300, y0 - 270, 612, 26); ctx.set_source_rgba(*hexc('#f4a261')); ctx.fill()
    ctx.rectangle(x - 300, y0 - 244, 612, 10); ctx.set_source_rgba(*hexc('#e76f51')); ctx.fill()
    rrect(ctx, x - 312, y0 - 150, 636, 46, 18); ctx.set_source_rgba(*hexc('#c9ccd3')); ctx.fill()     # bumpers
    # side window with curtains
    rrect(ctx, x - 255, y0 - 420, 170, 110, 16); ctx.set_source_rgba(*hexc('#bfe6f5')); ctx.fill()
    for cx0 in (x - 255, x - 125):
        rrect(ctx, cx0, y0 - 420, 40, 110, 10); ctx.set_source_rgba(*hexc('#f7a8b8')); ctx.fill()
    # door
    rrect(ctx, x - 40, y0 - 420, 120, 280, 14); ctx.set_line_width(5); ctx.set_source_rgba(*hexc('#5aa89a')); ctx.stroke()
    rrect(ctx, x - 20, y0 - 400, 80, 70, 10); ctx.set_source_rgba(*hexc('#bfe6f5')); ctx.fill()
    rrect(ctx, x + 56, y0 - 300, 16, 8, 4); ctx.set_source_rgba(*hexc('#555b66')); ctx.fill()
    # cab window with Leo
    ctx.save()
    ctx.move_to(x + 160, y0 - 415); ctx.line_to(x + 232, y0 - 415); ctx.line_to(x + 290, y0 - 295); ctx.line_to(x + 160, y0 - 295); ctx.close_path()
    ctx.set_source_rgba(*hexc('#cdeefb')); ctx.fill_preserve(); ctx.clip()
    leo_head(ctx, x + 210, y0 - 338, 0.72, t, expr)
    ctx.set_line_width(10); ctx.set_source_rgba(*hexc('#2b2d42')); ctx.arc(x + 240, y0 - 270, 42, math.pi * 1.1, math.pi * 1.75); ctx.stroke()   # steering wheel
    ctx.restore()
    ctx.set_line_width(6); ctx.set_source_rgba(*hexc('#5aa89a'))
    ctx.move_to(x + 160, y0 - 415); ctx.line_to(x + 232, y0 - 415); ctx.line_to(x + 290, y0 - 295); ctx.line_to(x + 160, y0 - 295); ctx.close_path(); ctx.stroke()
    # lights
    circle(ctx, x + 300, y0 - 200, 16, hexc('#fff3b0'))
    rrect(ctx, x - 306, y0 - 230, 14, 50, 6); ctx.set_source_rgba(*hexc(RED)); ctx.fill()
    rrect(ctx, x - 306, y0 - 178, 14, 24, 6); ctx.set_source_rgba(*hexc('#ffffff' if rev else '#d6d6d6')); ctx.fill()
    if rev and int(t * 6) % 2 == 0:
        g = cairo.RadialGradient(x - 306, y0 - 166, 2, x - 306, y0 - 166, 70); g.add_color_stop_rgba(0, 1, 1, 0.9, 0.7); g.add_color_stop_rgba(1, 1, 1, 0.9, 0)
        ctx.set_source(g); circle(ctx, x - 306, y0 - 166, 70, (1, 1, 1, 0)); ctx.arc(x - 306, y0 - 166, 70, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    # roof rack with a surfboard-ish esky
    rrect(ctx, x - 230, y0 - 512, 200, 34, 10); ctx.set_source_rgba(*hexc('#4361ee')); ctx.fill()
    rrect(ctx, x - 230, y0 - 512, 200, 12, 6); ctx.set_source_rgba(1, 1, 1, 0.9); ctx.fill()
    wheel(ctx, x - 185, GY - 56, ang); wheel(ctx, x + 205, GY - 56, ang)
    ctx.restore()
    if moving:                                                          # exhaust puffs at the back
        for k in range(3):
            ph = (t * 2.2 + k / 3) % 1
            circle(ctx, x - 320 - 60 * ph, GY - 110 - 30 * ph, 10 + 22 * ph, (0.9, 0.9, 0.92, 0.6 * (1 - ph)))

# ------------------------------------------------------------ ducks
def duck(ctx, x, y, s, t, face=1, ph=0.0, quack=False):
    if s <= 0.01: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s * face, s)
    wob = math.sin(t * 9 + ph) * 0.08
    ctx.rotate(wob)
    e4.ell(ctx, 0, 6, 50, 10, (0, 0, 0, 0.12))
    for dx in (-12, 12): e4.ell(ctx, dx, 2, 14, 6, hexc('#ff9f1c'))
    e4.ell(ctx, 0, -40, 52, 36, (1, 1, 1, 1))
    ctx.move_to(-46, -50); ctx.line_to(-72, -68); ctx.line_to(-44, -30); ctx.close_path(); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    e4.ell(ctx, -6, -40, 26, 16, hexc('#eef0f2'))
    circle(ctx, 30, -86, 28, (1, 1, 1, 1))
    circle(ctx, 38, -92, 5, hexc('#2b2d42'))
    if quack:
        ctx.move_to(52, -84); ctx.line_to(84, -96); ctx.line_to(56, -90); ctx.close_path(); ctx.set_source_rgba(*hexc('#ff9f1c')); ctx.fill()
        ctx.move_to(52, -80); ctx.line_to(82, -70); ctx.line_to(56, -76); ctx.close_path(); ctx.fill()
    else:
        e4.ell(ctx, 66, -82, 20, 8, hexc('#ff9f1c'))
    ctx.restore()

def big_duck(ctx, cx, cy, s, t, quack=False):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    circle(ctx, 0, 60, 230, (1, 1, 1, 1))
    circle(ctx, -80, -20, 30, hexc('#2b2d42')); circle(ctx, 80, -20, 30, hexc('#2b2d42'))
    circle(ctx, -70, -30, 10, (1, 1, 1, 1)); circle(ctx, 90, -30, 10, (1, 1, 1, 1))
    op = 30 if quack else 4
    e4.ell(ctx, 0, 80 - op / 2, 120, 38, hexc('#ff9f1c')); e4.ell(ctx, 0, 110 + op / 2, 105, 30, hexc('#f08a0c'))
    if quack: e4.ell(ctx, 0, 95, 70, op * 0.5, hexc('#7a1f2b'))
    circle(ctx, -28, 66 - op / 2, 7, hexc('#c46f00')); circle(ctx, 28, 66 - op / 2, 7, hexc('#c46f00'))
    ctx.restore()

def rear_cam(ctx, t, a, nd=1, quack=False):
    if a <= 0: return
    ctx.save(); ctx.translate(540, 870); ctx.scale(0.8 + 0.2 * a, 0.8 + 0.2 * a); ctx.translate(-540, -870)
    rrect(ctx, 130, 640, 820, 470, 34); ctx.set_source_rgba(*hexc('#15161f', a)); ctx.fill()
    ctx.save(); rrect(ctx, 152, 662, 776, 426, 22); ctx.clip()
    g = cairo.LinearGradient(0, 662, 0, 1088); g.add_color_stop_rgb(0, *hexc('#a9c7a0')[:3]); g.add_color_stop_rgb(1, *hexc('#5f8f5a')[:3]); ctx.set_source(g); ctx.paint()
    if nd == 1:
        big_duck(ctx, 540, 900, 1.0 + 0.03 * math.sin(t * 5), t, quack)
    else:
        for k, (dx, dy, s) in enumerate(((-230, 960, 0.6), (230, 960, 0.6), (0, 930, 0.75))):
            big_duck(ctx, 540 + dx + 8 * math.sin(t * 6 + k), dy, s, t, quack and k % 2 == int(t * 6) % 2)
    ctx.set_line_width(8)
    for (x0, x1, y, c) in ((300, 780, 1060, '#06d6a0'), (350, 730, 960, YEL), (400, 680, 870, RED)):
        ctx.set_source_rgba(*hexc(c, 0.9)); ctx.move_to(x0, y); ctx.line_to(x0 + 30, y); ctx.move_to(x1, y); ctx.line_to(x1 - 30, y); ctx.stroke()
    ctx.set_source_rgba(*hexc(RED, 0.9)); ctx.move_to(400, 870); ctx.line_to(300, 1088); ctx.move_to(680, 870); ctx.line_to(780, 1088); ctx.stroke()
    ctx.set_source_rgba(0, 0, 0, 0.12)
    for k in range(0, 430, 8): ctx.rectangle(152, 662 + k, 776, 2); ctx.fill()
    ctx.restore()
    txt(ctx, "REAR CAM", 200, 715, 30, (1, 1, 1, a), center=False)
    if int(t * 4) % 2 == 0:
        circle(ctx, 196 - 14, 705, 9, hexc(RED, a))
    rrect(ctx, 740, 680, 170, 50, 14); ctx.set_source_rgba(*hexc(RED, a)); ctx.fill()
    txt(ctx, "0.0 m", 825, 717, 32, (1, 1, 1, a))
    ctx.restore()

# ------------------------------------------------------------ props
def teacup(ctx, x, y, s=1.0, steam=True):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -26, -44, 52, 44, 10); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill(); e4.ell(ctx, 0, 4, 44, 8, (1, 1, 1, 1))
    ctx.set_line_width(6); ctx.set_source_rgba(1, 1, 1, 1); ctx.arc(30, -24, 12, -1.4, 1.4); ctx.stroke()
    e4.ell(ctx, 0, -42, 22, 5, hexc('#b5733b'))
    if steam:
        for k in range(2):
            ctx.set_line_width(4); ctx.set_source_rgba(1, 1, 1, 0.7); ctx.move_to(-8 + 16 * k, -56); ctx.curve_to(-18 + 16 * k, -76, 2 + 16 * k, -86, -8 + 16 * k, -104); ctx.stroke()
    ctx.restore()

def gran(ctx, t, expr="happy", mode="point", hand=(140, -330), x=WX):
    if mode == "point":
        wren(ctx, x, GY, WS, t, "point", expr=expr, hand=hand)
        teacup(ctx, x + hand[0] * WS + 4, GY + hand[1] * WS + 6, 0.9)
    else:
        wren(ctx, x, GY, WS, t, mode, expr=expr)

WREN_HEAD = (WX + 10, GY - 650 * WS)      # bubble tail target (top of Wren's head)
def cab(x): return (x + 225, GY - 470)    # bubble tail target (above Leo's cab)

# ------------------------------------------------------------ scenes
def s0(ctx, t, d):
    park(ctx, t); power_post(ctx)
    van(ctx, 760, t, 0, "smug" if t > 2.0 else "smile")
    gran(ctx, t)
    bubble_ml(ctx, 330, 960, ["Want a hand, love?"], 40, pop(t, 0.5, 1.9), WREN_HEAD)
    bubble_ml(ctx, 720, 960, ["Nah. It's got", "a camera, Gran."], 42, ramp(t, 2.0, 2.2), cab(760))
    header(ctx, ease(t / 0.2 + 1), "CARAVAN PARK, SITE 7", "Leo: “I'll reverse it in.”", "How hard can it be?", -0.3, t, main_size=56)
    meter(ctx, "POINT TURNS", "0"); wm(ctx)

KEYS = [(0.0, 760), (0.25, 760), (1.05, 600), (1.2, 600), (1.55, 740), (1.62, 740), (2.0, 602), (2.12, 602), (2.42, 735), (2.48, 735), (2.78, 604), (2.9, 604), (3.25, 700)]
HITS = [1.05, 2.0, 2.78]
def van_x(t):
    for (t0, x0), (t1, x1) in zip(KEYS, KEYS[1:]):
        if t0 <= t <= t1: return lerp(x0, x1, ease((t - t0) / (t1 - t0)) if t1 > t0 else 1), x1 - x0
    return KEYS[-1][1], 0

def s1(ctx, t, d):
    park(ctx, t)
    nh = sum(1 for h in HITS if t >= h)
    tilt_post = 0.0
    for i, h in enumerate(HITS):
        if t >= h: tilt_post = -(0.12 + 0.14 * i) - 0.08 * math.sin((t - h) * 18) * math.exp(-(t - h) * 5)
    power_post(ctx, tilt_post)
    x, dx = van_x(t)
    jolt = 0.0
    for h in HITS:
        if 0 <= t - h < 0.4: jolt = 0.03 * math.sin((t - h) * 30) * math.exp(-(t - h) * 8)
    rev = dx < 0 and t < 3.25
    expr = "shock" if any(0 <= t - h < 0.35 for h in HITS) else ("worry" if t > 1.2 and t < 3.3 else ("flat" if t >= 3.3 else "smug"))
    van(ctx, x, t, jolt, expr, rev=rev, moving=dx != 0 and t < 3.25)
    gran(ctx, t, expr="shock" if any(0 <= t - h < 0.35 for h in HITS) else "happy")
    if rev: sfx(ctx, "BEEP  BEEP", x - 120, 1420, 1.0, NAVY, 36, -0.04)
    for i, h in enumerate(HITS):
        a = pop(t, h, h + 0.45)
        if a > 0: sfx(ctx, "CLONK!", 450, 1330 - 50 * i, a, RED, 54, (-0.12, 0.08, -0.05)[i])
        if 0 <= t - h < 0.3: burst(ctx, POSTX + 20, GY - 220, 1 - (t - h) / 0.3, 80)
    turns = int(round(14 * clamp01((t - 0.25) / 3.0)))
    meter(ctx, "POINT TURNS", "%d" % turns, col=RED if turns > 3 else YEL)
    bubble_ml(ctx, 720, 960, ["Is it in?"], 44, ramp(t, 3.35, 3.5) * (1 - ramp(t, 3.85, 3.95)), cab(700))
    bubble_ml(ctx, 360, 960, ["Not even close,", "love."], 40, ramp(t, 3.9, 4.0), WREN_HEAD)
    header(ctx, ease(t / 0.2), "PLAN A: JUST REVERSE", "Beep. Beep. CLONK.", "Forward. Back. CLONK.", 1.2, t, main_size=56)
    wm(ctx)

DUCKS = [(360, 1790, 0.9, 1), (470, 1830, 0.8, -1), (560, 1785, 0.85, 1), (660, 1835, 0.8, 1), (760, 1790, 0.9, -1), (860, 1830, 0.8, 1), (960, 1785, 0.85, -1), (1030, 1835, 0.75, -1), (420, 1735, 0.7, 1)]
def s2(ctx, t, d):
    park(ctx, t); power_post(ctx, -0.40)
    x = lerp(700, 680, ramp(t, 0.1, 0.6))
    honk = 1.7
    expr = "smug" if t < 0.8 else ("flat" if t < honk else ("shock" if t < 3.0 else "worry"))
    van(ctx, x, t, 0.004 * math.sin(t * 40) if honk < t < honk + 0.3 else 0, expr, rev=t < 2.3, moving=t < 0.6)
    panel = ramp(t, 0.35, 0.55) * (1 - ramp(t, 2.25, 2.45))
    if t > 2.3:                                                      # the ducks, revealed
        for k, (dx_, dy_, s, f) in enumerate(DUCKS):
            a = ramp(t, 2.3 + 0.04 * k, 2.5 + 0.04 * k)
            duck(ctx, dx_, dy_ + (1 - a) * 40, s * a, t, f, k, quack=int(t * 5 + k) % 3 == 0)
    elif t > 0.6:
        duck(ctx, 360, 1790, 0.9, t, 1, 0, quack=0.8 < t < 1.2)
    gran(ctx, t, expr="shock" if 2.3 < t < 2.9 else "happy")
    rear_cam(ctx, t, panel, 1 if t < honk + 0.1 else 3, quack=(0.8 < t < 1.3) or (t > honk + 0.2 and int(t * 6) % 2 == 0))
    if panel > 0.5 and 0.8 < t < 1.4: sfx(ctx, "QUACK.", 540, 1160, pop(t, 0.8, 1.4), NAVY, 52, -0.05)
    bubble_ml(ctx, 780, 1200, ["Move, duck!"], 42, pop(t, 1.0, 1.65), cab(x))
    sfx(ctx, "HONK!", 820, 1200, pop(t, honk, honk + 0.5), RED, 60, 0.08)
    sfx(ctx, "QUACK QUACK QUACK", 600, 1590, pop(t, 2.4, 3.1), NAVY, 40, -0.04)
    bubble_ml(ctx, 380, 980, ["You've called", "their mates, love."], 40, ramp(t, 3.15, 3.3), WREN_HEAD)
    nd = 1 if t < 2.3 else 9
    meter(ctx, "DUCKS BEHIND THE VAN", "%d" % nd, col=RED if nd > 1 else YEL)
    header(ctx, ease(t / 0.2), "PLAN B: REVERSING CAMERA", "The whole screen: one duck.", "He honks. Big mistake.", 1.8, t, main_size=52)
    wm(ctx)

def s3(ctx, t, d):
    park(ctx, t, sign_hi=ramp(t, 0.15, 0.35) * (1 - ramp(t, 3.3, 3.6)))
    power_post(ctx, -0.40)
    # van drives off to the right, then comes back round from the left, forwards
    if t < 1.35:
        x = lerp(680, 1500, ramp(t, 0.65, 1.35) ** 1.3); moving = t > 0.65; expr = "shock" if t < 0.65 else "flat"
    else:
        x = lerp(-420, SITE_X, ramp(t, 1.55, 2.55)); moving = 1.55 < t < 2.55; expr = "flat" if t < 2.6 else ("smile" if t < 3.0 else "flat")
    van(ctx, x, t, 0, expr, moving=moving)
    for k, (dx_, dy_, s, f) in enumerate(DUCKS):                     # ducks waddle off to the sides
        side = -1 if dx_ < 620 else 1
        xx = dx_ + side * 700 * ramp(t, 1.0 + 0.05 * k, 2.0 + 0.05 * k)
        duck(ctx, xx, dy_, s, t, side * -1 if False else (1 if side > 0 else -1), k)
    gran(ctx, t, mode="point", hand=(150, -420) if t < 1.6 else (140, -330))
    sfx(ctx, "ONE LAP LATER...", 700, 1360, pop(t, 1.35, 1.95), NAVY, 40, -0.04)
    if 2.55 < t < 2.9: burst(ctx, SITE_X, 1240, 1 - (t - 2.55) / 0.35, 110)
    sfx(ctx, "FIRST GO!", 660, 1620, ramp(t, 2.6, 2.75) * (1 - ramp(t, 3.7, 3.9)), GREEN, 52, -0.06)
    bubble_ml(ctx, 370, 960, ["It's a drive-through,", "love."], 40, pop(t, 0.3, 1.6), WREN_HEAD)
    bubble_ml(ctx, 720, 960, ["There's a SIGN?!"], 44, ramp(t, 2.85, 3.0), cab(SITE_X))
    turns = 14 if t < 2.55 else 1
    meter(ctx, "POINT TURNS", "%d" % turns, col=GREEN if turns == 1 else RED)
    header(ctx, ease(t / 0.2), "WREN'S WAY", "Read the sign.", "Drive in forwards.", 1.6, t, main_size=58)
    wm(ctx)

def s4(ctx, t, d):
    mv.vgrad(ctx, '#fff3e0', '#ffd6a5')
    pp = ease(t / 0.4)
    wren(ctx, 540, 1640, 1.0 * (0.92 + 0.08 * pp), t, "wave")
    duck(ctx, 830, 1640, 1.3, t, -1, 0, quack=int(t * 3) % 2 == 0)
    duck(ctx, 230, 1650, 1.1, t, 1, 1.3)
    a = ease(t / 0.3)
    ctext(ctx, "Wren: “It's a drive-through, love.”", 205 - (1 - a) * 20, 52, hexc('#22223b', a), maxw=1000)
    ctext(ctx, "Leo: “14 point turns. 9 ducks.”", 290, 52, hexc(RED, ease((t - 0.5) / 0.3)), maxw=1000)
    a2 = ease((t - 1.0) / 0.3)
    mv.font(ctx, 54); s_ = "@wrentrips"; e = ctx.text_extents(s_)
    rrect(ctx, (W - e.x_advance) / 2 - 40, 400, e.x_advance + 80, 100, 50); ctx.set_source_rgba(*hexc(RED, a2)); ctx.fill()
    ctx.move_to((W - e.x_advance) / 2, 468); ctx.set_source_rgba(1, 1, 1, a2); ctx.show_text(s_)
    ctext(ctx, "Follow for more Leo & Wren", 560, 44, hexc('#5c2a1e', ease((t - 1.4) / 0.3)), bold=False)
    ctext(ctx, "Forwards or backwards? Comment below", 625, 38, hexc('#5c2a1e', ease((t - 1.8) / 0.3)), bold=False, maxw=1000)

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
        picks = [(s0, 0.0), (s0, 1.2), (s0, 3.0), (s1, 0.7), (s1, 1.1), (s1, 2.8), (s1, 4.1), (s2, 1.0), (s2, 2.0), (s2, 2.9), (s2, 3.8), (s3, 0.8), (s3, 2.0), (s3, 3.5)]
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

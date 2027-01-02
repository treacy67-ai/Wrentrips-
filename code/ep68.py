"""ep68 - Ski lodge boot room, day 1: Leo: 'Boots on in one minute.' The boot will not go on. Plan A: push harder: foot halfway in, he hops round the boot room with the boot flapping like a flipper, 12 min. Plan B: jump off the bench straight into the boot: CLUNK, IN! 'TA-DA!' ... it's Wren's pink boot. 38 min. Wren's way: flip open all four buckles first: click-click-click-click, the boot opens wide, the foot slides in, 3 seconds. 'Buckles first, love.' 'There are BUCKLES?!'"""
import cairo, math, random, subprocess, os, sys
import make_video as mv
from make_video import W, H, hexc, circle, rrect, ctext, ease, wren
import ep4 as e4
from ep5 import kid
from ep7 import header
from ep9 import bubble_ml, burst

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep68"))
os.makedirs(OUT, exist_ok=True)
RED = '#e63946'; YEL = '#ffd166'; NAVY = '#22223b'
BLUE = '#3a6ee8'; BLUE_D = '#264fb0'; PINK = '#ff7eb6'; PINK_D = '#e0559a'
def clamp01(x): return max(0.0, min(1.0, x))
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return ease(clamp01((t - a) / (b - a)))
def pop(t, t0, t1): return ramp(t, t0, t0 + 0.15) * (1 - ramp(t, t1 - 0.12, t1))
GY = 1720
WX, WS = 230, 0.95             # Wren, left
LX, LS = 800, 1.22              # Leo, right
BENCH_Y = 1470
BS = 0.88                      # Leo-sized boot scale

def meter(ctx, label, val, a=1.0, col=YEL):
    rrect(ctx, 90, 524, 900, 60, 30); ctx.set_source_rgba(*hexc('#10132b', 0.92 * a)); ctx.fill()
    mv.font(ctx, 26); ctx.move_to(122, 564); ctx.set_source_rgba(1, 1, 1, a); ctx.show_text(label)
    mv.font(ctx, 34); e = ctx.text_extents(val); ctx.move_to(960 - e.x_advance, 566); ctx.set_source_rgba(*hexc(col, a)); ctx.show_text(val)

def wm(ctx):                 # bottom-left on the floor mat, below everyone's feet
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

# ------------------------------------------------------------ ski boot
def ski_boot(ctx, x, y, s, col, dark, ang=0.0, open_k=0.0, buckles=(0, 0, 0, 0), flip=1):
    """(x, y) = bottom centre of the sole. open_k 0..1 opens the cuff. buckles: 0 closed .. 1 open per buckle."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s * flip, s)
    rrect(ctx, -64, -22, 140, 22, 8); ctx.set_source_rgba(*hexc('#2b2d42')); ctx.fill()          # sole
    # rear shell (cuff tips back when open)
    ctx.save(); ctx.translate(-50, -60); ctx.rotate(-0.25 * open_k)
    ctx.move_to(0, 40); ctx.line_to(-2, -110); ctx.curve_to(-2, -124, 8, -128, 20, -128); ctx.line_to(44, -128); ctx.line_to(44, 40); ctx.close_path()
    ctx.set_source_rgba(*hexc(dark)); ctx.fill(); ctx.restore()
    # front shell / toe box
    ctx.move_to(-52, -20); ctx.line_to(-52, -70); ctx.line_to(-8, -70); ctx.line_to(-6, -150); ctx.line_to(38, -156)
    ctx.line_to(40, -86); ctx.curve_to(60, -70, 80, -58, 78, -22); ctx.close_path(); ctx.set_source_rgba(*hexc(col)); ctx.fill()
    # tongue flaps forward when open
    ctx.save(); ctx.translate(20, -80); ctx.rotate(0.35 * open_k)
    rrect(ctx, -10, -86, 30, 90, 12); ctx.set_source_rgba(*hexc('#2b2d42')); ctx.fill(); ctx.restore()
    # four buckles down the front
    for i, (by, bx) in enumerate(((-38, 50), (-66, 44), (-108, 36), (-140, 34))):
        b = buckles[i]
        ctx.save(); ctx.translate(bx, by); ctx.rotate(-1.2 * b)
        rrect(ctx, -4, -6, 34, 12, 5); ctx.set_source_rgba(*hexc('#cfd6de')); ctx.fill()
        circle(ctx, 30, 0, 5, hexc('#8d99ae')); ctx.restore()
    ctx.restore()

def hot_choc(ctx, x, y, s=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -28, -52, 56, 52, 12); ctx.set_source_rgba(*hexc(RED)); ctx.fill()
    ctx.set_line_width(7); ctx.set_source_rgba(*hexc(RED)); ctx.arc(32, -28, 13, -1.4, 1.4); ctx.stroke()
    for dx, r in ((-12, 14), (4, 17), (16, 12)): circle(ctx, dx, -54, r, (1, 1, 1, 1))
    circle(ctx, 6, -70, 7, hexc('#ff9fb2'))
    ctx.restore()

# ------------------------------------------------------------ the boot room
_r = random.Random(68)
FLAKES = [(_r.uniform(560, 1000), _r.uniform(0, 1), _r.uniform(3, 6)) for _ in range(26)]
RACK = ['#3a6ee8', '#e63946', '#2a9d8f', '#ffd166', '#8338ec', '#06d6a0', '#ff8c42', '#3a6ee8', '#e63946', '#2a9d8f']

def lodge(ctx, t):
    # timber walls
    mv.vgrad(ctx, '#d79a62', '#b97843')
    for k in range(0, W, 90):
        ctx.rectangle(k, 600, 4, 900); ctx.set_source_rgba(*hexc('#a9693a', 0.6)); ctx.fill()
    for yy in (760, 1020, 1280):
        ctx.rectangle(0, yy, W, 3); ctx.set_source_rgba(*hexc('#a9693a', 0.35)); ctx.fill()
    # big window onto the slopes
    wx, wy, ww, wh = 560, 640, 460, 470
    ctx.save(); rrect(ctx, wx, wy, ww, wh, 18); ctx.clip()
    g = cairo.LinearGradient(0, wy, 0, wy + wh); g.add_color_stop_rgb(0, *hexc('#7cc6f2')[:3]); g.add_color_stop_rgb(1, *hexc('#e4f5ff')[:3]); ctx.set_source(g); ctx.paint()
    ctx.move_to(wx, wy + 330); ctx.line_to(wx + 150, wy + 140); ctx.line_to(wx + 260, wy + 260); ctx.line_to(wx + 360, wy + 110); ctx.line_to(wx + ww, wy + 280); ctx.line_to(wx + ww, wy + wh); ctx.line_to(wx, wy + wh); ctx.close_path()
    ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    ctx.move_to(wx + 150, wy + 140); ctx.line_to(wx + 112, wy + 190); ctx.line_to(wx + 190, wy + 185); ctx.close_path(); ctx.set_source_rgba(*hexc('#c9dff0')); ctx.fill()
    ctx.move_to(wx + 360, wy + 110); ctx.line_to(wx + 316, wy + 170); ctx.line_to(wx + 410, wy + 165); ctx.close_path(); ctx.fill()
    for px in (600, 660, 930, 985):                                        # pines
        ctx.move_to(px, wy + 330); ctx.line_to(px - 28, wy + 420); ctx.line_to(px + 28, wy + 420); ctx.close_path(); ctx.set_source_rgba(*hexc('#2f6b4f')); ctx.fill()
    # chairlift cable + moving chairs
    ctx.set_line_width(3); ctx.set_source_rgba(*hexc('#2b2d42')); ctx.move_to(wx, wy + 330); ctx.line_to(wx + ww, wy + 120); ctx.stroke()
    for k in range(3):
        ph = (t * 0.06 + k / 3) % 1; cx = wx + ph * ww; cy = wy + 330 - ph * 210
        ctx.move_to(cx, cy); ctx.line_to(cx, cy + 40); ctx.stroke(); rrect(ctx, cx - 18, cy + 38, 36, 10, 4); ctx.set_source_rgba(*hexc(RED)); ctx.fill()
        ctx.set_source_rgba(*hexc('#2b2d42'))
    for fx, fy0, r in FLAKES:
        fy = wy + ((fy0 + t * 0.08) % 1) * wh; circle(ctx, fx + 8 * math.sin(t + fy0 * 9), fy, r, (1, 1, 1, 0.9))
    ctx.restore()
    ctx.set_line_width(16); ctx.set_source_rgba(*hexc('#6b4423')); rrect(ctx, wx, wy, ww, wh, 18); ctx.stroke()
    ctx.move_to(wx + ww / 2, wy); ctx.line_to(wx + ww / 2, wy + wh); ctx.stroke()
    # BOOT ROOM sign
    rrect(ctx, 90, 640, 400, 96, 16); ctx.set_source_rgba(*hexc('#3d2a1a')); ctx.fill()
    txt(ctx, "BOOT ROOM", 290, 706, 48, hexc('#fff3e0'))
    # boot rack shelves
    for row, yy in enumerate((880, 1060)):
        rrect(ctx, 80, yy, 420, 16, 6); ctx.set_source_rgba(*hexc('#6b4423')); ctx.fill()
        for k in range(5):
            c = RACK[(row * 5 + k) % len(RACK)]; ski_boot(ctx, 118 + k * 82, yy, 0.42, c, c)
    # skis leaning on wall
    for k, c in enumerate(('#e63946', '#ffd166')):
        ctx.save(); ctx.translate(1035 + k * 22, 1460); ctx.rotate(-0.08)
        rrect(ctx, -9, -430, 18, 430, 9); ctx.set_source_rgba(*hexc(c)); ctx.fill(); ctx.restore()
    # bench along the back wall
    rrect(ctx, 430, BENCH_Y, 560, 34, 10); ctx.set_source_rgba(*hexc('#7a4a26')); ctx.fill()
    for bx in (470, 930): ctx.rectangle(bx, BENCH_Y + 30, 24, 140); ctx.set_source_rgba(*hexc('#5e3819')); ctx.fill()
    # floor: rubber mat
    ctx.rectangle(0, 1620, W, H - 1620); ctx.set_source_rgba(*hexc('#4a4e69')); ctx.fill()
    ctx.set_line_width(3); ctx.set_source_rgba(*hexc('#3c3f58'))
    for k in range(-10, 30): ctx.move_to(k * 60, 1620); ctx.line_to(k * 60 - 160, H); ctx.stroke()
    ctx.rectangle(0, 1612, W, 12); ctx.set_source_rgba(*hexc('#8d5524')); ctx.fill()

def gran(ctx, t, expr="happy", mode="point", hand=(140, -330), x=WX):
    if mode == "point":
        wren(ctx, x, GY, WS, t, "point", expr=expr, hand=hand)
        hot_choc(ctx, x + hand[0] * WS + 6, GY + hand[1] * WS + 8, 0.9)
    else:
        wren(ctx, x, GY, WS, t, mode, expr=expr)
    ski_boot(ctx, x + 200, GY + 2, 0.62, PINK, PINK_D, open_k=1, buckles=(1, 1, 1, 1))    # Wren's spare pink pair

WREN_HEAD = (WX + 10, GY - 650 * WS)
def leo_head(x, gy, s=LS): return (x, gy - 380 * s)

def foot(x, gy, side, s=LS): return (x + side * 24 * s, gy - 4 * s)

# ------------------------------------------------------------ scenes
def s0(ctx, t, d):
    lodge(ctx, t)
    gran(ctx, t)
    # Leo tugs the buckled boot onto his right foot: it only gets as far as his toes
    wig = math.sin(t * 14) * 0.12 * ramp(t, 0.3, 0.6)
    kid(ctx, LX, GY - 40, LS, t, "flat", (26, -90))
    fx, fy = foot(LX, GY - 40, 1)
    ski_boot(ctx, fx + 10, fy + 62 * LS, BS, BLUE, BLUE_D, ang=0.35 + wig)
    ski_boot(ctx, LX - 190, GY + 2, BS, BLUE, BLUE_D, ang=0.0, flip=-1)                  # the other one, waiting
    for k, tt in enumerate((0.7, 1.5, 2.2)): sfx(ctx, "SQUEAK", LX + 150 - 60 * k, GY - 470 - 50 * k, pop(t, tt, tt + 0.45), size=40, rot=0.12 - 0.1 * k)
    bubble_ml(ctx, 700, 1000, ["Need a hand, love?"], 40, ramp(t, 2.5, 2.7), (WREN_HEAD[0] + 60, WREN_HEAD[1] + 20))
    header(ctx, ease(t / 0.2 + 1), "SKI TRIP, DAY 1", "Leo: “Boots on in one minute.”", "The boot says no.", -0.3, t, main_size=52)
    meter(ctx, "TIME IN THE BOOT ROOM", "%d min" % (1 + int(3 * ramp(t, 0.3, 3.4)))); wm(ctx)

def s1(ctx, t, d):
    lodge(ctx, t)
    gran(ctx, t, expr="happy")
    hop = abs(math.sin(t * 2 * math.pi * 1.7)) * 70 * ramp(t, 0.2, 0.4) * (1 - ramp(t, 3.6, 3.9))
    x = LX + 90 * math.sin(t * 1.6)
    land = hop < 6 and 0.3 < t < 3.6
    kid(ctx, x, GY - hop - 40, LS, t, "shock", (-70 + 20 * math.sin(t * 9), -330))
    fx, fy = foot(x, GY - hop - 40, 1)
    ski_boot(ctx, fx + 12, fy + 62 * LS, BS, BLUE, BLUE_D, ang=0.4 + 0.25 * math.sin(t * 11))
    ski_boot(ctx, LX - 190, GY + 2, BS, BLUE, BLUE_D, flip=-1)
    if land: sfx(ctx, "CLUNK", x + 110, GY - 110, 1.0, size=40, rot=-0.1)
    bubble_ml(ctx, 720, 990, ["Push harder,", "it'll pop in!"], 42, ramp(t, 0.5, 0.7) * (1 - ramp(t, 2.2, 2.35)), leo_head(x, GY - 80))
    bubble_ml(ctx, 720, 990, ["It's SHRUNK!"], 46, ramp(t, 2.5, 2.7), leo_head(x, GY - 80))
    header(ctx, ease(t / 0.2), "PLAN A: PUSH HARDER", "Foot halfway in. Leo hops.", "The boot hops too.", 1.0, t, main_size=52)
    meter(ctx, "TIME IN THE BOOT ROOM", "%d min" % (4 + int(8 * ramp(t, 0.2, 3.8)))); wm(ctx)

def s2(ctx, t, d):
    lodge(ctx, t)
    jump = ramp(t, 0.9, 1.4)
    landed = t >= 1.4
    gran(ctx, t, expr="shock" if 2.3 < t < 2.6 else "happy", mode="point")
    bx = 700                                                                  # Wren's spare pink boot, open, on the floor
    if not landed:
        ski_boot(ctx, bx, GY + 2, BS, PINK, PINK_D, open_k=1, buckles=(1, 1, 1, 1))
    ski_boot(ctx, 900, GY + 2, BS, BLUE, BLUE_D, buckles=(0, 0, 0, 0))     # his own boot, still buckled
    x = lerp(760, bx - 24, jump); gy = lerp(BENCH_Y, GY, jump) - 240 * math.sin(math.pi * jump)
    squash = 1.0 - 0.12 * pop(t, 1.4, 1.75)
    ctx.save(); ctx.translate(x, gy); ctx.scale(1, squash); ctx.translate(-x, -gy)
    kid(ctx, x, gy, LS, t, "smug" if landed else "flat", (0, -360) if 0.9 < t < 1.6 else (60, -200))
    ctx.restore()
    if landed:
        fx, fy = foot(x, GY, 1)
        ski_boot(ctx, fx + 10, GY + 2, BS, PINK, PINK_D, open_k=0.3, buckles=(1, 1, 1, 1))
        burst(ctx, fx, GY - 40, 1 - clamp01((t - 1.4) / 0.35), 130)
    sfx(ctx, "CLUNK. IN!", 930, 1390, pop(t, 1.45, 2.3), size=52, rot=-0.08)
    bubble_ml(ctx, 760, 1000, ["TA-DA!"], 56, ramp(t, 1.6, 1.8) * (1 - ramp(t, 2.3, 2.45)), leo_head(x, GY))
    bubble_ml(ctx, 640, 1000, ["That's MY boot, love."], 42, ramp(t, 2.5, 2.7), (WREN_HEAD[0] + 60, WREN_HEAD[1] + 20))
    header(ctx, ease(t / 0.2), "PLAN B: JUMP IN", "Off the bench, into the boot.", "Wrong boot. It's Gran's.", 2.4, t, main_size=52)
    meter(ctx, "TIME IN THE BOOT ROOM", "%d min" % (12 + int(26 * ramp(t, 0.2, 2.4)))); wm(ctx)

CLICK_OPEN = (0.5, 0.7, 0.9, 1.1); CLICK_SHUT = (2.0, 2.15, 2.3, 2.45)
def s3(ctx, t, d):
    lodge(ctx, t)
    gran(ctx, t, expr="happy", mode="point", hand=(150, -330))
    bk = [ramp(t, a, a + 0.12) * (1 - ramp(t, b, b + 0.12)) for a, b in zip(CLICK_OPEN, CLICK_SHUT)]
    op = ramp(t, 1.15, 1.45) * (1 - ramp(t, 1.9, 2.05))
    # zoom inset on Leo's boot
    ia = ramp(t, 0.1, 0.35) * (1 - ramp(t, 2.75, 2.95))
    slide = ramp(t, 1.45, 1.85)
    if ia > 0:
        cx, cy, r = 560, 920, 250
        ctx.save(); ctx.arc(cx, cy, r * ia, 0, 2 * math.pi); ctx.set_source_rgba(1, 1, 1, 0.97); ctx.fill_preserve(); ctx.clip()
        if slide > 0:                                                         # Leo's sock slides in
            ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(70); ctx.set_source_rgba(*hexc('#3d405b'))
            ctx.move_to(cx + 10, cy - 330); ctx.line_to(cx + 10, lerp(cy - 250, cy - 60, slide)); ctx.stroke()
        ski_boot(ctx, cx - 10, cy + 170, 1.9 * ia, BLUE, BLUE_D, open_k=op, buckles=bk)
        ctx.restore()
        ctx.set_line_width(10); ctx.set_source_rgba(*hexc(NAVY, ia)); ctx.arc(cx, cy, r * ia, 0, 2 * math.pi); ctx.stroke()
        for k, tt in enumerate(CLICK_OPEN): sfx(ctx, "CLICK", 880 - 30 * (k % 2), 760 + 70 * k, pop(t, tt, tt + 0.35), col=BLUE_D, size=36, rot=0.1)
        for k, tt in enumerate(CLICK_SHUT): sfx(ctx, "CLICK", 250 + 30 * (k % 2), 760 + 70 * k, pop(t, tt, tt + 0.3), col=BLUE_D, size=36, rot=-0.1)
    # Leo, now in both blue boots
    kid(ctx, LX, GY - 8, LS, t, "smile" if t < 2.8 else "shock", (0, -160) if t < 2.8 else (-60, -340))
    for side in (-1, 1):
        fx, fy = foot(LX, GY, side)
        if side == -1 or t > 1.85: ski_boot(ctx, fx + 6 * side, GY + 2, BS, BLUE, BLUE_D, flip=side)
    if t <= 1.85: ski_boot(ctx, 980, GY + 2, BS, BLUE, BLUE_D, open_k=op, buckles=bk)
    bubble_ml(ctx, 560, 1000, ["Buckles first, love."], 44, ramp(t, 2.9, 3.1), (WREN_HEAD[0] + 60, WREN_HEAD[1] + 20))
    bubble_ml(ctx, 780, 1240, ["There are BUCKLES?!"], 40, ramp(t, 3.2, 3.4), leo_head(LX, GY - 8))
    header(ctx, ease(t / 0.2), "WREN'S WAY", "Open all four buckles first.", "Three seconds.", 2.5, t, main_size=52)
    meter(ctx, "TIME FOR BOOT No. 2", "0:0%d" % min(3, int(ramp(t, 0.4, 2.5) * 3.99)), col='#06d6a0'); wm(ctx)

def s4(ctx, t, d):
    mv.vgrad(ctx, '#fff3e0', '#ffd6a5')
    pp = ease(t / 0.4)
    wren(ctx, 540, 1640, 1.0 * (0.92 + 0.08 * pp), t, "wave")
    ski_boot(ctx, 820, 1650, 1.1, BLUE, BLUE_D, ang=0.08 * math.sin(t * 3), buckles=[(1 if math.sin(t * 6 + k) > 0.3 else 0) for k in range(4)])
    ski_boot(ctx, 250, 1650, 1.0, PINK, PINK_D, open_k=1, buckles=(1, 1, 1, 1), flip=-1)
    a = ease(t / 0.3)
    ctext(ctx, "Wren: “Buckles first, love.”", 205 - (1 - a) * 20, 56, hexc('#22223b', a), maxw=1000)
    ctext(ctx, "Leo: “38 minutes. Wrong boot.”", 290, 56, hexc(RED, ease((t - 0.5) / 0.3)), maxw=1000)
    a2 = ease((t - 1.0) / 0.3)
    mv.font(ctx, 54); s_ = "@wrentrips"; e = ctx.text_extents(s_)
    rrect(ctx, (W - e.x_advance) / 2 - 40, 400, e.x_advance + 80, 100, 50); ctx.set_source_rgba(*hexc(RED, a2)); ctx.fill()
    ctx.move_to((W - e.x_advance) / 2, 468); ctx.set_source_rgba(1, 1, 1, a2); ctx.show_text(s_)
    ctext(ctx, "Follow for more Leo & Wren", 560, 44, hexc('#5c2a1e', ease((t - 1.4) / 0.3)), bold=False)
    ctext(ctx, "Skis or hot chocolate? Comment below", 625, 38, hexc('#5c2a1e', ease((t - 1.8) / 0.3)), bold=False, maxw=1000)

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
        picks = [(s0, 0.0), (s0, 1.5), (s0, 3.0), (s1, 0.9), (s1, 1.6), (s1, 3.2), (s2, 0.5), (s2, 1.15), (s2, 1.9), (s2, 3.4), (s3, 1.0), (s3, 1.7), (s3, 2.3), (s3, 3.6)]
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

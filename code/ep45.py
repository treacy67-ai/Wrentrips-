"""ep45 - Ice rink, public skate: Leo has never skated. 'How hard can it be?' 2.4 seconds on his feet. Plan A: hug the wall, 0.01 km/h, while tiny kids zoom past. Plan B: let go, windmill, spin, splat. Wren glides in on the kids' skate-hire penguin, a hot chocolate balanced on its head, does a twirl. Not one drop spilled. 'Penguins never fall, love.'"""
import cairo, math, random, subprocess, os, sys
import make_video as mv
from make_video import W, H, hexc, circle, rrect, ctext, ease, wren
import ep4 as e4
from ep5 import kid
from ep7 import wm, header
from ep9 import bubble_ml, burst

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep45"))
os.makedirs(OUT, exist_ok=True)
RED = '#e63946'; YEL = '#ffd166'; GREEN = '#8be9a8'
def clamp01(x): return max(0.0, min(1.0, x))
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return ease(clamp01((t - a) / (b - a)))
GY = 1700
BT, BB = 1300, 1450             # rink boards top / bottom
LS = 0.9                        # Leo scale
BWX, BWY, BWS = 860, 1420, 0.8  # Wren behind the boards
PX = 700                        # where Leo ends up lying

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

# ------------------------------------------------------------ the rink
def rink(ctx, t, wren_gone=False):
    mv.vgrad(ctx, '#2b4c7e', '#5d8fc9')
    # roof trusses + lights
    ctx.set_line_width(8); ctx.set_source_rgba(*hexc('#1d355c'))
    for k in range(7):
        ctx.move_to(k * 180 - 40, 600); ctx.line_to(k * 180 + 50, 680); ctx.line_to(k * 180 + 140, 600); ctx.stroke()
    ctx.move_to(0, 600); ctx.line_to(W, 600); ctx.stroke(); ctx.move_to(0, 680); ctx.line_to(W, 680); ctx.stroke()
    for k in range(4):
        x = 140 + k * 270
        rrect(ctx, x - 50, 690, 100, 26, 10); ctx.set_source_rgba(*hexc('#e9ecef')); ctx.fill()
        g = cairo.RadialGradient(x, 716, 10, x, 716, 200); g.add_color_stop_rgba(0, 1, 1, 0.9, 0.35); g.add_color_stop_rgba(1, 1, 1, 0.9, 0)
        ctx.set_source(g); ctx.arc(x, 716, 200, 0, 2 * math.pi); ctx.fill()
    # bunting
    ctx.set_line_width(3); ctx.set_source_rgba(1, 1, 1, 0.7)
    ctx.move_to(0, 780); ctx.curve_to(300, 850, 780, 850, W, 780); ctx.stroke()
    cols = ['#e63946', '#ffd166', '#4cc9f0', '#80ed99', '#ff8fab']
    for k in range(13):
        u = k / 12; x = u * W; y = 780 + 4 * 0.75 * 70 * u * (1 - u) * 1.0 + 0
        sw = 0.08 * math.sin(t * 2 + k)
        ctx.save(); ctx.translate(x, y); ctx.rotate(sw)
        ctx.move_to(-26, 0); ctx.line_to(26, 0); ctx.line_to(0, 50); ctx.close_path(); ctx.set_source_rgba(*hexc(cols[k % 5])); ctx.fill(); ctx.restore()
    # stands with a little crowd
    ctx.rectangle(0, 1080, W, BT - 1080); ctx.set_source_rgba(*hexc('#3b5f94')); ctx.fill()
    for r in range(3):
        ctx.rectangle(0, 1100 + r * 66, W, 10); ctx.set_source_rgba(*hexc('#2d4a77')); ctx.fill()
    rc = random.Random(45)
    for r in range(3):
        for k in range(12):
            x = 40 + k * 90 + (r % 2) * 45 + rc.uniform(-10, 10)
            if abs(x - BWX) < 140 and not wren_gone: continue
            y = 1092 + r * 66 + 2 * math.sin(t * 3 + k + r)
            circle(ctx, x, y, 22, hexc(rc.choice(['#f2c6a0', '#c68642', '#8d5524', '#e0ac69'])))
            ctx.arc(x, y - 4, 23, math.pi, 0); ctx.close_path(); ctx.set_source_rgba(*hexc(rc.choice(['#e63946', '#ffd166', '#4cc9f0', '#2b2d42', '#80ed99']))); ctx.fill()
    # ice
    g = cairo.LinearGradient(0, BB, 0, H); g.add_color_stop_rgb(0, *hexc('#d6eefc')[:3]); g.add_color_stop_rgb(1, *hexc('#f4fbff')[:3]); ctx.set_source(g)
    ctx.rectangle(0, BB, W, H - BB); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.75)
    for x0, w in ((60, 90), (400, 60), (760, 120)):
        ctx.move_to(x0, H); ctx.line_to(x0 + w, H); ctx.line_to(x0 + w + 260, BB); ctx.line_to(x0 + 260, BB); ctx.close_path(); ctx.fill()
    ctx.set_line_width(3); ctx.set_source_rgba(*hexc('#a9d3f5', 0.8))
    for k, (cx, cy, r) in enumerate(((200, 1560, 160), (840, 1820, 220), (560, 1640, 120))):
        ctx.arc(cx, cy, r, 3.4, 5.2); ctx.stroke()
    # blue line on the ice
    ctx.rectangle(0, 1520, W, 10); ctx.set_source_rgba(*hexc('#4cc9f0', 0.35)); ctx.fill()

def boards(ctx, t, wren_gone=False):
    ctx.rectangle(0, BT, W, BB - BT); ctx.set_source_rgba(*hexc('#f8f9fa')); ctx.fill()
    rrect(ctx, -10, BT - 14, W + 20, 26, 12); ctx.set_source_rgba(*hexc('#1d6fd6')); ctx.fill()
    ctx.rectangle(0, BB - 30, W, 30); ctx.set_source_rgba(*hexc('#ffd166')); ctx.fill()
    for k in range(6): ctx.rectangle(k * 216 - 3, BT + 12, 6, BB - BT - 42); ctx.set_source_rgba(*hexc('#ced4da')); ctx.fill()
    for x, s_, c in ((108, "SKATE HIRE", '#1d6fd6'), (540, "PUBLIC SKATE", RED), (972, "HOT CHOC", '#8a4b2a')):
        txt(ctx, s_, x, BT + 88, 32 if len(s_) > 9 else 34, hexc(c))
    if wren_gone:   # Wren's spot: a little sign
        ctx.save(); ctx.translate(BWX, BT - 70); ctx.rotate(0.05 * math.sin(t * 2))
        rrect(ctx, -150, -60, 300, 110, 14); ctx.set_source_rgba(*hexc('#fff3e0')); ctx.fill()
        ctx.set_line_width(5); ctx.set_source_rgba(*hexc('#8a4b2a')); rrect(ctx, -150, -60, 300, 110, 14); ctx.stroke()
        txt(ctx, "BACK SOON", 0, -12, 32, hexc('#22223b')); txt(ctx, "- W.", 0, 30, 28, hexc(RED))
        ctx.restore()

# ------------------------------------------------------------ props
def mug(ctx, x, y, s=1.0, t=0.0, tilt=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(tilt); ctx.scale(s, s)
    ctx.set_line_width(9); ctx.set_source_rgba(*hexc(RED)); ctx.arc(36, -30, 18, -1.6, 1.6); ctx.stroke()
    ctx.move_to(-36, -62); ctx.line_to(36, -62); ctx.line_to(30, 0); ctx.line_to(-30, 0); ctx.close_path(); ctx.set_source_rgba(*hexc(RED)); ctx.fill()
    ctx.rectangle(-34, -46, 68, 12); ctx.set_source_rgba(1, 1, 1, 0.9); ctx.fill()
    e4.ell(ctx, 0, -62, 36, 9, hexc('#6b3e1f')); e4.ell(ctx, -6, -64, 14, 4, hexc('#fff3e0'))
    for k in range(2):
        ph = (t * 0.9 + k * 0.5) % 1
        ctx.set_line_width(5); ctx.set_source_rgba(1, 1, 1, 0.7 * (1 - ph))
        ctx.move_to(-10 + k * 20, -72 - ph * 60); ctx.curve_to(-22 + k * 20, -90 - ph * 60, 2 + k * 20, -104 - ph * 60, -10 + k * 20, -122 - ph * 60); ctx.stroke()
    ctx.restore()

def penguin(ctx, x, gy, p, t, cup=True):
    """Kids' skate-hire penguin with a push handle sticking out to the LEFT."""
    ctx.save(); ctx.translate(x, gy); ctx.scale(p, p)
    ctx.save(); ctx.scale(1, 0.2); circle(ctx, 0, 0, 90, (0, 0, 0, 0.12)); ctx.restore()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(18); ctx.set_source_rgba(*hexc('#adb5bd'))
    ctx.move_to(-30, -230); ctx.line_to(-70, -300); ctx.stroke()
    ctx.set_line_width(26); ctx.set_source_rgba(*hexc('#ffd166')); ctx.move_to(-70, -320); ctx.line_to(-70, -280); ctx.stroke()
    e4.ell(ctx, -36, -8, 34, 14, hexc('#ff9f1c')); e4.ell(ctx, 36, -8, 34, 14, hexc('#ff9f1c'))
    e4.ell(ctx, 0, -130, 88, 125, hexc('#1b263b'))
    e4.ell(ctx, 10, -118, 58, 96, hexc('#f8f9fa'))
    e4.ell(ctx, -78, -140, 22, 62, hexc('#1b263b'), 0.35); e4.ell(ctx, 82, -140, 22, 62, hexc('#1b263b'), -0.35 - 0.15 * math.sin(t * 4))
    circle(ctx, 0, -270, 64, hexc('#1b263b'))
    e4.ell(ctx, 10, -262, 44, 40, hexc('#f8f9fa'))
    for ex in (-8, 28): circle(ctx, ex, -275, 9, hexc('#1b263b')); circle(ctx, ex + 3, -278, 3, (1, 1, 1, 1))
    ctx.move_to(4, -258); ctx.line_to(48, -250); ctx.line_to(4, -240); ctx.close_path(); ctx.set_source_rgba(*hexc('#ff9f1c')); ctx.fill()
    circle(ctx, -14, -250, 8, hexc('#ff8fab', 0.6)); circle(ctx, 34, -244, 7, hexc('#ff8fab', 0.6))
    # scarf to match Wren
    rrect(ctx, -60, -214, 120, 22, 11); ctx.set_source_rgba(*hexc('#e63946')); ctx.fill()
    ctx.restore()
    if cup: mug(ctx, x, gy - 330 * p, 0.75, t)

def blades(ctx, xs, y, s, half=38):
    for lx in xs:
        ctx.set_source_rgba(*hexc('#6c757d'))
        for dx in (-half * 0.5, half * 0.5): ctx.rectangle(lx + dx * s - 3 * s, y - 6 * s, 6 * s, 10 * s); ctx.fill()
        rrect(ctx, lx - half * s, y + 2 * s, 2 * half * s, 7 * s, 3 * s); ctx.set_source_rgba(*hexc('#dee2e6')); ctx.fill()

def leo(ctx, x, gy, t, expr="smile", hands=(0, -200), rot=0.0, sx=1.0, s=LS):
    ctx.save(); ctx.translate(x, gy - 52 * s * math.sin(rot)); ctx.rotate(rot); ctx.scale(sx, 1)
    kid(ctx, 0, 0, s, t, expr, hands)
    blades(ctx, (-30 * s, 30 * s), 6 * s + math.sin(t * 2 * math.pi * 1.6) * 3 * s, s, 34)
    ctx.restore()

def leo_head(x, gy, rot, s=LS):
    hx, hy = 312 * s * math.sin(rot), -312 * s * math.cos(rot)
    return x + hx, gy - 52 * s * math.sin(rot) + hy

def stars(ctx, cx, cy, t, a=1.0):
    for k in range(3):
        ang = t * 5 + k * 2.09
        x, y = cx + 70 * math.cos(ang), cy + 22 * math.sin(ang)
        ctx.save(); ctx.translate(x, y); ctx.rotate(t * 3)
        ctx.move_to(0, -16)
        for i in range(1, 10): r = 16 if i % 2 == 0 else 7; ctx.line_to(r * math.sin(i * math.pi / 5), -r * math.cos(i * math.pi / 5))
        ctx.close_path(); ctx.set_source_rgba(*hexc('#ffd60a', a)); ctx.fill(); ctx.restore()

def tiny(ctx, x, gy, s, t, shirt, cap):
    """Small kid zooming past on skates, leaning forward."""
    ctx.save(); ctx.translate(x, gy); ctx.scale(s, s); ctx.rotate(-0.25)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(26); ctx.set_source_rgba(*hexc('#3d405b'))
    k = math.sin(t * 18) * 20
    ctx.move_to(0, -110); ctx.line_to(-20 + k, -10); ctx.stroke(); ctx.move_to(0, -110); ctx.line_to(20 - k, -10); ctx.stroke()
    blades(ctx, (-20 + k, 20 - k), 0, 1.0, 26)
    rrect(ctx, -44, -230, 88, 130, 26); ctx.set_source_rgba(*hexc(shirt)); ctx.fill()
    ctx.set_line_width(22); ctx.set_source_rgba(*hexc(shirt)); ctx.move_to(-30, -210); ctx.line_to(60, -200); ctx.stroke(); ctx.move_to(30, -210); ctx.line_to(-70, -160); ctx.stroke()
    circle(ctx, 0, -280, 46, hexc('#f2c6a0'))
    ctx.arc(0, -292, 49, math.pi, 0); ctx.close_path(); ctx.set_source_rgba(*hexc(cap)); ctx.fill()
    circle(ctx, 0, -345, 14, hexc(cap))
    circle(ctx, -16, -280, 5, hexc('#2b2d42')); circle(ctx, -40, -280, 5, hexc('#2b2d42'))
    ctx.set_line_width(4); ctx.set_source_rgba(*hexc('#7a3e2b')); ctx.arc(-28, -264, 12, 0.3, 2.8); ctx.stroke()
    ctx.restore()
    for k in range(3):   # speed lines
        ctx.set_line_width(6); ctx.set_source_rgba(1, 1, 1, 0.8)
        ctx.move_to(x + 70 * s, gy - (80 + k * 70) * s); ctx.line_to(x + (180 + 40 * k) * s, gy - (80 + k * 70) * s); ctx.stroke()

def wren_back(ctx, t, expr="happy", sip=0.0):
    hand = (150, -300 - 60 * sip)
    wren(ctx, BWX, BWY, BWS, t, "point", expr=expr, hand=hand)
    bob = math.sin(t * 2 * math.pi * 1.1) * 5
    mug(ctx, BWX + hand[0] * BWS + 4, BWY + (hand[1] + bob) * BWS + 22, 0.8, t, -0.4 * sip)

WHAND = (150, -250)
def wren_skate(ctx, x, t, spin=1.0, expr="happy"):
    """Wren gliding on skates, pushing the penguin. spin scales x for a twirl."""
    s = 0.92
    ctx.save(); ctx.translate(x, 0); ctx.scale(spin, 1); ctx.translate(-x, 0)
    wren(ctx, x, GY, s, t, "point", expr=expr, hand=WHAND)
    blades(ctx, (x - 42 * s, x + 42 * s), GY + 12 * s, s, 44)
    bob = math.sin(t * 2 * math.pi * 1.1) * 5
    hx, hy = x + WHAND[0] * s, GY + (WHAND[1] + bob) * s
    p = 0.75
    penguin(ctx, hx + 70 * p, GY, p, t)
    circle(ctx, hx, hy, 24 * s, hexc('#f2c6a0'))
    ctx.restore()

# ------------------------------------------------------------ scenes
def s0(ctx, t, d):
    rink(ctx, t); wren_back(ctx, t, "shock" if 2.6 < t < 3.0 else "happy", ramp(t, 1.0, 1.4) * (1 - ramp(t, 2.0, 2.4)))
    boards(ctx, t)
    LX = 440 + 40 * ramp(t, 0.2, 2.0)
    wob = 0.0 if t < 1.5 else 0.12 * math.sin((t - 1.5) * 22) * ramp(t, 1.5, 1.9)
    fall = ramp(t, 2.35, 2.65)
    rot = wob * (1 - fall) + fall * math.pi / 2
    hands = (0, -200) if t < 1.5 else ((-90 + 60 * math.sin(t * 20), -300) if fall < 0.5 else (60, -260))
    leo(ctx, LX, GY, t, "smug" if t < 1.5 else "shock", hands, rot)
    hx, hy = leo_head(LX, GY, rot)
    if 0 < t - 2.65 < 0.3: burst(ctx, hx, hy + 20, 1 - (t - 2.65) / 0.3, 120)
    if t > 2.7: stars(ctx, hx, hy - 70, t)
    sfx(ctx, "THUD!", hx - 60, hy - 140, ramp(t, 2.65, 2.75) * (1 - ramp(t, 3.3, 3.5)), RED, 56, -0.12)
    bubble_ml(ctx, 470, 1130, ["I'm a", "natural."], 46, ramp(t, 0.4, 0.6) * (1 - ramp(t, 1.4, 1.55)), (LX, GY - 360 * LS))
    bubble_ml(ctx, 620, 790, ["So natural,", "love."], 42, ramp(t, 3.0, 3.2), (BWX - 40, 880))
    header(ctx, ease(t / 0.2 + 1), "ICE SKATING", "Leo has never skated.", "“How hard can it be?”", -0.3, t, main_size=56)
    secs = min(t, 2.4)
    meter(ctx, "TIME ON HIS FEET", "%.1f s" % secs, col=RED if t > 2.4 else YEL); wm(ctx)

ZOOM = [(0.6, '#4cc9f0', '#f72585'), (1.7, '#80ed99', '#ffd166'), (2.7, '#ff8fab', '#4361ee')]
def s1(ctx, t, d):
    rink(ctx, t); wren_back(ctx, t, "happy", ramp(t, 2.0, 2.4) * (1 - ramp(t, 3.0, 3.4)))
    boards(ctx, t)
    gy = 1545
    LX = 420 + 110 * ramp(t, 0.0, 4.4)
    wob = 0.05 * math.sin(t * 9)
    leo(ctx, LX, gy, t, "flat" if t < 1.0 else "shock", (-30 + 8 * math.sin(t * 7), -262), wob)
    if t > 1.4:
        for k in range(2):
            ph = (t * 1.5 + k * 0.5) % 1
            ctx.save(); ctx.translate(LX - 60 + k * 120, gy - 340 * LS + ph * 70); ctx.scale(8, 12); circle(ctx, 0, 0, 1, hexc('#5ec8ff', 1 - ph)); ctx.restore()
    for k, (t0, sh, cp) in enumerate(ZOOM):
        u = (t - t0) / 0.75
        if 0 <= u <= 1:
            tiny(ctx, lerp(1250, -220, u), 1890, 0.5, t, sh, cp)
            sfx(ctx, "ZOOM!", lerp(1100, 0, u) + 150, 1690, 1.0, '#1d6fd6', 34, 0.06)
    bubble_ml(ctx, 470, 1010, ["I'm pacing", "myself."], 44, ramp(t, 3.3, 3.5), (LX, 1200))
    header(ctx, ease(t / 0.2), "PLAN A: HUG THE WALL", "Leo never lets go.", "Not for 47 minutes.", 0.8, t, main_size=56)
    meter(ctx, "LEO'S SPEED", "0.01 km/h", col=RED); wm(ctx)

def s2(ctx, t, d):
    rink(ctx, t, wren_gone=True); boards(ctx, t, wren_gone=True)
    slide = ramp(t, 0.5, 1.6)
    LX = lerp(470, PX, slide)
    if t < 0.5:
        hands, expr = (0, -210), "flat"
    elif t < 1.6:
        a = (t - 0.5) * 16
        hands, expr = (110 * math.cos(a), -250 + 110 * math.sin(a)), "shock"
    else:
        hands, expr = (0, -330), "shock"
    spin = math.cos(2 * math.pi * 3 * clamp01((t - 1.6) / 0.8)) if 1.6 < t < 2.4 else 1.0
    fall = ramp(t, 2.4, 2.7)
    wob = 0.15 * math.sin(t * 12) * clamp01(t / 0.5) * (1 - fall)
    rot = wob + fall * math.pi / 2
    if t > 2.7: hands, expr = (80, -250), "shock"
    # motion lines while sliding
    if 0.5 < t < 1.6:
        for k in range(3):
            ctx.set_line_width(6); ctx.set_source_rgba(*hexc('#4cc9f0', 0.7))
            ctx.move_to(LX - 150 - 40 * k, GY - 60 - k * 90); ctx.line_to(LX - 70, GY - 60 - k * 90); ctx.stroke()
    leo(ctx, LX, GY, t, expr, hands, rot, sx=spin if abs(spin) > 0.08 else 0.08)
    hx, hy = leo_head(LX, GY, rot)
    if 0 < t - 2.7 < 0.3: burst(ctx, hx, hy + 20, 1 - (t - 2.7) / 0.3, 130)
    if t > 2.75: stars(ctx, hx, hy - 70, t)
    sfx(ctx, "WHEEE!", 560, 1150, ramp(t, 1.6, 1.7) * (1 - ramp(t, 2.3, 2.45)), '#1d6fd6', 54, 0.08)
    sfx(ctx, "SPLAT!", hx - 80, hy - 150, ramp(t, 2.7, 2.8) * (1 - ramp(t, 3.3, 3.45)), RED, 58, -0.12)
    bubble_ml(ctx, 560, 1230, ["I live here", "now."], 46, ramp(t, 3.45, 3.65), (hx - 40, hy - 70))
    header(ctx, ease(t / 0.2), "PLAN B: LET GO", "Full speed.", "Leo forgot to learn stopping.", 0.8, t, main_size=56)
    sp = int(38 * ramp(t, 0.5, 1.6)) if t < 2.7 else 0
    meter(ctx, "LEO'S SPEED", "%d km/h" % sp, col=RED if t > 0.5 else YEL); wm(ctx)

def s3(ctx, t, d):
    rink(ctx, t, wren_gone=True); boards(ctx, t)
    leo(ctx, PX, GY, t, "flat" if t < 1.0 else "shock", (80, -250), math.pi / 2)
    hx, hy = leo_head(PX, GY, math.pi / 2)
    if t < 1.0: stars(ctx, hx, hy - 70, t, 1 - ramp(t, 0.6, 1.0))
    WX = lerp(-320, 440, ramp(t, 0.0, 1.4))
    if t < 1.4:   # glide lines
        for k in range(3):
            ctx.set_line_width(6); ctx.set_source_rgba(*hexc('#4cc9f0', 0.6 * (1 - ramp(t, 1.0, 1.4))))
            ctx.move_to(WX - 260 - 30 * k, GY - 120 - k * 150); ctx.line_to(WX - 160, GY - 120 - k * 150); ctx.stroke()
    spin = math.cos(2 * math.pi * 2 * clamp01((t - 1.5) / 0.8)) if 1.5 < t < 2.3 else 1.0
    wren_skate(ctx, WX, t, spin if abs(spin) > 0.06 else 0.06)
    sfx(ctx, "TWIRL!", 700, 1080, ramp(t, 1.5, 1.6) * (1 - ramp(t, 2.3, 2.45)), '#1d6fd6', 50, 0.08)
    bubble_ml(ctx, 590, 930, ["Penguins never", "fall, love."], 44, ramp(t, 2.5, 2.7), (500, 1060))
    header(ctx, ease(t / 0.2), "WREN'S MOVE", "She hires the skate penguin.", "Hot choc on its head.", 0.7, t, main_size=52)
    meter(ctx, "HOT CHOC SPILLED", "0 drops", col=GREEN); wm(ctx)

def s4(ctx, t, d):
    mv.vgrad(ctx, '#fff3e0', '#ffd6a5')
    pop = ease(t / 0.4)
    wren(ctx, 540, 1640, 1.0 * (0.92 + 0.08 * pop), t, "wave")
    penguin(ctx, 860, 1660 + 6 * math.sin(t * 2.5), 0.7, t)
    a = ease(t / 0.3)
    ctext(ctx, "Wren: “Penguins never fall, love.”", 205 - (1 - a) * 20, 52, hexc('#22223b', a), maxw=1000)
    ctext(ctx, "Leo: “I'm getting a penguin.”", 290, 52, hexc(RED, ease((t - 0.5) / 0.3)), maxw=1000)
    a2 = ease((t - 1.0) / 0.3)
    mv.font(ctx, 54); s_ = "@wrentrips"; e = ctx.text_extents(s_)
    rrect(ctx, (W - e.x_advance) / 2 - 40, 400, e.x_advance + 80, 100, 50); ctx.set_source_rgba(*hexc(RED, a2)); ctx.fill()
    ctx.move_to((W - e.x_advance) / 2, 468); ctx.set_source_rgba(1, 1, 1, a2); ctx.show_text(s_)
    ctext(ctx, "Follow for more Leo & Wren", 560, 44, hexc('#5c2a1e', ease((t - 1.4) / 0.3)), bold=False)
    ctext(ctx, "Tag someone who hugs the wall", 625, 38, hexc('#5c2a1e', ease((t - 1.8) / 0.3)), bold=False, maxw=1000)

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
        picks = [(s0, 0.0), (s0, 1.8), (s0, 3.4), (s1, 0.9), (s1, 2.0), (s1, 3.8), (s2, 1.0), (s2, 2.0), (s2, 3.9), (s3, 0.8), (s3, 1.7), (s3, 2.2), (s3, 3.6), (s4, 2.6)]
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

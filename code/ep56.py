"""ep56 - Lake pedal boats: Leo hires a swan pedal boat. 'I'll steer.' He jams his juice bottle in the handy 'cup holder' between the seats... and the swan starts spinning in circles. Plan A: pedal harder: faster circles, 41 laps, a line of ducklings overtakes them. Plan B: steer the swan by its neck like a horse: the boat reverses straight into the lake fountain, Leo is soaked. Wren lifts the juice bottle out of the 'cup holder': the lever springs straight, it was the rudder. One straight line to the jetty. 'That's the rudder, love.' 'Then where's the cup holder?!'"""
import cairo, math, random, subprocess, os, sys
import make_video as mv
from make_video import W, H, hexc, circle, rrect, ctext, ease, wren
import ep4 as e4
from ep5 import kid
from ep7 import wm, header
from ep9 import bubble_ml, burst

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep56"))
os.makedirs(OUT, exist_ok=True)
RED = '#e63946'; YEL = '#ffd166'; NAVY = '#22223b'
def clamp01(x): return max(0.0, min(1.0, x))
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return ease(clamp01((t - a) / (b - a)))
def pop(t, t0, t1): return ramp(t, t0, t0 + 0.15) * (1 - ramp(t, t1 - 0.12, t1))

BX, BY = 545, 1420            # boat origin: hull top centre
BS = 1.2                      # boat group scale
WLX, WS = -165, 0.78          # Wren local x, scale
LLX, LS = 145, 0.85           # Leo local x, scale
CGY = 120                     # characters' ground in boat-local coords
WATER = 1100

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

# ------------------------------------------------------------ props
def bottle(ctx, x, y, s=1.0, ang=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    rrect(ctx, -20, -70, 40, 80, 12); ctx.set_source_rgba(*hexc('#ff9f1c')); ctx.fill()
    rrect(ctx, -20, -48, 40, 30, 4); ctx.set_source_rgba(1, 1, 1, 0.95); ctx.fill()
    circle(ctx, 0, -33, 9, hexc('#7ac143'))
    rrect(ctx, -10, -88, 20, 22, 5); ctx.set_source_rgba(*hexc('#2a9d8f')); ctx.fill()
    rrect(ctx, -14, -60, 6, 52, 3); ctx.set_source_rgba(1, 1, 1, 0.35); ctx.fill()
    ctx.restore()

def duck(ctx, x, y, s=1.0, t=0.0, col='#8d6e4c'):
    ctx.save(); ctx.translate(x, y + 3 * math.sin(t * 9 + x * 0.05)); ctx.scale(s, s)
    e4.ell(ctx, 0, 0, 46, 24, hexc(col))
    ctx.move_to(-40, -6); ctx.line_to(-62, -22); ctx.line_to(-44, 6); ctx.close_path(); ctx.set_source_rgba(*hexc(col)); ctx.fill()
    circle(ctx, 30, -30, 20, hexc('#2d6a4f' if col == '#8d6e4c' else col))
    ctx.move_to(46, -34); ctx.line_to(68, -28); ctx.line_to(46, -22); ctx.close_path(); ctx.set_source_rgba(*hexc('#ff9f1c')); ctx.fill()
    circle(ctx, 34, -34, 4, hexc('#111111'))
    ctx.restore()

def swan_head(ctx, x0, y0, bend=0.0, s=1.0):
    """neck from (x0,y0) local; bend -1..1 swings head"""
    ctx.save(); ctx.translate(x0, y0); ctx.scale(s, s)
    hx, hy = 40 + 70 * bend, -300 + 20 * abs(bend)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(58)
    ctx.move_to(0, 30); ctx.curve_to(10, -120, 90 + 40 * bend, -170, hx, hy); ctx.set_source_rgba(*hexc('#f4f6f8')); ctx.stroke()
    ctx.set_line_width(46); ctx.move_to(0, 30); ctx.curve_to(10, -120, 90 + 40 * bend, -170, hx, hy); ctx.set_source_rgba(1, 1, 1, 1); ctx.stroke()
    circle(ctx, hx, hy, 42, (1, 1, 1, 1))
    ctx.move_to(hx + 30, hy - 14); ctx.line_to(hx + 92, hy + 6); ctx.line_to(hx + 30, hy + 22); ctx.close_path(); ctx.set_source_rgba(*hexc('#ff7b39')); ctx.fill()
    e4.ell(ctx, hx + 30, hy + 2, 12, 18, hexc('#22223b'))
    circle(ctx, hx + 8, hy - 10, 8, hexc('#22223b')); circle(ctx, hx + 11, hy - 13, 3, (1, 1, 1, 1))
    ctx.restore()

def lever(ctx, ang, with_bottle):
    """rudder lever between the seats; tip returned in local coords"""
    L = 120; tx, ty = math.sin(ang) * L, 20 - math.cos(ang) * L
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(16); ctx.set_source_rgba(*hexc('#3d405b'))
    ctx.move_to(0, 20); ctx.line_to(tx, ty); ctx.stroke()
    ctx.set_line_width(10); ctx.set_source_rgba(*hexc(RED)); ctx.arc(tx, ty, 26, 0, 2 * math.pi); ctx.stroke()   # the "cup holder" ring
    if with_bottle: bottle(ctx, tx, ty + 34, 1.0, ang)
    return tx, ty

def boat(ctx, t, cx, cy, spin=0.0, lev=0.0, has_bottle=True, w_kw=None, l_kw=None, bend=0.0, pedal=0.0, soaked=0.0, extra=None):
    w_kw = w_kw or {}; l_kw = l_kw or {}
    ctx.new_path()
    sx = math.cos(spin)
    ctx.save(); ctx.translate(cx, cy + 4 * math.sin(t * 2.4)); ctx.scale(BS * (sx if abs(sx) > 0.04 else 0.04), BS)
    # back of hull / seat
    rrect(ctx, -300, -70, 560, 90, 30); ctx.set_source_rgba(*hexc('#2a9d8f')); ctx.fill()
    rrect(ctx, -300, -70, 560, 22, 11); ctx.set_source_rgba(*hexc('#1f7a70')); ctx.fill()
    # paddle wheel at the back
    ctx.save(); ctx.translate(-330, 40); ctx.rotate(pedal)
    for k in range(6):
        ctx.rotate(math.pi / 3); rrect(ctx, -10, -70, 20, 70, 6); ctx.set_source_rgba(*hexc('#e9c46a')); ctx.fill()
    ctx.restore(); circle(ctx, -330, 40, 16, hexc('#b08900'))
    # characters
    wren(ctx, WLX, CGY, WS, t, **w_kw)
    kid(ctx, LLX, CGY, LS, t, **l_kw)
    if soaked > 0:
        hx, hy = LLX, CGY - 312 * LS
        for k in range(6):
            ph = (t * 1.3 + k / 6) % 1
            ctx.save(); ctx.translate(hx - 60 + k * 24, hy + 10 + ph * 140); ctx.scale(6, 10); circle(ctx, 0, 0, 1, hexc('#4cc9f0', soaked * (1 - ph))); ctx.restore()
        ctx.save(); ctx.translate(hx, hy - 40); ctx.scale(1, 0.35); circle(ctx, 0, 0, 62, hexc('#4cc9f0', 0.55 * soaked)); ctx.restore()
    # front of hull (covers legs)
    ctx.move_to(-350, 0); ctx.curve_to(-350, 110, -300, 160, -200, 160); ctx.line_to(260, 160)
    ctx.curve_to(360, 160, 400, 60, 380, 0); ctx.close_path(); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    for k in range(4):                                                     # feather wing
        ctx.move_to(-250 + k * 60, 40); ctx.curve_to(-200 + k * 60, 20, -120 + k * 60, 60, -150 + k * 60, 130)
        ctx.curve_to(-200 + k * 60, 110, -240 + k * 60, 80, -250 + k * 60, 40); ctx.set_source_rgba(*hexc('#e3e8ee')); ctx.fill()
    rrect(ctx, -360, -8, 750, 24, 12); ctx.set_source_rgba(*hexc(RED)); ctx.fill()
    ctx.move_to(-350, 130); ctx.curve_to(-300, 165, -200, 168, 0, 168); ctx.line_to(260, 168); ctx.curve_to(330, 168, 370, 120, 380, 90)
    ctx.set_line_width(8); ctx.set_source_rgba(*hexc('#cfd8e3')); ctx.stroke()
    tip = lever(ctx, lev, has_bottle)
    swan_head(ctx, 330, 0, bend)
    if extra: extra(ctx)
    ctx.restore()
    return (cx + BS * sx * tip[0], cy + BS * tip[1])

def wake_rings(ctx, cx, cy, t, speed, a=1.0):
    for k in range(4):
        ph = (t * speed * 0.35 + k / 4) % 1
        ctx.new_path()
        ctx.save(); ctx.translate(cx, cy + 195); ctx.scale(1, 0.16)
        ctx.arc(0, 0, 440 + ph * 260, 0, 2 * math.pi); ctx.restore()
        ctx.set_line_width(6); ctx.set_source_rgba(1, 1, 1, 0.55 * (1 - ph) * a); ctx.stroke()

# ------------------------------------------------------------ the lake
def lake_bg(ctx, t, off=0.0, fountain=0.0):
    g = cairo.LinearGradient(0, 0, 0, WATER); g.add_color_stop_rgb(0, *hexc('#7cc8f2')[:3]); g.add_color_stop_rgb(1, *hexc('#dff3ff')[:3]); ctx.set_source(g); ctx.rectangle(0, 0, W, WATER); ctx.fill()
    for cx, cy, r in ((180, 1140, 240), (520, 1170, 300), (900, 1140, 260)):        # far hills
        circle(ctx, cx - off * 0.2 % 1400, cy, r, hexc('#8ccf7e'))
        circle(ctx, cx - off * 0.2 % 1400 + 1400, cy, r, hexc('#8ccf7e'))
    for k in range(9):                                                             # trees
        x = (k * 150 + 40 - off * 0.35) % 1350 - 120
        rrect(ctx, x - 8, 980, 16, 90, 6); ctx.set_source_rgba(*hexc('#7a5230')); ctx.fill()
        circle(ctx, x, 960, 52, hexc('#3a8f5c')); circle(ctx, x - 30, 990, 36, hexc('#3a8f5c')); circle(ctx, x + 30, 990, 36, hexc('#3a8f5c'))
    g = cairo.LinearGradient(0, WATER, 0, H); g.add_color_stop_rgb(0, *hexc('#5ab8e6')[:3]); g.add_color_stop_rgb(1, *hexc('#2b7bb5')[:3]); ctx.set_source(g); ctx.rectangle(0, WATER, W, H - WATER); ctx.fill()
    ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(22):                                                            # ripples
        y = WATER + 40 + (k * 37) % 800; x = (k * 211 + 60 * math.sin(t + k) - off) % 1300 - 110
        ctx.move_to(x, y); ctx.line_to(x + 70 + (k % 3) * 20, y); ctx.set_source_rgba(1, 1, 1, 0.35); ctx.stroke()
    # jetty + sign (left, scrolls away)
    jx = 0 - off
    if jx > -420:
        for px in (40, 170, 300):
            rrect(ctx, jx + px - 10, 1050, 20, 110, 6); ctx.set_source_rgba(*hexc('#6b4423')); ctx.fill()
        rrect(ctx, jx - 40, 1060, 380, 34, 8); ctx.set_source_rgba(*hexc('#a9714a')); ctx.fill()
        for px in (60, 280): rrect(ctx, jx + px - 7, 880, 14, 190, 5); ctx.set_source_rgba(*hexc('#6b4423')); ctx.fill()
        rrect(ctx, jx + 30, 870, 280, 96, 14); ctx.set_source_rgba(*hexc('#fff8ee')); ctx.fill()
        txt(ctx, "PEDAL BOATS", jx + 170, 910, 30, hexc(RED)); txt(ctx, "$20 / 30 min", jx + 170, 948, 26, hexc(NAVY), bold=False)
    # kiosk jetty arriving on the right (s3)
    kx = 1500 - off
    if kx < W + 50:
        rrect(ctx, kx - 40, 1060, 420, 34, 8); ctx.set_source_rgba(*hexc('#a9714a')); ctx.fill()
        for px in (0, 150, 300): rrect(ctx, kx + px - 10, 1080, 20, 80, 6); ctx.set_source_rgba(*hexc('#6b4423')); ctx.fill()
    if fountain > 0:
        fx = 960
        h = 380 * fountain * (0.92 + 0.08 * math.sin(t * 13))
        ctx.move_to(fx - 22, 1200); ctx.curve_to(fx - 14, 1200 - h * 0.6, fx - 6, 1200 - h, fx, 1200 - h); ctx.curve_to(fx + 6, 1200 - h, fx + 14, 1200 - h * 0.6, fx + 22, 1200)
        ctx.close_path(); ctx.set_source_rgba(1, 1, 1, 0.85); ctx.fill()
        for k in range(14):
            ph = (t * 1.6 + k / 14) % 1; sg = -1 if k % 2 else 1
            circle(ctx, fx + sg * (20 + ph * 110), 1200 - h + ph * ph * h * 0.9, 9 * (1 - ph * 0.5), (1, 1, 1, 0.8 * (1 - ph)))
        e4.ell(ctx, fx, 1205, 90, 18, (1, 1, 1, 0.7))

# ------------------------------------------------------------ scenes
WREN_TOP = (BX + BS * WLX, BY + BS * (CGY - 700 * WS))       # just above Wren's bun
LEO_TOP = (BX + BS * LLX, BY + BS * (CGY - 385 * LS))        # just above Leo's cap

def s0(ctx, t, d):
    ins = ramp(t, 0.5, 0.9)
    spin = 0 if t < 1.3 else (t - 1.3) ** 1.6 * 2.6
    lake_bg(ctx, t)
    wake_rings(ctx, BX, BY, t, 1.0, ramp(t, 1.3, 1.8))
    # Leo carries the bottle to the ring
    lk = {"expr": "smile" if t < 2.4 else "shock", "hands": (lerp(0, -170, ins), lerp(-190, -290, ins)) if t < 0.95 else (0, -200)}
    def ex(c):
        if t < 0.9:
            bx_, by_ = LLX + lerp(0, -170, ins) * LS, CGY + lerp(-190, -290, ins) * LS
            bottle(c, bx_, by_ + lerp(70, 40, ins), 1.0, 0)
    boat(ctx, t, BX, BY, spin, lev=0.35 * ramp(t, 0.85, 1.05), has_bottle=t >= 0.9, w_kw={"mode": "wave" if t < 1.0 else "point", "expr": "happy" if t < 2.2 else "shock", "hand": (110, -220)},
         l_kw=lk, pedal=t * 4, extra=ex)
    sfx(ctx, "CLICK!", 560, 1090, pop(t, 0.9, 1.6), NAVY, 40, 0.1)
    bubble_ml(ctx, 720, 850, ["Why are we", "spinning?!"], 42, ramp(t, 2.4, 2.6), LEO_TOP)
    header(ctx, ease(t / 0.2 + 1), "SWAN PEDAL BOATS", "Leo: “I'll steer.”", "The swan has other ideas.", -0.3, t, main_size=56)
    meter(ctx, "LAPS OF THE SAME SPOT", "%d" % int(max(0, spin) / (2 * math.pi))); wm(ctx)

def s1(ctx, t, d):
    s0end = (3.8 - 1.3) ** 1.6 * 2.6
    spin = s0end + t * 7 + t * t * 2.5
    lake_bg(ctx, t)
    for k in range(5):                                                              # ducklings overtake
        x = lerp(-120, 1300, clamp01((t - 0.3) / 3.6)) - k * 95
        duck(ctx, x, 1245, 1.0 if k == 0 else 0.6, t, '#8d6e4c' if k == 0 else '#ffd166')
    wake_rings(ctx, BX, BY, t, 3.0)
    boat(ctx, t, BX, BY, spin, lev=0.35, w_kw={"mode": "point", "expr": "happy", "hand": (60, -240)}, l_kw={"expr": "shock", "hands": (0, -200)}, pedal=t * 14)
    for k in range(3):                                                              # dizzy stars over Leo
        a_ = t * 5 + k * 2.1; circle(ctx, LEO_TOP[0] + 60 * math.cos(a_), LEO_TOP[1] + 20 + 18 * math.sin(a_), 10, hexc(YEL))
    bubble_ml(ctx, 720, 780, ["PEDAL", "HARDER!"], 44, pop(t, 0.3, 1.9), LEO_TOP)
    bubble_ml(ctx, 420, 780, ["The ducks are", "winning, love."], 40, ramp(t, 2.3, 2.5), WREN_TOP)
    header(ctx, ease(t / 0.2), "PLAN A", "Pedal harder.", "Faster circles.", 1.0, t, main_size=56)
    meter(ctx, "LAPS OF THE SAME SPOT", "%d" % int(spin / (2 * math.pi))); wm(ctx)

def s2(ctx, t, d):
    cx = lerp(BX - 20, BX + 120, ramp(t, 0.6, 2.0))
    lake_bg(ctx, t, fountain=1.0)
    bend = math.sin(t * 9) * 0.8 * (1 - ramp(t, 1.9, 2.1)) if t > 0.3 else 0
    hit = ramp(t, 1.9, 2.15)
    boat(ctx, t, cx, BY, 0.0, lev=0.35, w_kw={"mode": "point", "expr": "happy", "hand": (60, -240)},
         l_kw={"expr": "shock" if t > 1.9 else "smile", "hands": (150 + 30 * bend, -250)}, bend=bend, pedal=-t * 6, soaked=hit)
    # fountain arc onto Leo
    if 1.8 < t < 3.0:
        k = ramp(t, 1.8, 2.05) * (1 - ramp(t, 2.7, 3.0))
        lx, ly = cx + BS * LLX, BY + BS * (CGY - 360 * LS)
        ctx.set_line_width(34 * k); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgba(1, 1, 1, 0.85 * k)
        ctx.move_to(960, 830); ctx.curve_to(900, 700, lx + 60, 700, lx + 10, ly); ctx.stroke()
        burst(ctx, lx + 30, ly - 100, k * (1 - ramp(t, 2.2, 2.6)), 80)
    sfx(ctx, "SPLOOSH!", 880, 1000, pop(t, 2.0, 2.9), '#1d7fb8', 46, -0.08)
    bubble_ml(ctx, 420, 780, ["Giddy-up,", "swan!"], 44, pop(t, 0.4, 1.8), (cx + BS * LLX - 40, LEO_TOP[1]))
    bubble_ml(ctx, 520, 780, ["This boat", "hates me."], 44, ramp(t, 3.0, 3.2), (cx + BS * LLX, LEO_TOP[1]))
    header(ctx, ease(t / 0.2), "PLAN B", "Steer it by the neck.", "Reverse. Into the fountain.", 1.2, t, main_size=56)
    meter(ctx, "LEO", "%s" % ("DRY" if hit < 0.5 else "100% SOAKED"), col=YEL if hit < 0.5 else '#4cc9f0'); wm(ctx)

def s3(ctx, t, d):
    reach = ramp(t, 0.2, 0.8); lift = ramp(t, 0.85, 1.2)
    glide = clamp01((t - 1.3) / 2.7)
    off = 900 * (glide * glide * 0.5 + glide * 0.5) if t > 1.3 else 0
    lev = 0.35 * (1 - lift) if t < 1.2 else 0.18 * math.exp(-(t - 1.2) * 4) * math.sin((t - 1.2) * 22)
    lake_bg(ctx, t, off=off)
    if t > 1.3:                                                                     # straight wake
        ctx.set_line_width(8)
        for k in range(5):
            y = BY + 180 + k * 10; ctx.move_to(BX - 420, y); ctx.line_to(BX - 420 - (120 + k * 60) * min(1, glide * 3), y + k * 14)
            ctx.set_source_rgba(1, 1, 1, 0.6 - k * 0.1); ctx.stroke()
    # Wren's hand: from rest -> lever tip -> up with the bottle
    tip0 = (math.sin(0.35) * 120, 20 - math.cos(0.35) * 120)
    rest = (60, -240)
    at_tip = ((tip0[0] - WLX) / WS, (tip0[1] + 30 - CGY) / WS)
    up = (150, -420)
    hand = (lerp(rest[0], at_tip[0], reach), lerp(rest[1], at_tip[1], reach))
    if t > 0.85: hand = (lerp(at_tip[0], up[0], lift), lerp(at_tip[1], up[1], lift))
    def ex(c):
        if t > 0.85:
            c.save(); bottle(c, WLX + hand[0] * WS, CGY + hand[1] * WS + 24, 1.0, 0.0); c.restore()
    boat(ctx, t, BX, BY, 0.0, lev=lev, has_bottle=t <= 0.85, w_kw={"mode": "point", "expr": "happy", "hand": hand},
         l_kw={"expr": "shock" if t < 2.6 else "flat", "hands": (0, -200)}, pedal=t * 6 if t > 1.3 else 0, soaked=0.5, extra=ex)
    sfx(ctx, "POP!", 600, 1050, pop(t, 0.95, 1.6), NAVY, 44, -0.1)
    bubble_ml(ctx, 400, 780, ["That's the", "rudder, love."], 42, pop(t, 1.4, 2.6), WREN_TOP)
    bubble_ml(ctx, 690, 780, ["That was my", "CUP HOLDER!"], 42, ramp(t, 2.7, 2.9), LEO_TOP)
    header(ctx, ease(t / 0.2), "WREN'S FIX", "She moves one juice bottle.", "Straight line. First go.", 1.3, t, main_size=54)
    meter(ctx, "DISTANCE TRAVELLED", "%d m" % int(off / 6)); wm(ctx)

def s4(ctx, t, d):
    mv.vgrad(ctx, '#fff3e0', '#ffd6a5')
    pp = ease(t / 0.4)
    wren(ctx, 540, 1640, 1.0 * (0.92 + 0.08 * pp), t, "wave")
    swan_head(ctx, 820, 1660, 0.25 * math.sin(t * 3), 1.15)
    bottle(ctx, 250, 1600, 1.5, -0.12 + 0.05 * math.sin(t * 3))
    a = ease(t / 0.3)
    ctext(ctx, "Wren: “That's the rudder, love.”", 205 - (1 - a) * 20, 56, hexc('#22223b', a), maxw=1000)
    ctext(ctx, "Leo: “Then where's the cup holder?!”", 290, 52, hexc(RED, ease((t - 0.5) / 0.3)), maxw=1000)
    a2 = ease((t - 1.0) / 0.3)
    mv.font(ctx, 54); s_ = "@wrentrips"; e = ctx.text_extents(s_)
    rrect(ctx, (W - e.x_advance) / 2 - 40, 400, e.x_advance + 80, 100, 50); ctx.set_source_rgba(*hexc(RED, a2)); ctx.fill()
    ctx.move_to((W - e.x_advance) / 2, 468); ctx.set_source_rgba(1, 1, 1, a2); ctx.show_text(s_)
    ctext(ctx, "Follow for more Leo & Wren", 560, 44, hexc('#5c2a1e', ease((t - 1.4) / 0.3)), bold=False)
    ctext(ctx, "Tag who you'd let steer the boat", 625, 38, hexc('#5c2a1e', ease((t - 1.8) / 0.3)), bold=False, maxw=1000)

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
        picks = [(s0, 0.0), (s0, 0.7), (s0, 3.0), (s1, 1.0), (s1, 2.0), (s1, 3.8), (s2, 0.8), (s2, 2.2), (s2, 3.6), (s3, 0.6), (s3, 1.0), (s3, 2.0), (s3, 3.5), (s4, 2.6)]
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

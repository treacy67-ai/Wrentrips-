"""ep47 - Sushi train: Leo wants ONE salmon plate. A hand from upstream snatches it right in front of him. Plan A: wait for the next one: 3 salmon plates, 3 faster hands (one with chopsticks). Plan B: grab first, look later: he gulps the green one whole. It's a ball of wasabi. Spice level 9000%. Wren taps the order tablet: DING, an express bullet train zooms down its own track and stops at her seat with 6 salmon plates. 'Express lane, love.' 'There's a TRAIN?!'"""
import cairo, math, random, subprocess, os, sys
import make_video as mv
from make_video import W, H, hexc, circle, rrect, ctext, ease, wren
import ep4 as e4
from ep5 import kid
from ep7 import wm, header
from ep9 import bubble_ml, burst

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep47"))
os.makedirs(OUT, exist_ok=True)
RED = '#e63946'; YEL = '#ffd166'; GREEN = '#8be9a8'
def clamp01(x): return max(0.0, min(1.0, x))
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return ease(clamp01((t - a) / (b - a)))

LX, LGY, LS = 370, 1720, 1.4      # Leo on his stool
WX, WGY, WS = 750, 1770, 1.1      # Wren on hers
BELT_Y = 1550                     # plate base on the belt
V = 170                           # belt speed px/s
GRAB = (205, BELT_Y - 30)         # where upstream hands snatch
LEO_REACH = (-60, -192)           # Leo's hands hovering over the belt
CUP_HAND = (150, -330)
TAB_HAND = (165, -430)

def kbob(t): return math.sin(t * 2 * math.pi * 1.6) * 3
def wbob(t): return math.sin(t * 2 * math.pi * 1.1) * 5
def leo_hand(t, h): return (LX + h[0] * LS, LGY + (h[1] + kbob(t)) * LS)
def wren_hand(t, h): return (WX + h[0] * WS, WGY + (h[1] + wbob(t)) * WS)
def leo_head(t): return (LX, LGY + (-312 + kbob(t)) * LS)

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

# ------------------------------------------------------------ food
def nigiri(ctx, x, y):
    rrect(ctx, x - 26, y - 20, 52, 22, 10); ctx.set_source_rgba(*hexc('#fffaf0')); ctx.fill()
    rrect(ctx, x - 30, y - 34, 60, 20, 10); ctx.set_source_rgba(*hexc('#ff8c5a')); ctx.fill()
    ctx.set_line_width(3); ctx.set_source_rgba(1, 1, 1, 0.75)
    for k in (-14, 0, 14): ctx.move_to(x + k - 6, y - 32); ctx.line_to(x + k + 6, y - 17); ctx.stroke()

def plate(ctx, x, y, kind, s=1.0, empty=False):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    col = {'salmon': RED, 'egg': '#4cc9f0', 'cucumber': YEL, 'wasabi': '#ff8fab'}[kind]
    e4.ell(ctx, 0, 4, 74, 18, (0, 0, 0, 0.18))
    e4.ell(ctx, 0, 0, 72, 17, hexc(col)); e4.ell(ctx, 0, -3, 56, 12, (1, 1, 1, 0.9))
    if not empty:
        if kind == 'salmon':
            nigiri(ctx, -26, 0); nigiri(ctx, 26, 0)
        elif kind == 'egg':
            for dx in (-26, 26):
                rrect(ctx, dx - 26, -20, 52, 22, 10); ctx.set_source_rgba(*hexc('#fffaf0')); ctx.fill()
                rrect(ctx, dx - 30, -36, 60, 22, 8); ctx.set_source_rgba(*hexc('#ffd60a')); ctx.fill()
                ctx.rectangle(dx - 8, -38, 16, 36); ctx.set_source_rgba(*hexc('#1b3022')); ctx.fill()
        elif kind == 'cucumber':
            for dx in (-28, 28):
                circle(ctx, dx, -20, 22, hexc('#1b3022')); circle(ctx, dx, -20, 16, hexc('#fffaf0')); circle(ctx, dx, -20, 7, hexc('#55a630'))
        elif kind == 'wasabi':
            ctx.move_to(-46, -4); ctx.curve_to(-40, -50, -14, -64, 0, -64); ctx.curve_to(14, -64, 40, -50, 46, -4); ctx.close_path()
            ctx.set_source_rgba(*hexc('#8ac926')); ctx.fill()
            ctx.move_to(-22, -30); ctx.curve_to(-18, -48, -6, -54, 4, -54); ctx.set_line_width(6); ctx.set_source_rgba(1, 1, 1, 0.45); ctx.stroke()
    ctx.restore()

# ------------------------------------------------------------ set
def shop(ctx, t):
    mv.vgrad(ctx, '#fbe8cc', '#f1cf9f')
    # wooden beam + lanterns
    ctx.rectangle(0, 596, W, 26); ctx.set_source_rgba(*hexc('#8a5a2b')); ctx.fill()
    for x, c in ((110, RED), (300, '#ff7b39')):
        ctx.set_line_width(3); ctx.set_source_rgba(*hexc('#5c3d1e')); ctx.move_to(x, 622); ctx.line_to(x, 650); ctx.stroke()
        mv.lantern(ctx, x, 710 + 4 * math.sin(t * 2 + x), 1.0, c)
    # plate-colour price board
    rrect(ctx, 600, 650, 420, 190, 18); ctx.set_source_rgba(*hexc('#3b2518')); ctx.fill()
    txt(ctx, "PLATE PRICES", 810, 700, 30, hexc(YEL))
    for k, (c, p) in enumerate(((RED, '$6'), ('#4cc9f0', '$4'), (YEL, '$3'), ('#ff8fab', '$1'))):
        x = 660 + k * 100
        e4.ell(ctx, x, 760, 34, 12, hexc(c)); txt(ctx, p, x, 815, 30, (1, 1, 1, 1))
    # shoji screen on the left
    rrect(ctx, -20, 900, 260, 520, 8); ctx.set_source_rgba(*hexc('#fff8ea')); ctx.fill()
    ctx.set_line_width(8); ctx.set_source_rgba(*hexc('#8a5a2b')); rrect(ctx, -20, 900, 260, 520, 8); ctx.stroke()
    ctx.set_line_width(4)
    for k in range(1, 3): ctx.move_to(-20 + k * 87, 900); ctx.line_to(-20 + k * 87, 1420); ctx.stroke()
    for k in range(1, 5): ctx.move_to(-20, 900 + k * 104); ctx.line_to(240, 900 + k * 104); ctx.stroke()
    # little bonsai on a shelf on the right of the price board
    rrect(ctx, 560, 940, 140, 14, 6); ctx.set_source_rgba(*hexc('#8a5a2b')); ctx.fill()
    rrect(ctx, 600, 905, 60, 36, 8); ctx.set_source_rgba(*hexc('#4361ee')); ctx.fill()
    for dx, dy, r in ((-24, -10, 22), (0, -28, 26), (26, -8, 20)): circle(ctx, 630 + dx, 890 + dy, r, hexc('#3a9e4f'))

def counter(ctx, t):
    # back ledge (where the express rail sits)
    ctx.rectangle(0, 1470, W, 36); ctx.set_source_rgba(*hexc('#c8935a')); ctx.fill()
    ctx.rectangle(0, 1470, W, 8); ctx.set_source_rgba(*hexc('#ddb07a')); ctx.fill()
    ctx.rectangle(0, 1464, W, 8); ctx.set_source_rgba(*hexc('#adb5bd')); ctx.fill()         # express rail
    # belt
    ctx.rectangle(0, 1506, W, 88); ctx.set_source_rgba(*hexc('#4a4e69')); ctx.fill()
    off = (t * V) % 60
    ctx.set_line_width(4); ctx.set_source_rgba(1, 1, 1, 0.12)
    for k in range(-1, 20):
        x = k * 60 + off; ctx.move_to(x, 1510); ctx.line_to(x + 22, 1550); ctx.line_to(x, 1590); ctx.stroke()
    ctx.rectangle(0, 1590, W, 30); ctx.set_source_rgba(*hexc('#adb5bd')); ctx.fill()
    ctx.rectangle(0, 1620, W, H - 1620); ctx.set_source_rgba(*hexc('#a0703c')); ctx.fill()
    ctx.set_source_rgba(0, 0, 0, 0.08)
    for k in range(0, W, 90): ctx.rectangle(k, 1620, 6, H - 1620); ctx.fill()

def tablet(ctx, t, pressed=0.0, order=False):
    ctx.set_line_width(14); ctx.set_source_rgba(*hexc('#6c757d')); ctx.move_to(990, 1470); ctx.line_to(990, 1330); ctx.stroke()
    rrect(ctx, 915, 1205, 150, 125, 16); ctx.set_source_rgba(*hexc('#22223b')); ctx.fill()
    rrect(ctx, 925, 1215, 130, 105, 10); ctx.set_source_rgba(*hexc('#f8f9fa')); ctx.fill()
    nigiri(ctx, 990, 1262)
    txt(ctx, "x6" if order else "ORDER", 990, 1288, 20, hexc('#22223b'))
    col = mv.mixc(hexc('#2a9d4b'), hexc('#80ed99'), pressed)
    rrect(ctx, 945, 1294, 90, 20, 8); ctx.set_source_rgba(*col); ctx.fill()

def snatcher(ctx, t, ts, sleeve, chop=False):
    """an upstream diner's arm swoops in from the left, grabs a plate at GRAB, pulls it away. returns the plate position while held."""
    if t < ts - 0.32 or t > ts + 0.55: return None
    start, away = (-90, 1260), (-160, 1180)
    if t < ts: k = ease((t - (ts - 0.32)) / 0.32); tip = (lerp(start[0], GRAB[0], k), lerp(start[1], GRAB[1], k))
    else: k = ease((t - ts) / 0.55); tip = (lerp(GRAB[0], away[0], k), lerp(GRAB[1], away[1], k))
    if chop: hand = (tip[0] - 100, tip[1] - 90)
    else: hand = tip
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(46); ctx.set_source_rgba(*hexc(sleeve))
    ctx.move_to(-140, hand[1] - 120); ctx.line_to(hand[0] - 30, hand[1] - 20); ctx.stroke()
    circle(ctx, hand[0], hand[1], 24, hexc('#e0ac69'))
    if chop:
        ctx.set_line_width(7); ctx.set_source_rgba(*hexc('#8a5a2b'))
        for dy in (-6, 8): ctx.move_to(hand[0], hand[1] + dy); ctx.line_to(tip[0] + 10, tip[1] + dy * 0.4); ctx.stroke()
    return (tip[0], tip[1] + 30) if t >= ts else None

def belt_plates(ctx, t, plates, held=None):
    """plates: list of (x0, kind, snatch_time or None). held: dict kind-index -> position override"""
    for i, (x0, kind, ts) in enumerate(plates):
        if held and i in held:
            if held[i] is not None: plate(ctx, *held[i], kind)
            continue
        if ts is not None and t >= ts: continue
        x = x0 + V * t
        if -100 < x < W + 100: plate(ctx, x, BELT_Y, kind)

def train(ctx, x, t, moving=0.0):
    y = 1464
    ctx.save(); ctx.translate(x, y)
    if moving > 0.05:
        ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for k in range(4):
            ctx.set_source_rgba(1, 1, 1, 0.8 * moving); ctx.move_to(-170 - 40 * k, -20 - 14 * k); ctx.line_to(-260 - 90 * moving - 40 * k, -20 - 14 * k); ctx.stroke()
    ctx.move_to(-150, 0); ctx.line_to(-150, -58); ctx.line_to(80, -58)
    ctx.curve_to(140, -58, 170, -30, 170, 0); ctx.close_path(); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    ctx.rectangle(-150, -24, 300, 12); ctx.set_source_rgba(*hexc('#1d6fd6')); ctx.fill()
    for k in range(4): rrect(ctx, -132 + k * 52, -48, 36, 18, 5); ctx.set_source_rgba(*hexc('#4a4e69')); ctx.fill()
    ctx.move_to(96, -52); ctx.curve_to(124, -50, 146, -36, 152, -22); ctx.line_to(96, -22); ctx.close_path(); ctx.set_source_rgba(*hexc('#4a4e69')); ctx.fill()
    for wx in (-110, 90): circle(ctx, wx, 2, 9, hexc('#22223b'))
    ctx.restore()

def train_stack_pos(x):
    return [(x - 95 + 95 * k, 1406) for k in range(3)]

def leo_heat(ctx, t, lvl):
    if lvl <= 0: return
    hx, hy = leo_head(t)
    circle(ctx, hx, hy, 58 * LS, hexc(RED, 0.42 * lvl))
    for sg in (-1, 1):
        for k in range(3):
            ph = (t * 1.6 + k / 3 + (0.17 if sg > 0 else 0)) % 1
            circle(ctx, hx + sg * (70 + ph * 24 + 8 * math.sin(ph * 8 + k)), hy - 10 - ph * 150, 14 + ph * 24, (1, 1, 1, (1 - ph) * 0.9 * lvl))

def wren_cup(ctx, t, expr="happy"):
    wren(ctx, WX, WGY, WS, t, "point", expr=expr, hand=CUP_HAND)
    cx, cy = wren_hand(t, CUP_HAND)
    rrect(ctx, cx - 26, cy - 12, 52, 54, 12); ctx.set_source_rgba(*hexc('#5c7a5c')); ctx.fill()
    for k in range(2):
        ph = (t * 0.9 + k * 0.5) % 1
        ctx.set_line_width(5); ctx.set_source_rgba(1, 1, 1, 0.7 * (1 - ph))
        ctx.move_to(cx - 8 + k * 16, cy - 20 - ph * 50); ctx.curve_to(cx - 18 + k * 16, cy - 36 - ph * 50, cx + 2 + k * 16, cy - 50 - ph * 50, cx - 8 + k * 16, cy - 66 - ph * 50); ctx.stroke()

# ------------------------------------------------------------ scenes
S0_PLATES = [(GRAB[0] - V * 1.0, 'salmon', 1.0), (-240, 'egg', None), (-500, 'cucumber', None), (330, 'cucumber', None), (590, 'egg', None)]
def s0(ctx, t, d):
    shop(ctx, t); tablet(ctx, t)
    wren_cup(ctx, t)
    reach = t < 1.6
    h = LEO_REACH if reach else (0, -180)
    kid(ctx, LX, LGY, LS, t, "smug" if t < 1.0 else ("shock" if t < 1.6 else "flat"), h)
    counter(ctx, t)
    pos = snatcher(ctx, t, 1.0, '#4361ee')
    belt_plates(ctx, t, S0_PLATES, held={0: pos} if t >= 1.0 else None)
    sfx(ctx, "SWIPE!", 200, 1300, ramp(t, 1.0, 1.08) * (1 - ramp(t, 1.7, 1.8)), '#1d6fd6', 46, -0.12)
    bubble_ml(ctx, 400, 1050, ["Hey! That was", "MINE."], 44, ramp(t, 1.9, 2.1), (LX, 1185))
    header(ctx, ease(t / 0.2 + 1), "SUSHI TRAIN", "Leo wants ONE salmon plate.", "The belt has other plans.", -0.3, t, main_size=54)
    meter(ctx, "SALMON FOR LEO", "0"); wm(ctx)

S1_TS = [0.8, 1.95, 3.1]
S1_PLATES = [(GRAB[0] - V * ts, 'salmon', ts) for ts in S1_TS] + [(330, 'egg', None), (600, 'cucumber', None), (860, 'egg', None), (-560, 'cucumber', None)]
def s1(ctx, t, d):
    shop(ctx, t); tablet(ctx, t)
    wren_cup(ctx, t)
    nxt = [ts for ts in S1_TS if t < ts + 0.25]
    lean = nxt and t > nxt[0] - 0.6
    kid(ctx, LX, LGY, LS, t, "smug" if (lean and t < nxt[0]) else "flat", LEO_REACH if lean else (0, -180))
    counter(ctx, t)
    held = {}
    for i, (ts, sl) in enumerate(zip(S1_TS, ('#2a9d4b', '#ff8c42', '#7b2cbf'))):
        if t >= ts: held[i] = snatcher(ctx, t, ts, sl, chop=(i == 2))
        else: snatcher(ctx, t, ts, sl, chop=(i == 2))
    belt_plates(ctx, t, S1_PLATES, held=held)
    for i, ts in enumerate(S1_TS):
        sfx(ctx, ["SWIPE!", "SNATCH!", "YOINK!"][i], 140 + 20 * i, 1330 - 45 * i, ramp(t, ts, ts + 0.07) * (1 - ramp(t, ts + 0.6, ts + 0.7)), '#1d6fd6', 44 + 3 * i, -0.12 + 0.1 * (i % 2))
    bubble_ml(ctx, 400, 1050, ["The belt is", "RIGGED."], 44, ramp(t, 3.7, 3.9), (LX, 1185))
    header(ctx, ease(t / 0.2), "PLAN A: WAIT FOR IT", "3 salmon plates come.", "3 hands get there first.", 0.9, t, main_size=56)
    n = sum(1 for ts in S1_TS if t >= ts)
    meter(ctx, "SALMON SNATCHED", "%d" % (1 + n), col=RED if n else YEL); wm(ctx)

S2_PLATES = [(LX + LEO_REACH[0] * LS - V * 0.6, 'wasabi', None), (-150, 'egg', None), (-420, 'cucumber', None), (450, 'egg', None), (720, 'cucumber', None)]
def s2(ctx, t, d):
    shop(ctx, t); tablet(ctx, t)
    wren_cup(ctx, t, "shock" if 1.5 < t < 2.5 else "happy")
    # Leo's hands: hover -> grab at 0.6 -> up to mouth 1.0 -> gulp 1.3 -> down
    if t < 0.6: h = LEO_REACH
    elif t < 1.0: k = ease((t - 0.6) / 0.4); h = (lerp(LEO_REACH[0], 0, k), lerp(LEO_REACH[1], -268, k))
    elif t < 1.5: h = (0, -268)
    else: k = ramp(t, 1.5, 1.9); h = (lerp(0, -10, k), lerp(-268, -182, k))
    heat = ramp(t, 1.4, 1.7)
    kid(ctx, LX, LGY, LS, t, "smug" if t < 1.4 else "shock", h)
    leo_heat(ctx, t, heat)
    counter(ctx, t)
    held = None
    if t >= 0.6:
        px, py = leo_hand(t, h); held = {0: (px, py + 14)}
    belt_plates(ctx, t, S2_PLATES, held=held)
    if t >= 0.6:   # re-draw the held plate (in front), empty after the gulp
        px, py = leo_hand(t, h)
        ctx.save(); ctx.translate(px, py + 14); ctx.rotate(-0.25 * ramp(t, 0.9, 1.1) * (1 - ramp(t, 1.5, 1.8)))
        plate(ctx, 0, 0, 'wasabi', 0.9, empty=t >= 1.3); ctx.restore()
    sfx(ctx, "GULP", LX + 190, 1300, ramp(t, 1.3, 1.36) * (1 - ramp(t, 1.75, 1.85)), '#5c2a1e', 40, 0.1)
    if 1.5 < t < 1.85: burst(ctx, leo_head(t)[0], leo_head(t)[1] - 40, 1 - (t - 1.5) / 0.35, 150)
    sfx(ctx, "HOT HOT HOT!", 560, 960, ramp(t, 1.6, 1.68) * (1 - ramp(t, 2.45, 2.55)), RED, 56, -0.08)
    bubble_ml(ctx, 700, 850, ["That's the wasabi,", "love."], 40, ramp(t, 2.6, 2.8), (WX - 30, 985))
    header(ctx, ease(t / 0.2), "PLAN B: GRAB FIRST", "Look later.", "Leo grabs the green one.", 0.7, t, main_size=56)
    meter(ctx, "SPICE LEVEL", "%d%%" % int(9000 * ramp(t, 1.4, 2.2)), col=RED if t > 1.4 else YEL); wm(ctx)

S3_PLATES = [(-120, 'egg', None), (-400, 'cucumber', None), (420, 'cucumber', None), (700, 'egg', None)]
TR_IN, TR_STOP = 0.9, 1.8
def s3(ctx, t, d):
    shop(ctx, t); tablet(ctx, t, pressed=ramp(t, 0.5, 0.6) * (1 - ramp(t, 0.9, 1.1)), order=t > 0.55)
    # Wren: cup -> taps the tablet -> back to pointing at the train
    if t < 0.2: hd = CUP_HAND
    elif t < 0.55: k = ease((t - 0.2) / 0.35); hd = (lerp(CUP_HAND[0], TAB_HAND[0], k), lerp(CUP_HAND[1], TAB_HAND[1], k))
    elif t < 1.0: hd = TAB_HAND
    else: k = ramp(t, 1.0, 1.4); hd = (lerp(TAB_HAND[0], 120, k), lerp(TAB_HAND[1], -330, k))
    wren(ctx, WX, WGY, WS, t, "point", expr="happy", hand=hd)
    # Leo, still a bit red; shock as the train flies past
    gets = t > 3.25
    lh = (-20, -190) if gets else (0, -180)
    kid(ctx, LX, LGY, LS, t, "shock" if 1.0 < t < 3.25 else ("smug" if gets else "flat"), lh)
    leo_heat(ctx, t, 0.35 * (1 - ramp(t, 3.0, 3.6)))
    counter(ctx, t)
    belt_plates(ctx, t, S3_PLATES)
    # express train
    if t > TR_IN:
        k = clamp01((t - TR_IN) / (TR_STOP - TR_IN)); u = 1 - (1 - k) ** 3
        tx = lerp(-320, WX - 20, u); mv_ = (1 - k) if k < 1 else 0
        train(ctx, tx, t, mv_)
        pos = train_stack_pos(tx)
        for i, (px, py) in enumerate(pos):
            for j in range(2):
                if i == 0 and j == 1 and t > 2.8:
                    continue
                plate(ctx, px, py - 26 * j, 'salmon', 0.85)
        if t > 2.8:   # Wren slides the top plate over to Leo
            sx, sy = pos[0][0], pos[0][1] - 26
            ex, ey = leo_hand(t, lh); ey += 16
            k2 = ease(clamp01((t - 2.8) / 0.45))
            plate(ctx, lerp(sx, ex, k2), lerp(sy, ey, k2) - 140 * math.sin(math.pi * k2), 'salmon', lerp(0.85, 1.0, k2))
        if TR_STOP < t < TR_STOP + 0.5:
            for sg in (-1, 1): burst(ctx, tx + sg * 150, 1462, 0.6 * (1 - (t - TR_STOP) / 0.5), 50)
    sfx(ctx, "DING!", 960, 1130, ramp(t, 0.6, 0.66) * (1 - ramp(t, 1.2, 1.3)), '#2a9d4b', 44, 0.1)
    sfx(ctx, "WHOOSH!", 560, 1300, ramp(t, 1.0, 1.08) * (1 - ramp(t, 1.75, 1.85)), '#1d6fd6', 50, -0.08)
    bubble_ml(ctx, 700, 850, ["Express lane,", "love."], 44, ramp(t, 2.0, 2.2) * (1 - ramp(t, 3.0, 3.15)), (WX - 30, 985))
    bubble_ml(ctx, 400, 1050, ["There's a", "TRAIN?!"], 46, ramp(t, 3.15, 3.3), (LX, 1185))
    header(ctx, ease(t / 0.2), "WREN'S TURN", "One tap on the tablet.", "Salmon x6. Express.", 0.6, t, main_size=56)
    meter(ctx, "SALMON FOR WREN", "%d" % (6 if t > TR_STOP else 0), col=GREEN); wm(ctx)

def s4(ctx, t, d):
    mv.vgrad(ctx, '#fff3e0', '#ffd6a5')
    pop = ease(t / 0.4)
    wren(ctx, 540, 1640, 1.0 * (0.92 + 0.08 * pop), t, "wave")
    plate(ctx, 860, 1650 - 12 * abs(math.sin(t * 3)), 'salmon', 1.15)
    a = ease(t / 0.3)
    ctext(ctx, "Wren: “Express lane, love.”", 205 - (1 - a) * 20, 56, hexc('#22223b', a), maxw=1000)
    ctext(ctx, "Leo: “There's a TRAIN?!”", 290, 56, hexc(RED, ease((t - 0.5) / 0.3)), maxw=1000)
    a2 = ease((t - 1.0) / 0.3)
    mv.font(ctx, 54); s_ = "@wrentrips"; e = ctx.text_extents(s_)
    rrect(ctx, (W - e.x_advance) / 2 - 40, 400, e.x_advance + 80, 100, 50); ctx.set_source_rgba(*hexc(RED, a2)); ctx.fill()
    ctx.move_to((W - e.x_advance) / 2, 468); ctx.set_source_rgba(1, 1, 1, a2); ctx.show_text(s_)
    ctext(ctx, "Follow for more Leo & Wren", 560, 44, hexc('#5c2a1e', ease((t - 1.4) / 0.3)), bold=False)
    ctext(ctx, "Tag the friend who steals your salmon", 625, 38, hexc('#5c2a1e', ease((t - 1.8) / 0.3)), bold=False, maxw=1000)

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
        picks = [(s0, 0.0), (s0, 1.1), (s0, 3.0), (s1, 0.85), (s1, 3.15), (s1, 4.0), (s2, 0.8), (s2, 1.2), (s2, 2.0), (s2, 3.6), (s3, 0.6), (s3, 1.3), (s3, 2.5), (s3, 3.6)]
        dmap = {fn: d for fn, d in SCENES}; ims = []
        for i, (fn, tt) in enumerate(picks):
            p = f"{OUT}/prev_{i}.png"; frame(fn, tt, dmap[fn]).write_to_png(p)
            ims.append(Image.open(p).convert("RGB").resize((300, 533)))
        frame(s4, 2.6, 3.2).write_to_png(f"{OUT}/prev_end.png")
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

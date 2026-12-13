"""ep48 - Departure gate vending machine, 11 PM, flight delayed: Leo wants ONE packet of chips. It gets stuck on the coil. Plan A: buy another to knock it down: now 2 stuck, then 3 ($13.50). Plan B: call the help line on the sticker: 'You are caller number 4,812.' Wren buys the big water bottle in the slot right above: THUNK, the bottle knocks all 3 packets down. 'Buy the heavy one above, love.' 'Who taught you THAT?!' '1974.'"""
import cairo, math, random, subprocess, os, sys
import make_video as mv
from make_video import W, H, hexc, circle, rrect, ctext, ease, wren
import ep4 as e4
from ep5 import kid
from ep7 import wm, header
from ep9 import bubble_ml, burst

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep48"))
os.makedirs(OUT, exist_ok=True)
RED = '#e63946'; YEL = '#ffd166'; GREEN = '#8be9a8'; BLUE = '#1d6fd6'
def clamp01(x): return max(0.0, min(1.0, x))
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return ease(clamp01((t - a) / (b - a)))

GY = 1700
LX, LS = 640, 1.05          # Leo, s0-s2
WX, WS = 885, 1.0           # Wren, s0-s2
COLS = [145, 235, 325]      # slot centres
ROWS = [840, 990, 1140, 1290]   # shelf lines (item bottoms), rows A-D
GLASS = (100, 700, 270, 720)    # x, y, w, h
TRAY = (110, 1470, 250, 100)
KEY = (455, 1300)           # where a hand presses the keypad

def wbob(t): return math.sin(t * 2 * math.pi * 1.1) * 5
def kbob(t): return math.sin(t * 2 * math.pi * 1.6) * 3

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

# ------------------------------------------------------------ snacks
def packet(ctx, x, y, col, s=1.0, ang=0.0, label="CHIPS"):
    """chip packet standing with its bottom centre at (x, y)"""
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    ctx.move_to(-34, -100); ctx.line_to(34, -100); ctx.curve_to(40, -60, 40, -40, 34, 0); ctx.line_to(-34, 0); ctx.curve_to(-40, -40, -40, -60, -34, -100); ctx.close_path()
    ctx.set_source_rgba(*hexc(col)); ctx.fill()
    for yy in (-100, 0):                                       # crimped ends
        for k in range(7):
            ctx.move_to(-34 + k * 10, yy); ctx.line_to(-29 + k * 10, yy + (-7 if yy == 0 else 7)); ctx.line_to(-24 + k * 10, yy)
        ctx.set_source_rgba(0, 0, 0, 0.18); ctx.fill()
    e4.ell(ctx, 0, -52, 22, 16, hexc('#ffe08a'))
    txt(ctx, label, 0, -18, 13, (1, 1, 1, 1))
    ctx.restore()

def bottle(ctx, x, y, s=1.0, ang=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    rrect(ctx, -24, -112, 48, 112, 14); ctx.set_source_rgba(*hexc('#8fd3ff', 0.95)); ctx.fill()
    rrect(ctx, -24, -78, 48, 36, 4); ctx.set_source_rgba(*hexc(BLUE)); ctx.fill()
    txt(ctx, "1.5L", 0, -53, 13, (1, 1, 1, 1))
    rrect(ctx, -11, -132, 22, 24, 5); ctx.set_source_rgba(*hexc('#1450a3')); ctx.fill()
    ctx.set_line_width(5); ctx.set_source_rgba(1, 1, 1, 0.55); ctx.move_to(-13, -100); ctx.line_to(-13, -20); ctx.stroke()
    ctx.restore()

def choc(ctx, x, y, col):
    rrect(ctx, x - 30, y - 82, 60, 82, 8); ctx.set_source_rgba(*hexc(col)); ctx.fill()
    rrect(ctx, x - 30, y - 56, 60, 22, 2); ctx.set_source_rgba(1, 1, 1, 0.85); ctx.fill()

def cookie_tube(ctx, x, y, col):
    rrect(ctx, x - 26, y - 90, 52, 90, 20); ctx.set_source_rgba(*hexc(col)); ctx.fill()
    circle(ctx, x, y - 45, 14, hexc('#c9822f'))

def coil(ctx, x, y):
    ctx.set_line_width(4); ctx.set_source_rgba(*hexc('#c0c6cf'))
    for k in range(5):
        ctx.arc(x - 32 + k * 16, y - 4, 8, 0, math.pi); ctx.stroke()

# ------------------------------------------------------------ set
def lounge(ctx, t):
    mv.vgrad(ctx, '#e9e5dd', '#d9d3c7')
    # big window with the night apron
    ctx.save(); ctx.rectangle(0, 600, W, 660); ctx.clip()
    g = cairo.LinearGradient(0, 600, 0, 1260); g.add_color_stop_rgb(0, *hexc('#14203d')[:3]); g.add_color_stop_rgb(1, *hexc('#34497a')[:3])
    ctx.set_source(g); ctx.paint()
    rnd = random.Random(48)
    for _ in range(26):
        sx, sy = rnd.uniform(0, W), rnd.uniform(620, 900); tw = 0.5 + 0.5 * math.sin(t * 3 + sx)
        circle(ctx, sx, sy, 2.2, (1, 1, 1, 0.4 + 0.4 * tw))
    circle(ctx, 960, 700, 34, hexc('#fff3c4', 0.9)); circle(ctx, 975, 690, 30, hexc('#1b2a4f'))   # crescent moon
    ctx.rectangle(0, 1170, W, 90); ctx.set_source_rgba(*hexc('#2a2f45')); ctx.fill()                # tarmac
    for k in range(14):
        on = (int(t * 4) + k) % 4 != 0
        circle(ctx, 20 + k * 80, 1190, 5, hexc('#ffd166', 0.9 if on else 0.35))
    # parked plane
    ctx.save(); ctx.translate(820, 1085)
    e4.ell(ctx, 0, 0, 330, 46, hexc('#f1f3f7'))
    ctx.move_to(250, -20); ctx.line_to(320, -140); ctx.line_to(360, -140); ctx.line_to(330, -10); ctx.close_path(); ctx.set_source_rgba(*hexc(RED)); ctx.fill()
    ctx.move_to(-40, 20); ctx.line_to(120, 90); ctx.line_to(170, 90); ctx.line_to(80, 10); ctx.close_path(); ctx.set_source_rgba(*hexc('#c9ced8')); ctx.fill()
    for k in range(12): circle(ctx, -230 + k * 36, -8, 7, hexc('#3a4f7a'))
    ctx.move_to(-330, 0); ctx.curve_to(-325, -22, -300, -34, -270, -36); ctx.line_to(-270, -8); ctx.close_path(); ctx.set_source_rgba(*hexc('#3a4f7a')); ctx.fill()
    blink = 1.0 if (t * 1.2) % 1 < 0.15 else 0.0
    circle(ctx, 335, -140, 7, hexc('#ff4d5a', 0.3 + 0.7 * blink))
    ctx.restore()
    ctx.restore()
    ctx.set_line_width(14); ctx.set_source_rgba(*hexc('#9aa3b5'))
    for x in (270, 540, 810): ctx.move_to(x, 600); ctx.line_to(x, 1260); ctx.stroke()
    ctx.rectangle(0, 592, W, 16); ctx.set_source_rgba(*hexc('#9aa3b5')); ctx.fill()
    # gate sign
    ctx.set_line_width(4); ctx.set_source_rgba(*hexc('#555b6e')); ctx.move_to(800, 608); ctx.line_to(800, 626); ctx.move_to(960, 608); ctx.line_to(960, 626); ctx.stroke()
    rrect(ctx, 760, 624, 240, 64, 12); ctx.set_source_rgba(*hexc('#ffd60a')); ctx.fill()
    txt(ctx, "GATE 23", 880, 670, 36, hexc('#14203d'))
    # carpet
    ctx.rectangle(0, 1260, W, H - 1260); ctx.set_source_rgba(*hexc('#3f4d73')); ctx.fill()
    for yy in range(1290, H, 60):
        for xx in range(0, W + 60, 60): circle(ctx, xx + (30 if (yy // 60) % 2 else 0), yy, 4, hexc('#56659a'))
    # row of gate chairs behind the characters
    for k in range(4):
        x = 560 + k * 135
        rrect(ctx, x, 1300, 120, 120, 18); ctx.set_source_rgba(*hexc('#2b6cb0')); ctx.fill()
        rrect(ctx, x - 4, 1410, 128, 34, 12); ctx.set_source_rgba(*hexc('#245a94')); ctx.fill()
    ctx.rectangle(560, 1444, 530, 14); ctx.set_source_rgba(*hexc('#8b93a7')); ctx.fill()
    for x in (600, 1000): ctx.rectangle(x, 1444, 12, 80); ctx.fill()

def machine(ctx, t, display="SNACKS", vend=None, stuck=0, stuck_t=None, bottle_fall=None, tray_items=None, b2_gone=False):
    """vend: progress 0..1 of the packet currently leaving C2 (None = idle).
       stuck: number of packets already hanging on the C2 coil.
       bottle_fall: (y, ang) of the B2 bottle while it drops; packets_fall: list of (x, y, ang)."""
    ctx.save(); ctx.translate(6, 8); rrect(ctx, 70, 640, 430, 1000, 26); ctx.set_source_rgba(0, 0, 0, 0.25); ctx.fill(); ctx.restore()
    rrect(ctx, 70, 640, 430, 1000, 26); ctx.set_source_rgba(*hexc('#c1121f')); ctx.fill()
    rrect(ctx, 70, 640, 430, 50, 22); ctx.set_source_rgba(*hexc('#9b0e19')); ctx.fill()
    txt(ctx, "SNACK  STOP", 285, 677, 28, hexc('#ffe8a3'))
    gx, gy0, gw, gh = GLASS
    rrect(ctx, gx, gy0, gw, gh, 10); ctx.set_source_rgba(*hexc('#1a1d2e')); ctx.fill()
    ctx.save(); rrect(ctx, gx, gy0, gw, gh, 10); ctx.clip()
    g = cairo.LinearGradient(0, gy0, 0, gy0 + gh); g.add_color_stop_rgba(0, 1, 1, 1, 0.10); g.add_color_stop_rgba(1, 1, 1, 1, 0.02)
    ctx.set_source(g); ctx.paint()
    choc_cols = ['#6b3e26', '#7b2cbf', '#2a9d8f']; tube_cols = ['#ff8c42', '#e63946', '#4361ee']
    for r, sy in enumerate(ROWS):
        ctx.rectangle(gx, sy, gw, 8); ctx.set_source_rgba(*hexc('#8b93a7')); ctx.fill()
        for c, cx in enumerate(COLS):
            if r == 0: choc(ctx, cx, sy - 6, choc_cols[c])
            elif r == 1:
                if not (c == 1 and b2_gone): bottle(ctx, cx, sy - 6, 0.95)
            elif r == 2: packet(ctx, cx, sy - 6, ['#ffb703', RED, '#2a9d4b'][c], 0.95)
            else: cookie_tube(ctx, cx, sy - 6, tube_cols[c])
            coil(ctx, cx, sy)
            rrect(ctx, cx - 20, sy + 8, 40, 18, 4); ctx.set_source_rgba(1, 1, 1, 0.9); ctx.fill()
            txt(ctx, "ABCD"[r] + str(c + 1), cx, sy + 23, 14, hexc('#22223b'))
    # packets stuck on the C2 coil, plus the one being vended
    for k in range(stuck):
        packet(ctx, COLS[1] + 4 + k * 7, ROWS[2] + 40 + k * 12, RED, 1.06, 0.42 + 0.09 * k)
    if vend is not None:
        p = ease(vend); k = stuck
        packet(ctx, COLS[1] + (4 + k * 7) * p, ROWS[2] - 6 + (46 + k * 12) * p, RED, 0.95 + 0.11 * p, (0.42 + 0.09 * k) * p)
    if bottle_fall is not None:
        for (kind, x, y, a) in bottle_fall:
            if kind == 'b': bottle(ctx, x, y, 0.95, a)
            else: packet(ctx, x, y, RED, 1.06, a)
    # glass reflections
    ctx.set_source_rgba(1, 1, 1, 0.10)
    for x0 in (gx + 40, gx + 150):
        ctx.move_to(x0, gy0); ctx.line_to(x0 + 60, gy0); ctx.line_to(x0 - 120, gy0 + gh); ctx.line_to(x0 - 180, gy0 + gh); ctx.close_path(); ctx.fill()
    ctx.restore()
    ctx.set_line_width(8); ctx.set_source_rgba(*hexc('#7a0b13')); rrect(ctx, gx, gy0, gw, gh, 10); ctx.stroke()
    # right panel: help sticker, card reader, display, keypad
    rrect(ctx, 384, 720, 104, 120, 10); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    txt(ctx, "STUCK?", 436, 756, 18, hexc(RED)); txt(ctx, "CALL", 436, 780, 18, hexc('#22223b'))
    rrect(ctx, 418, 792, 36, 34, 8); ctx.set_source_rgba(*hexc('#2a9d4b')); ctx.fill()
    ctx.set_line_width(5); ctx.set_source_rgba(1, 1, 1, 1); ctx.arc(436, 812, 9, math.pi * 1.1, math.pi * 1.9); ctx.stroke()
    rrect(ctx, 396, 880, 80, 110, 12); ctx.set_source_rgba(*hexc('#22223b')); ctx.fill()
    rrect(ctx, 410, 900, 52, 8, 4); ctx.set_source_rgba(*hexc('#8b93a7')); ctx.fill()
    circle(ctx, 436, 960, 10, hexc('#2a9d4b', 0.6 + 0.4 * (math.sin(t * 6) > 0)))
    rrect(ctx, 384, 1060, 104, 60, 8); ctx.set_source_rgba(*hexc('#0b3d2e')); ctx.fill()
    mv.font(ctx, 20); e = ctx.text_extents(display); sz = 20 if e.x_advance < 92 else 20 * 92 / e.x_advance
    txt(ctx, display, 436, 1098, sz, hexc('#7dff9a'))
    for r in range(4):
        for c in range(3):
            rrect(ctx, 392 + c * 32, 1150 + r * 44, 26, 34, 6); ctx.set_source_rgba(*hexc('#e9ecef')); ctx.fill()
    # pickup flap
    tx, ty, tw, th = TRAY
    rrect(ctx, tx - 10, ty - 10, tw + 20, th + 20, 14); ctx.set_source_rgba(*hexc('#7a0b13')); ctx.fill()
    rrect(ctx, tx, ty, tw, th, 10); ctx.set_source_rgba(*hexc('#14151f')); ctx.fill()
    if tray_items:
        ctx.save(); rrect(ctx, tx, ty, tw, th, 10); ctx.clip()
        for (kind, x, y, a) in tray_items:
            if kind == 'b': bottle(ctx, x, y, 0.95, a)
            else: packet(ctx, x, y, RED, 1.0, a)
        ctx.restore()
    txt(ctx, "PUSH", 235, 1600, 20, hexc('#ffe8a3'))

def leo(ctx, t, expr, hands, x=LX, s=LS):
    kid(ctx, x, GY, s, t, expr, hands)

def leo_hand(t, h, x=LX, s=LS): return (x + h[0] * s, GY + (h[1] + kbob(t)) * s)
def leo_head_top(x=LX, s=LS): return (x, GY - 390 * s)

def wren_cup(ctx, t, expr="happy"):
    hand = (150, -330)
    wren(ctx, WX, GY, WS, t, "point", expr=expr, hand=hand)
    cx, cy = WX + hand[0] * WS, GY + (hand[1] + wbob(t)) * WS
    ctx.move_to(cx - 24, cy - 40); ctx.line_to(cx + 24, cy - 40); ctx.line_to(cx + 18, cy + 26); ctx.line_to(cx - 18, cy + 26); ctx.close_path()
    ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    rrect(ctx, cx - 27, cy - 50, 54, 14, 5); ctx.set_source_rgba(*hexc('#6b4423')); ctx.fill()
    rrect(ctx, cx - 20, cy - 18, 40, 22, 4); ctx.set_source_rgba(*hexc('#c98d5e')); ctx.fill()
    for k in range(2):
        ph = (t * 0.9 + k * 0.5) % 1
        ctx.set_line_width(5); ctx.set_source_rgba(1, 1, 1, 0.7 * (1 - ph))
        ctx.move_to(cx - 8 + k * 16, cy - 58 - ph * 50); ctx.curve_to(cx - 18 + k * 16, cy - 74 - ph * 50, cx + 2 + k * 16, cy - 88 - ph * 50, cx - 8 + k * 16, cy - 104 - ph * 50); ctx.stroke()

def held_packets(ctx, t, x, s, n, hands):
    hx, hy = x + hands[0] * s, GY + (hands[1] + kbob(t)) * s
    for k in range(n):
        packet(ctx, hx - 50 + k * 50, hy + 40 - (10 if k == 1 else 0), RED, 0.9, -0.3 + 0.3 * k)

def press_hands(t, t_press):
    """Leo's hands: rest -> keypad at t_press -> back"""
    rest = (-10, -180); tgt = ((KEY[0] - LX) / LS, (KEY[1] - GY) / LS)
    k = ramp(t, t_press - 0.3, t_press) * (1 - ramp(t, t_press + 0.25, t_press + 0.5))
    return (lerp(rest[0], tgt[0], k), lerp(rest[1], tgt[1], k))

# ------------------------------------------------------------ scenes
def s0(ctx, t, d):
    lounge(ctx, t)
    v = clamp01((t - 0.5) / 0.9)
    stuck = 1 if t >= 1.4 else 0
    disp = "C2 $4.50" if t < 1.5 else ("ENJOY!" if int(t * 3) % 2 == 0 else "")
    machine(ctx, t, disp, vend=v if 0.5 <= t < 1.4 else None, stuck=stuck)
    wren_cup(ctx, t, "shock" if 1.5 < t < 2.3 else "happy")
    h = press_hands(t, 0.35) if t < 1.0 else (-120, -230)
    leo(ctx, t, "smug" if t < 1.4 else "shock", h)
    if 1.4 < t < 1.75: burst(ctx, COLS[1] + 10, ROWS[2] + 10, 1 - (t - 1.4) / 0.35, 110)
    sfx(ctx, "STUCK.", 250, 1250, ramp(t, 1.45, 1.52), RED, 50, -0.12)
    bubble_ml(ctx, 640, 800, ["No. No no no."], 46, ramp(t, 2.1, 2.3), leo_head_top())
    header(ctx, ease(t / 0.2 + 1), "GATE 23, FLIGHT DELAYED", "Leo wants ONE snack.", "The machine keeps it.", -0.3, t, main_size=56)
    meter(ctx, "SNACKS FOR LEO", "0", col=RED if t > 1.4 else YEL); wm(ctx)

S1_V = [(0.5, 1.4), (2.2, 3.1)]
def s1(ctx, t, d):
    lounge(ctx, t)
    stuck = 1 + sum(1 for a, b in S1_V if t >= b)
    vend = None
    for a, b in S1_V:
        if a <= t < b: vend = clamp01((t - a) / (b - a))
    paid = 4.50 * (1 + sum(1 for a, b in S1_V if t >= a - 0.15))
    landed = [b for a, b in S1_V if t >= b]
    disp = ("ENJOY!" if int(t * 3) % 2 == 0 else "") if landed and t - landed[-1] > 0.1 else "C2 $4.50"
    machine(ctx, t, disp, vend=vend, stuck=stuck)
    wren_cup(ctx, t)
    if t < 1.0: h = press_hands(t, 0.35)
    elif t < 2.2: h = press_hands(t, 2.05) if t > 1.6 else (-120, -230)
    else: h = (-120, -230) if t > 2.6 else press_hands(t, 2.05)
    leo(ctx, t, "smug" if (0.3 < t < 1.4 or 2.0 < t < 3.1) else "flat", h)
    for a, b in S1_V:
        if b < t < b + 0.35: burst(ctx, COLS[1] + 20, ROWS[2] + 30, 1 - (t - b) / 0.35, 100)
    sfx(ctx, "2 STUCK.", 250, 1250, ramp(t, 1.45, 1.52) * (1 - ramp(t, 2.1, 2.2)), RED, 48, -0.12)
    sfx(ctx, "3 STUCK.", 250, 1250, ramp(t, 3.15, 3.22), RED, 48, 0.08)
    bubble_ml(ctx, 640, 800, ["It's a hostage", "situation."], 44, ramp(t, 3.5, 3.7), leo_head_top())
    header(ctx, ease(t / 0.2), "PLAN A: BUY ANOTHER ONE", "It'll knock the first one down.", "It does not.", 1.6, t, main_size=50)
    meter(ctx, "MONEY IN THE MACHINE", "$%.2f" % paid, col=RED if paid > 4.6 else YEL); wm(ctx)

def phone(ctx, x, y, ang=0.3):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    rrect(ctx, -22, -44, 44, 88, 10); ctx.set_source_rgba(*hexc('#1a1c2e')); ctx.fill()
    rrect(ctx, -17, -36, 34, 70, 6); ctx.set_source_rgba(*hexc('#8ecae6')); ctx.fill()
    ctx.restore()

def s2(ctx, t, d):
    lounge(ctx, t)
    machine(ctx, t, "ENJOY!" if int(t * 3) % 2 == 0 else "", stuck=3)
    wren_cup(ctx, t)
    # Leo: point at sticker, then phone to his ear
    if t < 0.7: h = (-170, -330)
    else: h = (52, -300)
    leo(ctx, t, "flat" if t > 1.2 else "smug", h)
    if t >= 0.7:
        px, py = leo_hand(t, (70, -305)); phone(ctx, px + 6, py - 4, 0.25)
    # sticker highlight
    if t < 0.9:
        ctx.set_line_width(7); ctx.set_source_rgba(*hexc(YEL, 1 - ramp(t, 0.6, 0.9))); rrect(ctx, 378, 714, 116, 132, 14); ctx.stroke()
    # hold music notes
    if t > 2.4:
        for k in range(3):
            ph = ((t - 2.4) * 0.9 + k / 3) % 1
            nx, ny = LX + 90 + 40 * k + 30 * math.sin(ph * 6), 1330 - 160 * ph
            e4.ell(ctx, nx, ny, 14, 10, hexc('#ffffff', 1 - ph)); ctx.set_line_width(5); ctx.set_source_rgba(1, 1, 1, 1 - ph)
            ctx.move_to(nx + 12, ny); ctx.line_to(nx + 12, ny - 46); ctx.line_to(nx + 30, ny - 36); ctx.stroke()
    bubble_ml(ctx, 640, 800, ["You are caller", "number 4,812."], 42, ramp(t, 1.0, 1.2) * (1 - ramp(t, 2.6, 2.75)), (LX + 80, 1300))
    bubble_ml(ctx, 640, 800, ["Hold music.", "Of course."], 44, ramp(t, 2.85, 3.0), leo_head_top())
    header(ctx, ease(t / 0.2), "PLAN B: THE HELP LINE", "Leo calls the sticker number.", "Hold time: 38 minutes.", 1.8, t, main_size=52)
    mins = 38.2 * ramp(t, 1.3, 3.8)
    meter(ctx, "TIME ON HOLD", "%d:%02d" % (int(mins), int((mins % 1) * 60)), col=RED if mins > 5 else YEL); wm(ctx)

# s3: Wren steps up (mirrored so she faces the machine), Leo moves aside
S3X, S3S = 640, 1.0
L3X, L3S = 905, 0.95
T_PRESS, T_DROP, T_HIT, T_LAND = 0.45, 0.62, 0.86, 1.18
def s3(ctx, t, d):
    lounge(ctx, t)
    # falling objects
    b2_gone = t >= T_DROP
    falls, tray = [], None
    bx = COLS[1]; by0 = ROWS[1] - 6
    if T_DROP <= t:
        k = clamp01((t - T_DROP) / (T_LAND - T_DROP))
        y = lerp(by0, 1560, k * k)
        if t < T_LAND: falls.append(('b', bx + 6 * k, y, 0.5 * k))
    stuck = 3 if t < T_HIT else 0
    if T_HIT <= t < T_LAND + 0.08:
        k = clamp01((t - T_HIT) / (T_LAND + 0.08 - T_HIT))
        for j in range(3):
            sx, sy = COLS[1] + 4 + j * 7, ROWS[2] + 40 + j * 12
            falls.append(('p', sx + (j - 1) * 30 * k, lerp(sy, 1560, k * k), 0.42 + 0.09 * j + (j - 1) * 1.2 * k))
    if t >= T_LAND:
        tray = [('p', 160, 1600, 1.3), ('p', 230, 1590, 1.6), ('p', 300, 1600, 1.9), ('b', 210, 1565, 1.45)]
        if t > 2.3: tray = [('b', 210, 1565, 1.45)]
    disp = "B2 $3.80" if t < T_DROP else "ENJOY!"
    machine(ctx, t, disp, stuck=stuck, bottle_fall=falls, tray_items=tray, b2_gone=b2_gone)
    # Wren
    rest = (150, -320); tgt = ((S3X - KEY[0]) / S3S, (KEY[1] - GY) / S3S)
    kk = ramp(t, 0.1, T_PRESS) * (1 - ramp(t, T_PRESS + 0.3, T_PRESS + 0.6))
    hd = (lerp(rest[0], tgt[0], kk), lerp(rest[1], tgt[1], kk))
    if t > 1.3: hd = (lerp(hd[0], 175, ramp(t, 1.3, 1.6)), lerp(hd[1], -430, ramp(t, 1.3, 1.6)))
    ctx.save(); ctx.translate(S3X, 0); ctx.scale(-1, 1)
    wren(ctx, 0, GY, S3S, t, "point", expr="happy", hand=hd)
    ctx.restore()
    # Leo
    has = t > 2.3
    lh = (0, -200) if has else (-30, -190)
    kid(ctx, L3X, GY, L3S, t, "shock" if T_HIT < t < 2.3 else ("smug" if has else "flat"), lh)
    if has: held_packets(ctx, t, L3X, L3S, 3, lh)
    if T_HIT < t < T_HIT + 0.4: burst(ctx, COLS[1] + 10, ROWS[2] + 40, 1 - (t - T_HIT) / 0.4, 120)
    sfx(ctx, "THUNK!", 285, 1452, ramp(t, T_HIT, T_HIT + 0.06) * (1 - ramp(t, 1.9, 2.0)), BLUE, 54, -0.1)
    sfx(ctx, "+3", 420, 1530, ramp(t, T_LAND, T_LAND + 0.06) * (1 - ramp(t, 2.1, 2.2)), '#2a9d4b', 44, 0.1)
    wtop = (S3X, GY - 700 * S3S)
    bubble_ml(ctx, 600, 820, ["Buy the heavy one", "above it, love."], 42, ramp(t, 1.3, 1.45) * (1 - ramp(t, 2.3, 2.4)), wtop)
    bubble_ml(ctx, 760, 820, ["Who taught", "you THAT?!"], 46, ramp(t, 2.45, 2.6) * (1 - ramp(t, 3.15, 3.25)), (L3X, GY - 390 * L3S))
    bubble_ml(ctx, 600, 840, ["1974."], 54, ramp(t, 3.25, 3.35), wtop)
    header(ctx, ease(t / 0.2), "WREN'S TURN", "She buys the water above it.", "Gravity does the rest.", 1.0, t, main_size=54)
    n = 3 if t >= T_LAND else 0
    meter(ctx, "SNACKS FOR LEO", "%d" % n, col=GREEN if n else YEL); wm(ctx)

def s4(ctx, t, d):
    mv.vgrad(ctx, '#fff3e0', '#ffd6a5')
    pop = ease(t / 0.4)
    wren(ctx, 540, 1640, 1.0 * (0.92 + 0.08 * pop), t, "wave")
    packet(ctx, 845, 1650 - 12 * abs(math.sin(t * 3)), RED, 1.4, 0.15)
    a = ease(t / 0.3)
    ctext(ctx, "Wren: “Buy the heavy one above.”", 205 - (1 - a) * 20, 54, hexc('#22223b', a), maxw=1000)
    ctext(ctx, "Leo: “I just wanted ONE snack.”", 290, 54, hexc(RED, ease((t - 0.5) / 0.3)), maxw=1000)
    a2 = ease((t - 1.0) / 0.3)
    mv.font(ctx, 54); s_ = "@wrentrips"; e = ctx.text_extents(s_)
    rrect(ctx, (W - e.x_advance) / 2 - 40, 400, e.x_advance + 80, 100, 50); ctx.set_source_rgba(*hexc(RED, a2)); ctx.fill()
    ctx.move_to((W - e.x_advance) / 2, 468); ctx.set_source_rgba(1, 1, 1, a2); ctx.show_text(s_)
    ctext(ctx, "Follow for more Leo & Wren", 560, 44, hexc('#5c2a1e', ease((t - 1.4) / 0.3)), bold=False)
    ctext(ctx, "Tag a friend who's lost to a vending machine", 625, 36, hexc('#5c2a1e', ease((t - 1.8) / 0.3)), bold=False, maxw=1000)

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
        picks = [(s0, 0.0), (s0, 1.0), (s0, 2.6), (s1, 1.2), (s1, 3.0), (s1, 4.0), (s2, 0.5), (s2, 1.6), (s2, 3.4), (s3, 0.5), (s3, 0.95), (s3, 1.8), (s3, 2.8), (s3, 3.6)]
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

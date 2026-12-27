"""ep62 - Cruise ship, sea day: Leo: 'It's just a chair, Gran.' One folding deckchair. Plan A: pull it open: it opens... SNAP, it shuts on his fingers and he hops round the deck with the chair hanging off his hand. Plan B: wrestle it: a cartoon dust-cloud fight, Leo wins, 'Ta-da!' ... it's standing with its legs in the air. He sits on it: CLACK, flat as a pancake. 40 minutes on deck. Wren picks it up, flips it the right way up: CLICK. 'It was upside down, love.' 'For FORTY minutes?!'"""
import cairo, math, random, subprocess, os, sys
import make_video as mv
from make_video import W, H, hexc, circle, rrect, ctext, ease, wren
import ep4 as e4
from ep5 import kid
from ep7 import header
from ep9 import bubble_ml, burst

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep62"))
os.makedirs(OUT, exist_ok=True)
RED = '#e63946'; YEL = '#ffd166'; NAVY = '#22223b'; GREEN = '#06d6a0'
def clamp01(x): return max(0.0, min(1.0, x))
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return ease(clamp01((t - a) / (b - a)))
def pop(t, t0, t1): return ramp(t, t0, t0 + 0.15) * (1 - ramp(t, t1 - 0.12, t1))
GY = 1700
LX, LS = 360, 0.95         # Leo (left)
WX, WS = 840, 1.05         # Wren (right)
CX, CS = 585, 0.9          # the deckchair

def meter(ctx, label, val, a=1.0, col=YEL):
    rrect(ctx, 90, 524, 900, 60, 30); ctx.set_source_rgba(*hexc('#10132b', 0.92 * a)); ctx.fill()
    mv.font(ctx, 26); ctx.move_to(122, 564); ctx.set_source_rgba(1, 1, 1, a); ctx.show_text(label)
    mv.font(ctx, 34); e = ctx.text_extents(val); ctx.move_to(960 - e.x_advance, 566); ctx.set_source_rgba(*hexc(col, a)); ctx.show_text(val)

def wm(ctx):                 # bottom-left on the deck, below everyone's feet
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

def leo_face(ctx, x, gy, s, t, mood):
    """overlay an open mouth ('gasp') or a wince ('ouch') on Leo"""
    ctx.save(); ctx.translate(x, gy); ctx.scale(s, s); ctx.translate(0, kbob(t))
    e4.ell(ctx, 0, -282, 26, 14, hexc('#c68642'))
    if mood == "gasp":
        e4.ell(ctx, 0, -280, 11, 14, hexc('#7a3e2b'))
    else:   # ouch: squeezed eyes + wobbly mouth
        circle(ctx, -20, -306, 11, hexc('#c68642')); circle(ctx, 20, -306, 11, hexc('#c68642'))
        ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgba(*hexc('#2b2d42'))
        for sg in (-1, 1):
            ctx.move_to(sg * 28, -312); ctx.line_to(sg * 14, -306); ctx.line_to(sg * 28, -300); ctx.stroke()
        ctx.set_source_rgba(*hexc('#7a3e2b')); ctx.move_to(-16, -278)
        for k in range(1, 5): ctx.line_to(-16 + 8 * k, -278 + (5 if k % 2 else -1))
        ctx.stroke()
    ctx.restore()

def leo(ctx, x, gy, t, mood="smile", hands=(0, -200)):
    base = {"smile": "smile", "smug": "smug", "flat": "flat", "gasp": "flat", "ouch": "flat"}[mood]
    kid(ctx, x, gy, LS, t, base, hands)
    if mood in ("gasp", "ouch"): leo_face(ctx, x, gy, LS, t, mood)

def hands_to(x, gy, wx, wy):
    """Leo-local hand coords that put his hands at world (wx, wy)"""
    return ((wx - x) / LS, (wy - gy) / LS)

# ------------------------------------------------------------ the deckchair
P_OPEN = dict(A=(-30, 0), T=(-170, -330), F=(150, 0), SF=(120, -170), SB=(-94, -150), C1=(-120, -120), C2=(30, -100))
P_FOLD = dict(A=(-12, 0), T=(-22, -380), F=(14, -4), SF=(10, -360), SB=(-16, -180), C1=(-8, -260), C2=(4, -210))
P_FLAT = dict(A=(30, -12), T=(200, -14), F=(-180, -16), SF=(-150, -40), SB=(110, -26), C1=(80, -44), C2=(-60, -44))
JOINTS = ('A', 'T', 'F', 'SF', 'SB')
def morph(p, q, k): return {n: (lerp(p[n][0], q[n][0], k), lerp(p[n][1], q[n][1], k)) for n in p}
def rotp(p, ang, c=(0, -165)):
    ca, sa = math.cos(ang), math.sin(ang)
    return {n: (c[0] + (x - c[0]) * ca - (y - c[1]) * sa, c[1] + (x - c[0]) * sa + (y - c[1]) * ca) for n, (x, y) in p.items()}
P_UPSIDE = rotp(P_OPEN, math.pi)

def chair(ctx, pose, x, y, s=CS, anchor=None, swing=0.0):
    """draw the deckchair; rests on ground y unless anchor names a joint pinned at (x, y)"""
    if swing and anchor: pose = rotp(pose, swing, pose[anchor])
    if anchor: ox, oy = x - pose[anchor][0] * s, y - pose[anchor][1] * s
    else: ox, oy = x, y - max(pose[n][1] for n in JOINTS) * s
    P = {n: (ox + px * s, oy + py * s) for n, (px, py) in pose.items()}
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    def bar(a, b, col='#b5733b', w=20):
        ctx.set_line_width(w * s); ctx.set_source_rgba(*hexc(col)); ctx.move_to(*P[a]); ctx.line_to(*P[b]); ctx.stroke()
    bar('A', 'T', '#9c5f2e')
    ctx.set_line_cap(cairo.LINE_CAP_BUTT)
    for col, dash in (('#e63946', None), ('#ffffff', [26 * s, 26 * s])):      # striped canvas
        ctx.set_line_width(66 * s); ctx.set_source_rgba(*hexc(col))
        if dash: ctx.set_dash(dash)
        ctx.move_to(*P['T']); ctx.curve_to(*P['C1'], *P['C2'], *P['SF']); ctx.stroke()
        ctx.set_dash([])
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    bar('F', 'SF'); bar('SF', 'SB')
    for n in ('SB', 'SF'): circle(ctx, *P[n], 8 * s, hexc('#5a2d1a'))
    return P

def drink(ctx, x, y, s=1.0):
    """tall mocktail, (x, y) = bottom centre"""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.move_to(-30, -130); ctx.line_to(30, -130); ctx.line_to(20, 0); ctx.line_to(-20, 0); ctx.close_path()
    ctx.set_source_rgba(*hexc('#ff9f1c', 0.9)); ctx.fill()
    ctx.move_to(-30, -130); ctx.line_to(30, -130); ctx.line_to(27, -95); ctx.line_to(-27, -95); ctx.close_path(); ctx.set_source_rgba(*hexc('#ffbf69')); ctx.fill()
    circle(ctx, 30, -128, 18, hexc('#7ac143'))
    ctx.set_line_width(6); ctx.set_source_rgba(*hexc(RED)); ctx.move_to(-6, -60); ctx.line_to(-24, -190); ctx.stroke()
    ctx.set_line_width(3); ctx.set_source_rgba(*hexc('#5a2d1a')); ctx.move_to(8, -120); ctx.line_to(14, -190); ctx.stroke()
    ctx.move_to(-36, -186); ctx.curve_to(-20, -222, 48, -222, 64, -186); ctx.close_path(); ctx.set_source_rgba(*hexc('#4cc9f0')); ctx.fill()
    ctx.restore()

# ------------------------------------------------------------ cruise ship deck
def deck_bg(ctx, t):
    g = cairo.LinearGradient(0, 360, 0, 1090); g.add_color_stop_rgb(0, *hexc('#4cc9f0')[:3]); g.add_color_stop_rgb(1, *hexc('#d7f3ff')[:3])
    ctx.set_source(g); ctx.paint()
    circle(ctx, 930, 760, 110, hexc('#fff3b0', 0.45)); circle(ctx, 930, 760, 74, hexc('#ffd60a'))
    for cx, cy, s in ((560 + (t * 12) % 200, 700, 1.0), (180 + (t * 8) % 120, 900, 0.7)):
        for dx, dy, r in ((-60, 10, 44), (0, -14, 60), (64, 8, 46)): circle(ctx, cx + dx * s, cy + dy * s, r * s, (1, 1, 1, 0.92))
    # ship funnel (left) with smoke puffs
    ctx.move_to(70, 1090); ctx.line_to(90, 760); ctx.line_to(250, 760); ctx.line_to(270, 1090); ctx.close_path(); ctx.set_source_rgba(*hexc(RED)); ctx.fill()
    rrect(ctx, 82, 760, 176, 46, 10); ctx.set_source_rgba(*hexc(NAVY)); ctx.fill()
    ctx.rectangle(84, 850, 172, 40); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    for k in range(3):
        ph = (t * 0.45 + k / 3) % 1; circle(ctx, 170 + 90 * ph, 730 - 260 * ph, 30 + 40 * ph, (1, 1, 1, 0.75 * (1 - ph)))
    # signal-flag bunting from the funnel to the right edge
    cols = ['#e63946', '#ffd166', '#4361ee', '#06d6a0', '#f72585', '#ffffff']
    for k in range(11):
        u0, u1 = k / 11, (k + 0.8) / 11
        x0, x1 = lerp(250, W, u0), lerp(250, W, u1)
        y0, y1 = 780 + 70 * math.sin(math.pi * u0), 780 + 70 * math.sin(math.pi * u1)
        sw = 4 * math.sin(t * 4 + k)
        ctx.move_to(x0, y0); ctx.line_to(x1, y1); ctx.line_to((x0 + x1) / 2 + sw, (y0 + y1) / 2 + 52); ctx.close_path()
        ctx.set_source_rgba(*hexc(cols[k % 6])); ctx.fill()
    ctx.set_line_width(3); ctx.set_source_rgba(*hexc(NAVY, 0.6)); ctx.move_to(250, 780); ctx.curve_to(500, 870, 830, 870, W, 780); ctx.stroke()
    # sea
    ctx.rectangle(0, 1090, W, 130); ctx.set_source_rgba(*hexc('#219ebc')); ctx.fill()
    for k in range(9):
        x = (k * 150 - t * 40) % (W + 150) - 75; y = 1120 + (k % 3) * 30
        ctx.set_line_width(5); ctx.set_source_rgba(1, 1, 1, 0.55); ctx.move_to(x, y); ctx.curve_to(x + 20, y - 12, x + 40, y - 12, x + 60, y); ctx.stroke()
    # railing
    ctx.set_line_width(10); ctx.set_source_rgba(1, 1, 1, 1)
    for ry in (1140, 1185, 1230): ctx.move_to(0, ry); ctx.line_to(W, ry); ctx.stroke()
    for k in range(10): rrect(ctx, 20 + k * 120, 1128, 16, 140, 6); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    # lifebuoy
    ctx.set_line_width(30)
    for k in range(4):
        ctx.arc(560, 1196, 46, k * math.pi / 2, (k + 1) * math.pi / 2); ctx.set_source_rgba(*hexc('#ff7b00' if k % 2 == 0 else '#ffffff')); ctx.stroke()
    # teak deck
    ctx.rectangle(0, 1262, W, H - 1262); ctx.set_source_rgba(*hexc('#c8925a')); ctx.fill()
    for k, y in enumerate(range(1262, H, 58)):
        ctx.rectangle(0, y, W, 4); ctx.set_source_rgba(*hexc('#9c6b3c')); ctx.fill()
        for j in range(5):
            xs = (j * 260 + (k % 2) * 130) % (W + 130); ctx.rectangle(xs, y, 4, 58); ctx.fill()

def wren_drink(ctx, t, x=WX, expr="happy"):
    hx, hy = 150, -330
    wren(ctx, x, GY, WS, t, "point", expr=expr, hand=(hx, hy))
    drink(ctx, x + hx * WS + 4, GY + hy * WS + 50, 0.8)

# ------------------------------------------------------------ scenes
def s0(ctx, t, d):
    deck_bg(ctx, t)
    T = (CX - 22 * CS, GY - 380 * CS)
    chair(ctx, P_FOLD, CX, GY)
    leo(ctx, LX, GY, t, "smug" if t > 2.0 else "smile", hands_to(LX, GY, T[0] - 8, T[1] + 40))
    wren_drink(ctx, t)
    bubble_ml(ctx, 790, 900, ["Need a hand,", "love?"], 44, pop(t, 0.5, 2.0), (WX - 20, GY - 640))
    bubble_ml(ctx, 360, 1150, ["It's just a", "chair, Gran."], 44, ramp(t, 2.0, 2.2), (LX, GY - 390))
    header(ctx, ease(t / 0.2 + 1), "CRUISE SHIP, SEA DAY", "Leo vs. one deckchair.", "Place your bets.", -0.3, t, main_size=58)
    meter(ctx, "DECKCHAIRS UP", "0 / 1", col=RED); wm(ctx)

SNAP = 1.55
def s1(ctx, t, d):
    deck_bg(ctx, t)
    wren_drink(ctx, t, expr="shock" if SNAP < t < SNAP + 1.0 else "happy")
    if t < SNAP:
        k = ramp(t, 0.3, 1.3)
        wob = 0.04 * math.sin(t * 30) * (0.3 < t < 1.3)
        pose = morph(P_FOLD, P_OPEN, k); pose = rotp(pose, wob)
        P = chair(ctx, pose, CX, GY)
        leo(ctx, LX, GY, t, "flat" if t > 0.3 else "smile", hands_to(LX, GY, P['T'][0] - 8, P['T'][1] + 30))
        if t > 1.3: sfx(ctx, "creak...", 640, 1150, pop(t, 1.3, SNAP + 0.1), '#8a5226', 34, 0.06)
    else:
        hop = abs(math.sin((t - SNAP) * 7)) * 46
        gy = GY - hop
        hx, hy = 125, -410
        leo(ctx, LX, gy, t, "ouch", (hx, hy))
        wx, wy = LX + (hx - 18) * LS, gy + (hy + kbob(t)) * LS
        chair(ctx, P_FOLD, wx, wy + 6, anchor='T', swing=0.2 * math.sin((t - SNAP) * 8))
        if SNAP < t < SNAP + 0.35: burst(ctx, wx, wy, 1 - (t - SNAP) / 0.35, 120)
    sfx(ctx, "SNAP!", 640, 1110, pop(t, SNAP, SNAP + 1.1), RED, 64, -0.08)
    bubble_ml(ctx, 330, 1060, ["It BIT me!"], 46, ramp(t, 2.4, 2.6), (LX - 40, GY - 380))
    bubble_ml(ctx, 800, 900, ["Gently,", "love."], 44, ramp(t, 3.2, 3.4), (WX - 20, GY - 640))
    header(ctx, ease(t / 0.2), "PLAN A: PULL IT OPEN", "Open... open...", "SNAP.", SNAP, t, main_size=58)
    meter(ctx, "FINGERS IN CHAIR", "%d" % (4 if t > SNAP else 0), col=RED if t > SNAP else YEL); wm(ctx)

FIGHT0, FIGHT1, JUMP0, JUMP1, CLACK = 0.2, 1.3, 2.2, 2.7, 2.75
def fight_cloud(ctx, t, a):
    cx, cy = 500, 1480
    rnd = random.Random(int(t * 12))
    for k in range(9):
        ang = k * 2 * math.pi / 9 + t * 2
        circle(ctx, cx + 170 * math.cos(ang) + rnd.uniform(-14, 14), cy + 120 * math.sin(ang) + rnd.uniform(-14, 14), 110, hexc('#e9ecef', a))
    circle(ctx, cx, cy, 170, hexc('#f8f9fa', a))
    # bits poking out: a sneaker, a chair leg, a striped corner, a fist, stars
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(4):
        ang = rnd.uniform(0, 2 * math.pi); r0 = 200
        x, y = cx + r0 * math.cos(ang), cy + r0 * 0.75 * math.sin(ang)
        if k == 0: e4.ell(ctx, x, y, 30, 15, hexc('#f8f9fa', a)); e4.ell(ctx, x, y + 6, 30, 8, hexc('#adb5bd', a))
        elif k == 1:
            ctx.set_line_width(18); ctx.set_source_rgba(*hexc('#b5733b', a)); ctx.move_to(x, y); ctx.line_to(x + 70 * math.cos(ang), y + 70 * math.sin(ang)); ctx.stroke()
        elif k == 2: rrect(ctx, x - 30, y - 30, 60, 60, 8); ctx.set_source_rgba(*hexc(RED, a)); ctx.fill(); ctx.rectangle(x - 10, y - 30, 20, 60); ctx.set_source_rgba(1, 1, 1, a); ctx.fill()
        else: circle(ctx, x, y, 22, hexc('#c68642', a))
    for k in range(3):
        x, y = cx + rnd.uniform(-150, 150), cy - 190 + rnd.uniform(-30, 30)
        ctx.save(); ctx.translate(x, y); ctx.rotate(t * 5 + k)
        for j in range(5):
            aa = j * 2 * math.pi / 5; ctx.line_to(26 * math.cos(aa), 26 * math.sin(aa)); ctx.line_to(11 * math.cos(aa + 0.63), 11 * math.sin(aa + 0.63))
        ctx.close_path(); ctx.set_source_rgba(*hexc(YEL, a)); ctx.fill(); ctx.restore()

def s2(ctx, t, d):
    deck_bg(ctx, t)
    wren_drink(ctx, t, expr="shock" if CLACK < t < CLACK + 0.9 else "happy")
    fighting = FIGHT0 < t < FIGHT1
    if t < CLACK:
        pose = P_FOLD if t < FIGHT0 else P_UPSIDE
        if not fighting: chair(ctx, pose, CX, GY)
    else:
        pose = morph(P_UPSIDE, P_FLAT, ramp(t, CLACK, CLACK + 0.12))
        chair(ctx, pose, CX, GY)
    if t < FIGHT0:
        leo(ctx, LX, GY, t, "flat", (90, -300))
    elif fighting:
        fight_cloud(ctx, t, 1.0)
    elif t < JUMP0:
        leo(ctx, LX, GY, t, "smug", (0, -150))
    elif t < CLACK:
        k = clamp01((t - JUMP0) / (JUMP1 - JUMP0))
        x = lerp(LX, CX - 20, k); gy = lerp(GY, GY - 300, k) - 220 * math.sin(math.pi * k)
        leo(ctx, x, gy, t, "smile", (0, -380))
    else:
        # flat on the flattened chair, head to the left
        ctx.save(); ctx.translate(775, GY - 70); ctx.rotate(-math.pi / 2)
        kid(ctx, 0, 0, LS, 0.0, "flat", (0, -150)); ctx.restore()
        if CLACK < t < CLACK + 0.4: burst(ctx, CX, GY - 60, 1 - (t - CLACK) / 0.4, 200)
    if FIGHT1 < t < FIGHT1 + 0.3: burst(ctx, 500, 1480, 1 - (t - FIGHT1) / 0.3, 220)
    sfx(ctx, "BIFF! BONK! CREAK!", 540, 1150, pop(t, FIGHT0 + 0.1, FIGHT1), '#4361ee', 40, -0.05)
    sfx(ctx, "CLACK!", 620, 1180, pop(t, CLACK, CLACK + 1.0), RED, 64, 0.08)
    bubble_ml(ctx, 330, 1150, ["Ta-da!"], 50, pop(t, FIGHT1 + 0.1, JUMP0 + 0.1), (LX, GY - 390))
    bubble_ml(ctx, 440, 1300, ["I meant to", "do that."], 44, ramp(t, 3.3, 3.5), (520, GY - 110))
    header(ctx, ease(t / 0.2), "PLAN B: WRESTLE IT", "Leo wins the fight.", "Then he sits down.", JUMP0, t, main_size=58)
    meter(ctx, "MINUTES ON DECK", "%d" % int(round(lerp(12, 40, ramp(t, 0.2, 3.0))))); wm(ctx)

UP0, FLIP0, FLIP1 = 0.3, 0.8, 1.6
def s3(ctx, t, d):
    deck_bg(ctx, t)
    drink(ctx, 1010, GY + 10, 0.8)
    if t < UP0: pose, lift, ang = P_FLAT, 0, 0
    elif t < FLIP0: pose, lift, ang = morph(P_FLAT, P_UPSIDE, ramp(t, UP0, FLIP0)), 0, 0
    else:
        k = ramp(t, FLIP0, FLIP1)
        pose, lift, ang = P_UPSIDE, 160 * math.sin(math.pi * k), math.pi * k
    pose = rotp(pose, ang)
    P = chair(ctx, pose, CX, GY - lift)
    # Wren holds the chair's right-hand end while she flips it
    if t < FLIP1 + 0.2:
        right = max((P[n] for n in JOINTS), key=lambda p: p[0])
        hw = (right[0] + 30, min(GY - 120, right[1] - 10))
        wren(ctx, WX, GY, WS, t, "point", expr="happy", hand=((hw[0] - WX) / WS, (hw[1] - GY) / WS))
    else:
        wren(ctx, WX, GY, WS, t, "point", expr="happy", hand=(-140, -330))
    if FLIP1 < t < FLIP1 + 0.4: burst(ctx, CX - 60, GY - 200, 1 - (t - FLIP1) / 0.4, 160)
    mood = "flat" if t < FLIP1 else ("gasp" if t < 3.0 else "flat")
    leo(ctx, LX - 60, GY, t, mood, (0, -150))
    sfx(ctx, "CLICK.", 620, 1150, pop(t, FLIP1, FLIP1 + 1.0), GREEN, 60, -0.06)
    bubble_ml(ctx, 790, 900, ["It was upside", "down, love."], 42, pop(t, 1.9, 3.0), (WX - 20, GY - 640))
    bubble_ml(ctx, 320, 1110, ["For FORTY", "minutes?!"], 46, ramp(t, 3.0, 3.2), (LX - 60, GY - 390))
    header(ctx, ease(t / 0.2), "WREN'S TURN", "One flip...", "CLICK.", FLIP1, t, main_size=58)
    up = t > FLIP1
    meter(ctx, "DECKCHAIRS UP", "1 / 1" if up else "0 / 1", col=GREEN if up else RED); wm(ctx)

def s4(ctx, t, d):
    mv.vgrad(ctx, '#fff3e0', '#ffd6a5')
    pp = ease(t / 0.4)
    wren(ctx, 540, 1640, 1.0 * (0.92 + 0.08 * pp), t, "wave")
    chair(ctx, rotp(P_OPEN, 0.04 * math.sin(t * 2)), 880, 1650, 0.62)
    drink(ctx, 180, 1650, 0.8)
    a = ease(t / 0.3)
    ctext(ctx, "Wren: “Legs go at the bottom.”", 205 - (1 - a) * 20, 56, hexc('#22223b', a), maxw=1000)
    ctext(ctx, "Leo: “The chair started it.”", 290, 56, hexc(RED, ease((t - 0.5) / 0.3)), maxw=1000)
    a2 = ease((t - 1.0) / 0.3)
    mv.font(ctx, 54); s_ = "@wrentrips"; e = ctx.text_extents(s_)
    rrect(ctx, (W - e.x_advance) / 2 - 40, 400, e.x_advance + 80, 100, 50); ctx.set_source_rgba(*hexc(RED, a2)); ctx.fill()
    ctx.move_to((W - e.x_advance) / 2, 468); ctx.set_source_rgba(1, 1, 1, a2); ctx.show_text(s_)
    ctext(ctx, "Follow for more Leo & Wren", 560, 44, hexc('#5c2a1e', ease((t - 1.4) / 0.3)), bold=False)
    ctext(ctx, "Tag someone who'd lose to a deckchair", 625, 38, hexc('#5c2a1e', ease((t - 1.8) / 0.3)), bold=False, maxw=1000)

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
        picks = [(s0, 0.0), (s0, 1.2), (s0, 3.2), (s1, 0.9), (s1, 1.7), (s1, 3.8), (s2, 0.7), (s2, 1.8), (s2, 2.5), (s2, 3.8), (s3, 1.2), (s3, 2.4), (s3, 3.6), (s4, 2.6)]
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

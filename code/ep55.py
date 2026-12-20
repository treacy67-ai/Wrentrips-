"""ep55 - Drive-through coffee run: Wren pulls up and loudly orders 'TWO FLAT WHITES!' ... into the rubbish bin. Leo points out the real speaker. The crackly speaker hears 'TWELVE'. At the pickup window the trays keep coming: 12 flat whites stacked in the convertible, the queue behind starts honking. Wren's fix: she hands the spare coffees down the queue. Honks turn to thank-you toots. 'I definitely said two.' 'You said it to the bin.'"""
import cairo, math, random, subprocess, os, sys
import make_video as mv
from make_video import W, H, hexc, circle, rrect, ctext, ease, wren
import ep4 as e4
from ep5 import kid
from ep7 import wm, header
from ep9 import bubble_ml, burst

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep55"))
os.makedirs(OUT, exist_ok=True)
RED = '#e63946'; YEL = '#ffd166'; LGREEN = '#8be9a8'; NAVY = '#22223b'
def clamp01(x): return max(0.0, min(1.0, x))
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return ease(clamp01((t - a) / (b - a)))
def pop(t, t0, t1): return ramp(t, t0, t0 + 0.12) * (1 - ramp(t, t1 - 0.1, t1))

GY = 1700
WX, WS = 470, 0.95            # Wren in the driver's seat
LX, LS, LGY = 775, 0.9, 1560  # Leo in the passenger seat
WREN_HEAD = (WX, GY - 600 * WS)
LEO_HEAD = (LX, LGY - 360 * LS)
SPK = (118, 1215)             # speaker box
BIN = (175, 1420)             # bin lid centre
TOWER_X = 965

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
def cup(ctx, x, y, s=1.0, ang=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    ctx.move_to(-22, -50); ctx.line_to(22, -50); ctx.line_to(17, 0); ctx.line_to(-17, 0); ctx.close_path(); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    ctx.move_to(-21, -36); ctx.line_to(21, -36); ctx.line_to(19, -16); ctx.line_to(-19, -16); ctx.close_path(); ctx.set_source_rgba(*hexc('#b5835a')); ctx.fill()
    rrect(ctx, -26, -60, 52, 14, 6); ctx.set_source_rgba(*hexc('#5c3d2e')); ctx.fill()
    rrect(ctx, -10, -66, 20, 8, 3); ctx.fill()
    ctx.restore()

def tray(ctx, x, y, s=1.0, ang=0.0, n=4):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    for k in range(n): cup(ctx, -66 + k * 44, -14, 0.9)
    rrect(ctx, -92, -26, 184, 30, 8); ctx.set_source_rgba(*hexc('#c9a27e')); ctx.fill()
    ctx.set_line_width(3); ctx.set_source_rgba(*hexc('#a27c58'))
    for k in range(3): ctx.move_to(-44 + k * 44, -24); ctx.line_to(-44 + k * 44, 2); ctx.stroke()
    ctx.restore()

def tower(ctx, t, ncups):
    """stack of trays on the back seat; ncups 0..12"""
    full, rest = divmod(ncups, 4)
    lv = 0
    for i in range(full + (1 if rest else 0)):
        n = 4 if i < full else rest
        wob = math.sin(t * 5 + i) * (i * 3)
        tray(ctx, TOWER_X + wob, 1400 - i * 96, 1.0, 0.02 * math.sin(t * 4 + i) * i, n)

def car(ctx, t, x0=280, col='#5fa8d3'):
    # body
    ctx.move_to(x0, 1460); ctx.curve_to(x0, 1400, x0 + 30, 1390, x0 + 90, 1390); ctx.line_to(W + 60, 1390); ctx.line_to(W + 60, 1650)
    ctx.line_to(x0 + 40, 1650); ctx.curve_to(x0 - 10, 1650, x0, 1600, x0, 1560); ctx.close_path(); ctx.set_source_rgba(*hexc(col)); ctx.fill()
    rrect(ctx, x0 + 60, 1382, W - x0, 24, 12); ctx.set_source_rgba(*hexc('#3d7ea6')); ctx.fill()          # top trim
    ctx.set_line_width(5); ctx.set_source_rgba(*hexc('#3d7ea6')); ctx.move_to(x0 + 440, 1420); ctx.line_to(x0 + 440, 1620); ctx.stroke()   # door seam
    rrect(ctx, x0 + 330, 1450, 70, 16, 8); ctx.set_source_rgba(*hexc('#e9ecef')); ctx.fill()         # handles
    rrect(ctx, x0 + 470, 1450, 70, 16, 8); ctx.fill()
    e4.ell(ctx, x0 + 22, 1480, 22, 30, hexc('#fff3b0'))                                              # headlight
    rrect(ctx, x0 - 20, 1600, 120, 30, 12); ctx.set_source_rgba(*hexc('#cfd6de')); ctx.fill()          # bumper
    ctx.move_to(x0 + 90, 1390); ctx.line_to(x0 + 60, 1250); ctx.set_line_width(8); ctx.set_source_rgba(*hexc('#3d7ea6')); ctx.stroke()  # windscreen frame
    ctx.move_to(x0 + 60, 1250); ctx.line_to(x0 + 90, 1250); ctx.line_to(x0 + 120, 1390); ctx.line_to(x0 + 90, 1390); ctx.close_path(); ctx.set_source_rgba(0.8, 0.93, 1, 0.5); ctx.fill()
    for wx in (x0 + 170, x0 + 700):
        circle(ctx, wx, 1660, 74, hexc('#22223b')); circle(ctx, wx, 1660, 34, hexc('#cfd6de'))
        ctx.save(); ctx.translate(wx, 1660); ctx.rotate(0.0)
        for k in range(5): ctx.rotate(2 * math.pi / 5); rrect(ctx, -4, -30, 8, 22, 3); ctx.set_source_rgba(*hexc('#9aa5b1')); ctx.fill()
        ctx.restore()

def mini_car(ctx, x, y, s, col, t, happy=0.0, honk=0.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    jig = 4 * math.sin(t * 30) * honk
    ctx.translate(jig, 0)
    rrect(ctx, -80, -150, 160, 90, 30); ctx.set_source_rgba(*hexc(col)); ctx.fill()        # cabin
    rrect(ctx, -64, -138, 128, 62, 18); ctx.set_source_rgba(*hexc('#cde8f6')); ctx.fill()   # windscreen
    circle(ctx, 0, -96, 22, hexc('#3d405b'))                                               # driver silhouette
    ctx.set_line_width(4); ctx.set_source_rgba(1, 1, 1, 1)
    if happy > 0.5: ctx.arc(0, -96, 11, 0.3, math.pi - 0.3); ctx.stroke()
    else: ctx.move_to(-10, -86); ctx.line_to(10, -86); ctx.stroke()
    rrect(ctx, -120, -70, 240, 80, 26); ctx.set_source_rgba(*hexc(col)); ctx.fill()        # body
    e4.ell(ctx, -88, -36, 18, 14, hexc('#fff3b0')); e4.ell(ctx, 88, -36, 18, 14, hexc('#fff3b0'))
    rrect(ctx, -40, -40, 80, 26, 6); ctx.set_source_rgba(*hexc('#2b2d42', 0.5)); ctx.fill()    # grille
    for wx in (-80, 80): rrect(ctx, wx - 22, 0, 44, 30, 10); ctx.set_source_rgba(*hexc('#22223b')); ctx.fill()
    ctx.restore()

# ------------------------------------------------------------ set
def lights(ctx, t, x0, x1, y):
    ctx.set_line_width(3); ctx.set_source_rgba(*hexc('#2b2d42'))
    n = 12
    for k in range(n):
        xa = lerp(x0, x1, k / n); xb = lerp(x0, x1, (k + 1) / n)
        ctx.move_to(xa, y); ctx.curve_to(xa + 10, y + 24, xb - 10, y + 24, xb, y); ctx.stroke()
    cols = ['#e63946', '#ffd166', '#06d6a0', '#4cc9f0']
    for k in range(n):
        xm = lerp(x0, x1, (k + 0.5) / n); on = (int(t * 4) + k) % 2
        circle(ctx, xm, y + 22, 9, hexc(cols[k % 4], 1.0 if on else 0.45))

def sky_and_ground(ctx, t):
    mv.vgrad(ctx, '#ffb38a', '#ffe0b5')
    circle(ctx, 880, 760, 70, hexc('#fff1c1', 0.9))
    ctx.rectangle(0, 1250, W, H - 1250); ctx.set_source_rgba(*hexc('#5c6370')); ctx.fill()
    ctx.rectangle(0, 1250, W, 16); ctx.set_source_rgba(*hexc('#c7cbd1')); ctx.fill()
    for k in range(6): rrect(ctx, k * 200 + 20, 1330, 110, 14, 7); ctx.set_source_rgba(*hexc('#ffd166')); ctx.fill()

def building(ctx, t, window=False):
    rrect(ctx, 470, 860, 640, 400, 10); ctx.set_source_rgba(*hexc('#fff1e0')); ctx.fill()
    for k in range(8): ctx.rectangle(470 + k * 80, 820, 40, 52); ctx.set_source_rgba(*hexc(RED)); ctx.fill()
    for k in range(8): ctx.rectangle(510 + k * 80, 820, 40, 52); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    lights(ctx, t, 470, W, 872)
    rrect(ctx, 600, 960, 380, 200, 14); ctx.set_source_rgba(*hexc('#ffe9a8')); ctx.fill()
    ctx.set_line_width(8); ctx.set_source_rgba(*hexc('#8a5a2b')); rrect(ctx, 600, 960, 380, 200, 14); ctx.stroke()
    # roof sign
    rrect(ctx, 640, 700, 320, 90, 20); ctx.set_source_rgba(*hexc(NAVY)); ctx.fill()
    blink = 1.0 if int(t * 3) % 4 else 0.6
    txt(ctx, "DRIVE THRU", 800, 762, 44, hexc(YEL, blink))
    ctx.rectangle(700, 790, 12, 30); ctx.rectangle(890, 790, 12, 30); ctx.set_source_rgba(*hexc(NAVY)); ctx.fill()

def menu_post(ctx, t, glow=0.0):
    # menu board
    rrect(ctx, 20, 760, 250, 330, 18); ctx.set_source_rgba(*hexc(NAVY)); ctx.fill()
    txt(ctx, "MENU", 145, 815, 34, hexc(YEL))
    for k, (a, b) in enumerate((("Flat white", "$5"), ("Latte", "$5"), ("Toastie", "$8"), ("Muffin", "$4"))):
        txt(ctx, a, 44, 870 + k * 50, 26, (1, 1, 1, 1), center=False, bold=False)
        txt(ctx, b, 214, 870 + k * 50, 26, hexc(YEL), center=False)
    ctx.rectangle(SPK[0] - 9, 1090, 18, 300); ctx.set_source_rgba(*hexc('#3d405b')); ctx.fill()
    # speaker box
    x, y = SPK
    rrect(ctx, x - 62, y - 80, 124, 160, 18); ctx.set_source_rgba(*hexc('#8d99ae')); ctx.fill()
    rrect(ctx, x - 46, y - 62, 92, 92, 12); ctx.set_source_rgba(*hexc('#2b2d42')); ctx.fill()
    for i in range(4):
        for j in range(4): circle(ctx, x - 30 + i * 20, y - 46 + j * 20, 5, hexc('#5c6370'))
    circle(ctx, x, y + 54, 10, hexc('#06d6a0' if glow > 0 else '#495057'))
    if glow > 0:
        ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for r in (80, 110):
            ctx.set_source_rgba(1, 1, 1, 0.7 * glow); ctx.arc(x, y - 16, r, -0.6, 0.6); ctx.stroke()

def rubbish_bin(ctx, t, flap=0.0):
    x, y = BIN
    ctx.move_to(x - 62, y + 10); ctx.line_to(x + 62, y + 10); ctx.line_to(x + 52, y + 210); ctx.line_to(x - 52, y + 210); ctx.close_path()
    ctx.set_source_rgba(*hexc('#2d6a4f')); ctx.fill()
    for k in (-26, 0, 26): rrect(ctx, x + k - 5, y + 40, 10, 140, 5); ctx.set_source_rgba(*hexc('#1b4332')); ctx.fill()
    ctx.save(); ctx.translate(x - 66, y + 8); ctx.rotate(-0.5 * flap)
    rrect(ctx, 0, -18, 132, 22, 10); ctx.set_source_rgba(*hexc('#40916c')); ctx.fill(); ctx.restore()
    txt(ctx, "BIN", x, y + 130, 30, (1, 1, 1, 0.9))

def wren_m(ctx, t, mode, expr, hand, mirror=False, x=WX):
    if mirror:
        ctx.save(); ctx.translate(x, 0); ctx.scale(-1, 1); ctx.translate(-x, 0)
    wren(ctx, x, GY, WS, t, mode, expr=expr, hand=hand)
    if mirror: ctx.restore()

def hand_to(px, py, x=WX):
    """local 'point' hand (mirrored) that lands on world point px,py"""
    return ((x - px) / WS, (py - GY) / WS)

def leo(ctx, t, expr, hands=(-60, -230)):
    kid(ctx, LX, LGY, LS, t, expr, hands)

# ------------------------------------------------------------ scenes
def s0(ctx, t, d):
    sky_and_ground(ctx, t); building(ctx, t); menu_post(ctx, t)
    rubbish_bin(ctx, t, flap=abs(math.sin(t * 9)) if 0.4 < t < 1.9 else 0)
    shout = 0.3 < t < 2.0
    wren_m(ctx, t, "point", "shock" if shout else "happy", hand_to(BIN[0] + 10, BIN[1] - 14), mirror=True)
    leo(ctx, t, "flat" if t > 1.9 else "smile", (-60, -230))
    car(ctx, t)
    for k in range(3):
        a = pop(t, 0.35 + k * 0.12, 1.95)
        if a > 0:
            ctx.set_line_width(6); ctx.set_source_rgba(*hexc(RED, a))
            ctx.arc(BIN[0] + 10, BIN[1] - 20, 70 + k * 30, math.pi * 1.1, math.pi * 1.5); ctx.stroke()
    bubble_ml(ctx, 430, 830, ["TWO FLAT WHITES,", "PLEASE!"], 50, ramp(t, 0.25, 0.4) * (1 - ramp(t, 1.9, 2.0)), (WREN_HEAD[0] - 40, WREN_HEAD[1] - 120))
    bubble_ml(ctx, 720, 1000, ["Nan.", "That's the bin."], 46, ramp(t, 2.05, 2.2), (LEO_HEAD[0], LEO_HEAD[1] - 50))
    header(ctx, ease(t / 0.2 + 1), "DRIVE-THROUGH COFFEE RUN", "Wren orders nice and loud...", "...into the rubbish bin.", 0.9, t, main_size=50)
    meter(ctx, "ORDERING FROM", "THE BIN" if t > 1.0 else "...", col=RED if t > 1.0 else YEL)
    wm(ctx)

def s1(ctx, t, d):
    sky_and_ground(ctx, t); building(ctx, t); menu_post(ctx, t, glow=pop(t, 0.2, 1.9) + pop(t, 3.1, 4.4))
    rubbish_bin(ctx, t)
    wren_m(ctx, t, "point", "shock" if 1.9 < t < 3.0 else "happy", hand_to(SPK[0] + 60, SPK[1] + 10), mirror=True)
    leo(ctx, t, "flat" if t > 1.9 else "smile", (-60, -230))
    car(ctx, t)
    bubble_ml(ctx, 520, 830, ["*KSSHH*", "...TWELVE flat whites?"], 42, ramp(t, 0.25, 0.4) * (1 - ramp(t, 1.85, 1.95)), (SPK[0] + 40, SPK[1] - 90))
    bubble_ml(ctx, 430, 830, ["Yes! TWO!"], 52, ramp(t, 2.0, 2.15) * (1 - ramp(t, 3.0, 3.1)), (WREN_HEAD[0] - 40, WREN_HEAD[1] - 120))
    bubble_ml(ctx, 520, 830, ["*KSSHH*", "TWELVE. Lovely!"], 46, ramp(t, 3.15, 3.3), (SPK[0] + 40, SPK[1] - 90))
    header(ctx, ease(t / 0.2), "THE ACTUAL SPEAKER", "Lots of crackle.", "“Two” becomes... “twelve”.", 1.0, t, main_size=52)
    meter(ctx, "ORDER", "2 FLAT WHITES" if t < 1.0 else "12 FLAT WHITES", col=YEL if t < 1.0 else RED)
    wm(ctx)

TRAYS = (0.5, 1.3, 2.1)
def s2(ctx, t, d):
    sky_and_ground(ctx, t)
    # pickup window wall on the left
    rrect(ctx, -20, 700, 420, 560, 10); ctx.set_source_rgba(*hexc('#fff1e0')); ctx.fill()
    for k in range(6): ctx.rectangle(-20 + k * 80, 660, 40, 52); ctx.set_source_rgba(*hexc(RED)); ctx.fill()
    for k in range(6): ctx.rectangle(20 + k * 80, 660, 40, 52); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    lights(ctx, t, -20, 400, 712)
    rrect(ctx, 20, 900, 300, 260, 14); ctx.set_source_rgba(*hexc('#ffe9a8')); ctx.fill()
    ctx.set_line_width(8); ctx.set_source_rgba(*hexc('#8a5a2b')); rrect(ctx, 20, 900, 300, 260, 14); ctx.stroke()
    txt(ctx, "PICK UP", 170, 880, 36, hexc(RED))
    building_far = False
    # arm handing trays out of the window
    ncups = 0
    for k, t0 in enumerate(TRAYS):
        k_out = ramp(t, t0, t0 + 0.3) * (1 - ramp(t, t0 + 0.45, t0 + 0.7))
        if t0 <= t < t0 + 0.7:
            ax = lerp(200, 420, k_out)
            ctx.set_line_width(40); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgba(*hexc('#e63946'))
            ctx.move_to(150, 1080); ctx.line_to(ax, 1080); ctx.stroke(); circle(ctx, ax + 10, 1080, 20, hexc('#c98d5e'))
            if t < t0 + 0.45: tray(ctx, ax + 30, 1068, 0.9)
        if t >= t0 + 0.45: ncups += 4
    wren(ctx, WX, GY, WS, t, "point", expr="shock" if t > 2.6 else "happy", hand=(60, -200))
    leo(ctx, t, "shock" if t > 1.3 else "smile", (0, -170) if t > 1.6 else (-60, -230))
    car(ctx, t)
    tower(ctx, t, ncups)
    for t0 in TRAYS:
        if t0 + 0.45 <= t < t0 + 0.75: burst(ctx, TOWER_X, 1380 - (TRAYS.index(t0)) * 96, 1 - (t - t0 - 0.45) / 0.3, 110)
    bubble_ml(ctx, 520, 820, ["Nan... there's only", "TWO of us."], 44, ramp(t, 2.75, 2.9), (LEO_HEAD[0] - 30, LEO_HEAD[1] - 60))
    header(ctx, ease(t / 0.2), "PICKUP WINDOW", "The trays keep coming.", "And coming.", 1.2, t, main_size=52)
    meter(ctx, "FLAT WHITES", "%d" % ncups, col=RED if ncups > 4 else YEL)
    wm(ctx)

QUEUE = [(80, 1110, '#ffd166'), (210, 1110, '#a0c4ff'), (340, 1110, '#caffbf')]
FLY = [(1.25, 0), (1.55, 1), (1.85, 2)]
def s3(ctx, t, d):
    sky_and_ground(ctx, t)
    # queue of cars waiting behind
    for k, (qx, qy, col) in enumerate(QUEUE):
        got = t > FLY[k][0] + 0.45
        mini_car(ctx, qx, qy + 145, 0.55, col, t, happy=1.0 if got else 0.0, honk=0.0 if got or t > 1.2 else 1.0)
    shown = 12 - 4 * sum(1 for tf, _ in FLY if t > tf)
    tossing = 1.1 < t < 2.3
    wren(ctx, WX, GY, WS, t, "point" if tossing else "cheer", expr="happy", hand=(200, -560 + 60 * math.sin(t * 12)) if tossing else (180, -300))
    leo(ctx, t, "shock" if t < 2.3 else "smile", (-60, -230))
    car(ctx, t)
    tower(ctx, t, shown)
    for tf, k in FLY:
        ph = clamp01((t - tf) / 0.45)
        if 0 < ph < 1:
            qx, qy, _ = QUEUE[k]
            x = lerp(TOWER_X, qx, ph); y = lerp(1300, qy + 20, ph) - 340 * math.sin(math.pi * ph)
            tray(ctx, x, y, 0.85, 0.5 * math.sin(ph * math.pi))
        qx, qy, _ = QUEUE[k]
        sfx(ctx, "TOOT!", qx + 50, qy - 40 - 50 * k, pop(t, tf + 0.5, tf + 1.4), '#2a9d8f', 38, 0.08 * (k - 1))
    for k, (qx, qy, _) in enumerate(QUEUE):
        sfx(ctx, "HONK!", qx + 60, qy - 40 - 50 * k, pop(t, 0.1 + k * 0.15, 1.15), RED, 40, -0.12 + 0.1 * k)
    bubble_ml(ctx, 720, 760, ["You just shouted", "the whole queue!"], 42, ramp(t, 2.35, 2.5) * (1 - ramp(t, 3.15, 3.25)), (LEO_HEAD[0], LEO_HEAD[1] - 60))
    bubble_ml(ctx, 400, 760, ["Merry Christmas,", "love."], 46, ramp(t, 3.25, 3.4), (WREN_HEAD[0], WREN_HEAD[1] - 120))
    header(ctx, ease(t / 0.2), "THE QUEUE STARTS HONKING", "12 coffees. 2 people.", "So Wren hands them out.", 0.9, t, main_size=50)
    meter(ctx, "QUEUE MOOD", "FURIOUS" if t < 1.6 else "FESTIVE", col=RED if t < 1.6 else LGREEN)
    wm(ctx)

def s4(ctx, t, d):
    mv.vgrad(ctx, '#fff3e0', '#ffd6a5')
    pp = ease(t / 0.4)
    wren(ctx, 540, 1640, 1.0 * (0.92 + 0.08 * pp), t, "wave")
    tray(ctx, 830, 1560, 1.3, 0.1 * math.sin(t * 3))
    cup(ctx, 250, 1560, 1.6, -0.12 + 0.05 * math.sin(t * 3))
    a = ease(t / 0.3)
    ctext(ctx, "Wren: “I definitely said two.”", 205 - (1 - a) * 20, 58, hexc('#22223b', a), maxw=1000)
    ctext(ctx, "Leo: “You said it to the bin.”", 290, 58, hexc(RED, ease((t - 0.5) / 0.3)), maxw=1000)
    a2 = ease((t - 1.0) / 0.3)
    mv.font(ctx, 54); s_ = "@wrentrips"; e = ctx.text_extents(s_)
    rrect(ctx, (W - e.x_advance) / 2 - 40, 400, e.x_advance + 80, 100, 50); ctx.set_source_rgba(*hexc(RED, a2)); ctx.fill()
    ctx.move_to((W - e.x_advance) / 2, 468); ctx.set_source_rgba(1, 1, 1, a2); ctx.show_text(s_)
    ctext(ctx, "Follow for more Leo & Wren", 560, 44, hexc('#5c2a1e', ease((t - 1.4) / 0.3)), bold=False)
    ctext(ctx, "Tag your drive-through buddy", 625, 38, hexc('#5c2a1e', ease((t - 1.8) / 0.3)), bold=False, maxw=1000)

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
        picks = [(s0, 0.0), (s0, 1.2), (s0, 3.0), (s1, 1.0), (s1, 2.5), (s1, 3.8), (s2, 0.8), (s2, 1.9), (s2, 3.6), (s3, 0.6), (s3, 1.5), (s3, 2.8), (s3, 3.7), (s4, 2.6)]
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

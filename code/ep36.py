"""ep36 - Harbour ferry: Leo buys 30 hot chips. One seagull takes one. He hides them: nine gulls take 17 more. He holds the cone up high: a gull takes the whole cone. Wren opens her umbrella on a sunny day. Gulls bounce off. 'Gull-proof roof. Chip, dear?'"""
import cairo, math, random, subprocess, os, sys
import make_video as mv
from make_video import W, H, hexc, circle, rrect, ctext, ease, wren
import ep4 as e4
from ep5 import kid
from ep7 import wm, header
from ep9 import bubble_ml, burst

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep36"))
os.makedirs(OUT, exist_ok=True)
RED = '#e63946'; YEL = '#ffd166'; GREEN = '#2ecc71'
def clamp01(x): return max(0.0, min(1.0, x))
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return ease(clamp01((t - a) / (b - a)))
GY = 1700
RAIL = 1330                                     # top of the ferry railing
LX, LS = 420, 0.95                              # Leo
WX, WS = 800, 0.95                              # Wren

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

# ------------------------------------------------------------ ferry deck
def ferry_bg(ctx, t):
    g = cairo.LinearGradient(0, 560, 0, 1150); g.add_color_stop_rgb(0, *hexc('#7fc8f8')[:3]); g.add_color_stop_rgb(1, *hexc('#e8f7ff')[:3])
    ctx.set_source(g); ctx.rectangle(0, 0, W, 1150); ctx.fill()
    circle(ctx, 900, 760, 70, hexc('#fff3b0')); circle(ctx, 900, 760, 100, hexc('#fff3b0', 0.3))
    mv.cloud(ctx, 120 + 12 * math.sin(t * 0.4), 700, 0.55); mv.cloud(ctx, 560 - 10 * t, 820, 0.45)
    # far shore: little town, hills and a lighthouse
    for cx, r in ((140, 120), (330, 90), (620, 70)): circle(ctx, cx, 1170, r, hexc('#8fc1a9'))
    for k, (bx, bw, bh) in enumerate(((40, 50, 90), (100, 40, 130), (150, 60, 70), (220, 45, 110), (275, 55, 80), (340, 40, 100), (390, 60, 60))):
        ctx.rectangle(bx, 1150 - bh, bw, bh); ctx.set_source_rgba(*hexc(('#9db4c8', '#b8c9d9', '#a7bccd')[k % 3])); ctx.fill()
    ctx.rectangle(990, 1030, 26, 120); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    for k in range(3): ctx.rectangle(990, 1050 + k * 34, 26, 14); ctx.set_source_rgba(*hexc(RED)); ctx.fill()
    ctx.move_to(984, 1030); ctx.line_to(1003, 1008); ctx.line_to(1022, 1030); ctx.close_path(); ctx.set_source_rgba(*hexc(RED)); ctx.fill()
    # sea
    g = cairo.LinearGradient(0, 1150, 0, 1460); g.add_color_stop_rgb(0, *hexc('#3fa7d6')[:3]); g.add_color_stop_rgb(1, *hexc('#1b6fa0')[:3])
    ctx.set_source(g); ctx.rectangle(0, 1150, W, 320); ctx.fill()
    ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for row in range(5):
        y = 1180 + row * 50; off = (t * (30 + row * 12) + row * 70) % 180
        for x in range(-200, W + 200, 180):
            ctx.move_to(x + off, y); ctx.curve_to(x + off + 20, y - 10, x + off + 40, y - 10, x + off + 60, y)
        ctx.set_source_rgba(1, 1, 1, 0.45); ctx.stroke()
    # deck
    ctx.rectangle(0, 1460, W, H - 1460); ctx.set_source_rgba(*hexc('#4f7f8c')); ctx.fill()
    for k in range(6): ctx.rectangle(0, 1500 + k * 75, W, 4); ctx.set_source_rgba(*hexc('#41707c')); ctx.fill()
    ctx.rectangle(0, 1450, W, 18); ctx.set_source_rgba(*hexc('#f1f3f5')); ctx.fill()
    # railing
    ctx.set_source_rgba(1, 1, 1, 1)
    for x in range(30, W, 150): rrect(ctx, x, RAIL, 16, 130, 6); ctx.fill()
    rrect(ctx, -20, RAIL - 8, W + 40, 18, 9); ctx.fill()
    rrect(ctx, -20, RAIL + 50, W + 40, 10, 5); ctx.fill()
    # life ring
    ctx.set_line_width(26); ctx.set_source_rgba(*hexc(RED)); ctx.arc(1010, 1400, 46, 0, 2 * math.pi); ctx.stroke()
    ctx.set_source_rgba(1, 1, 1, 1)
    for k in range(4): ctx.arc(1010, 1400, 46, k * math.pi / 2 + 0.5, k * math.pi / 2 + 0.95); ctx.stroke()

def gull(ctx, x, y, s, t, mode="fly", flip=1, ph=0.0, chip=False, cone=False, dizzy=0.0, rot=0.0):
    """Drawn facing right. y is the body centre (stand: feet are at y + 46*s)."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(flip * s, s)
    grey, dark = hexc('#c3ccd6'), hexc('#22223b')
    if mode == "fly":
        w = math.sin(t * 16 + ph)
        for side, col in ((1, hexc('#aab4bf')), (-1, grey)):
            ty = -80 * w * side if side == 1 else -90 * w
            ctx.move_to(-28, -6); ctx.curve_to(-40, -6 + ty * 0.6, -70, ty, -100, ty + 6)
            ctx.curve_to(-60, ty * 0.3 + 8, -20, 6, 18, -2); ctx.close_path(); ctx.set_source_rgba(*col); ctx.fill()
            circle(ctx, -96, ty + 6, 9, dark)
    ctx.move_to(-50, -8); ctx.line_to(-86, -18); ctx.line_to(-80, 10); ctx.close_path(); ctx.set_source_rgba(*grey); ctx.fill()
    e4.ell(ctx, 0, 0, 56, 26, (1, 1, 1, 1))
    if mode == "stand":
        e4.ell(ctx, -14, -6, 40, 15, grey); ctx.move_to(-52, -6); ctx.line_to(-72, -2); ctx.line_to(-50, 6); ctx.close_path(); ctx.set_source_rgba(*dark); ctx.fill()
        ctx.set_line_width(5); ctx.set_source_rgba(*hexc('#f4a261'))
        for dx in (-8, 10): ctx.move_to(dx, 20); ctx.line_to(dx + 2, 46); ctx.stroke()
    circle(ctx, 42, -20, 22, (1, 1, 1, 1))
    ctx.move_to(58, -22); ctx.line_to(94, -15); ctx.line_to(58, -8); ctx.close_path(); ctx.set_source_rgba(*hexc('#ffc300')); ctx.fill()
    circle(ctx, 86, -14, 3.5, hexc(RED))
    if dizzy > 0:
        ctx.set_line_width(4); ctx.set_source_rgba(*dark)
        for dx in (44, 54):
            ctx.move_to(dx - 5, -31); ctx.line_to(dx + 5, -21); ctx.move_to(dx + 5, -31); ctx.line_to(dx - 5, -21)
        ctx.stroke()
    else:
        circle(ctx, 50, -25, 4.5, dark)
        ctx.set_line_width(4); ctx.set_source_rgba(*dark); ctx.move_to(40, -36); ctx.line_to(58, -31); ctx.stroke()   # cheeky brow
    if chip:
        ctx.save(); ctx.translate(96, -10); ctx.rotate(0.5); rrect(ctx, -6, -24, 12, 48, 5); ctx.set_source_rgba(*hexc('#f6c453')); ctx.fill(); ctx.restore()
    if cone:
        ctx.save(); ctx.translate(92, 8); ctx.rotate(0.15); chips(ctx, 0, 60, 0.75, 1.0); ctx.restore()
    ctx.restore()
    if dizzy > 0:
        for k in range(3):
            a = t * 6 + k * 2.1
            star(ctx, x + 40 * math.cos(a), y - 50 * s + 14 * math.sin(a), 11, hexc(YEL, dizzy))

def star(ctx, x, y, r, col):
    ctx.move_to(x, y - r)
    for k in range(1, 10):
        a = -math.pi / 2 + k * math.pi / 5; rr = r if k % 2 == 0 else r * 0.45
        ctx.line_to(x + rr * math.cos(a), y + rr * math.sin(a))
    ctx.close_path(); ctx.set_source_rgba(*col); ctx.fill()

def chips(ctx, x, y, s, frac):
    """Paper cone, tip at (x, y)."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    n = int(math.ceil(8 * frac))
    for k in range(n):
        dx = -30 + k * 8.5; ctx.save(); ctx.translate(dx, -96); ctx.rotate(-0.25 + 0.07 * k)
        rrect(ctx, -6, -34 - (k % 3) * 8, 12, 50, 5); ctx.set_source_rgba(*hexc('#f6c453' if k % 2 else '#eab35a')); ctx.fill(); ctx.restore()
    ctx.move_to(-44, -100); ctx.line_to(44, -100); ctx.line_to(0, 6); ctx.close_path(); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    ctx.save(); ctx.move_to(-44, -100); ctx.line_to(44, -100); ctx.line_to(0, 6); ctx.close_path(); ctx.clip()
    for k in range(4): ctx.rectangle(-60, -92 + k * 26, 140, 12); ctx.set_source_rgba(*hexc(RED)); ctx.fill()
    ctx.restore()
    ctx.restore()

def leo_hand(hand, x=LX, s=LS):
    return x + hand[0] * s, GY + hand[1] * s

def wren_hand(hand, x=WX, s=WS):
    return x + hand[0] * s, GY + hand[1] * s

def umbrella_closed(ctx, hx, hy):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(8); ctx.set_source_rgba(*hexc('#22223b')); ctx.move_to(hx, hy - 6); ctx.line_to(hx + 18, GY - 12); ctx.stroke()
    ctx.move_to(hx + 4, hy + 30); ctx.line_to(hx - 14, hy + 190); ctx.line_to(hx + 22, GY - 40); ctx.line_to(hx + 34, hy + 190); ctx.close_path()
    ctx.set_source_rgba(*hexc(RED)); ctx.fill()
    ctx.set_line_width(12); ctx.set_source_rgba(*hexc('#8a5a2b')); ctx.arc(hx - 18, hy - 10, 20, math.pi, 2 * math.pi + 0.3); ctx.stroke()

def umbrella_open(ctx, cx, rim, hy, k, wob=0.0):
    """Canopy centred at cx with its rim at y=rim; shaft down to the hand at hy."""
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(9); ctx.set_source_rgba(*hexc('#22223b')); ctx.move_to(cx, rim - 40); ctx.line_to(cx, hy); ctx.stroke()
    ctx.set_line_width(12); ctx.set_source_rgba(*hexc('#8a5a2b')); ctx.arc(cx - 18, hy + 14, 20, 0, math.pi * 0.95); ctx.stroke()
    R = 330 * (0.12 + 0.88 * k); Ry = 210 * (0.75 + 0.25 * k) * (1 - 0.08 * wob)
    ctx.save(); ctx.translate(cx, rim); ctx.scale(R, Ry); ctx.arc(0, 0, 1, math.pi, 2 * math.pi); ctx.close_path(); ctx.restore()
    ctx.save(); ctx.clip()
    for i in range(6):
        ctx.rectangle(cx - R + i * 2 * R / 6, rim - Ry - 10, 2 * R / 6 + 1, Ry + 20); ctx.set_source_rgba(*hexc(RED if i % 2 == 0 else '#ffffff')); ctx.fill()
    ctx.restore()
    for i in range(6):
        sx = cx - R + (i + 0.5) * 2 * R / 6
        ctx.save(); ctx.translate(sx, rim); ctx.scale(R / 6, 22); ctx.arc(0, 0, 1, 0, math.pi); ctx.restore()
        ctx.set_source_rgba(*hexc(RED if i % 2 == 0 else '#ffffff')); ctx.fill()
    circle(ctx, cx, rim - Ry - 10, 12, hexc('#22223b'))

def swoop(t, t0, dur, p0, p1, p2):
    u = (t - t0) / dur
    if u <= 0 or u >= 1: return None
    if u < 0.5:
        k = ease(u / 0.5); x = lerp(p0[0], p1[0], k); y = lerp(p0[1], p1[1], k * k); grabbed = False
        fl = 1 if p1[0] >= p0[0] else -1
    else:
        k = (u - 0.5) / 0.5; x = lerp(p1[0], p2[0], k); y = lerp(p1[1], p2[1], math.sqrt(k)); grabbed = True
        fl = 1 if p2[0] >= p1[0] else -1
    return x, y, fl, grabbed

RAIL_SPOTS = [(560, 1), (150, 1), (650, -1), (1050, -1), (250, -1), (980, 1), (60, 1), (700, 1), (1020, 1)]
def rail_gulls(ctx, t, n, t0=0.0):
    for i in range(min(n, len(RAIL_SPOTS))):
        x, fl = RAIL_SPOTS[i]
        bob = 3 * math.sin(t * 4 + i)
        gull(ctx, x, RAIL - 8 - 46 * 0.85 + bob, 0.85, t, "stand", fl)

# ------------------------------------------------------------ scenes
def s0(ctx, t, d):
    ferry_bg(ctx, t)
    land = ramp(t, 0.2, 0.9)
    umbrella_closed(ctx, *wren_hand((150, -260)))
    wren(ctx, WX, GY, WS, t, "point", expr="happy", hand=(150, -260))
    gx0, gy0 = 600, RAIL - 8 - 46 * 0.85
    hand = (95, -205); hx, hy = leo_hand(hand)
    grab = 29 if t > 1.75 else 30
    kid(ctx, LX, GY, LS, t, "smile" if t < 1.75 else "shock", hand)
    chips(ctx, hx, hy + 10, 0.9, grab / 30 if t < 1.75 else 0.85)
    sw = swoop(t, 1.4, 1.3, (gx0, gy0), (hx + 40, hy - 70), (-160, 760))
    if t < 1.4:
        if land < 1: gull(ctx, lerp(1200, gx0, land), lerp(820, gy0, land), 0.85, t, "fly", -1)
        else: gull(ctx, gx0, gy0 + 2 * math.sin(t * 4), 0.85, t, "stand", -1)
    elif sw:
        gull(ctx, sw[0], sw[1], 0.85, t, "fly", sw[2], chip=sw[3])
    if 1.75 < t < 2.05: burst(ctx, hx, hy - 60, 1 - (t - 1.75) / 0.3, 100)
    sfx(ctx, "SQUAWK!", 700, 1120, ramp(t, 1.6, 1.7) * (1 - ramp(t, 2.4, 2.6)), RED, 50, -0.1)
    bubble_ml(ctx, 400, 1120, ["HEY! That was", "my best chip!"], 42, ramp(t, 2.4, 2.6), (LX, 1320))
    header(ctx, ease(t / 0.2 + 1), "HOT CHIPS ON THE FERRY", "Leo has 30 chips.", "The seagulls have a plan.", -0.3, t, main_size=56)
    meter(ctx, "CHIPS LEFT", "%d" % grab, col=YEL if grab == 30 else RED); wm(ctx)

def s1(ctx, t, d):
    ferry_bg(ctx, t)
    n = 1 + int(8 * clamp01((t - 0.2) / 2.4))
    rail_gulls(ctx, t, n)
    for i in range(min(n, len(RAIL_SPOTS))):                                # newcomers flap in
        pass
    umbrella_closed(ctx, *wren_hand((150, -260)))
    wren(ctx, WX, GY, WS, t, "point", expr="happy", hand=(150, -260))
    hand = (40, -160); hx, hy = leo_hand(hand)
    left = 29 - int(17 * clamp01((t - 0.9) / 2.5))
    kid(ctx, LX, GY, LS, t, "flat", hand)
    chips(ctx, hx, hy + 10, 0.9, left / 30)
    for j, t0 in enumerate((0.9, 1.75, 2.6)):
        st = (1100, 700 + 60 * j) if j % 2 == 0 else (-120, 720)
        ex = (-150, 640) if j % 2 == 0 else (1200, 660)
        sw = swoop(t, t0, 1.0, st, (hx + 10, hy - 90), ex)
        if sw: gull(ctx, sw[0], sw[1], 0.8, t, "fly", sw[2], ph=j, chip=sw[3])
        if 0 < t - (t0 + 0.5) < 0.25: burst(ctx, hx, hy - 70, 1 - (t - t0 - 0.5) / 0.25, 80)
    bubble_ml(ctx, 400, 1120, ["Nobody look", "at my chips."], 42, ramp(t, 0.3, 0.5) * (1 - ramp(t, 2.3, 2.45)), (LX, 1320))
    bubble_ml(ctx, 760, 900, ["They can smell", "fear, dear."], 42, ramp(t, 2.9, 3.1), (WX - 20, 1030))
    header(ctx, ease(t / 0.2), "PLAN B: HIDE THEM", "Leo guards his chips.", "Backup arrives.", 1.2, t, main_size=56)
    meter(ctx, "SEAGULLS ON DECK", "%d" % n, col=RED if n > 4 else YEL); wm(ctx)

def s2(ctx, t, d):
    ferry_bg(ctx, t)
    rail_gulls(ctx, t, 9)
    for j in range(2):                                                       # circling overhead
        a = t * 1.6 + j * math.pi
        gull(ctx, 540 + 330 * math.cos(a), 760 + 60 * math.sin(a), 0.6, t, "fly", -1 if math.sin(a) > 0 else 1, ph=j)
    umbrella_closed(ctx, *wren_hand((150, -260)))
    wren(ctx, WX, GY, WS, t, "point", expr="happy" if t < 2.0 else "shock", hand=(150, -260))
    up = ramp(t, 0.2, 0.6)
    hand = (lerp(40, 70, up), lerp(-160, -420, up)); hx, hy = leo_hand(hand)
    kid(ctx, LX, GY, LS, t, "smug" if t < 2.0 else "shock", hand)
    sw = swoop(t, 1.5, 1.6, (1150, 640), (hx + 20, hy - 100), (-200, 620))
    if t < 2.3: chips(ctx, hx, hy + 10, 0.9, 12 / 30)
    if sw:
        gull(ctx, sw[0], sw[1], 1.0, t, "fly", sw[2], cone=sw[3])
    if 2.25 < t < 2.6: burst(ctx, hx, hy - 60, 1 - (t - 2.25) / 0.35, 120)
    sfx(ctx, "SNATCH!", 760, 1180, ramp(t, 2.3, 2.4) * (1 - ramp(t, 3.3, 3.5)), RED, 54, -0.1)
    bubble_ml(ctx, 360, 1000, ["Out of reach.", "Checkmate, birds."], 40, ramp(t, 0.6, 0.8) * (1 - ramp(t, 2.1, 2.25)), (LX - 30, 1240))
    bubble_ml(ctx, 400, 1000, ["He took the", "WHOLE CONE!"], 44, ramp(t, 3.0, 3.2), (LX - 30, 1240))
    header(ctx, ease(t / 0.2), "PLAN C: HOLD THEM HIGH", "Out of reach. Surely.", "Nope.", 2.3, t, main_size=56)
    meter(ctx, "CHIPS LEFT", "12" if t < 2.3 else "0", col=RED); wm(ctx)

W3X = 640
def s3(ctx, t, d):
    ferry_bg(ctx, t)
    rail_gulls(ctx, t, 5)
    open_k = ramp(t, 0.3, 0.75)
    hand = (115, -430) if open_k > 0 else (150, -260)
    hx, hy = wren_hand(hand, W3X)
    # deck box with Wren's own chips, under the canopy edge
    rrect(ctx, 930, 1560, 150, 140, 12); ctx.set_source_rgba(*hexc('#e9c46a')); ctx.fill()
    ctx.rectangle(930, 1600, 150, 8); ctx.set_source_rgba(*hexc('#d4a64a')); ctx.fill()
    chips(ctx, 1000, 1560, 0.85, 1.0)
    lx = lerp(LX, 470, ramp(t, 2.1, 2.8))
    kid(ctx, lx, GY, LS, t, "shock" if t < 2.1 else "smile", (0, -200))
    wren(ctx, W3X, GY, WS, t, "point", expr="happy", hand=hand)
    rim = hy - 300
    hits = (1.0, 1.55, 2.1)
    wob = sum(max(0.0, 1 - abs(t - (h0 + 0.35)) / 0.2) for h0 in hits)
    if open_k <= 0: umbrella_closed(ctx, hx, hy)
    else: umbrella_open(ctx, hx, rim, hy, open_k, wob)
    for j, h0 in enumerate(hits):
        hitx = hx - 120 + 120 * j; hity = rim - 200
        u = t - h0
        if u < 0: continue
        if u < 0.35:
            k = u / 0.35; gull(ctx, lerp(hitx + 260 * (1 if j % 2 else -1), hitx, k), lerp(640, hity - 20, k * k), 0.8, t, "fly", -1 if j % 2 else 1, ph=j)
        elif u < 1.6:
            k = (u - 0.35) / 1.25
            x = hitx + (1 if j % 2 == 0 else -1) * 380 * k * (-1 if j == 1 else 1)
            y = hity - 20 - 150 * math.sin(math.pi * min(1, k * 1.4)) + 500 * max(0, k - 0.7)
            gull(ctx, x, y, 0.8, t, "fly", 1, ph=j, dizzy=1.0, rot=k * 8)
        if 0.3 < u < 0.6: burst(ctx, hitx, hity + 10, 1 - (u - 0.3) / 0.3, 90)
    bonk_a = max(ramp(t, h0 + 0.33, h0 + 0.4) * (1 - ramp(t, h0 + 0.7, h0 + 0.8)) for h0 in hits)
    sfx(ctx, "BONK!", 230, 880, bonk_a, '#10132b', 54, 0.12)
    bubble_ml(ctx, 330, 1160, ["It's not even", "raining!"], 42, ramp(t, 0.7, 0.9) * (1 - ramp(t, 1.9, 2.05)), (LX, 1320))
    bubble_ml(ctx, 300, 900, ["Gull-proof roof.", "Chip, dear?"], 42, ramp(t, 2.7, 2.9), (W3X - 60, 1060))
    header(ctx, ease(t / 0.2), "WREN'S MOVE", "She opens her umbrella.", "It's not raining.", 0.6, t, main_size=56)
    n = sum(1 for h0 in hits if t > h0 + 0.35)
    meter(ctx, "GULLS BOUNCED", "%d" % n, col=GREEN); wm(ctx)

def gull_icon(ctx, x, y, s, t):
    gull(ctx, x, y + 6 * math.sin(t * 3), s, t, "fly", -1, chip=True)

def s4(ctx, t, d):
    mv.vgrad(ctx, '#fff3e0', '#ffd6a5')
    pop = ease(t / 0.4)
    wren(ctx, 540, 1640, 1.0 * (0.92 + 0.08 * pop), t, "wave")
    gull_icon(ctx, 870, 1260, 1.1, t)
    a = ease(t / 0.3)
    ctext(ctx, "Wren: “Always pack a roof.”", 205 - (1 - a) * 20, 60, hexc('#22223b', a), maxw=940)
    ctext(ctx, "Leo: “It's SUNNY, Grandma.”", 290, 60, hexc(RED, ease((t - 0.5) / 0.3)), maxw=940)
    a2 = ease((t - 1.0) / 0.3)
    mv.font(ctx, 54); s_ = "@wrentrips"; e = ctx.text_extents(s_)
    rrect(ctx, (W - e.x_advance) / 2 - 40, 400, e.x_advance + 80, 100, 50); ctx.set_source_rgba(*hexc(RED, a2)); ctx.fill()
    ctx.move_to((W - e.x_advance) / 2, 468); ctx.set_source_rgba(1, 1, 1, a2); ctx.show_text(s_)
    ctext(ctx, "Follow for more Leo & Wren", 560, 44, hexc('#5c2a1e', ease((t - 1.4) / 0.3)), bold=False)
    ctext(ctx, "Tag someone who lost chips to a gull", 625, 38, hexc('#5c2a1e', ease((t - 1.8) / 0.3)), bold=False, maxw=980)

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
        picks = [(s0, 0.0), (s0, 1.6), (s0, 3.0), (s1, 1.2), (s1, 2.2), (s1, 3.8), (s2, 1.0), (s2, 2.0), (s2, 3.6), (s3, 1.3), (s3, 2.45), (s3, 3.4), (s4, 2.6), (s0, 2.0)]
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

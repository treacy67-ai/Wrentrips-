"""ep46 - Mini golf, hole 7: the windmill. Leo: 'One shot. Easy.' The blade swats his ball straight back. Plan A: time the gap: CLONK, CLONK, CLONK, 5 strokes, ball hasn't moved. Plan B: full power: CLANG off the roof, the ball lands in Wren's tea. Wren fishes it out, one gentle tap: PING off the blade, BONK off Leo's head, PLOP. Hole in one. 'Hole in one, love.' 'That was my HEAD.'"""
import cairo, math, random, subprocess, os, sys
import make_video as mv
from make_video import W, H, hexc, circle, rrect, ctext, ease, wren
import ep4 as e4
from ep5 import kid
from ep7 import wm, header
from ep9 import bubble_ml, burst

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep46"))
os.makedirs(OUT, exist_ok=True)
RED = '#e63946'; YEL = '#ffd166'; GREEN = '#8be9a8'
def clamp01(x): return max(0.0, min(1.0, x))
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return ease(clamp01((t - a) / (b - a)))
GY = 1760                     # felt / Leo's feet
BR = 14                       # ball radius
BY = GY - BR                  # ball centre on the felt
MX, HUBY, BL = 760, 1400, 352 # windmill centre, hub height, blade length
HOLEX = 935
LX, LS = 400, 0.85            # Leo putting spot / scale
BALL0 = 540
CONTACT = MX - 6 - BR         # ball x when it meets a blade at the bottom
WX0, WY0, WS0 = 205, 1560, 0.7   # Wren watching from the bank
WHAND0 = (150, -300)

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

# ------------------------------------------------------------ the course
def course(ctx, t):
    mv.vgrad(ctx, '#7cc8f5', '#d9f1ff')
    for cx, cy, s in ((160 + t * 8, 760, 0.55), (820 - t * 5, 880, 0.45)): mv.cloud(ctx, cx, cy, s, 0.9)
    # palm tree (fake, fibreglass) on the right
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(34); ctx.set_source_rgba(*hexc('#a0703c'))
    ctx.move_to(1010, 1470); ctx.curve_to(1000, 1250, 960, 1100, 990, 930); ctx.stroke()
    for k in range(5):
        a = -2.6 + k * 0.55 + 0.05 * math.sin(t * 2 + k)
        e4.ell(ctx, 990 + 110 * math.cos(a), 930 + 60 * math.sin(a) + 20, 120, 30, hexc('#3a9e4f'), a)
    # hedge with bunting
    for k in range(10): circle(ctx, k * 120, 1300, 90, hexc('#4c9a4a'))
    ctx.rectangle(0, 1300, W, 200); ctx.set_source_rgba(*hexc('#4c9a4a')); ctx.fill()
    ctx.set_line_width(3); ctx.set_source_rgba(1, 1, 1, 0.8)
    ctx.move_to(0, 1190); ctx.curve_to(300, 1250, 780, 1250, W, 1190); ctx.stroke()
    cols = ['#e63946', '#ffd166', '#4cc9f0', '#80ed99', '#ff8fab']
    for k in range(13):
        u = k / 12; x = u * W; y = 1190 + 4 * 45 * u * (1 - u)
        ctx.save(); ctx.translate(x, y); ctx.rotate(0.08 * math.sin(t * 2 + k))
        ctx.move_to(-22, 0); ctx.line_to(22, 0); ctx.line_to(0, 42); ctx.close_path(); ctx.set_source_rgba(*hexc(cols[k % 5])); ctx.fill(); ctx.restore()
    # grass bank and path where Wren stands
    ctx.rectangle(0, 1460, W, 240); ctx.set_source_rgba(*hexc('#8fd18a')); ctx.fill()
    ctx.rectangle(0, 1540, W, 40); ctx.set_source_rgba(*hexc('#e9d8a6')); ctx.fill()
    # felt fairway with timber border
    ctx.rectangle(0, 1690, W, 14); ctx.set_source_rgba(*hexc('#8a5a2b')); ctx.fill()
    ctx.rectangle(0, 1704, W, 136); ctx.set_source_rgba(*hexc('#2a9d4b')); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.06)
    for k in range(0, W, 24): ctx.rectangle(k, 1704, 12, 136); ctx.fill()
    ctx.rectangle(0, 1840, W, 18); ctx.set_source_rgba(*hexc('#8a5a2b')); ctx.fill()
    ctx.rectangle(0, 1858, W, H - 1858); ctx.set_source_rgba(*hexc('#e9c46a')); ctx.fill()
    # hole + flag
    e4.ell(ctx, HOLEX, GY + 2, 30, 9, hexc('#1b2b1b'))

def flag(ctx, t, wiggle=0.0, left=False):
    ctx.set_line_width(8); ctx.set_source_rgba(*hexc('#f8f9fa')); ctx.move_to(HOLEX, GY); ctx.line_to(HOLEX, 1500); ctx.stroke()
    w = 0.05 * math.sin(t * 4) + wiggle * 0.25 * math.sin(t * 40)
    ctx.save(); ctx.translate(HOLEX + (-4 if left else 4), 1504); ctx.rotate(w)
    if left: ctx.scale(-1, 1)
    ctx.move_to(0, 0); ctx.line_to(100, 34); ctx.line_to(0, 70); ctx.close_path(); ctx.set_source_rgba(*hexc(RED)); ctx.fill()
    if left: ctx.scale(-1, 1); txt(ctx, "7", -34, 50, 34, (1, 1, 1, 1))
    else: txt(ctx, "7", 34, 50, 34, (1, 1, 1, 1))
    ctx.restore()

def windmill(ctx, ang, t):
    # body
    ctx.move_to(MX - 120, GY); ctx.line_to(MX + 120, GY); ctx.line_to(MX + 92, 1460); ctx.line_to(MX - 92, 1460); ctx.close_path()
    ctx.set_source_rgba(*hexc('#fff1d6')); ctx.fill()
    for k in range(4):
        y = 1500 + k * 66; ctx.rectangle(MX - 120 + (GY - y) * 0.0, y, 240, 6); ctx.set_source_rgba(*hexc('#f1d9b0')); ctx.fill()
    ctx.move_to(MX - 120, 1468); ctx.line_to(MX + 120, 1468); ctx.line_to(MX, 1330); ctx.close_path(); ctx.set_source_rgba(*hexc(RED)); ctx.fill()
    circle(ctx, MX, 1560, 26, hexc('#4cc9f0')); ctx.set_line_width(6); ctx.set_source_rgba(*hexc('#8a5a2b')); ctx.arc(MX, 1560, 26, 0, 2 * math.pi); ctx.stroke()
    # door tunnel
    ctx.move_to(MX - 48, GY); ctx.line_to(MX - 48, GY - 70); ctx.arc(MX, GY - 70, 48, math.pi, 0); ctx.line_to(MX + 48, GY); ctx.close_path()
    ctx.set_source_rgba(*hexc('#3b2518')); ctx.fill()
    # blades
    for k in range(4):
        a = ang + k * math.pi / 2
        ctx.save(); ctx.translate(MX, HUBY); ctx.rotate(-a)
        rrect(ctx, -7, 20, 14, BL - 20, 6); ctx.set_source_rgba(*hexc('#8a5a2b')); ctx.fill()
        ctx.rectangle(7, 90, 64, BL - 110); ctx.set_source_rgba(*hexc('#fffaf0', 0.95)); ctx.fill()
        ctx.set_line_width(4); ctx.set_source_rgba(*hexc('#8a5a2b'))
        ctx.rectangle(7, 90, 64, BL - 110); ctx.stroke()
        for j in range(1, 5): ctx.move_to(7, 90 + j * (BL - 110) / 5); ctx.line_to(71, 90 + j * (BL - 110) / 5); ctx.stroke()
        ctx.move_to(39, 90); ctx.line_to(39, BL - 20); ctx.stroke()
        ctx.restore()
    circle(ctx, MX, HUBY, 24, hexc('#5a3a22')); circle(ctx, MX, HUBY, 9, hexc(YEL))

def ball(ctx, x, y, a=1.0):
    ctx.save(); ctx.scale(1, 1); e4.ell(ctx, x, GY + 2, BR * (0.9 if y > GY - 40 else 0.5), 4, (0, 0, 0, 0.18 * a)); ctx.restore()
    circle(ctx, x, y, BR, (1, 1, 1, a)); circle(ctx, x - 4, y - 4, 4, hexc('#dee2e6', a))

def putter(ctx, hx, hy, ang, L=145, col='#4361ee'):
    ex, ey = hx + L * math.sin(ang), hy + L * math.cos(ang)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(8); ctx.set_source_rgba(*hexc('#adb5bd')); ctx.move_to(hx, hy); ctx.line_to(ex, ey); ctx.stroke()
    ctx.set_line_width(12); ctx.set_source_rgba(*hexc('#22223b')); ctx.move_to(hx, hy); ctx.line_to(hx + 34 * math.sin(ang), hy + 34 * math.cos(ang)); ctx.stroke()
    ctx.save(); ctx.translate(ex, ey); ctx.rotate(-ang * 0.4)
    rrect(ctx, -22, -9, 44, 18, 6); ctx.set_source_rgba(*hexc(col)); ctx.fill(); ctx.restore()

def leo(ctx, x, t, expr, ang, hands=(60, -170), club=True):
    kid(ctx, x, GY, LS, t, expr, hands)
    if club:
        bob = math.sin(t * 2 * math.pi * 1.6) * 3
        putter(ctx, x + hands[0] * LS, GY + (hands[1] + bob) * LS, ang)

def mug(ctx, x, y, s=1.0, t=0.0, tilt=0.0, ballin=False):
    ctx.save(); ctx.translate(x, y); ctx.rotate(tilt); ctx.scale(s, s)
    ctx.set_line_width(9); ctx.set_source_rgba(*hexc('#4cc9f0')); ctx.arc(36, -30, 18, -1.6, 1.6); ctx.stroke()
    ctx.move_to(-36, -62); ctx.line_to(36, -62); ctx.line_to(30, 0); ctx.line_to(-30, 0); ctx.close_path(); ctx.set_source_rgba(*hexc('#4cc9f0')); ctx.fill()
    ctx.rectangle(-34, -46, 68, 10); ctx.set_source_rgba(1, 1, 1, 0.9); ctx.fill()
    e4.ell(ctx, 0, -62, 36, 9, hexc('#b07a4a'))
    if ballin: circle(ctx, 4, -66, BR / s, (1, 1, 1, 1))
    for k in range(2):
        ph = (t * 0.9 + k * 0.5) % 1
        ctx.set_line_width(5); ctx.set_source_rgba(1, 1, 1, 0.7 * (1 - ph))
        ctx.move_to(-10 + k * 20, -72 - ph * 60); ctx.curve_to(-22 + k * 20, -90 - ph * 60, 2 + k * 20, -104 - ph * 60, -10 + k * 20, -122 - ph * 60); ctx.stroke()
    ctx.restore()

def wren_bank(ctx, t, expr="happy", ballin=False):
    wren(ctx, WX0, WY0, WS0, t, "point", expr=expr, hand=WHAND0)
    bob = math.sin(t * 2 * math.pi * 1.1) * 5
    mx, my = WX0 + WHAND0[0] * WS0 + 4, WY0 + (WHAND0[1] + bob) * WS0 + 22
    mug(ctx, mx, my, 0.8, t, 0.0, ballin)
    return mx, my - 62 * 0.8

def stars(ctx, cx, cy, t, a=1.0):
    for k in range(3):
        ang = t * 5 + k * 2.09
        x, y = cx + 70 * math.cos(ang), cy + 22 * math.sin(ang)
        ctx.save(); ctx.translate(x, y); ctx.rotate(t * 3)
        ctx.move_to(0, -16)
        for i in range(1, 10): r = 16 if i % 2 == 0 else 7; ctx.line_to(r * math.sin(i * math.pi / 5), -r * math.cos(i * math.pi / 5))
        ctx.close_path(); ctx.set_source_rgba(*hexc('#ffd60a', a)); ctx.fill(); ctx.restore()

def swing_ang(t, hit, back=-0.35, follow=0.75):
    """putter angle around a hit time: address 0.39, backswing, strike, follow-through, settle."""
    if t < hit - 0.5: return 0.39
    if t < hit - 0.15: return lerp(0.39, back, ease((t - (hit - 0.5)) / 0.35))
    if t < hit: return lerp(back, 0.39, (t - (hit - 0.15)) / 0.15)
    if t < hit + 0.15: return lerp(0.39, follow, (t - hit) / 0.15)
    return lerp(follow, 0.39, ramp(t, hit + 0.4, hit + 0.8))

def blade_ang(t, hit_times, roll=0.35):
    """windmill angle arranged so a blade sits at the bottom exactly when the ball arrives."""
    w = (math.pi / 2) / 0.9
    base = 0.0
    if hit_times:
        arr = hit_times[0] + roll
        base = -w * arr
    return w * t + base

def roll_shot(t, hit, roll=0.35, back_to=BALL0, back_d=0.7):
    """ball x for a putt that hits the blade and rolls back."""
    if t < hit: return BALL0
    if t < hit + roll: return lerp(BALL0, CONTACT, (t - hit) / roll)
    return lerp(CONTACT, back_to, ease(clamp01((t - hit - roll) / back_d)) )

# ------------------------------------------------------------ scenes
def s0(ctx, t, d):
    course(ctx, t)
    hit = 0.7
    ang_w = blade_ang(t, [hit])
    wren_bank(ctx, t, "happy")
    windmill(ctx, ang_w, t); flag(ctx, t)
    bx = roll_shot(t, hit, back_to=470, back_d=0.9)
    if t > hit + 0.35: bx = lerp(CONTACT, 470, ease(clamp01((t - hit - 0.35) / 0.9)))
    expr = "smug" if t < hit + 0.35 else "flat"
    leo(ctx, LX, t, expr, swing_ang(t, hit))
    ball(ctx, bx, BY)
    sfx(ctx, "CLONK!", CONTACT - 20, 1630, ramp(t, hit + 0.35, hit + 0.45) * (1 - ramp(t, 2.0, 2.2)), RED, 50, -0.1)
    bubble_ml(ctx, 500, 1150, ["One shot.", "Easy."], 46, ramp(t, 0.05, 0.2) * (1 - ramp(t, 0.95, 1.1)), (LX + 20, 1430))
    bubble_ml(ctx, 380, 860, ["Lovely swing,", "love."], 42, ramp(t, 2.4, 2.6), (WX0 + 30, 1040))
    header(ctx, ease(t / 0.2 + 1), "MINI GOLF · HOLE 7", "The windmill.", "Leo: “Par is 2.”", -0.3, t, main_size=58)
    meter(ctx, "LEO'S STROKES", "%d" % (1 if t >= hit else 0)); wm(ctx)

S1_HITS = [0.5, 1.4, 2.3, 3.2]
def s1(ctx, t, d):
    course(ctx, t)
    w = (math.pi / 2) / 0.9
    ang_w = w * t - w * (S1_HITS[0] + 0.35)
    wren_bank(ctx, t, "happy")
    windmill(ctx, ang_w, t); flag(ctx, t)
    # each hit arrives 0.35 s later, exactly 0.9 s apart = one blade later
    cur = None
    for h in S1_HITS:
        if t >= h - 0.5: cur = h
    bx = BALL0
    if cur is not None and t >= cur:
        u = t - cur
        bx = lerp(BALL0, CONTACT, u / 0.35) if u < 0.35 else lerp(CONTACT, BALL0, ease(clamp01((u - 0.35) / 0.45)))
    n = sum(1 for h in S1_HITS if t >= h)
    expr = "smug" if n < 1 else "flat"
    leo(ctx, LX, t, expr, swing_ang(t, cur, back=-0.15, follow=0.6) if cur else 0.39)
    ball(ctx, bx, BY)
    for i, h in enumerate(S1_HITS):
        a = ramp(t, h + 0.35, h + 0.42) * (1 - ramp(t, h + 0.75, h + 0.85))
        sfx(ctx, "CLONK!", CONTACT - 30 + 20 * (i % 2), 1620 - 30 * i, a, RED, 44 + 4 * i, -0.1 + 0.08 * (i % 2))
    # Leo's angry steam
    if t > 2.4:
        for k in range(2):
            ph = (t * 1.5 + k * 0.5) % 1
            circle(ctx, LX - 40 + 80 * k + 10 * math.sin(ph * 6), 1430 - ph * 90, 14 + 16 * ph, (1, 1, 1, 0.8 * (1 - ph)))
    bubble_ml(ctx, 520, 1000, ["It's", "mocking me."], 44, ramp(t, 3.6, 3.8), (LX + 20, 1420))
    header(ctx, ease(t / 0.2), "PLAN A: TIME THE GAP", "Wait for it... wait...", "Every. Single. Time.", 1.2, t, main_size=56)
    meter(ctx, "LEO'S STROKES", "%d" % (1 + n), col=RED if n >= 2 else YEL); wm(ctx)

def s2(ctx, t, d):
    course(ctx, t)
    w = (math.pi / 2) / 0.9
    ang_w = w * t + 0.3
    hit = 1.0
    # mug position (Wren's hand bobs, so use her mug top as the target)
    tgt = None
    ctx.save(); land = 2.0
    mtop = wren_bank(ctx, t, "shock" if land < t < land + 0.35 else "happy", ballin=t >= land)
    ctx.restore()
    windmill(ctx, ang_w, t); flag(ctx, t)
    # big swing: putter goes right up over his head
    if t < 0.2: ang = 0.39
    elif t < hit - 0.1: ang = lerp(0.39, -2.6, ease((t - 0.2) / (hit - 0.3)))
    elif t < hit + 0.12: ang = lerp(-2.6, 1.3, (t - (hit - 0.1)) / 0.22)
    else: ang = lerp(1.3, 0.6, ramp(t, hit + 0.4, hit + 0.9))
    hands = (60, -170) if t < 0.2 else ((20, -300) if t < hit else (80, -200))
    leo(ctx, LX, t, "smug" if t < hit else "flat", ang, hands)
    # ball path: fast to roof, CLANG, high arc into the mug
    cl = (MX - 70, 1430)
    if t < hit: bx, by = BALL0, BY
    elif t < hit + 0.15:
        u = (t - hit) / 0.15; bx, by = lerp(BALL0, cl[0], u), lerp(BY, cl[1], u * u)
    elif t < land:
        u = (t - hit - 0.15) / (land - hit - 0.15)
        bx = lerp(cl[0], mtop[0] + 4, u); by = lerp(cl[1], mtop[1] - 6, u) - 560 * math.sin(math.pi * u)
    else: bx = None
    if bx is not None:
        ball(ctx, bx, by)
        if t > hit + 0.15:   # motion trail
            for k in range(1, 4): circle(ctx, bx + 18 * k, by + 10 * k, BR - 3 * k, (1, 1, 1, 0.35 - 0.08 * k))
    if hit + 0.15 < t < hit + 0.45: burst(ctx, cl[0], cl[1], 1 - (t - hit - 0.15) / 0.3, 110)
    sfx(ctx, "WHACK!", LX + 120, 1380, ramp(t, hit, hit + 0.08) * (1 - ramp(t, hit + 0.5, hit + 0.6)), '#1d6fd6', 50, 0.08)
    sfx(ctx, "CLANG!", cl[0] + 90, cl[1] - 120, ramp(t, hit + 0.15, hit + 0.22) * (1 - ramp(t, hit + 0.8, hit + 0.9)), RED, 54, -0.1)
    sfx(ctx, "SPLOSH!", mtop[0] + 160, mtop[1] - 100, ramp(t, land, land + 0.08) * (1 - ramp(t, land + 0.7, land + 0.8)), '#1d6fd6', 50, 0.1)
    if land < t < land + 0.6:   # tea splash
        u = (t - land) / 0.6
        for k in range(7):
            a = -math.pi / 2 + (k - 3) * 0.35
            circle(ctx, mtop[0] + math.cos(a) * 90 * u, mtop[1] + math.sin(a) * 90 * u + 200 * u * u, 9 * (1 - u) + 3, hexc('#b07a4a', 1 - u))
    bubble_ml(ctx, 420, 850, ["Ooh, one lump.", "Thank you, love."], 42, ramp(t, 2.9, 3.1), (WX0 + 40, 1040))
    header(ctx, ease(t / 0.2), "PLAN B: FULL POWER", "Leo swings like it's", "the Olympics.", 0.6, t, main_size=56)
    if t < land: meter(ctx, "LEO'S STROKES", "6", col=RED)
    else: meter(ctx, "WHERE'S THE BALL?", "IN WREN'S TEA", col=RED)
    wm(ctx)

S3X = 465
B3 = 590
def s3(ctx, t, d):
    course(ctx, t)
    hit, arr = 0.9, 1.25          # tap, reaches blade
    bonk, plop = 1.95, 2.35
    w = (math.pi / 2) / 0.9
    ang_w = w * t - w * arr
    windmill(ctx, ang_w, t); flag(ctx, t, wiggle=1.0 if plop < t < plop + 0.6 else 0.0, left=True)
    # Leo sulking by the hole, putter on the ground
    LX3 = 1012
    lexpr = "flat"
    kid(ctx, LX3, GY, LS, t, lexpr, (-20, -150))
    hx, hy = LX3, GY - 312 * LS
    if t > bonk: stars(ctx, hx, hy - 70, t)
    # Wren putts
    hand = (110, -200)
    wren(ctx, S3X, GY, LS, t, "point", expr="happy", hand=hand)
    bob = math.sin(t * 2 * math.pi * 1.1) * 5
    hw = (S3X + hand[0] * LS, GY + (hand[1] + bob) * LS)
    if t < hit - 0.4: pa = -0.05
    elif t < hit - 0.1: pa = lerp(-0.05, -0.25, ease((t - (hit - 0.4)) / 0.3))
    elif t < hit: pa = lerp(-0.25, -0.05, (t - (hit - 0.1)) / 0.1)
    elif t < hit + 0.1: pa = lerp(-0.05, 0.12, (t - hit) / 0.1)
    else: pa = lerp(0.12, -0.05, ramp(t, hit + 0.3, hit + 0.7))
    putter(ctx, hw[0], hw[1], pa, L=150, col=RED)
    # ball: roll -> PING up off blade -> BONK on Leo's head -> PLOP in the hole
    head = (hx - 10, hy - 60)
    if t < hit: bx, by = B3, BY
    elif t < arr: bx, by = lerp(B3, CONTACT, (t - hit) / (arr - hit)), BY
    elif t < bonk:
        u = (t - arr) / (bonk - arr); bx = lerp(CONTACT, head[0], u); by = lerp(BY, head[1], u) - 520 * math.sin(math.pi * u)
    elif t < plop:
        u = (t - bonk) / (plop - bonk); bx = lerp(head[0], HOLEX, u); by = lerp(head[1], BY, u) - 120 * math.sin(math.pi * u)
    else: bx = None
    if bx is not None: ball(ctx, bx, by)
    if 0 < t - bonk < 0.3: burst(ctx, head[0], head[1], 1 - (t - bonk) / 0.3, 90)
    sfx(ctx, "tap", B3 + 40, 1640, ramp(t, hit, hit + 0.06) * (1 - ramp(t, hit + 0.35, hit + 0.45)), '#5c2a1e', 36, -0.05)
    sfx(ctx, "PING!", CONTACT + 10, 1310, ramp(t, arr, arr + 0.06) * (1 - ramp(t, arr + 0.5, arr + 0.6)), '#1d6fd6', 46, 0.08)
    sfx(ctx, "BONK!", head[0] - 60, head[1] - 150, ramp(t, bonk, bonk + 0.06) * (1 - ramp(t, bonk + 0.5, bonk + 0.6)), RED, 50, -0.12)
    if t > plop:   # confetti + HOLE IN ONE
        rc = random.Random(46)
        for k in range(26):
            u = t - plop; x0 = rc.uniform(80, 1000); vy = rc.uniform(80, 200)
            y = 640 + u * vy + 18 * math.sin(u * 5 + k)
            ctx.save(); ctx.translate(x0 + 20 * math.sin(u * 3 + k), y); ctx.rotate(u * 4 + k)
            ctx.rectangle(-9, -5, 18, 10); ctx.set_source_rgba(*hexc(['#e63946', '#ffd166', '#4cc9f0', '#80ed99', '#ff8fab'][k % 5])); ctx.fill(); ctx.restore()
        sfx(ctx, "HOLE IN ONE!", 700, 1100, ramp(t, plop, plop + 0.12), '#2a9d4b', 58, -0.06)
    bubble_ml(ctx, 400, 900, ["Hole in one,", "love."], 46, ramp(t, 2.8, 3.0), (S3X - 10, 1120))
    header(ctx, ease(t / 0.2), "WREN'S TURN", "She fishes it out of her tea.", "One tap.", 0.7, t, main_size=50)
    meter(ctx, "WREN'S STROKES", "%d" % (1 if t >= hit else 0), col=GREEN); wm(ctx)

def s4(ctx, t, d):
    mv.vgrad(ctx, '#fff3e0', '#ffd6a5')
    pop = ease(t / 0.4)
    wren(ctx, 540, 1640, 1.0 * (0.92 + 0.08 * pop), t, "wave")
    # little flag + ball beside her
    ctx.set_line_width(8); ctx.set_source_rgba(*hexc('#8a5a2b')); ctx.move_to(860, 1660); ctx.line_to(860, 1330); ctx.stroke()
    ctx.save(); ctx.translate(864, 1334); ctx.rotate(0.06 * math.sin(t * 4))
    ctx.move_to(0, 0); ctx.line_to(110, 38); ctx.line_to(0, 76); ctx.close_path(); ctx.set_source_rgba(*hexc(RED)); ctx.fill()
    txt(ctx, "7", 36, 54, 36, (1, 1, 1, 1)); ctx.restore()
    e4.ell(ctx, 860, 1664, 46, 12, hexc('#2a9d4b')); circle(ctx, 820, 1646 - 10 * abs(math.sin(t * 3)), 16, (1, 1, 1, 1))
    a = ease(t / 0.3)
    ctext(ctx, "Wren: “Hole in one, love.”", 205 - (1 - a) * 20, 56, hexc('#22223b', a), maxw=1000)
    ctext(ctx, "Leo: “That was my HEAD.”", 290, 56, hexc(RED, ease((t - 0.5) / 0.3)), maxw=1000)
    a2 = ease((t - 1.0) / 0.3)
    mv.font(ctx, 54); s_ = "@wrentrips"; e = ctx.text_extents(s_)
    rrect(ctx, (W - e.x_advance) / 2 - 40, 400, e.x_advance + 80, 100, 50); ctx.set_source_rgba(*hexc(RED, a2)); ctx.fill()
    ctx.move_to((W - e.x_advance) / 2, 468); ctx.set_source_rgba(1, 1, 1, a2); ctx.show_text(s_)
    ctext(ctx, "Follow for more Leo & Wren", 560, 44, hexc('#5c2a1e', ease((t - 1.4) / 0.3)), bold=False)
    ctext(ctx, "Tag your mini golf rival", 625, 38, hexc('#5c2a1e', ease((t - 1.8) / 0.3)), bold=False, maxw=1000)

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
        picks = [(s0, 0.0), (s0, 1.05), (s0, 3.4), (s1, 0.85), (s1, 2.65), (s1, 4.0), (s2, 0.8), (s2, 1.2), (s2, 1.6), (s2, 3.6), (s3, 1.25), (s3, 1.95), (s3, 3.6), (s4, 2.6)]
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

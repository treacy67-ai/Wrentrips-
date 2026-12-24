"""ep59 - Christmas Eve, department store revolving door: Leo comes out of the last-minute shopping with 14 bags. 'One push. Easy.' The bags wedge against the glass: CLUNK, jammed. Plan A: push harder: the door unjams and will not stop, Leo goes round and round (8 laps) inside it. Plan B: dive for the gap: Leo gets out onto the pavement, his 14 bags stay in the door, still spinning. Wren presses the SLOW button on the door frame: the door slows to a stroll and the bags hop out one by one into a neat pile. 'There's a SLOW button, love.' 'That was 12 laps of cardio.'"""
import cairo, math, random, subprocess, os, sys
import make_video as mv
from make_video import W, H, hexc, circle, rrect, ctext, ease, wren
import ep4 as e4
from ep5 import kid
from ep7 import header
from ep9 import bubble_ml, burst

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep59"))
os.makedirs(OUT, exist_ok=True)
RED = '#e63946'; YEL = '#ffd166'; NAVY = '#22223b'; GREEN = '#2a9d8f'
def clamp01(x): return max(0.0, min(1.0, x))
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return ease(clamp01((t - a) / (b - a)))
def pop(t, t0, t1): return ramp(t, t0, t0 + 0.15) * (1 - ramp(t, t1 - 0.12, t1))
GY = 1700
CX, R = 600, 220            # revolving door centre and radius
DT, DB = 990, 1700          # door top / bottom
WREN_X, WS = 165, 0.95
LS = 0.9                    # Leo scale inside the door
BTN = (325, 1290)           # the SLOW button on the left door frame
BAGC = ['#e63946', '#2a9d8f', '#ffd166', '#4361ee', '#f4a261', '#9b5de5', '#06d6a0',
        '#ff70a6', '#e63946', '#118ab2', '#ffd166', '#2a9d8f', '#f4a261', '#9b5de5']

def meter(ctx, label, val, a=1.0, col=YEL):
    rrect(ctx, 90, 524, 900, 60, 30); ctx.set_source_rgba(*hexc('#10132b', 0.92 * a)); ctx.fill()
    mv.font(ctx, 26); ctx.move_to(122, 564); ctx.set_source_rgba(1, 1, 1, a); ctx.show_text(label)
    mv.font(ctx, 34); e = ctx.text_extents(val); ctx.move_to(960 - e.x_advance, 566); ctx.set_source_rgba(*hexc(col, a)); ctx.show_text(val)

def wm(ctx):                 # watermark below the characters' feet, clear of everyone
    rrect(ctx, 60, 1768, 262, 54, 27); ctx.set_source_rgba(1, 1, 1, 0.9); ctx.fill()
    mv.font(ctx, 28); s_ = "@wrentrips"; e = ctx.text_extents(s_)
    ctx.move_to(60 + (262 - e.x_advance) / 2, 1805); ctx.set_source_rgba(*hexc(RED)); ctx.show_text(s_)

def txt(ctx, s, x, y, size, col, center=True, bold=True):
    mv.font(ctx, size, bold); e = ctx.text_extents(s); ctx.move_to(x - (e.x_advance / 2 if center else 0), y); ctx.set_source_rgba(*col); ctx.show_text(s)

def sfx(ctx, s, x, y, a, col=RED, size=50, rot=-0.1):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(0.7 + 0.3 * a, 0.7 + 0.3 * a)
    mv.font(ctx, size); e = ctx.text_extents(s)
    rrect(ctx, -e.x_advance / 2 - 18, -size * 0.95, e.x_advance + 36, size * 1.3, 18); ctx.set_source_rgba(1, 1, 1, 0.95 * a); ctx.fill()
    txt(ctx, s, 0, 0, size, hexc(col, a)); ctx.restore()

def star(ctx, x, y, r, col, rot=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    for k in range(10):
        rr = r if k % 2 == 0 else r * 0.45; a = -math.pi / 2 + k * math.pi / 5
        (ctx.line_to if k else ctx.move_to)(rr * math.cos(a), rr * math.sin(a))
    ctx.close_path(); ctx.set_source_rgba(*col); ctx.fill(); ctx.restore()

def dizzy(ctx, x, y, t, a=1.0):
    if a <= 0: return
    for k in range(3):
        ang = t * 5 + k * 2 * math.pi / 3
        star(ctx, x + 70 * math.cos(ang), y + 18 * math.sin(ang), 16, hexc('#ffd60a', a), ang)

def teacup(ctx, x, y):
    rrect(ctx, x - 30, y - 50, 60, 50, 12); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill(); e4.ell(ctx, x, y + 4, 50, 9, (1, 1, 1, 1))
    ctx.set_line_width(7); ctx.set_source_rgba(1, 1, 1, 1); ctx.arc(x + 32, y - 28, 14, -1.3, 1.3); ctx.stroke()

# ------------------------------------------------------------ props
def shop_bag(ctx, x, y, s, col, ang=0.0):
    """shopping bag, (x, y) = bottom centre"""
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    ctx.set_line_width(5); ctx.set_source_rgba(*hexc('#5c4033')); ctx.arc(0, -66, 16, math.pi, 0); ctx.stroke()
    ctx.move_to(-28, -66); ctx.line_to(28, -66); ctx.line_to(32, 0); ctx.line_to(-32, 0); ctx.close_path(); ctx.set_source_rgba(*hexc(col)); ctx.fill()
    ctx.rectangle(-30, -66, 60, 8); ctx.set_source_rgba(0, 0, 0, 0.12); ctx.fill()
    star(ctx, 0, -32, 11, (1, 1, 1, 0.9))
    ctx.restore()

def bag_fan(ctx, hx, hy, s, t, n=14, spread=1.0):
    """Leo's 14 bags hanging from both hands and fanning out sideways"""
    for side in (-1, 1):
        for j in range(n // 2 - 1, -1, -1):
            k = j if side < 0 else j + n // 2
            bx = hx + side * (14 + j * 24 * spread) * s; by = hy + (78 + (j % 2) * 12 + 2 * math.sin(t * 6 + j)) * s
            shop_bag(ctx, bx, by, 0.95 * s, BAGC[k], side * 0.05 * j)

def store(ctx, t):
    g = cairo.LinearGradient(0, 0, 0, 900); g.add_color_stop_rgb(0, *hexc('#1d2b64')[:3]); g.add_color_stop_rgb(1, *hexc('#6b5ca5')[:3])
    ctx.set_source(g); ctx.paint()
    circle(ctx, 930, 640, 34, hexc('#fff3c4'))
    # facade
    ctx.rectangle(0, 680, W, GY - 680); ctx.set_source_rgba(*hexc('#f1e3c8')); ctx.fill()
    ctx.set_line_width(2); ctx.set_source_rgba(*hexc('#d9c6a3'))
    for y in range(740, GY, 60): ctx.move_to(0, y); ctx.line_to(W, y); ctx.stroke()
    ctx.rectangle(0, 670, W, 30); ctx.set_source_rgba(*hexc('#d4bf96')); ctx.fill()
    # sign
    rrect(ctx, 290, 730, 620, 100, 20); ctx.set_source_rgba(*hexc('#9b2226')); ctx.fill()
    ctx.set_line_width(5); ctx.set_source_rgba(*hexc('#e9c46a')); rrect(ctx, 300, 740, 600, 80, 14); ctx.stroke()
    txt(ctx, "PEPPERMINT & CO", 600, 798, 46, hexc('#ffe8a3'))
    # garland with blinking lights
    for x0 in (0, 360, 720):
        ctx.set_line_width(14); ctx.set_source_rgba(*hexc('#2d6a4f'))
        ctx.move_to(x0, 700); ctx.curve_to(x0 + 90, 770, x0 + 270, 770, x0 + 360, 700); ctx.stroke()
        for k in range(7):
            u = (k + 0.5) / 7; bx = x0 + 360 * u; by = 700 + 70 * 4 * u * (1 - u) * 0.75 + 6
            on = (int(t * 3) + k) % 3 != 0
            circle(ctx, bx, by, 9, hexc(['#ff4d6d', '#ffd60a', '#4cc9f0'][k % 3], 1.0 if on else 0.35))
    # shop windows with Christmas displays
    for wx, ww in ((20, 290), (880, 180)):
        rrect(ctx, wx, 900, ww, 560, 16); ctx.set_source_rgba(*hexc('#ffd98a')); ctx.fill()
        tx = wx + ww / 2
        for k in range(3):
            ctx.move_to(tx - 70 + k * 14, 1300 - k * 100); ctx.line_to(tx, 1180 - k * 100); ctx.line_to(tx + 70 - k * 14, 1300 - k * 100); ctx.close_path()
            ctx.set_source_rgba(*hexc('#2d6a4f')); ctx.fill()
        star(ctx, tx, 1000, 22, hexc('#ffd60a'), 0.1 * math.sin(t * 2))
        for k, c in enumerate((RED, '#4361ee', GREEN)):
            rrect(ctx, wx + 20 + k * (ww - 60) / 2, 1330, 54, 54, 6); ctx.set_source_rgba(*hexc(c)); ctx.fill()
            ctx.rectangle(wx + 20 + k * (ww - 60) / 2 + 22, 1330, 10, 54); ctx.set_source_rgba(*hexc(YEL)); ctx.fill()
        ctx.set_line_width(12); ctx.set_source_rgba(*hexc('#8a6d3b')); rrect(ctx, wx, 900, ww, 560, 16); ctx.stroke()
    # pavement
    ctx.rectangle(0, 1640, W, H - 1640); ctx.set_source_rgba(*hexc('#b8b8c4')); ctx.fill()
    ctx.set_line_width(3); ctx.set_source_rgba(*hexc('#a3a3b2'))
    for y in (1720, 1800, 1880): ctx.move_to(0, y); ctx.line_to(W, y); ctx.stroke()
    for k in range(8): ctx.move_to(k * 150 + (40 if k % 2 else 0), 1640); ctx.line_to(k * 150 + (40 if k % 2 else 0) - 60, H); ctx.stroke()

def door_back(ctx, t, slow_glow=0.0):
    # canopy drum
    rrect(ctx, CX - R - 40, DT - 90, 2 * R + 80, 96, 18); ctx.set_source_rgba(*hexc('#1b4332')); ctx.fill()
    ctx.rectangle(CX - R - 40, DT - 14, 2 * R + 80, 10); ctx.set_source_rgba(*hexc('#e9c46a')); ctx.fill()
    txt(ctx, "MERRY CHRISTMAS", CX, DT - 30, 34, hexc('#ffe8a3'))
    # interior glimpse
    g = cairo.LinearGradient(0, DT, 0, DB); g.add_color_stop_rgb(0, *hexc('#ffe9b8')[:3]); g.add_color_stop_rgb(1, *hexc('#f2c879')[:3])
    ctx.set_source(g); ctx.rectangle(CX - R, DT, 2 * R, DB - DT); ctx.fill()
    for y in (1100, 1210): ctx.rectangle(CX - R, y, 2 * R, 10); ctx.set_source_rgba(*hexc('#c99a52')); ctx.fill()
    for k in range(6):
        rrect(ctx, CX - R + 20 + k * 72, 1060, 46, 40, 6); ctx.set_source_rgba(*hexc(BAGC[k], 0.6)); ctx.fill()
        rrect(ctx, CX - R + 40 + k * 72, 1170, 40, 40, 6); ctx.set_source_rgba(*hexc(BAGC[k + 6], 0.6)); ctx.fill()
    e4.ell(ctx, CX, DB - 4, R, 22, hexc('#9c7a4a'))           # floor disc
    # brass pillars
    for px in (CX - R - 30, CX + R):
        ctx.rectangle(px, DT, 30, DB - DT); ctx.set_source_rgba(*hexc('#b08d57')); ctx.fill()
        ctx.rectangle(px + 6, DT, 6, DB - DT); ctx.set_source_rgba(*hexc('#d9b77a')); ctx.fill()
    # SLOW button plate on the left frame
    bx, by = BTN
    rrect(ctx, bx - 30, by - 62, 60, 120, 12); ctx.set_source_rgba(*hexc('#d9b77a')); ctx.fill()
    circle(ctx, bx, by + 10, 20, hexc('#3a86ff'))
    if slow_glow > 0: circle(ctx, bx, by + 10, 20 + 14 * slow_glow, hexc('#9bf6ff', 0.6 * slow_glow))
    txt(ctx, "SLOW", bx, by - 26, 17, hexc(NAVY))

def wing(ctx, a):
    x1 = CX + R * math.sin(a); z = math.cos(a)
    x0 = min(CX, x1); w = abs(x1 - CX)
    ctx.rectangle(x0, DT + 6, w, DB - DT - 12); ctx.set_source_rgba(0.75, 0.9, 1.0, 0.18 + 0.1 * (z + 1) / 2); ctx.fill()
    ctx.set_line_width(9); ctx.set_source_rgba(*hexc('#6c757d'))
    ctx.move_to(x1, DT + 6); ctx.line_to(x1, DB - 6); ctx.stroke()
    ctx.set_line_width(6); ctx.move_to(CX, DT + 8); ctx.line_to(x1, DT + 8); ctx.stroke(); ctx.move_to(CX, DB - 8); ctx.line_to(x1, DB - 8); ctx.stroke()
    ctx.set_line_width(8); ctx.set_source_rgba(*hexc('#b08d57')); ctx.move_to(CX, 1360); ctx.line_to(CX + (x1 - CX) * 0.85, 1360); ctx.stroke()   # push bar

def door_front(ctx):
    ctx.set_source_rgba(1, 1, 1, 0.08); ctx.rectangle(CX - R, DT, 2 * R, DB - DT); ctx.fill()
    ctx.set_line_width(10); ctx.set_source_rgba(1, 1, 1, 0.35)
    ctx.move_to(CX - R * 0.62, DT + 40); ctx.line_to(CX - R * 0.62, DT + 260); ctx.stroke()
    ctx.move_to(CX - R * 0.48, DT + 40); ctx.line_to(CX - R * 0.48, DT + 140); ctx.stroke()

def door(ctx, t, theta, items, glow=0.0):
    """items: list of (z, draw_fn). theta in radians. Draws wings and items in depth order."""
    door_back(ctx, t, glow)
    layers = []
    for k in range(4):
        a = theta + k * math.pi / 2
        layers.append((0.5 * math.cos(a), lambda a=a: wing(ctx, a)))
    layers.append((0.0, lambda: (ctx.rectangle(CX - 10, DT, 20, DB - DT), ctx.set_source_rgba(*hexc('#6c757d')), ctx.fill())))
    layers += items
    for z, fn in sorted(layers, key=lambda p: p[0]): fn()
    door_front(ctx)

def dimmed(ctx, z, fn):
    """draw fn inside a group, faded when at the back of the drum (behind glass)"""
    a = 0.5 + 0.5 * (z + 1) / 2
    ctx.push_group(); fn(); ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def leo_in_door(ctx, t, phi, expr, bags=True, ghost=0.0, spread=1.0):
    def one(p, alpha):
        z = math.cos(p); x = CX + 0.55 * R * math.sin(p); s = LS * (0.88 + 0.12 * (z + 1) / 2)
        def draw():
            kid(ctx, x, GY - 6 * (1 - z), s, t, expr, (0, -200))
            if bags: bag_fan(ctx, x, GY - 200 * s, s, t, spread=spread)
        ctx.push_group(); draw(); ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha * (0.5 + 0.5 * (z + 1) / 2))
    items = []
    if ghost > 0:
        for g in (2, 1):
            p = phi - g * ghost
            items.append((0.55 * math.cos(p) - 0.001 * g, lambda p=p, g=g: one(p, 0.22 / g)))
    items.append((0.55 * math.cos(phi), lambda: one(phi, 1.0)))
    return items

def bags_in_door(ctx, theta, skip=()):
    items = []
    for i in range(14):
        if i in skip: continue
        comp = i % 4; row = i // 4
        p = theta + math.pi / 4 + comp * math.pi / 2 + (row - 1.5) * 0.12
        r = R * (0.3 + 0.16 * row)
        z = math.cos(p) * r / R; x = CX + r * math.sin(p)
        items.append((z, lambda x=x, z=z, i=i: dimmed(ctx, z, lambda: shop_bag(ctx, x, GY - 10 - 6 * (1 - z), 0.9 + 0.1 * z, BAGC[i]))))
    return items

def bag_pos(theta, i):
    comp = i % 4; row = i // 4
    p = theta + math.pi / 4 + comp * math.pi / 2 + (row - 1.5) * 0.12; r = R * (0.3 + 0.16 * row)
    return CX + r * math.sin(p), GY - 10 - 6 * (1 - math.cos(p) * r / R)

PILE = []
for row, cnt in enumerate((5, 4, 3, 2)):
    for j in range(cnt): PILE.append((CX + (j - (cnt - 1) / 2) * 62, GY + 70 - row * 58))

def kid_rot(ctx, x, y, s, t, expr, ang, hands=(0, -200)):
    """Leo rotated about his middle; (x, y) = body centre"""
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); kid(ctx, 0, 180 * s, s, t, expr, hands); ctx.restore()

def wren_tea(ctx, t, expr="happy"):
    wren(ctx, WREN_X, GY, WS, t, "point", expr=expr, hand=(150, -330))
    teacup(ctx, WREN_X + 150 * WS + 4, GY - 330 * WS - 2)

# ------------------------------------------------------------ door speed (rev/s) and angle per scene
def theta_s1(t):
    # strain 0-0.5, then ramps 0 -> 2.5 rev/s over 0.5-1.5, then constant
    if t < 0.5: return math.radians(14 + 2 * math.sin(t * 40) * ramp(t, 0.1, 0.3))
    a0 = math.radians(14)
    if t < 1.5: u = t - 0.5; return a0 + 2 * math.pi * 2.5 * (u * u / 2)
    return a0 + 2 * math.pi * (1.25 + 2.5 * (t - 1.5))
LAPS_S1 = (theta_s1(4.4) - math.radians(14)) / (2 * math.pi)
def theta_s2(t): return theta_s1(4.4) + 2 * math.pi * 2.5 * t
LAUNCH = 1.4
LAPS_TOTAL = int(LAPS_S1 + 2.5 * LAUNCH)
def theta_s3(t):
    # 2.5 rev/s until press at 0.6, decelerates to 0.15 rev/s by 1.3
    base = 0.37
    if t < 0.6: return base + 2 * math.pi * 2.5 * t
    a = base + 2 * math.pi * 2.5 * 0.6
    if t < 1.3: u = t - 0.6; return a + 2 * math.pi * (2.5 * u - (2.35 / 0.7) * u * u / 2)
    a += 2 * math.pi * (2.5 * 0.7 - 2.35 * 0.7 / 2)
    return a + 2 * math.pi * 0.15 * (t - 1.3)

# ------------------------------------------------------------ scenes
def s0(ctx, t, d):
    store(ctx, t)
    jam = 1.2
    th = math.radians(14) * ramp(t, 0.6, jam)
    if jam < t < jam + 0.35: th += math.radians(2) * math.sin(t * 60) * (1 - (t - jam) / 0.35)
    expr = "smile" if t < jam else ("shock" if t < 2.1 else "flat")
    door(ctx, t, th, leo_in_door(ctx, t, th - math.pi / 4, expr))
    wren_tea(ctx, t)
    sfx(ctx, "CLUNK!", 560, 1130, pop(t, jam, jam + 0.9), RED, 54, -0.08)
    bubble_ml(ctx, 640, 900, ["One push.", "Easy."], 44, pop(t, 0.15, 1.15), (520, 1340))
    bubble_ml(ctx, 400, 900, ["It goes round, love.", "Not through."], 38, ramp(t, 2.2, 2.4), (WREN_X + 20, 1015))
    header(ctx, ease(t / 0.2 + 1), "CHRISTMAS EVE SHOPPING", "Leo has 14 bags.", "The exit is a revolving door.", -0.3, t, main_size=58)
    meter(ctx, "DOOR", "STUCK" if t > jam else "turning...", col=RED if t > jam else YEL); wm(ctx)

def s1(ctx, t, d):
    store(ctx, t)
    th = theta_s1(t)
    w = 0.0 if t < 0.5 else 2.5 * min(1, (t - 0.5))
    phi = th - math.pi / 4
    door(ctx, t, th, leo_in_door(ctx, t, phi, "flat" if t < 0.5 else "shock", ghost=0.09 * w, spread=0.8))
    wren_tea(ctx, t, "shock" if t > 1.0 else "happy")
    sfx(ctx, "WHOOSH", 860, 1180, pop(t, 0.5, 1.4), GREEN, 46, 0.1)
    bubble_ml(ctx, 620, 880, ["Gran, which", "way is OUT?!"], 44, ramp(t, 2.3, 2.5), (CX, 1000))
    laps = max(0, (th - math.radians(14)) / (2 * math.pi))
    header(ctx, ease(t / 0.2), "PLAN A: PUSH HARDER", "The door unjams...", "...and does NOT stop.", 1.0, t, main_size=58)
    meter(ctx, "LAPS", "%d" % int(laps)); wm(ctx)

def s2(ctx, t, d):
    store(ctx, t)
    th = theta_s2(t)
    LX, LYG = 830, GY
    items = []
    if t < LAUNCH:
        items += leo_in_door(ctx, t, th - math.pi / 4, "shock", ghost=0.22, spread=0.8)
    else:
        items += bags_in_door(ctx, th)
    door(ctx, t, th, items)
    wren_tea(ctx, t, "shock" if 1.4 < t < 2.6 else "happy")
    s_ = 0.85
    if t >= LAUNCH:
        fly = clamp01((t - LAUNCH) / 0.55)
        if t < LAUNCH + 0.55:
            x = lerp(CX + 0.55 * R, LX, fly); y = lerp(GY - 180 * LS, GY - 40, fly) - 260 * math.sin(math.pi * fly)
            kid_rot(ctx, x, y, s_, t, "shock", fly * 1.57, (60, -330))
        elif t < 2.9:
            kid_rot(ctx, LX, GY - 40, s_, t, "flat", 1.57, (60, -330))
        else:
            up = ramp(t, 2.9, 3.2)
            kid_rot(ctx, lerp(LX, 960, up), lerp(GY - 40, GY - 180 * s_, up), s_, t, "flat", 1.57 * (1 - up))
            dizzy(ctx, 960, GY - 380 * s_, t, up)
        land = LAUNCH + 0.55
        if land < t < land + 0.35: burst(ctx, LX + 40, GY - 50, 1 - (t - land) / 0.35, 140)
        sfx(ctx, "THUD!", 760, 1530, pop(t, land, land + 0.9), RED, 52, 0.1)
    bubble_ml(ctx, 640, 880, ["On three...", "THREE!"], 44, pop(t, 0.2, 1.35), (CX, 1000))
    bubble_ml(ctx, 760, 900, ["I'm out!", "My presents aren't."], 40, ramp(t, 3.3, 3.45), (950, 1395))
    outside = 0 if t < LAUNCH else 0
    header(ctx, ease(t / 0.2), "PLAN B: DIVE FOR THE GAP", "Leo gets out.", "His 14 bags don't.", 2.1, t, main_size=58)
    meter(ctx, "BAGS ON THE PAVEMENT", "%d / 14" % outside); wm(ctx)

EXIT0, EXITG = 1.3, 0.16
def s3(ctx, t, d):
    store(ctx, t)
    th = theta_s3(t)
    reach = ramp(t, 0.0, 0.5) * (1 - ramp(t, 1.0, 1.4))
    glow = pop(t, 0.6, 1.4)
    gone = [i for i in range(14) if t >= EXIT0 + i * EXITG]
    items = bags_in_door(ctx, th, skip=gone)
    door(ctx, t, th, items, glow)
    # Wren reaches for the button, then back to tea
    hx0, hy0 = 150, -330
    hx1, hy1 = (BTN[0] - WREN_X) / WS, (BTN[1] + 10 - GY) / WS
    wren(ctx, WREN_X, GY, WS, t, "point", expr="happy", hand=(lerp(hx0, hx1, reach), lerp(hy0, hy1, reach)))
    if reach < 0.05: teacup(ctx, WREN_X + 150 * WS + 4, GY - 330 * WS - 2)
    if 0.55 < t < 0.85: burst(ctx, BTN[0], BTN[1] + 10, 1 - (t - 0.55) / 0.3, 70)
    # bags hop out into a neat pile
    n_done = 0
    for i in range(14):
        t0 = EXIT0 + i * EXITG
        if t < t0: continue
        k = clamp01((t - t0) / 0.35)
        sx, sy = CX, GY - 10
        px, py = PILE[i]
        x = lerp(sx, px, ease(k)); y = lerp(sy, py, k) - 160 * math.sin(math.pi * k)
        shop_bag(ctx, x, y, 1.0, BAGC[i], (1 - k) * 0.6 * (1 if i % 2 else -1))
        if k >= 1: n_done += 1
    LX = 960
    kid(ctx, LX, GY, 0.85, t, "flat" if t < 3.0 else "smile", (0, -200))
    dizzy(ctx, LX, GY - 380 * 0.85, t, 1 - ramp(t, 2.6, 3.0))
    sfx(ctx, "BOOP", 400, 1180, pop(t, 0.6, 1.3), '#3a86ff', 40, -0.1)
    bubble_ml(ctx, 400, 880, ["There's a SLOW", "button, love."], 40, pop(t, 1.3, 3.0), (WREN_X + 20, 1015))
    bubble_ml(ctx, 790, 900, ["That was", "%d laps of cardio." % LAPS_TOTAL], 40, ramp(t, 3.0, 3.15), (LX - 10, 1395))
    header(ctx, ease(t / 0.2), "WREN'S TURN", "One button on the door frame.", "SLOW.", 0.7, t, main_size=54)
    meter(ctx, "BAGS RESCUED", "%d / 14" % n_done, col=YEL if n_done < 14 else '#06d6a0'); wm(ctx)

def s4(ctx, t, d):
    mv.vgrad(ctx, '#fff3e0', '#ffd6a5')
    pp = ease(t / 0.4)
    wren(ctx, 540, 1640, 1.0 * (0.92 + 0.08 * pp), t, "wave")
    for i, (px, py) in enumerate(PILE[:9]):
        shop_bag(ctx, 860 + (px - CX) * 0.8, 1640 + (py - GY - 70) * 0.8 + 3 * math.sin(t * 3 + i), 0.85, BAGC[i])
    a = ease(t / 0.3)
    ctext(ctx, "Wren: “There's a SLOW button, love.”", 205 - (1 - a) * 20, 50, hexc('#22223b', a), maxw=1020)
    ctext(ctx, "Leo: “That was %d laps of cardio.”" % LAPS_TOTAL, 290, 52, hexc(RED, ease((t - 0.5) / 0.3)), maxw=1000)
    a2 = ease((t - 1.0) / 0.3)
    mv.font(ctx, 54); s_ = "@wrentrips"; e = ctx.text_extents(s_)
    rrect(ctx, (W - e.x_advance) / 2 - 40, 400, e.x_advance + 80, 100, 50); ctx.set_source_rgba(*hexc(RED, a2)); ctx.fill()
    ctx.move_to((W - e.x_advance) / 2, 468); ctx.set_source_rgba(1, 1, 1, a2); ctx.show_text(s_)
    ctext(ctx, "Follow for more Leo & Wren", 560, 44, hexc('#5c2a1e', ease((t - 1.4) / 0.3)), bold=False)
    ctext(ctx, "Tag someone who fights revolving doors", 625, 38, hexc('#5c2a1e', ease((t - 1.8) / 0.3)), bold=False, maxw=1000)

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
        picks = [(s0, 0.0), (s0, 1.4), (s0, 3.2), (s1, 0.3), (s1, 1.8), (s1, 3.6), (s2, 0.6), (s2, 1.7), (s2, 2.5), (s2, 4.0), (s3, 0.7), (s3, 2.0), (s3, 3.7), (s4, 2.6)]
        if len(sys.argv) > 2: picks = [(dict(s0=s0, s1=s1, s2=s2, s3=s3, s4=s4)[a.split(':')[0]], float(a.split(':')[1])) for a in sys.argv[2:]]
        dmap = {fn: d for fn, d in SCENES}; ims = []
        for i, (fn, tt) in enumerate(picks):
            p = f"{OUT}/prev_{i}.png"; frame(fn, tt, dmap[fn]).write_to_png(p)
            ims.append(Image.open(p).convert("RGB").resize((300, 533)))
        c = Image.new("RGB", (310 * 7, 543 * 2), "white")
        for i, im in enumerate(ims): c.paste(im, ((i % 7) * 310, (i // 7) * 543))
        c.save(f"{OUT}/contact.png")
        print("laps s1 %.2f total %d" % (LAPS_S1, LAPS_TOTAL))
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

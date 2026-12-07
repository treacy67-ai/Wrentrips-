"""ep42 - Park picnic: Leo packed the perfect picnic. So did 4,000 ants. He flaps a napkin: they carry off all 3 sandwiches. He climbs on a bench with the basket: they bring a ladder. Wren lays out a tiny blanket 3 m away with one sugar cube and a sign: ANTS' PICNIC. Every ant marches over. 'Everyone loves a picnic, love.'"""
import cairo, math, random, subprocess, os, sys
import make_video as mv
from make_video import W, H, hexc, circle, rrect, ctext, ease, wren
import ep4 as e4
from ep5 import kid
from ep7 import wm, header
from ep9 import bubble_ml, burst

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep42"))
os.makedirs(OUT, exist_ok=True)
RED = '#e63946'; YEL = '#ffd166'
ANT = '#2b1a12'
def clamp01(x): return max(0.0, min(1.0, x))
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return ease(clamp01((t - a) / (b - a)))
GY = 1700
LX, LS = 400, 0.95                               # Leo
WX, WS = 800, 0.95                               # Wren
GRASS = 1300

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

# ------------------------------------------------------------ ants
def ant(ctx, x, y, ang, t, s=1.0, ph=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    ctx.set_line_width(3); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgba(*hexc(ANT))
    w = math.sin(t * 28 + ph) * 5
    for k, lx in enumerate((-8, 0, 8)):
        sg = 1 if k % 2 == 0 else -1
        ctx.move_to(lx, 0); ctx.line_to(lx + sg * w - 3, -13); ctx.stroke()
        ctx.move_to(lx, 0); ctx.line_to(lx - sg * w - 3, 13); ctx.stroke()
    ctx.move_to(20, -3); ctx.line_to(30, -10); ctx.stroke(); ctx.move_to(20, 3); ctx.line_to(30, 10); ctx.stroke()
    e4.ell(ctx, -16, 0, 11, 8, hexc(ANT)); e4.ell(ctx, 0, 0, 7, 5, hexc(ANT)); circle(ctx, 14, 0, 7, hexc(ANT))
    ctx.restore()

def plen(pts):
    return [math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1)]

def ppt(pts, d):
    ls = plen(pts)
    for i, l in enumerate(ls):
        if d <= l or i == len(ls) - 1:
            k = clamp01(d / l) if l else 0
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]
            return x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, math.atan2(y1 - y0, x1 - x0)
        d -= l

def column(ctx, pts, t, speed, gap, n, start=0.0, s=1.0):
    """Ants walking along pts. Returns how many have reached the end."""
    L = sum(plen(pts)); arrived = 0
    for i in range(n):
        d = (t - start) * speed - i * gap
        if d < 0: continue
        if d > L: arrived += 1; continue
        x, y, a = ppt(pts, d)
        ant(ctx, x, y, a, t, s, i * 1.7)
    return arrived

def cluster(ctx, cx, cy, n, t, rx=60, ry=20, seed=1, s=0.9):
    rnd = random.Random(seed)
    for i in range(n):
        x = cx + rnd.uniform(-rx, rx) + math.sin(t * 3 + i) * 4; y = cy + rnd.uniform(-ry, ry)
        ant(ctx, x, y, rnd.uniform(0, 6.28) + math.sin(t * 2 + i) * 0.4, t, s, i)

# ------------------------------------------------------------ props
def quad(u, v, c):
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = c                      # TL TR BR BL
    tx, ty = lerp(x0, x1, u), lerp(y0, y1, u); bx, by = lerp(x3, x2, u), lerp(y3, y2, u)
    return lerp(tx, bx, v), lerp(ty, by, v)

def gingham(ctx, c, nu=8, nv=5, col='#e63946'):
    for i in range(nu):
        for j in range(nv):
            pts = [quad(i / nu, j / nv, c), quad((i + 1) / nu, j / nv, c), quad((i + 1) / nu, (j + 1) / nv, c), quad(i / nu, (j + 1) / nv, c)]
            ctx.move_to(*pts[0])
            for p in pts[1:]: ctx.line_to(*p)
            ctx.close_path()
            ctx.set_source_rgba(*(hexc(col) if (i + j) % 2 == 0 else (1, 1, 1, 1))); ctx.fill()

BLANKET = [(150, 1560), (930, 1560), (1040, 1880), (40, 1880)]

def sandwich(ctx, x, y, s=1.0, ang=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    rrect(ctx, -60, 10, 120, 24, 10); ctx.set_source_rgba(*hexc('#e9b872')); ctx.fill()
    ctx.move_to(-64, 10)
    for k in range(9): ctx.line_to(-64 + k * 16, 2 if k % 2 else 14)
    ctx.line_to(64, 10); ctx.close_path(); ctx.set_source_rgba(*hexc('#6abf4b')); ctx.fill()
    rrect(ctx, -54, -2, 108, 10, 4); ctx.set_source_rgba(*hexc('#e63946')); ctx.fill()
    ctx.move_to(-58, -6); ctx.line_to(58, -6); ctx.line_to(48, 4); ctx.line_to(-48, 4); ctx.close_path(); ctx.set_source_rgba(*hexc('#ffd166')); ctx.fill()
    rrect(ctx, -60, -32, 120, 28, 12); ctx.set_source_rgba(*hexc('#e9b872')); ctx.fill()
    rrect(ctx, -52, -28, 104, 14, 7); ctx.set_source_rgba(*hexc('#f6d7a7')); ctx.fill()
    ctx.restore()

def plate(ctx, x, y):
    e4.ell(ctx, x, y + 6, 160, 34, (0, 0, 0, 0.15)); e4.ell(ctx, x, y, 160, 34, hexc('#ffffff')); e4.ell(ctx, x, y, 118, 22, hexc('#eef1f4'))

def basket(ctx, x, y, s=1.0, ang=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    ctx.new_path(); ctx.set_line_width(12); ctx.set_source_rgba(*hexc('#8a5a2b')); ctx.arc(0, -10, 70, math.pi, 0); ctx.stroke()
    ctx.move_to(-104, -10); ctx.line_to(104, -10); ctx.line_to(86, 80); ctx.line_to(-86, 80); ctx.close_path(); ctx.set_source_rgba(*hexc('#c58b4c')); ctx.fill()
    ctx.set_line_width(4); ctx.set_source_rgba(*hexc('#9a6633'))
    for k in range(5): ctx.move_to(-100 + k * 2, 8 + k * 16); ctx.line_to(100 - k * 2, 8 + k * 16); ctx.stroke()
    ctx.move_to(-110, -10); ctx.line_to(-70, -36); ctx.line_to(-20, -10); ctx.close_path(); ctx.set_source_rgba(*hexc(RED)); ctx.fill()
    rrect(ctx, -110, -20, 220, 20, 8); ctx.set_source_rgba(*hexc('#8a5a2b')); ctx.fill()
    ctx.restore()

def teacup(ctx, x, y, s=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    e4.ell(ctx, 0, 22, 46, 9, hexc('#ffffff'))
    ctx.set_line_width(7); ctx.set_source_rgba(*hexc('#ffffff')); ctx.new_path(); ctx.arc(32, 2, 13, -1.6, 1.6); ctx.stroke()
    ctx.move_to(-32, -16); ctx.line_to(32, -16); ctx.curve_to(30, 14, 18, 20, 0, 20); ctx.curve_to(-18, 20, -30, 14, -32, -16); ctx.close_path(); ctx.set_source_rgba(*hexc('#ffffff')); ctx.fill()
    ctx.rectangle(-28, -6, 56, 8); ctx.set_source_rgba(*hexc('#8ecae6')); ctx.fill()
    ctx.restore()

def bench(ctx, x, seat):
    for lx in (x - 150, x + 150):
        ctx.rectangle(lx - 9, seat, 18, GY - seat + 6); ctx.set_source_rgba(*hexc('#3b3f46')); ctx.fill()
    for k in range(3):
        rrect(ctx, x - 190, seat - 230 + k * 50, 380, 34, 8); ctx.set_source_rgba(*hexc('#a0623a')); ctx.fill()
    for lx in (x - 150, x + 150):
        ctx.rectangle(lx - 8, seat - 240, 16, 240); ctx.set_source_rgba(*hexc('#3b3f46')); ctx.fill()

def bench_seat(ctx, x, seat):
    rrect(ctx, x - 200, seat, 400, 30, 8); ctx.set_source_rgba(*hexc('#b8733f')); ctx.fill()
    ctx.rectangle(x - 200, seat + 22, 400, 8); ctx.set_source_rgba(0, 0, 0, 0.15); ctx.fill()

def ladder(ctx, x0, y0, x1, y1, a=1.0):
    if a <= 0: return
    ctx.save(); ctx.set_line_width(5); ctx.set_source_rgba(*hexc('#d9a441', a))
    dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy); nx, ny = -dy / L * 14, dx / L * 14
    for sg in (-1, 1): ctx.move_to(x0 + nx * sg, y0 + ny * sg); ctx.line_to(x1 + nx * sg, y1 + ny * sg); ctx.stroke()
    for k in range(1, 9):
        px, py = x0 + dx * k / 9, y0 + dy * k / 9
        ctx.move_to(px - nx, py - ny); ctx.line_to(px + nx, py + ny); ctx.stroke()
    ctx.restore()

def sugar(ctx, x, y, t, s=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.move_to(-22, -12); ctx.line_to(8, -24); ctx.line_to(30, -12); ctx.line_to(0, 0); ctx.close_path(); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    ctx.move_to(-22, -12); ctx.line_to(0, 0); ctx.line_to(0, 26); ctx.line_to(-22, 14); ctx.close_path(); ctx.set_source_rgba(*hexc('#e6e9ee')); ctx.fill()
    ctx.move_to(0, 0); ctx.line_to(30, -12); ctx.line_to(30, 14); ctx.line_to(0, 26); ctx.close_path(); ctx.set_source_rgba(*hexc('#d0d5dc')); ctx.fill()
    tw = 0.5 + 0.5 * math.sin(t * 6)
    ctx.set_line_width(4); ctx.set_source_rgba(*hexc('#ffd60a', tw))
    ctx.move_to(36, -44); ctx.line_to(36, -20); ctx.stroke(); ctx.move_to(24, -32); ctx.line_to(48, -32); ctx.stroke()
    ctx.restore()

TINY = [(830, 1790), (1030, 1790), (1060, 1870), (800, 1870)]
def ants_picnic(ctx, t, a=1.0, cube=True):
    ctx.save(); ctx.push_group()
    gingham(ctx, TINY, 6, 3, '#2a9d8f')
    ctx.rectangle(954, 1630, 10, 200); ctx.set_source_rgba(*hexc('#8a5a2b')); ctx.fill()
    rrect(ctx, 856, 1600, 200, 80, 14); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    ctx.set_line_width(4); ctx.set_source_rgba(*hexc('#22223b')); rrect(ctx, 856, 1600, 200, 80, 14); ctx.stroke()
    txt(ctx, "ANTS'", 956, 1635, 28, hexc('#22223b')); txt(ctx, "PICNIC", 956, 1667, 28, hexc(RED))
    if cube: sugar(ctx, 900, 1826, t, 1.4)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def park(ctx, t, blanket=True):
    mv.vgrad(ctx, '#7cc8f7', '#e0f4ff')
    circle(ctx, 880, 760, 70, hexc('#fff3b0'))
    for k in range(3):
        cx = (k * 400 + t * 12) % 1400 - 150
        for dx, dy, r in ((0, 0, 50), (50, -16, 60), (105, 0, 46)): circle(ctx, cx + dx, 880 + k * 60 + dy, r, (1, 1, 1, 0.85))
    for k in range(9):                                                               # distant trees
        x = k * 135 + 10; r = 90 + (k * 37) % 50
        ctx.rectangle(x - 10, GRASS - 120, 20, 120); ctx.set_source_rgba(*hexc('#7a5230')); ctx.fill()
        circle(ctx, x, GRASS - 150 - (k % 3) * 30, r, hexc('#3f9b4e' if k % 2 else '#4fae5c'))
    g = cairo.LinearGradient(0, GRASS, 0, H); g.add_color_stop_rgb(0, *hexc('#8fd16f')[:3]); g.add_color_stop_rgb(1, *hexc('#5fae49')[:3])
    ctx.set_source(g); ctx.rectangle(0, GRASS, W, H - GRASS); ctx.fill()
    rnd = random.Random(42)
    for k in range(40):                                                              # grass tufts and flowers
        x, y = rnd.uniform(0, W), rnd.uniform(GRASS + 30, H)
        ctx.set_line_width(4); ctx.set_source_rgba(*hexc('#4c9a3a'))
        for d in (-8, 0, 8): ctx.move_to(x, y); ctx.line_to(x + d, y - 18); ctx.stroke()
        if k % 5 == 0: circle(ctx, x, y - 22, 8, hexc(['#ff8fab', '#ffd166', '#ffffff'][k % 3]))
    if blanket:
        ctx.save(); ctx.translate(0, 10); gingham(ctx, BLANKET); ctx.restore()

def picnic_items(ctx, t):
    basket(ctx, 600, 1620, 0.85)

# ------------------------------------------------------------ character helpers
def kid_bob(t): return math.sin(t * 2 * math.pi * 1.6) * 3
def kid_pt(x, gy, s, t, lx, ly): return x + lx * s, gy + (ly + kid_bob(t)) * s
def wren_bob(t): return math.sin(t * 2 * math.pi * 1.1) * 5
def wren_pt(t, lx, ly, x=WX, s=WS, gy=GY): return x + lx * s, gy + (ly + wren_bob(t)) * s

def wren_tea(ctx, t, hand=(150, -260), x=WX, gy=GY, sip=False):
    wren(ctx, x, gy, WS, t, "point", expr="happy", hand=hand)
    hx, hy = wren_pt(t, hand[0], hand[1], x, WS, gy)
    teacup(ctx, hx + 4, hy - 26, 0.9)
    if sip:
        for k in range(2):
            ph = (t * 0.8 + k * 0.5) % 1
            ctx.set_line_width(4); ctx.set_source_rgba(1, 1, 1, 0.7 * (1 - ph))
            ctx.move_to(hx - 6 + k * 16, hy - 50 - ph * 50); ctx.curve_to(hx + 6 + k * 16, hy - 62 - ph * 50, hx - 14 + k * 16, hy - 76 - ph * 50, hx + k * 16, hy - 90 - ph * 50); ctx.stroke()

def sweat(ctx, x, y, t, a=1.0):
    for k in range(2):
        ph = (t * 1.5 + k * 0.5) % 1
        ctx.save(); ctx.translate(x + k * 120 - 60, y + ph * 70); ctx.scale(8, 12); circle(ctx, 0, 0, 1, hexc('#5ec8ff', a * (1 - ph))); ctx.restore()

# ------------------------------------------------------------ scenes
P0 = [(-40, 1850), (200, 1830), (470, 1800)]
def s0(ctx, t, d):
    park(ctx, t); picnic_items(ctx, t)
    plate(ctx, 560, 1790)
    sandwich(ctx, 520, 1772, 0.75, -0.05); sandwich(ctx, 610, 1774, 0.75, 0.06)
    arr = column(ctx, P0, t, 260, 46, 40, 0.3)
    cluster(ctx, 560, 1785, min(arr, 14), t, 90, 14, 3, 0.75)
    hands = (40, -200)
    kid(ctx, LX, GY, LS, t, "smile" if t < 2.0 else "smug", hands)
    hx, hy = kid_pt(LX, GY, LS, t, hands[0], hands[1])
    sandwich(ctx, hx, hy - 10, 1.0)
    wren_tea(ctx, t, sip=True)
    bubble_ml(ctx, 400, 920, ["Nobody touches", "my sandwich."], 44, ramp(t, 2.1, 2.3), (LX, 1330))
    header(ctx, ease(t / 0.2 + 1), "SUNDAY PICNIC IN THE PARK", "Leo packed the perfect picnic.", "So did 4,000 ants.", -0.3, t, main_size=54)
    meter(ctx, "UNINVITED GUESTS", "{:,}".format(int(lerp(0, 4000, ramp(t, 0.3, 3.4))))); wm(ctx)

FLAPS = [0.3, 0.75, 1.2, 1.65]
CARRY = [1.3, 2.1, 2.9]
SW_OFF = [(-55, 0.7), (25, 0.75), (85, 0.7)]
def s1(ctx, t, d):
    park(ctx, t); picnic_items(ctx, t)
    plate(ctx, 560, 1790)
    column(ctx, P0, t + 3.5, 260, 46, 60, 0.3)
    cluster(ctx, 560, 1785, 16, t, 100, 14, 5, 0.75)
    taken = 0
    for k, c in enumerate(CARRY):
        ox, sc = SW_OFF[k]
        if t < c:
            sandwich(ctx, 560 + ox, 1772, sc, 0.04 * (k - 1))
        else:
            taken += 1; dt = t - c
            x = 560 + ox - dt * 430 - (dt * 80) ** 1.0
            y = 1800 + k * 22 + math.sin(dt * 18) * 3
            for j in range(5): ant(ctx, x - 50 + j * 25, y + 26, math.pi, t, 0.8, j)
            sandwich(ctx, x, y - 4 + math.sin(dt * 24) * 4, sc, math.sin(dt * 9) * 0.05)
    flap = any(0 <= t - p < 0.22 for p in FLAPS) and t < 2.0
    wave = math.sin(t * 2 * math.pi * 2.2) if t < 2.0 else 0
    hands = (40 + 50 * wave, -300 + 50 * abs(wave)) if t < 2.0 else (40, -190)
    kid(ctx, LX, GY, LS, t, "smile" if t < 1.4 else "shock", hands)
    hx, hy = kid_pt(LX, GY, LS, t, hands[0], hands[1])
    ctx.save(); ctx.translate(hx, hy - 20); ctx.rotate(wave * 0.6)
    rrect(ctx, -46, -40, 92, 80, 8); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    ctx.set_line_width(4); ctx.set_source_rgba(*hexc(RED)); ctx.rectangle(-36, -30, 72, 60); ctx.stroke(); ctx.restore()
    for p in FLAPS:
        a = 1 - clamp01((t - p) / 0.4) if t >= p else 0
        if a > 0: sfx(ctx, "SHOO!", hx + (170 if FLAPS.index(p) % 2 else -170), hy - 170 - 40 * (1 - a), a, RED, 44, 0.12 if FLAPS.index(p) % 2 else -0.12)
    if t > 2.0: sweat(ctx, LX, 1300, t)
    wren_tea(ctx, t, sip=True)
    bubble_ml(ctx, 400, 900, ["That's MY", "lunch!"], 48, ramp(t, 3.0, 3.2), (LX, 1330))
    header(ctx, ease(t / 0.2), "PLAN A: SHOO!", "Leo flaps a napkin.", "They take the sandwiches.", 1.3, t, main_size=56)
    meter(ctx, "SANDWICHES LEFT", "%d" % (3 - taken), col=RED if taken else YEL); wm(ctx)

SEAT = 1480
def s2(ctx, t, d):
    park(ctx, t, blanket=False)
    bench(ctx, LX, SEAT)
    bench_seat(ctx, LX, SEAT)
    # column up the left leg
    pa = [(-40, 1760), (LX - 150, 1700), (LX - 150, SEAT + 4), (LX - 60, SEAT + 2)]
    on1 = column(ctx, pa, t, 300, 48, 40, 0.1, 0.85)
    # ladder on the right
    la = ramp(t, 1.6, 1.9)
    lx0, ly0, lx1, ly1 = LX + 280, 1700, LX + 205, SEAT + 6
    ladder(ctx, lx0, ly0 - (1 - la) * 60, lx1, ly1 - (1 - la) * 60, la)
    if 1.85 < t < 2.3: burst(ctx, (lx0 + lx1) / 2, (ly0 + ly1) / 2, 1 - (t - 1.85) / 0.45, 140)
    pb = [(1120, 1780), (lx0, ly0), (lx1, ly1), (LX + 70, SEAT + 2)]
    on2 = column(ctx, pb, t, 300, 48, 30, 2.0, 0.85)
    cluster(ctx, LX - 30, SEAT + 2, min(on1 + on2, 14), t, 40, 3, 9, 0.7)
    jy = -abs(math.sin(t * 7)) * 10 if t > 2.2 else 0
    hands = (0, -440)
    kid(ctx, LX, SEAT + jy, LS, t, "smile" if t < 1.9 else "shock", hands)
    hx, hy = kid_pt(LX, SEAT + jy, LS, t, 0, -440)
    basket(ctx, hx, hy - 10, 0.8, 0.08 * math.sin(t * 5))
    if t > 2.2: sweat(ctx, LX, SEAT - 360, t)
    wren_tea(ctx, t, sip=True)
    bubble_ml(ctx, 330, 790, ["They brought", "a LADDER?!"], 48, ramp(t, 2.6, 2.8), (LX - 60, 960))
    header(ctx, ease(t / 0.2), "PLAN B: HIGH GROUND", "Up on the bench.", "Ants can climb.", 1.2, t, main_size=56)
    meter(ctx, "ANTS ON THE BENCH", "{:,}".format(int(lerp(0, 2850, ramp(t, 0.6, 3.6))))); wm(ctx)

def s3(ctx, t, d):
    park(ctx, t); picnic_items(ctx, t)
    plate(ctx, 560, 1790)
    pa = ramp(t, 0.15, 0.45)
    ants_picnic(ctx, t, pa)
    if 0.35 < t < 0.75: burst(ctx, 930, 1820, 1 - (t - 0.35) / 0.4, 150)
    left = max(0, 16 - int(max(0, t - 0.6) * 8))
    cluster(ctx, 560, 1785, left, t, 100, 14, 5, 0.75)
    p1 = [(560, 1800), (720, 1880), (890, 1840)]
    p2 = [(-40, 1850), (300, 1900), (720, 1905), (890, 1850)]
    a1 = column(ctx, p1, t, 260, 42, 16, 0.6, 0.8)
    a2 = column(ctx, p2, t, 330, 46, 30, 0.7, 0.8)
    cluster(ctx, 935, 1835, min(a1 + a2, 22), t, 80, 22, 11, 0.7)
    kid(ctx, LX, GY, LS, t, "shock" if t < 2.4 else "flat", (40, -190))
    hand = (150, -260)
    wren_tea(ctx, t, hand, sip=t > 2.4)
    bubble_ml(ctx, 640, 870, ["I booked them", "their own table."], 44, ramp(t, 0.6, 0.8) * (1 - ramp(t, 2.3, 2.45)), (WX - 40, 1060))
    bubble_ml(ctx, 420, 880, ["You CATERED", "for the ants?"], 46, ramp(t, 2.5, 2.7), (LX, 1330))
    header(ctx, ease(t / 0.2), "WREN'S MOVE", "One sugar cube, 3 metres away.", "Their own picnic.", 0.6, t, main_size=52)
    meter(ctx, "ANTS ON OUR BLANKET", "{:,}".format(int(lerp(4000, 0, ramp(t, 0.6, 3.2))))); wm(ctx)

def s4(ctx, t, d):
    mv.vgrad(ctx, '#fff3e0', '#ffd6a5')
    pop = ease(t / 0.4)
    wren(ctx, 540, 1640, 1.0 * (0.92 + 0.08 * pop), t, "wave")
    basket(ctx, 190, 1500 + 8 * math.sin(t * 2.5), 1.0, 0.12 * math.sin(t * 2))
    ctx.save(); ctx.translate(-40, -250); ants_picnic(ctx, t, 1.0); cluster(ctx, 945, 1835, 12, t, 70, 18, 4, 0.7); ctx.restore()
    a = ease(t / 0.3)
    ctext(ctx, "Wren: “Everyone loves a picnic.”", 205 - (1 - a) * 20, 58, hexc('#22223b', a), maxw=1000)
    ctext(ctx, "Leo: “They left a 5-star review.”", 290, 58, hexc(RED, ease((t - 0.5) / 0.3)), maxw=1000)
    a2 = ease((t - 1.0) / 0.3)
    mv.font(ctx, 54); s_ = "@wrentrips"; e = ctx.text_extents(s_)
    rrect(ctx, (W - e.x_advance) / 2 - 40, 400, e.x_advance + 80, 100, 50); ctx.set_source_rgba(*hexc(RED, a2)); ctx.fill()
    ctx.move_to((W - e.x_advance) / 2, 468); ctx.set_source_rgba(1, 1, 1, a2); ctx.show_text(s_)
    ctext(ctx, "Follow for more Leo & Wren", 560, 44, hexc('#5c2a1e', ease((t - 1.4) / 0.3)), bold=False)
    ctext(ctx, "Tag the friend who always attracts ants", 625, 38, hexc('#5c2a1e', ease((t - 1.8) / 0.3)), bold=False, maxw=1000)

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
        picks = [(s0, 0.0), (s0, 1.5), (s0, 3.2), (s1, 0.45), (s1, 2.4), (s1, 3.6), (s2, 0.5), (s2, 2.2), (s2, 3.6), (s3, 0.5), (s3, 1.8), (s3, 3.6), (s4, 0.1), (s4, 2.6)]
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

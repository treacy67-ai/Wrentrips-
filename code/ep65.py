"""ep65 - New Year's Eve fireworks on the harbour foreshore: Leo: 'I'll film the WHOLE thing.' Phone storage: 99% full. Plan A: film the countdown: 10... 9... 8... and at midnight, as the first firework bursts, 'Storage Full.' Plan B: delete stuff: 187 koala photos, 214 gallery photos, storage freed... and the battery hits 1%, then dies while the finale goes off right over his head. Plan C, Wren's way: 'Phone down, chin up, love.' She hands him a cuppa, he looks up: the whole sky explodes. 'WOW.' ... 'Did anyone FILM that?!'"""
import cairo, math, random, subprocess, os, sys
import make_video as mv
from make_video import W, H, hexc, circle, rrect, ctext, ease, wren
import ep4 as e4
from ep5 import kid
from ep7 import header
from ep9 import bubble_ml, burst

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep65"))
os.makedirs(OUT, exist_ok=True)
RED = '#e63946'; YEL = '#ffd166'; NAVY = '#22223b'; GREEN = '#06d6a0'; BLUE = '#3a86ff'
FW = ['#ff4d6d', '#ffd166', '#4cc9f0', '#06d6a0', '#f72585', '#b388ff', '#ff9f1c', '#ffffff']
def clamp01(x): return max(0.0, min(1.0, x))
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return ease(clamp01((t - a) / (b - a)))
def pop(t, t0, t1): return ramp(t, t0, t0 + 0.15) * (1 - ramp(t, t1 - 0.12, t1))
HZ = 1250                    # skyline base / water line
SHORE = 1500                 # grass edge
GY = 1720
LX, LS = 320, 1.0            # Leo
WX, WS = 800, 0.95           # Wren

def meter(ctx, label, val, a=1.0, col=YEL):
    rrect(ctx, 90, 524, 900, 60, 30); ctx.set_source_rgba(*hexc('#10132b', 0.92 * a)); ctx.fill()
    mv.font(ctx, 26); ctx.move_to(122, 564); ctx.set_source_rgba(1, 1, 1, a); ctx.show_text(label)
    mv.font(ctx, 34); e = ctx.text_extents(val); ctx.move_to(960 - e.x_advance, 566); ctx.set_source_rgba(*hexc(col, a)); ctx.show_text(val)

def wm(ctx):                 # bottom-left on the grass, below everyone's feet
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

# ------------------------------------------------------------ fireworks
def firework(ctx, t, t0, x, y, col, r=170, n=26, life=1.8, seed=0):
    """rocket rises for 0.45 s before t0, bursts at (x, y) at t0"""
    if t < t0 - 0.45 or t > t0 + life: return
    if t < t0:
        k = (t - (t0 - 0.45)) / 0.45; ry = lerp(HZ - 20, y, ease(k))
        ctx.set_line_width(5); ctx.set_source_rgba(*hexc('#ffe8a3', 0.7)); ctx.move_to(x, ry); ctx.line_to(x + 4 * math.sin(k * 20), ry + 70); ctx.stroke()
        circle(ctx, x, ry, 7, hexc('#fff6d5')); return
    dt = t - t0; a = clamp01(1 - dt / life)
    if dt < 0.25: circle(ctx, x, y, 60 * (1 - dt / 0.25) + 10, hexc('#ffffff', 0.6 * (1 - dt / 0.25)))
    rnd = random.Random(seed * 101 + int(x))
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        ang = 2 * math.pi * i / n + rnd.uniform(-0.08, 0.08); sp = r * rnd.uniform(0.85, 1.05)
        def pos(tt):
            d = sp * (1 - math.exp(-tt * 3.2)); return x + math.cos(ang) * d, y + math.sin(ang) * d + 55 * tt * tt
        px, py = pos(dt); qx, qy = pos(max(0, dt - 0.18))
        ctx.set_line_width(6); ctx.set_source_rgba(*hexc(col, 0.55 * a)); ctx.move_to(qx, qy); ctx.line_to(px, py); ctx.stroke()
        tw = 0.6 + 0.4 * math.sin(t * 40 + i)
        circle(ctx, px, py, 6.5, hexc(col, a * tw)); circle(ctx, px, py, 3, (1, 1, 1, a * tw))

def fw_reflect(ctx, t, shows):
    for (t0, x, y, col, r) in shows:
        dt = t - t0
        if 0 <= dt < 1.6:
            a = 0.45 * (1 - dt / 1.6)
            for k in range(6):
                yy = HZ + 24 + k * 36; w = r * (0.7 - 0.08 * k) + 10 * math.sin(t * 8 + k)
                ctx.set_line_width(8); ctx.set_source_rgba(*hexc(col, a * (1 - k / 7))); ctx.move_to(x - w / 2, yy); ctx.line_to(x + w / 2, yy); ctx.stroke()

def fireworks(ctx, t, shows, seed=0):
    for i, (t0, x, y, col, r) in enumerate(shows): firework(ctx, t, t0, x, y, col, r, seed=seed + i)

# ------------------------------------------------------------ the harbour at night
_r = random.Random(65)
STARS = [(_r.uniform(0, W), _r.uniform(600, 1150), _r.uniform(1.5, 3.5), _r.uniform(0, 6)) for _ in range(70)]
TOWERS = []
_x = -20
while _x < W + 40:
    w_ = _r.randint(60, 130); h_ = _r.randint(90, 330); TOWERS.append((_x, w_, h_)); _x += w_ + _r.randint(-10, 8)
WIN = [(_r.random(), _r.random(), _r.random()) for _ in range(400)]

def night(ctx, t, glow=0.0):
    g = cairo.LinearGradient(0, 0, 0, HZ); g.add_color_stop_rgb(0, *hexc('#070a24')[:3]); g.add_color_stop_rgb(0.6, *hexc('#1b1b4d')[:3]); g.add_color_stop_rgb(1, *hexc('#3b2a6b')[:3])
    ctx.rectangle(0, 0, W, HZ); ctx.set_source(g); ctx.fill()
    if glow > 0: ctx.rectangle(0, 0, W, HZ); ctx.set_source_rgba(*hexc('#ff7bd0', 0.12 * glow)); ctx.fill()
    for sx, sy, sr, ph in STARS: circle(ctx, sx, sy, sr, (1, 1, 1, 0.35 + 0.35 * math.sin(t * 2 + ph)))
    circle(ctx, 900, 700, 46, hexc('#fff3c4')); circle(ctx, 920, 690, 42, hexc('#1b1b4d'))      # crescent moon
    # skyline
    wi = 0
    for x0, w_, h_ in TOWERS:
        ctx.rectangle(x0, HZ - h_, w_, h_); ctx.set_source_rgba(*hexc('#14123a')); ctx.fill()
        for wy in range(int(HZ - h_ + 18), HZ - 14, 30):
            for wx in range(int(x0 + 12), int(x0 + w_ - 16), 24):
                p, q, ph = WIN[wi % len(WIN)]; wi += 1
                if p < 0.42: ctx.rectangle(wx, wy, 10, 14); ctx.set_source_rgba(*hexc('#ffd98a', 0.45 + 0.3 * q)); ctx.fill()
    # a generic steel arch bridge on the left
    ctx.set_line_width(16); ctx.set_source_rgba(*hexc('#2a2752'))
    ctx.move_to(-60, HZ - 60); ctx.curve_to(80, HZ - 330, 420, HZ - 330, 560, HZ - 60); ctx.stroke()
    ctx.set_line_width(8); ctx.move_to(-60, HZ - 40); ctx.curve_to(80, HZ - 270, 420, HZ - 270, 560, HZ - 40); ctx.stroke()
    ctx.rectangle(-60, HZ - 70, 640, 18); ctx.fill()
    ctx.set_line_width(4)
    for k in range(1, 12):
        xx = -60 + k * 52; u = (xx + 60) / 620.0; yy = HZ - 60 - 4 * 0.75 * 270 * u * (1 - u)
        ctx.move_to(xx, yy); ctx.line_to(xx, HZ - 60); ctx.stroke()
    for k in range(9): circle(ctx, -40 + k * 72, HZ - 62, 4, hexc('#ffd98a', 0.8))
    # water
    g = cairo.LinearGradient(0, HZ, 0, SHORE); g.add_color_stop_rgb(0, *hexc('#1d2a5e')[:3]); g.add_color_stop_rgb(1, *hexc('#0b1230')[:3])
    ctx.rectangle(0, HZ, W, SHORE - HZ); ctx.set_source(g); ctx.fill()
    ctx.set_line_width(3); ctx.set_source_rgba(1, 0.85, 0.55, 0.25)
    for k in range(10):
        y = HZ + 14 + k * 24; x0 = (k * 211 + t * 30 * (1 if k % 2 else -1)) % (W + 200) - 100
        ctx.move_to(x0, y); ctx.line_to(x0 + 60 + k * 5, y); ctx.stroke()

def shore(ctx, t, blanket=True):
    ctx.move_to(0, SHORE)
    for k in range(13): ctx.line_to(k * 90, SHORE - 8 * math.sin(k * 1.7))
    ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path(); ctx.set_source_rgba(*hexc('#1f3b2c')); ctx.fill()
    ctx.rectangle(0, SHORE - 4, W, 18); ctx.set_source_rgba(*hexc('#6b6e80')); ctx.fill()       # sea wall
    for k in range(12): ctx.rectangle(k * 96 + 40, SHORE - 4, 4, 18); ctx.set_source_rgba(*hexc('#4b4e60')); ctx.fill()
    if blanket:
        ctx.save(); ctx.translate(840, 1745); ctx.scale(1, 0.3)
        rrect(ctx, -260, -150, 520, 300, 40); ctx.set_source_rgba(*hexc('#e63946')); ctx.fill()
        for k in range(5): ctx.rectangle(-260 + k * 110, -150, 54, 300); ctx.set_source_rgba(1, 1, 1, 0.25); ctx.fill()
        ctx.restore()
        thermos(ctx, 1010, 1740)

def thermos(ctx, x, y, s=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -26, -130, 52, 130, 16); ctx.set_source_rgba(*hexc('#2a9d8f')); ctx.fill()
    rrect(ctx, -30, -150, 60, 30, 10); ctx.set_source_rgba(*hexc('#1f7a70')); ctx.fill()
    ctx.rectangle(-26, -90, 52, 10); ctx.set_source_rgba(1, 1, 1, 0.5); ctx.fill()
    ctx.restore()

def teacup(ctx, x, y, s=1.0, steam=True):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -26, -44, 52, 44, 10); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill(); e4.ell(ctx, 0, 4, 44, 8, (1, 1, 1, 1))
    ctx.set_line_width(6); ctx.set_source_rgba(1, 1, 1, 1); ctx.arc(30, -24, 12, -1.4, 1.4); ctx.stroke()
    e4.ell(ctx, 0, -42, 22, 5, hexc('#b5733b'))
    if steam:
        for k in range(2):
            ctx.set_line_width(4); ctx.set_source_rgba(1, 1, 1, 0.6); ctx.move_to(-8 + 16 * k, -56); ctx.curve_to(-18 + 16 * k, -76, 2 + 16 * k, -86, -8 + 16 * k, -104); ctx.stroke()
    ctx.restore()

def phone(ctx, x, y, s=1.0, screen='#7fb7ff', dead=False):
    """small phone in world coords, (x, y) = bottom centre"""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -40, -130, 80, 130, 14); ctx.set_source_rgba(*hexc('#111320')); ctx.fill()
    rrect(ctx, -33, -122, 66, 114, 9); ctx.set_source_rgba(*hexc('#05060c' if dead else screen)); ctx.fill()
    if not dead: circle(ctx, -18, -108, 6, hexc(RED))
    ctx.restore()

def leo(ctx, t, mood, hands, ph=None, x=LX, gy=GY, dead=False):
    kid(ctx, x, gy, LS, t, mood, hands)
    if ph:
        bob = math.sin(t * 2 * math.pi * 1.6) * 3
        low = hands[1] > -300
        phone(ctx, x + LS * hands[0], gy + LS * (hands[1] + bob) + (75 if low else 30), 0.85 if low else 1.0, dead=dead)

# ------------------------------------------------------------ scenes
S0FW = [(0.6, 640, 820, FW[1], 120), (1.5, 980, 760, FW[2], 110), (2.6, 560, 700, FW[0], 130), (3.3, 900, 900, FW[3], 100)]
def s0(ctx, t, d):
    night(ctx, t); fireworks(ctx, t, S0FW); fw_reflect(ctx, t, S0FW); shore(ctx, t)
    up = 0.25 < t < 1.9 or t > 2.0
    leo(ctx, t, "smug" if t > 2.0 else "smile", (40, -440) if up else (0, -180), ph=True)
    wren(ctx, WX, GY, WS, t, "point", expr="happy", hand=(150, -330))
    teacup(ctx, WX + 150 * WS + 4, GY - 330 * WS + 6)
    bubble_ml(ctx, 640, 900, ["Why not just", "watch it, love?"], 40, pop(t, 0.5, 1.9), (WX - 40, GY - 690 * WS))
    bubble_ml(ctx, 330, 960, ["I'm filming", "ALL of it!"], 44, ramp(t, 2.0, 2.2), (LX - 60, GY - 580))
    header(ctx, ease(t / 0.2 + 1), "NEW YEAR'S EVE FIREWORKS", "Leo: “I'll film the WHOLE thing.”", "Wren brought a thermos.", -0.3, t, main_size=50)
    meter(ctx, "LEO'S PHONE STORAGE", "99% FULL", col=RED); wm(ctx)

# phone POV
SCR = (170, 640, 910, 1640)                  # screen rect x0, y0, x1, y1
S1FW = [(3.35, 540, 980, FW[0], 230), (3.55, 340, 860, FW[1], 160), (3.7, 760, 900, FW[2], 170), (3.95, 560, 780, FW[4], 150)]
CD0, CDS = 0.35, 0.3                         # countdown start / step
def s1(ctx, t, d):
    night(ctx, t); ctx.rectangle(0, 0, W, H); ctx.set_source_rgba(0, 0, 0, 0.55); ctx.paint()
    x0, y0, x1, y1 = SCR
    # phone body
    rrect(ctx, x0 - 34, y0 - 40, (x1 - x0) + 68, (y1 - y0) + 80, 70); ctx.set_source_rgba(*hexc('#111320')); ctx.fill()
    ctx.save(); rrect(ctx, x0, y0, x1 - x0, y1 - y0, 46); ctx.clip()
    ctx.save(); ctx.translate(540, 1140); ctx.scale(1.15, 1.15); ctx.translate(-540, -1060)
    night(ctx, t, glow=ramp(t, 3.35, 3.6)); fireworks(ctx, t, S1FW, seed=10); fw_reflect(ctx, t, S1FW)
    ctx.restore()
    # crowd heads at the bottom of the shot
    for k in range(9): circle(ctx, x0 + 20 + k * 92, y1 - 10 + 12 * (k % 2), 62, hexc('#0b0d1e'))
    # camera UI
    rec = t > 0.25
    if rec:
        circle(ctx, x0 + 60, y0 + 62, 14, hexc(RED, 0.6 + 0.4 * math.sin(t * 8)))
        txt(ctx, "REC  00:0%d" % min(9, int((t - 0.25) * 1.0 / 0.45)), x0 + 84, y0 + 74, 30, (1, 1, 1, 0.95), center=False)
    k = int((t - CD0) / CDS)
    if 0 <= k < 10 and t < 3.35:
        fr = ((t - CD0) / CDS) % 1
        txt(ctx, "%d" % (10 - k), 540, 1120, int(240 + 60 * (1 - fr)), (1, 1, 1, 0.95 - 0.4 * fr))
    if t > 3.35 and t < 3.5: txt(ctx, "HAPPY NEW YEAR!", 540, 1200, 64, hexc(YEL))
    ctx.restore()
    rrect(ctx, 470, y0 - 26, 140, 20, 10); ctx.set_source_rgba(*hexc('#05060c')); ctx.fill()        # speaker notch
    # Storage Full dialog
    da = ramp(t, 3.45, 3.6)
    if da > 0:
        ctx.save(); ctx.translate(540, 1150); ctx.scale(0.85 + 0.15 * da, 0.85 + 0.15 * da)
        rrect(ctx, -320, -170, 640, 340, 40); ctx.set_source_rgba(0.97, 0.97, 0.98, 0.97 * da); ctx.fill()
        txt(ctx, "Storage Full", 0, -70, 54, hexc(NAVY, da))
        txt(ctx, "Video can't be recorded.", 0, -8, 32, hexc('#555a6e', da), bold=False)
        ctx.rectangle(-320, 56, 640, 3); ctx.set_source_rgba(0, 0, 0, 0.12 * da); ctx.fill()
        txt(ctx, "OK", 0, 132, 44, hexc(BLUE, da))
        ctx.restore()
    # Leo's thumbs on the sides
    for sx in (x0 - 40, x1 + 40):
        e4.ell(ctx, sx, 1500, 32, 78, hexc('#c68642'))
    sfx(ctx, "NOOO!", 540, 1780, ramp(t, 3.75, 3.9), RED, 70, -0.06)
    header(ctx, ease(t / 0.2), "11:59 PM. PLAN A: FILM IT", "10... 9... 8... REC.", "“Storage Full.”", 3.45, t, main_size=56)
    meter(ctx, "FIREWORKS FILMED", "0", col=RED); wm(ctx)

S2FW = [(1.2, 200, 760, FW[3], 150), (1.7, 900, 720, FW[4], 160), (2.3, 560, 1040, FW[1], 200), (2.8, 160, 1020, FW[5], 150),
        (3.0, 930, 1000, FW[0], 170), (3.4, 560, 760, FW[7], 220), (3.7, 300, 880, FW[6], 160), (3.9, 820, 860, FW[2], 170)]
DEL = [("Delete 187 koala photos?", 0.25, 0.95), ("Delete 214 gallery selfies?", 1.0, 1.7)]
DIE = 3.0
def card(ctx, t):
    """big phone-UI card floating above Leo (what he's staring at)"""
    a = ramp(t, 0.1, 0.3)
    if a <= 0: return
    cx0, cy0, cw, ch = 150, 640, 780, 300
    dead = t > DIE
    rrect(ctx, cx0, cy0, cw, ch, 36); ctx.set_source_rgba(*(hexc('#05060c', 0.97 * a) if dead else (0.97, 0.97, 0.98, 0.96 * a))); ctx.fill()
    ctx.set_line_width(8); rrect(ctx, cx0, cy0, cw, ch, 36); ctx.set_source_rgba(*hexc('#111320', a)); ctx.stroke()
    if dead:
        txt(ctx, "( phone died )", 540, cy0 + 170, 36, (1, 1, 1, 0.35)); return
    if t < 1.75:
        lab, a0, a1 = DEL[0] if t < 1.0 else DEL[1]
        txt(ctx, lab, 540, cy0 + 90, 40, hexc(NAVY))
        pr = clamp01((t - a0) / (a1 - a0 - 0.15))
        rrect(ctx, 220, cy0 + 150, 640, 30, 15); ctx.set_source_rgba(0, 0, 0, 0.1); ctx.fill()
        rrect(ctx, 220, cy0 + 150, max(30, 640 * pr), 30, 15); ctx.set_source_rgba(*hexc(RED)); ctx.fill()
        txt(ctx, "Deleting... %d%%" % int(100 * pr), 540, cy0 + 250, 32, hexc('#555a6e'), bold=False)
    elif t < 2.45:
        txt(ctx, "Storage: OK!", 540, cy0 + 130, 54, hexc(GREEN)); txt(ctx, "Ready to record.", 540, cy0 + 210, 34, hexc('#555a6e'), bold=False)
    else:
        bl = 1 if int(t * 6) % 2 else 0.4
        rrect(ctx, 400, cy0 + 70, 240, 110, 18); ctx.set_line_width(8); ctx.set_source_rgba(*hexc(NAVY)); ctx.stroke()
        rrect(ctx, 640, cy0 + 105, 20, 40, 6); ctx.set_source_rgba(*hexc(NAVY)); ctx.fill()
        rrect(ctx, 412, cy0 + 82, 14, 86, 6); ctx.set_source_rgba(*hexc(RED, bl)); ctx.fill()
        txt(ctx, "Battery 1%", 540, cy0 + 255, 46, hexc(RED))

def s2(ctx, t, d):
    night(ctx, t); fireworks(ctx, t, S2FW, seed=20); fw_reflect(ctx, t, S2FW); shore(ctx, t)
    dead = t > DIE
    mood = "smile" if 1.75 < t < 2.45 else "flat"
    leo(ctx, t, mood, (10, -180), ph=True, dead=dead)
    up = 1.0 < t < 3.6
    wren(ctx, WX, GY, WS, t, "point", expr="happy" if not up else "shock", hand=(150, -650) if up else (150, -330))
    if not up: teacup(ctx, WX + 150 * WS + 4, GY - 330 * WS + 6)
    card(ctx, t)
    bubble_ml(ctx, 760, 1040, ["Leo! Look UP!"], 40, pop(t, 1.3, 2.9), (WX - 50, GY - 690 * WS))
    sfx(ctx, "BEEP.", 540, 1060, pop(t, DIE - 0.05, DIE + 0.6), NAVY, 56, 0.06)
    bubble_ml(ctx, 360, 1110, ["...it's dead."], 42, ramp(t, 3.5, 3.65), (LX - 40, GY - 390))
    header(ctx, ease(t / 0.2), "PLAN B: DELETE STUFF", "Bye-bye, 187 koala photos.", "Then: 1% battery.", 2.45, t, main_size=54)
    if t < 2.45: meter(ctx, "STORAGE FREED", "%.1f GB" % (3.8 * ramp(t, 0.25, 1.6)), col=GREEN)
    else: meter(ctx, "LEO'S BATTERY", "1%" if not dead else "0%", col=RED)
    wm(ctx)

S3FW = [(0.3, 540, 820, FW[0], 200), (0.7, 220, 760, FW[1], 170), (0.9, 860, 740, FW[2], 180), (1.3, 400, 1000, FW[4], 190),
        (1.5, 720, 1020, FW[3], 190), (1.8, 540, 700, FW[7], 260), (2.1, 180, 940, FW[5], 160), (2.2, 900, 920, FW[6], 170),
        (2.5, 360, 760, FW[2], 190), (2.6, 720, 760, FW[0], 190), (2.9, 540, 960, FW[1], 240), (3.2, 260, 880, FW[3], 170), (3.3, 820, 880, FW[4], 170)]
def s3(ctx, t, d):
    night(ctx, t, glow=0.5 + 0.5 * math.sin(t * 5) ** 2); fireworks(ctx, t, S3FW, seed=30); fw_reflect(ctx, t, S3FW); shore(ctx, t)
    got = t > 0.9
    leo(ctx, t, "smile" if t < 2.6 else "flat", (0, -190) if got else (10, -180), ph=not got, dead=True)
    if got:
        teacup(ctx, LX, GY - 190 + 20, 0.9)
        phone(ctx, 200, GY + 4, 0.8, dead=True)                     # phone face-down on the grass
    hand = (lerp(150, 90, ramp(t, 0.4, 0.9)), -330) if t < 1.0 else (140, -640)
    wren(ctx, WX, GY, WS, t, "point", expr="happy", hand=hand)
    if t < 0.9: teacup(ctx, WX + hand[0] * WS + 4, GY + hand[1] * WS + 6)
    bubble_ml(ctx, 640, 960, ["Phone down.", "Chin up, love."], 40, pop(t, 0.3, 1.6), (WX - 40, GY - 690 * WS))
    bubble_ml(ctx, 330, 1060, ["WOW."], 54, pop(t, 1.7, 2.6), (LX - 30, GY - 400))
    bubble_ml(ctx, 400, 1050, ["Did anyone", "FILM that?!"], 46, ramp(t, 2.7, 2.85), (LX - 30, GY - 400))
    header(ctx, ease(t / 0.2), "PLAN C: WREN'S WAY", "No screen. Just sky.", "And a cuppa.", 0.9, t, main_size=56)
    meter(ctx, "FIREWORKS LEO ACTUALLY SAW", "%d" % int(lerp(0, 312, ramp(t, 0.3, 3.3))), col=GREEN); wm(ctx)

def spark(ctx, x, y, s, col, t, ph=0.0):
    k = (t * 0.8 + ph) % 1
    for i in range(10):
        a = i * math.pi / 5; r = s * (0.4 + 0.6 * ease(k))
        circle(ctx, x + math.cos(a) * r, y + math.sin(a) * r + 30 * k * k, 7, hexc(col, 1 - k))

def s4(ctx, t, d):
    mv.vgrad(ctx, '#fff3e0', '#ffd6a5')
    pp = ease(t / 0.4)
    spark(ctx, 210, 1060, 90, '#f72585', t); spark(ctx, 880, 980, 110, '#3a86ff', t, 0.45); spark(ctx, 860, 1300, 70, '#ff9f1c', t, 0.75)
    wren(ctx, 540, 1640, 1.0 * (0.92 + 0.08 * pp), t, "wave")
    teacup(ctx, 830, 1620, 1.4)
    phone(ctx, 220, 1640, 1.3, dead=True)
    a = ease(t / 0.3)
    ctext(ctx, "Wren: “I saved it all up here.”", 205 - (1 - a) * 20, 56, hexc('#22223b', a), maxw=1000)
    ctext(ctx, "Leo: “Great. Send it to me.”", 290, 56, hexc(RED, ease((t - 0.5) / 0.3)), maxw=1000)
    a2 = ease((t - 1.0) / 0.3)
    mv.font(ctx, 54); s_ = "@wrentrips"; e = ctx.text_extents(s_)
    rrect(ctx, (W - e.x_advance) / 2 - 40, 400, e.x_advance + 80, 100, 50); ctx.set_source_rgba(*hexc(RED, a2)); ctx.fill()
    ctx.move_to((W - e.x_advance) / 2, 468); ctx.set_source_rgba(1, 1, 1, a2); ctx.show_text(s_)
    ctext(ctx, "Follow for more Leo & Wren", 560, 44, hexc('#5c2a1e', ease((t - 1.4) / 0.3)), bold=False)
    ctext(ctx, "Tag the friend who films everything", 625, 38, hexc('#5c2a1e', ease((t - 1.8) / 0.3)), bold=False, maxw=1000)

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
        picks = [(s0, 0.0), (s0, 1.2), (s0, 3.2), (s1, 1.5), (s1, 3.4), (s1, 4.1), (s2, 0.6), (s2, 2.0), (s2, 2.7), (s2, 3.9), (s3, 1.0), (s3, 2.0), (s3, 3.5), (s4, 2.6)]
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

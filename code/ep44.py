"""ep44 - Cinema, the quiet scene: Leo opens ONE packet of chips. Slowly: every crinkle turns another head, 46 people glaring, 'SHHH!'. Plan B, rip it fast: the packet explodes, chips rain on the row in front and the usher's torch finds him. Wren waits for the on-screen explosion, KA-BOOM, and crunches a whole handful. Nobody hears a thing. 'Crunch on the boom, love.'"""
import cairo, math, random, subprocess, os, sys
import make_video as mv
from make_video import W, H, hexc, circle, rrect, ctext, ease, wren
import ep4 as e4
from ep5 import kid
from ep7 import wm, header
from ep9 import bubble_ml, burst

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep44"))
os.makedirs(OUT, exist_ok=True)
RED = '#e63946'; YEL = '#ffd166'; GREEN = '#8be9a8'
def clamp01(x): return max(0.0, min(1.0, x))
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return ease(clamp01((t - a) / (b - a)))
GY = 1700
LX, LS = 340, 0.95                               # Leo
WX, WS = 790, 0.92                               # Wren
SX0, SY0, SX1, SY1 = 90, 616, 990, 950            # cinema screen
HEADS = [60, 190, 320, 450, 600, 740, 880, 1020]  # row in front
HEAD_Y = 1000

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

# ------------------------------------------------------------ cinema
def screen(ctx, t, mode="quiet", boom=0.0):
    ctx.save(); rrect(ctx, SX0, SY0, SX1 - SX0, SY1 - SY0, 10); ctx.clip()
    g = cairo.LinearGradient(0, SY0, 0, SY1); g.add_color_stop_rgb(0, *hexc('#1d2b5a')[:3]); g.add_color_stop_rgb(1, *hexc('#3b4f8a')[:3]); ctx.set_source(g); ctx.paint()
    circle(ctx, 800, 720, 54, hexc('#fff6d5')); circle(ctx, 822, 708, 50, hexc('#2a3a6e', 0.0))
    for i in range(14):
        rnd = random.Random(i); sx, sy = rnd.uniform(110, 970), rnd.uniform(630, 820)
        circle(ctx, sx, sy, 3, (1, 1, 1, 0.5 + 0.5 * math.sin(t * 3 + i)))
    # hills + lake
    ctx.move_to(SX0, 870); ctx.curve_to(300, 800, 500, 830, 640, 860); ctx.curve_to(780, 820, 900, 830, SX1, 850); ctx.line_to(SX1, SY1); ctx.line_to(SX0, SY1); ctx.close_path()
    ctx.set_source_rgba(*hexc('#14203f')); ctx.fill()
    ctx.rectangle(SX0, 890, SX1 - SX0, 60); ctx.set_source_rgba(*hexc('#24356a')); ctx.fill()
    for k in range(4): ctx.rectangle(760 + k * 8 - 20, 900 + k * 12, 80 - k * 14, 4); ctx.set_source_rgba(1, 1, 0.85, 0.5); ctx.fill()
    if mode == "quiet":
        txt(ctx, "[ silence ]", 540, 880, 30, (1, 1, 1, 0.9), bold=False)
    elif mode == "tense":
        txt(ctx, "[ tense silence ]", 540, 880, 30, (1, 1, 1, 0.9), bold=False)
    if boom > 0:
        ctx.set_source_rgba(*hexc('#ff8c42', 0.85 * boom)); ctx.paint()
        cx, cy = 540, 820
        for r, c in ((360, '#ffd166'), (250, '#ff6b35'), (150, '#fff3b0')):
            rr = r * (0.6 + 0.4 * boom) * (1 + 0.04 * math.sin(t * 30))
            ctx.move_to(cx + rr, cy)
            for k in range(1, 25):
                a = k * math.pi / 12; q = rr if k % 2 == 0 else rr * 0.72
                ctx.line_to(cx + q * math.cos(a), cy + q * math.sin(a))
            ctx.close_path(); ctx.set_source_rgba(*hexc(c, boom)); ctx.fill()
    ctx.restore()
    if boom > 0:
        ctx.save(); ctx.translate(540, 830); ctx.rotate(-0.06); ctx.scale(0.8 + 0.25 * boom, 0.8 + 0.25 * boom)
        mv.font(ctx, 110); e = ctx.text_extents("KA-BOOM!")
        ctx.move_to(-e.x_advance / 2, 38); ctx.text_path("KA-BOOM!"); ctx.set_line_width(14); ctx.set_source_rgba(*hexc('#22223b', boom)); ctx.stroke_preserve()
        ctx.set_source_rgba(*hexc('#e63946', boom)); ctx.fill(); ctx.restore()

def head(ctx, x, turn, t, i):
    """A person in the row in front. turn 0 = back of head, 1 = glaring at Leo."""
    y = HEAD_Y + 4 * math.sin(i * 1.7)
    circle(ctx, x, y, 44, hexc('#0e0a1e'))
    if turn > 0:
        circle(ctx, x, y, 44, hexc('#4a3d6e', turn))
        for ex in (-15, 15):
            circle(ctx, x + ex, y - 4, 9, (1, 1, 1, turn)); circle(ctx, x + ex + (-3 if x > LX else 3), y - 3, 4, hexc('#10132b', turn))
            ctx.set_line_width(5); ctx.set_source_rgba(1, 1, 1, turn)
            ctx.move_to(x + ex - 11, y - 22 + (4 if ex < 0 else -4) * -1); ctx.line_to(x + ex + 11, y - 22 + (-4 if ex < 0 else 4) * -1); ctx.stroke()
        rrect(ctx, x - 9, y + 16, 18, 10, 5); ctx.set_source_rgba(*hexc('#10132b', turn)); ctx.fill()

def cinema(ctx, t, mode="quiet", boom=0.0, turns=None):
    mv.vgrad(ctx, '#211a3d', '#120d24')
    # curtains
    for x0, sg in ((0, 1), (W, -1)):
        for k in range(4):
            ctx.rectangle(x0 + sg * (k * 22) - (22 if sg < 0 else 0), 580, 22, 420); ctx.set_source_rgba(*hexc('#7a1424' if k % 2 else '#9b1b30')); ctx.fill()
    rrect(ctx, SX0 - 14, SY0 - 14, SX1 - SX0 + 28, SY1 - SY0 + 28, 16); ctx.set_source_rgba(*hexc('#05040b')); ctx.fill()
    screen(ctx, t, mode, boom)
    # projector light glow on the room
    if boom > 0: ctx.rectangle(0, 960, W, H - 960); ctx.set_source_rgba(*hexc('#ff8c42', 0.22 * boom)); ctx.fill()
    # row in front: seat backs + heads
    for i, x in enumerate(HEADS):
        head(ctx, x, (turns or [0] * 8)[i], t, i)
    for i, x in enumerate(HEADS):
        rrect(ctx, x - 62, HEAD_Y + 36, 124, 110, 22); ctx.set_source_rgba(*hexc('#8b1e2f')); ctx.fill()
        rrect(ctx, x - 62, HEAD_Y + 36, 124, 18, 9); ctx.set_source_rgba(*hexc('#a6283c')); ctx.fill()
    # our row: seat backs behind Leo and Wren
    for x in (LX - 330, LX, 565, WX, WX + 250):
        rrect(ctx, x - 120, 1250, 240, 420, 50); ctx.set_source_rgba(*hexc('#a6283c')); ctx.fill()
        rrect(ctx, x - 100, 1270, 200, 380, 40); ctx.set_source_rgba(*hexc('#c0354b')); ctx.fill()

def front_row(ctx, boom=0.0):
    ctx.rectangle(0, 1640, W, H - 1640); ctx.set_source_rgba(*hexc('#2a1530')); ctx.fill()
    for x in range(-60, W + 120, 250):
        rrect(ctx, x, 1620, 230, 320, 40); ctx.set_source_rgba(*hexc('#6d1726')); ctx.fill()
        rrect(ctx, x, 1620, 230, 22, 11); ctx.set_source_rgba(*hexc('#8b1e2f')); ctx.fill()
    if boom > 0: ctx.rectangle(0, 1620, W, H - 1620); ctx.set_source_rgba(*hexc('#ff8c42', 0.18 * boom)); ctx.fill()

# ------------------------------------------------------------ props
def packet(ctx, x, y, s=1.0, ang=0.0, open_=0.0, crinkle=0.0, t=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang + crinkle * 0.08 * math.sin(t * 40)); ctx.scale(s, s)
    ctx.move_to(-52, -70)
    for k in range(9): ctx.line_to(-52 + k * 13, -70 - (8 if k % 2 else 0) - 30 * open_ * (1 if k > 4 else 0))
    ctx.line_to(52, 70)
    for k in range(9): ctx.line_to(52 - k * 13, 70 + (8 if k % 2 else 0))
    ctx.close_path(); ctx.set_source_rgba(*hexc('#ffd60a')); ctx.fill()
    ctx.rectangle(-52, -30, 104, 46); ctx.set_source_rgba(*hexc(RED)); ctx.fill()
    txt(ctx, "CHIPS", 0, 2, 24, (1, 1, 1, 1))
    e4.ell(ctx, 0, 42, 22, 14, hexc('#e9a23b'))
    if crinkle > 0:
        ctx.set_line_width(3); ctx.set_source_rgba(1, 1, 1, 0.8 * crinkle)
        for k in range(3):
            a = t * 9 + k * 2.1; ctx.move_to(-40 + 30 * k, -50); ctx.line_to(-30 + 30 * k + 8 * math.sin(a), -40); ctx.line_to(-38 + 30 * k, -28); ctx.stroke()
    ctx.restore()

def chip(ctx, x, y, ang, s=1.0, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); e4.ell(ctx, 0, 0, 18 * s, 11 * s, hexc('#f4c25b', a)); e4.ell(ctx, -4 * s, -2 * s, 8 * s, 4 * s, hexc('#ffe39a', a)); ctx.restore()

def sweat(ctx, x, y, t, a=1.0):
    for k in range(2):
        ph = (t * 1.5 + k * 0.5) % 1
        ctx.save(); ctx.translate(x + k * 120 - 60, y + ph * 70); ctx.scale(8, 12); circle(ctx, 0, 0, 1, hexc('#5ec8ff', a * (1 - ph))); ctx.restore()

def kid_pt(t, lx, ly): return LX + lx * LS, GY + (ly + math.sin(t * 2 * math.pi * 1.6) * 3) * LS
def wren_pt(t, lx, ly): return WX + lx * WS, GY + (ly + math.sin(t * 2 * math.pi * 1.1) * 5) * WS

def wren_snack(ctx, t, open_=0.0, crunch=0.0, expr="happy"):
    hand = (150, -250)
    wren(ctx, WX, GY, WS, t, "point", expr=expr, hand=hand)
    hx, hy = wren_pt(t, *hand)
    packet(ctx, hx + 10, hy - 50, 0.85, 0.12, open_)

# ------------------------------------------------------------ scenes
def s0(ctx, t, d):
    cinema(ctx, t)
    c = ramp(t, 2.4, 2.55) * (1 - ramp(t, 3.3, 3.6))
    kid(ctx, LX, GY, LS, t, "smug" if t < 2.4 else "shock", (130, -215))
    hx, hy = kid_pt(t, 110, -215)
    packet(ctx, hx, hy - 50, 1.0, -0.1, 0, c, t)
    wren_snack(ctx, t)
    front_row(ctx)
    sfx(ctx, "CRINKLE!", hx + 20, hy - 190, c, RED, 46, -0.12)
    bubble_ml(ctx, 330, 1180, ["Nobody will", "notice."], 44, ramp(t, 1.2, 1.4) * (1 - ramp(t, 2.3, 2.45)), (LX, 1345))
    header(ctx, ease(t / 0.2 + 1), "CINEMA SNACKS", "Leo opens ONE packet of chips.", "During the quiet scene.", -0.3, t, main_size=50)
    meter(ctx, "CINEMA VOLUME", "%d dB" % (12 + int(86 * c)), col=RED if c > 0.5 else YEL); wm(ctx)

def s1(ctx, t, d):
    turns = [ramp(t, 0.4 + 0.33 * k, 0.6 + 0.33 * k) for k in (3, 2, 4, 1, 5, 0, 6, 7)]
    cinema(ctx, t, turns=turns)
    tug = [0.4, 1.2, 2.0, 2.8]
    c = max([clamp01(1 - abs(t - (a + 0.25)) / 0.3) for a in tug])
    kid(ctx, LX, GY, LS, t, "flat" if t < 2.0 else "shock", (130, -215))
    hx, hy = kid_pt(t, 110, -215)
    packet(ctx, hx, hy - 50, 1.0, -0.1, 0.08 * ramp(t, 0.4, 3.2), c, t)
    if t > 2.2: sweat(ctx, LX, 1300, t)
    wren_snack(ctx, t)
    front_row(ctx)
    for k, a in enumerate(tug):
        sfx(ctx, "crinkle", hx + [-10, 40, 0, 50][k], hy - 170 - 40 * (t - a), ramp(t, a, a + 0.15) * (1 - ramp(t, a + 0.5, a + 0.7)), RED, 34, [-0.15, 0.12, -0.05, 0.1][k])
    for i, x in enumerate(HEADS):
        if turns[i] > 0.9 and i in (1, 3, 5, 7):
            sfx(ctx, "SHHH!", x, HEAD_Y - 70, ramp(t, 0.6 + 0.33 * [3, 2, 4, 1, 5, 0, 6, 7][i], 0.8 + 0.33 * [3, 2, 4, 1, 5, 0, 6, 7][i]), '#22223b', 30, 0.1 if i % 2 else -0.1)
    bubble_ml(ctx, 330, 1180, ["It's LOUDER", "slowly!"], 46, ramp(t, 3.4, 3.6), (LX, 1345))
    header(ctx, ease(t / 0.2), "PLAN A: OPEN IT SLOWLY", "One millimetre per minute.", "Every crinkle turns a head.", 1.0, t, main_size=50)
    meter(ctx, "PEOPLE GLARING", "%d" % int(46 * ramp(t, 0.4, 3.2)), col=RED); wm(ctx)

rc = random.Random(44)
CHIPS = [(rc.uniform(-1, 1) * 520, rc.uniform(-1300, -600), rc.uniform(0, 6), rc.uniform(-8, 8)) for _ in range(30)]

def s2(ctx, t, d):
    turns = [1 - 0.3 * ramp(t, 0.0, 0.5)] * 8
    turns = [0.7 if t < 1.2 else 1.0] * 8
    cinema(ctx, t, turns=turns)
    pull = ramp(t, 0.4, 0.95)
    popped = t > 1.0
    hands = (130, -215 - 40 * pull) if not popped else (160, -260)
    kid(ctx, LX, GY, LS, t, "flat" if t < 1.0 else "shock", hands)
    hx, hy = kid_pt(t, *hands)
    if not popped:
        packet(ctx, hx, hy - 50, 1.0 + 0.12 * pull, -0.1, 0, pull, t)
    else:
        # two halves of the packet in his hands
        packet(ctx, hx - 15, hy - 20, 0.7, -0.6, 1.0)
        packet(ctx, hx + 85, hy - 30, 0.7, 0.9, 1.0)
    wren_snack(ctx, t, expr="shock" if 1.0 < t < 2.4 else "happy")
    # chips fly up and rain on the row in front
    if popped:
        k = t - 1.0
        for i, (vx, vy, a0, spin) in enumerate(CHIPS):
            x = hx + vx * k * 0.9; y = hy - 60 + vy * k + 1400 * k * k
            if i < 4: x, y = min(x, LX + 40), y        # a few land on Leo
            y = min(y, HEAD_Y - 30 if i % 3 else 1660)
            if i < 4: y = min(y, GY - 370 * LS + 10)
            chip(ctx, x, y, a0 + spin * min(k, 1.2), 1.0)
        burst(ctx, hx, hy - 50, 1 - clamp01(k / 0.35), 170)
    front_row(ctx)
    sfx(ctx, "POP!", hx + 40, hy - 230, ramp(t, 1.0, 1.1) * (1 - ramp(t, 1.8, 2.0)), RED, 70, -0.15)
    # usher torch beam
    if t > 2.1:
        a = ramp(t, 2.1, 2.4)
        ctx.move_to(-20, 900); ctx.line_to(-20, 960); ctx.line_to(LX + 140, 1500); ctx.line_to(LX - 140, 1250); ctx.close_path()
        ctx.set_source_rgba(1, 0.97, 0.7, 0.28 * a); ctx.fill()
        circle(ctx, LX, 1390, 170, (1, 0.97, 0.7, 0.18 * a))
        rrect(ctx, -10, 900, 50, 60, 10); ctx.set_source_rgba(*hexc('#3d405b', a)); ctx.fill()
    bubble_ml(ctx, 360, 1170, ["...anyone", "want chips?"], 44, ramp(t, 3.1, 3.3), (LX, 1345))
    header(ctx, ease(t / 0.2), "PLAN B: RIP IT FAST", "One big pull.", "The packet explodes.", 0.9, t, main_size=56)
    meter(ctx, "CHIPS LEFT IN PACKET", "%d" % int(30 * (1 - ramp(t, 1.0, 2.0))), col=RED if t > 1.0 else YEL); wm(ctx)

def s3(ctx, t, d):
    boom = ramp(t, 0.9, 1.05) * (1 - ramp(t, 2.3, 2.8))
    cinema(ctx, t, mode="tense" if t < 0.9 else "", boom=boom)
    kid(ctx, LX, GY, LS, t, "flat" if t < 2.8 else "shock", (60, -160))
    chip(ctx, LX - 20, GY - 372 * LS, 0.3); chip(ctx, LX + 30, GY - 365 * LS, -0.5)
    lift = ramp(t, 0.9, 1.05) * (1 - ramp(t, 2.1, 2.3))
    hand = (150 + 15 * lift, -250 - 150 * lift + 12 * lift * math.sin(t * 25))
    wren(ctx, WX, GY, WS, t, "point", expr="happy", hand=hand)
    hx, hy = wren_pt(t, *hand)
    packet(ctx, hx + 10, hy - 50, 0.85, 0.12 - 0.7 * lift, 1.0 if t > 0.9 else 0.0)
    if lift > 0.5:
        mx, my = wren_pt(t, 0, -505)
        for k in range(3):
            ph = (t * 3 + k / 3) % 1
            chip(ctx, lerp(hx - 20, mx + 40, ph), lerp(hy - 110, my, ph) - 30 * math.sin(math.pi * ph), k + t * 5, 0.8)
    if 1.0 < t < 2.2:
        a = clamp01((t - 1.0) / 0.1) * (1 - clamp01((t - 2.0) / 0.2))
        txt(ctx, "crunch crunch", hx + 10, hy + 80, 22, (1, 1, 1, 0.45 * a), bold=False)
    front_row(ctx, boom)
    if t > 0.85: chip(ctx, LX - 20, GY - 372 * LS, 0.3)
    sfx(ctx, "NOBODY HEARD.", 540, 1030, ramp(t, 2.2, 2.35) * (1 - ramp(t, 2.95, 3.05)), '#2a9d8f', 42, -0.05)
    bubble_ml(ctx, 760, 900, ["Crunch on the", "BOOM, love."], 44, ramp(t, 3.0, 3.2), (WX - 20, 1060))
    header(ctx, ease(t / 0.2), "WREN'S MOVE", "She waits for the explosion.", "Then she crunches.", 0.7, t, main_size=52)
    meter(ctx, "PEOPLE WHO HEARD WREN", "0", col=GREEN); wm(ctx)

def s4(ctx, t, d):
    mv.vgrad(ctx, '#fff3e0', '#ffd6a5')
    pop = ease(t / 0.4)
    wren(ctx, 540, 1640, 1.0 * (0.92 + 0.08 * pop), t, "wave")
    packet(ctx, 830, 1520 + 8 * math.sin(t * 2.5), 1.3, 0.15, 1.0)
    for k in range(3): chip(ctx, 780 + k * 50, 1650 + (k % 2) * 10, k * 0.8, 1.3)
    a = ease(t / 0.3)
    ctext(ctx, "Wren: “Crunch on the BOOM, love.”", 205 - (1 - a) * 20, 52, hexc('#22223b', a), maxw=1000)
    ctext(ctx, "Leo: “Mine came with a spotlight.”", 290, 52, hexc(RED, ease((t - 0.5) / 0.3)), maxw=1000)
    a2 = ease((t - 1.0) / 0.3)
    mv.font(ctx, 54); s_ = "@wrentrips"; e = ctx.text_extents(s_)
    rrect(ctx, (W - e.x_advance) / 2 - 40, 400, e.x_advance + 80, 100, 50); ctx.set_source_rgba(*hexc(RED, a2)); ctx.fill()
    ctx.move_to((W - e.x_advance) / 2, 468); ctx.set_source_rgba(1, 1, 1, a2); ctx.show_text(s_)
    ctext(ctx, "Follow for more Leo & Wren", 560, 44, hexc('#5c2a1e', ease((t - 1.4) / 0.3)), bold=False)
    ctext(ctx, "Tag the loudest snacker you know", 625, 38, hexc('#5c2a1e', ease((t - 1.8) / 0.3)), bold=False, maxw=1000)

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
        picks = [(s0, 0.0), (s0, 1.5), (s0, 2.8), (s1, 1.4), (s1, 2.6), (s1, 3.8), (s2, 0.8), (s2, 1.4), (s2, 3.6), (s3, 0.5), (s3, 1.5), (s3, 2.4), (s3, 3.6), (s4, 2.6)]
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

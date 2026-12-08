"""ep43 - Christmas gift wrapping in the living room: Leo wraps ONE present. The paper is 2 cm short, then still 2 cm short the other way. He patches it with 9 scraps and 11 metres of sticky tape: it looks like a mummy. 'Where are the scissors?' Wren drops her gift into a gift bag, two puffs of tissue, a bow: 3 seconds. The scissors are inside Leo's present."""
import cairo, math, random, subprocess, os, sys
import make_video as mv
from make_video import W, H, hexc, circle, rrect, ctext, ease, wren
import ep4 as e4
from ep5 import kid
from ep7 import wm, header
from ep9 import bubble_ml, burst

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep43"))
os.makedirs(OUT, exist_ok=True)
RED = '#e63946'; YEL = '#ffd166'; GOLD = '#f4c430'; PAPER = '#1f8a5b'
def clamp01(x): return max(0.0, min(1.0, x))
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return ease(clamp01((t - a) / (b - a)))
GY = 1700
LX, LS = 400, 0.95                               # Leo
WX, WS = 870, 0.92                               # Wren
TX, TOP = 570, 1530                              # coffee table centre and top
BW, BH = 210, 150                                # box size
BX, BY = TX - BW / 2, TOP - BH                   # box top-left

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

# ------------------------------------------------------------ room
def tree(ctx, x, base, t):
    ctx.rectangle(x - 18, base - 70, 36, 70); ctx.set_source_rgba(*hexc('#7a5230')); ctx.fill()
    rrect(ctx, x - 60, base - 40, 120, 60, 10); ctx.set_source_rgba(*hexc(RED)); ctx.fill()
    for k, (w, y0, y1) in enumerate(((190, base - 60, base - 260), (150, base - 200, base - 390), (105, base - 330, base - 500))):
        ctx.move_to(x - w, y0); ctx.line_to(x + w, y0); ctx.line_to(x, y1); ctx.close_path(); ctx.set_source_rgba(*hexc('#2f8f4e' if k % 2 else '#277a43')); ctx.fill()
    rnd = random.Random(7)
    cols = ['#ffd166', '#e63946', '#8ecae6', '#ffffff', '#ff8fab']
    for i in range(18):
        yy = rnd.uniform(base - 430, base - 80); hw = (base - 40 - (base - 500)) and (yy - (base - 500)) / 460 * 180
        xx = x + rnd.uniform(-hw * 0.8, hw * 0.8)
        tw = 0.55 + 0.45 * math.sin(t * 5 + i * 1.3)
        circle(ctx, xx, yy, 9, hexc(cols[i % 5], tw))
    # star
    ctx.save(); ctx.translate(x, base - 515); ctx.rotate(0.1 * math.sin(t * 2))
    ctx.move_to(0, -34)
    for k in range(1, 10):
        r = 34 if k % 2 == 0 else 14; a = -math.pi / 2 + k * math.pi / 5
        ctx.line_to(r * math.cos(a), r * math.sin(a))
    ctx.close_path(); ctx.set_source_rgba(*hexc(GOLD)); ctx.fill(); ctx.restore()

def room(ctx, t, table=True):
    mv.vgrad(ctx, '#fde4c8', '#f6cfa6')
    for k in range(9):                                                            # wallpaper stripes
        ctx.rectangle(k * 130 + 40, 0, 40, 1460); ctx.set_source_rgba(1, 1, 1, 0.18); ctx.fill()
    # window with summer sky
    rrect(ctx, 650, 690, 360, 420, 20); ctx.set_source_rgba(*hexc('#a9e1ff')); ctx.fill()
    circle(ctx, 930, 780, 40, hexc('#fff3b0'))
    ctx.set_line_width(14); ctx.set_source_rgba(1, 1, 1, 1); rrect(ctx, 650, 690, 360, 420, 20); ctx.stroke()
    ctx.move_to(830, 690); ctx.line_to(830, 1110); ctx.stroke(); ctx.move_to(650, 900); ctx.line_to(1010, 900); ctx.stroke()
    # bunting across window
    for k in range(7):
        x0 = 640 + k * 56; sag = 26 * math.sin(math.pi * (k + 0.5) / 7)
        ctx.move_to(x0, 660 + sag); ctx.line_to(x0 + 50, 660 + sag); ctx.line_to(x0 + 25, 704 + sag); ctx.close_path()
        ctx.set_source_rgba(*hexc([RED, '#2a9d8f', GOLD][k % 3])); ctx.fill()
    # skirting and floor
    ctx.rectangle(0, 1440, W, 30); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    ctx.rectangle(0, 1470, W, H - 1470); ctx.set_source_rgba(*hexc('#b9824f')); ctx.fill()
    for k in range(8): ctx.rectangle(k * 150 - 20, 1470, 6, H - 1470); ctx.set_source_rgba(*hexc('#a3703f')); ctx.fill()
    e4.ell(ctx, 600, 1760, 520, 90, hexc('#c44536', 0.85))                       # rug
    e4.ell(ctx, 600, 1760, 440, 66, hexc('#e07a5f', 0.6))
    tree(ctx, 150, 1450, t)
    if table:
        coffee_table(ctx)

def coffee_table(ctx):
    for lx in (TX - 150, TX + 150):
        ctx.rectangle(lx - 10, TOP + 20, 20, GY - TOP - 30); ctx.set_source_rgba(*hexc('#6b4423')); ctx.fill()
    rrect(ctx, TX - 185, TOP, 370, 30, 10); ctx.set_source_rgba(*hexc('#8a5a2b')); ctx.fill()
    ctx.rectangle(TX - 185, TOP + 22, 370, 8); ctx.set_source_rgba(0, 0, 0, 0.15); ctx.fill()

# ------------------------------------------------------------ props
def paper_fill(ctx, x, y, w, h, col=PAPER, dot=GOLD):
    ctx.save(); ctx.rectangle(x, y, w, h); ctx.clip()
    ctx.rectangle(x, y, w, h); ctx.set_source_rgba(*hexc(col)); ctx.fill()
    for i in range(-2, 12):
        for j in range(-2, 12):
            px, py = BX + i * 34 + (17 if j % 2 else 0), BY - 20 + j * 30
            circle(ctx, px, py, 6, hexc(dot))
    ctx.restore()

def box_plain(ctx, x=BX, y=BY, w=BW, h=BH):
    rrect(ctx, x, y, w, h, 6); ctx.set_source_rgba(*hexc('#d9a86c')); ctx.fill()
    ctx.set_line_width(3); ctx.set_source_rgba(*hexc('#b98848')); ctx.move_to(x + w / 2, y); ctx.line_to(x + w / 2, y + 40); ctx.stroke()
    txt(ctx, "THIS WAY UP", x + w / 2, y + h - 22, 18, hexc('#8a5a2b'))

def roll(ctx, x, y, ang=0.0, s=1.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    rrect(ctx, -110, -22, 220, 44, 22); ctx.set_source_rgba(*hexc(PAPER)); ctx.fill()
    for k in range(6): circle(ctx, -85 + k * 34, (k % 2) * 12 - 6, 5, hexc(GOLD))
    e4.ell(ctx, 110, 0, 10, 22, hexc('#c9a26a')); circle(ctx, 110, 0, 6, hexc('#8a5a2b'))
    ctx.restore()

def tape_roll(ctx, x, y, s=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    circle(ctx, 0, 0, 30, hexc('#dfe7ee', 0.95)); circle(ctx, 0, 0, 16, hexc('#9fb3c4')); circle(ctx, 0, 0, 10, hexc('#f6cfa6'))
    ctx.restore()

def tape_strip(ctx, x, y, ln, ang, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    rrect(ctx, -ln / 2, -9, ln, 18, 3); ctx.set_source_rgba(0.92, 0.96, 1.0, 0.75 * a); ctx.fill()
    ctx.set_line_width(1.5); ctx.set_source_rgba(1, 1, 1, 0.9 * a); ctx.move_to(-ln / 2 + 4, -5); ctx.line_to(ln / 2 - 4, -5); ctx.stroke()
    ctx.restore()

SCRAP_COLS = ['#1f8a5b', '#e63946', '#3a86ff', '#ffbe0b', '#8338ec', '#1f8a5b', '#ff8fab', '#e63946', '#2a9d8f']
rs = random.Random(11)
SCRAPS = [(rs.uniform(-20, BW - 40), rs.uniform(-30, BH - 40), rs.uniform(60, 110), rs.uniform(40, 80), rs.uniform(-0.5, 0.5)) for _ in range(9)]
TAPES = [(rs.uniform(-30, BW + 30), rs.uniform(-30, BH + 20), rs.uniform(90, 200), rs.uniform(-1.4, 1.4)) for _ in range(22)]

def lumpy(ctx, k_scraps, k_tape, t=0.0, scissors=False, ox=0, oy=0, s=1.0):
    """Leo's patched-up present. k_* in 0..1 control how many scraps/tapes are on."""
    ctx.save(); ctx.translate(BX + ox, BY + oy); ctx.scale(s, s); ctx.translate(-BX, -BY)
    paper_fill(ctx, BX, BY, BW / 2 - 13, BH); paper_fill(ctx, BX + BW / 2 + 13, BY, BW / 2 - 13, BH)
    ctx.rectangle(BX + BW / 2 - 13, BY, 26, BH); ctx.set_source_rgba(*hexc('#d9a86c')); ctx.fill()
    if scissors:                                                                  # handles poking out of the top
        ctx.save(); ctx.translate(BX + BW * 0.68, BY - 10); ctx.rotate(-0.4)
        ctx.set_line_width(12); ctx.set_source_rgba(*hexc(RED))
        for dx in (-22, 22): ctx.new_path(); ctx.arc(dx, -30, 22, 0, 2 * math.pi); ctx.stroke()
        ctx.restore()
    n = int(round(k_scraps * len(SCRAPS)))
    for i in range(n):
        sx, sy, sw, sh, sa = SCRAPS[i]
        ctx.save(); ctx.translate(BX + sx + sw / 2, BY + sy + sh / 2); ctx.rotate(sa)
        rrect(ctx, -sw / 2, -sh / 2, sw, sh, 4); ctx.set_source_rgba(*hexc(SCRAP_COLS[i])); ctx.fill()
        for k in range(3): circle(ctx, -sw / 4 + k * sw / 4, 0, 4, (1, 1, 1, 0.6))
        ctx.restore()
    m = int(round(k_tape * len(TAPES)))
    for i in range(m):
        x, y, ln, a = TAPES[i]; tape_strip(ctx, BX + x, BY + y, ln, a)
    ctx.restore()

def bow(ctx, x, y, s=1.0, col=RED):
    if s <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    for sg in (-1, 1):
        ctx.move_to(0, 0); ctx.curve_to(sg * 30, -50, sg * 80, -30, sg * 60, 0); ctx.curve_to(sg * 80, 30, sg * 30, 40, 0, 0)
        ctx.set_source_rgba(*hexc(col)); ctx.fill()
    for sg in (-1, 1):
        ctx.move_to(-6 * sg, 6); ctx.line_to(sg * 30, 60); ctx.line_to(sg * 14, 56); ctx.line_to(sg * 2, 10); ctx.close_path(); ctx.fill()
    circle(ctx, 0, 0, 14, hexc('#b5212e'))
    ctx.restore()

def gift_bag(ctx, x, y, t, tissue=0.0, bow_k=0.0, s=1.0):
    """x,y = top-centre of the bag (where the handles start)."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    # tissue puffs behind the handles
    for i, (dx, dy, r, col) in enumerate(((-40, -10, 46, '#ffffff'), (30, -20, 50, '#ffe0ea'), (0, -40, 44, '#ffffff'))):
        k = ramp(tissue * 3, i, i + 1) if tissue > 0 else 0
        if k > 0:
            for j in range(4):
                ang = j * 1.6 + i
                circle(ctx, dx + math.cos(ang) * r * 0.45 * k, dy - r * 0.5 * k + math.sin(ang) * r * 0.3 * k - (1 - k) * -40, r * 0.55 * k, hexc(col))
    ctx.set_line_width(10); ctx.set_source_rgba(*hexc('#b5212e'))
    for dx in (-45, 45): ctx.new_path(); ctx.arc(dx, 10, 26, math.pi, 0); ctx.stroke()
    ctx.move_to(-100, 10); ctx.line_to(100, 10); ctx.line_to(115, 230); ctx.line_to(-115, 230); ctx.close_path(); ctx.set_source_rgba(*hexc(RED)); ctx.fill()
    ctx.move_to(-100, 10); ctx.line_to(100, 10); ctx.line_to(100, 30); ctx.line_to(-100, 30); ctx.close_path(); ctx.set_source_rgba(*hexc('#c62f3c')); ctx.fill()
    # snowflake print
    ctx.set_line_width(4); ctx.set_source_rgba(1, 1, 1, 0.85)
    for (fx, fy) in ((-50, 90), (40, 150), (-20, 190), (60, 70)):
        for k in range(3):
            a = k * math.pi / 3; ctx.move_to(fx - 14 * math.cos(a), fy - 14 * math.sin(a)); ctx.line_to(fx + 14 * math.cos(a), fy + 14 * math.sin(a)); ctx.stroke()
    bow(ctx, 0, 80, bow_k * 0.8, GOLD)
    ctx.restore()

def scissors_icon(ctx, x, y, s=1.0, ang=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    ctx.set_line_width(10); ctx.set_source_rgba(*hexc(RED))
    for dy in (-20, 20): ctx.new_path(); ctx.arc(-40, dy, 18, 0, 2 * math.pi); ctx.stroke()
    ctx.set_source_rgba(*hexc('#b8c0c8'))
    ctx.move_to(-22, -16); ctx.line_to(60, 6); ctx.line_to(-22, 2); ctx.close_path(); ctx.fill()
    ctx.move_to(-22, 16); ctx.line_to(60, -6); ctx.line_to(-22, -2); ctx.close_path(); ctx.fill()
    ctx.restore()

def teacup(ctx, x, y, s=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    e4.ell(ctx, 0, 22, 46, 9, hexc('#ffffff'))
    ctx.set_line_width(7); ctx.set_source_rgba(*hexc('#ffffff')); ctx.new_path(); ctx.arc(32, 2, 13, -1.6, 1.6); ctx.stroke()
    ctx.move_to(-32, -16); ctx.line_to(32, -16); ctx.curve_to(30, 14, 18, 20, 0, 20); ctx.curve_to(-18, 20, -30, 14, -32, -16); ctx.close_path(); ctx.set_source_rgba(*hexc('#ffffff')); ctx.fill()
    ctx.rectangle(-28, -6, 56, 8); ctx.set_source_rgba(*hexc('#8ecae6')); ctx.fill()
    ctx.restore()

# ------------------------------------------------------------ character helpers
def kid_bob(t): return math.sin(t * 2 * math.pi * 1.6) * 3
def kid_pt(x, gy, s, t, lx, ly): return x + lx * s, gy + (ly + kid_bob(t)) * s
def wren_bob(t): return math.sin(t * 2 * math.pi * 1.1) * 5
def wren_pt(t, lx, ly, x=WX, s=WS, gy=GY): return x + lx * s, gy + (ly + wren_bob(t)) * s

def wren_tea(ctx, t, hand=(150, -260)):
    wren(ctx, WX, GY, WS, t, "point", expr="happy", hand=hand)
    hx, hy = wren_pt(t, hand[0], hand[1])
    teacup(ctx, hx + 4, hy - 26, 0.9)
    for k in range(2):
        ph = (t * 0.8 + k * 0.5) % 1
        ctx.set_line_width(4); ctx.set_source_rgba(1, 1, 1, 0.7 * (1 - ph))
        ctx.move_to(hx - 6 + k * 16, hy - 50 - ph * 50); ctx.curve_to(hx + 6 + k * 16, hy - 62 - ph * 50, hx - 14 + k * 16, hy - 76 - ph * 50, hx + k * 16, hy - 90 - ph * 50); ctx.stroke()

def sweat(ctx, x, y, t, a=1.0):
    for k in range(2):
        ph = (t * 1.5 + k * 0.5) % 1
        ctx.save(); ctx.translate(x + k * 120 - 60, y + ph * 70); ctx.scale(8, 12); circle(ctx, 0, 0, 1, hexc('#5ec8ff', a * (1 - ph))); ctx.restore()

LHANDS = (150, -200)

# ------------------------------------------------------------ scenes
def s0(ctx, t, d):
    room(ctx, t)
    box_plain(ctx)
    roll(ctx, TX + 40, GY - 20, 0.0, 0.8)
    kid(ctx, LX, GY, LS, t, "smile" if t < 2.2 else "smug", (60 + 20 * math.sin(t * 4), -230))
    hx, hy = kid_pt(LX, GY, LS, t, 60 + 20 * math.sin(t * 4), -230)
    scissors_icon(ctx, hx + 10, hy - 6, 0.7, -0.3 + 0.15 * math.sin(t * 8))
    wren_tea(ctx, t)
    bubble_ml(ctx, 390, 930, ["How hard", "can it be?"], 46, ramp(t, 1.9, 2.1), (LX, 1340))
    header(ctx, ease(t / 0.2 + 1), "CHRISTMAS GIFT WRAPPING", "Leo wraps ONE present.", "The paper fights back.", -0.3, t, main_size=56)
    meter(ctx, "PRESENTS WRAPPED", "0 of 1"); wm(ctx)

def s1(ctx, t, d):
    room(ctx, t)
    box_plain(ctx)
    # try 1: left/right flaps, 2 cm short
    if t < 2.2:
        k = ramp(t, 0.2, 1.0)
        wl = k * (BW / 2 - 13)
        paper_fill(ctx, BX, BY, wl, BH); paper_fill(ctx, BX + BW - wl, BY, wl, BH)
        if t > 1.0:
            ctx.set_line_width(5); ctx.set_source_rgba(*hexc(RED))
            ctx.move_to(TX - 13, BY + 70); ctx.line_to(TX + 13, BY + 70); ctx.stroke()
            for sg in (-1, 1): ctx.move_to(TX + sg * 13, BY + 58); ctx.line_to(TX + sg * 13, BY + 82); ctx.stroke()
    else:
        # try 2: turned around, top/bottom flaps, still short
        k = ramp(t, 2.3, 3.0)
        hl = k * (BH / 2 - 10)
        paper_fill(ctx, BX, BY, BW, hl); paper_fill(ctx, BX, BY + BH - hl, BW, hl)
        if t > 3.0:
            ctx.set_line_width(5); ctx.set_source_rgba(*hexc(RED))
            ctx.move_to(TX + 40, BY + BH / 2 - 10); ctx.line_to(TX + 40, BY + BH / 2 + 10); ctx.stroke()
    kid(ctx, LX, GY, LS, t, "smile" if t < 1.1 else ("flat" if t < 2.3 else "shock"), LHANDS)
    wren_tea(ctx, t)
    sfx(ctx, "2 cm SHORT!", TX - 20, BY - 50, ramp(t, 1.05, 1.25) * (1 - ramp(t, 2.0, 2.2)), RED, 46, -0.08)
    sfx(ctx, "STILL 2 cm SHORT!", TX - 40, BY - 50, ramp(t, 3.05, 3.25), RED, 44, 0.08)
    if t > 3.0: sweat(ctx, LX, 1300, t)
    bubble_ml(ctx, 390, 920, ["The paper", "SHRANK!"], 48, ramp(t, 3.4, 3.6), (LX, 1340))
    header(ctx, ease(t / 0.2), "PLAN A: FOLD", "Measure twice? Never.", "2 cm short. Both ways.", 1.0, t, main_size=56)
    meter(ctx, "PAPER SHORT BY", "2 cm", col=RED if t > 1.05 else YEL); wm(ctx)

def s2(ctx, t, d):
    room(ctx, t)
    ks = ramp(t, 0.1, 2.0); kt = ramp(t, 0.5, 3.0)
    jig = math.sin(t * 18) * 3 if t < 3.0 else 0
    lumpy(ctx, ks, kt, t, oy=jig)
    # hands patching furiously
    w = math.sin(t * 2 * math.pi * 2.5)
    hands = (150 + 30 * w, -210 - 20 * abs(w)) if t < 3.0 else (60, -160)
    kid(ctx, LX, GY, LS, t, "flat" if t < 2.6 else "shock", hands)
    hx, hy = kid_pt(LX, GY, LS, t, hands[0], hands[1])
    tape_roll(ctx, hx + 18, hy, 0.9)
    # long strand of tape from roll stuck to Leo's cap and arm
    if t > 1.2:
        a = ramp(t, 1.2, 1.5)
        tape_strip(ctx, LX - 10, GY - 330 * LS, 120, -0.25, a)                 # on his cap
    if t > 2.0:
        tape_strip(ctx, LX - 40, GY - 190 * LS, 110, 0.6, ramp(t, 2.0, 2.3))     # on his shirt
    if t > 2.6: sweat(ctx, LX, 1290, t)
    wren_tea(ctx, t)
    if 0.4 < t < 3.0:
        k = int(t * 2) % 3; ph = (t * 2) % 1
        sfx(ctx, ["RRRIP!", "SCRITCH!", "RRRIP!"][k], TX + [-60, 40, -20][k], BY - 40 - 60 * ph, (1 - ph) * 0.95, '#22223b', 36, [-0.2, 0.15, 0.05][k])
    bubble_ml(ctx, 400, 900, ["Done! Wait...", "where are the scissors?"], 42, ramp(t, 3.15, 3.35), (LX, 1340))
    header(ctx, ease(t / 0.2), "PLAN B: PATCH IT", "9 scraps of paper.", "One sticky-tape mummy.", 1.0, t, main_size=56)
    meter(ctx, "STICKY TAPE USED", "%.1f m" % lerp(0, 11.2, ramp(t, 0.5, 3.0))); wm(ctx)

def s3(ctx, t, d):
    room(ctx, t)
    lumpy(ctx, 1, 1, t)
    kid(ctx, LX, GY, LS, t, "shock" if t < 2.4 else "flat", (60, -160))
    tape_strip(ctx, LX - 10, GY - 330 * LS, 120, -0.25)
    tape_strip(ctx, LX - 40, GY - 190 * LS, 110, 0.6)
    # Wren holds a gift bag, a gift drops in, tissue puffs, bow
    hand = (120, -250)
    wren(ctx, WX, GY, WS, t, "point", expr="happy", hand=hand)
    hx, hy = wren_pt(t, hand[0], hand[1])
    drop = ramp(t, 0.3, 0.7)
    if t < 0.75:
        gx, gy = hx, lerp(700, hy + 30, drop * drop)
        rrect(ctx, gx - 50, gy - 40, 100, 80, 8); ctx.set_source_rgba(*hexc('#3a86ff')); ctx.fill()
        ctx.rectangle(gx - 8, gy - 40, 16, 80); ctx.set_source_rgba(*hexc(GOLD)); ctx.fill()
    gift_bag(ctx, hx, hy - 6, t, tissue=ramp(t, 0.8, 1.7), bow_k=ramp(t, 1.8, 2.05), s=0.75)
    if 0.7 < t < 1.0: burst(ctx, hx, hy - 10, 1 - (t - 0.7) / 0.3, 110)
    if 1.95 < t < 2.4: burst(ctx, hx, hy + 70, 1 - (t - 1.95) / 0.45, 140)
    sfx(ctx, "DONE.", hx - 30, hy + 300, ramp(t, 2.0, 2.2), '#2a9d8f', 46, 0.1)
    bubble_ml(ctx, 400, 900, ["That's", "CHEATING!"], 48, ramp(t, 2.3, 2.5) * (1 - ramp(t, 3.0, 3.1)), (LX, 1340))
    bubble_ml(ctx, 620, 880, ["It's called", "a gift bag, love."], 42, ramp(t, 3.1, 3.3), (WX - 30, 1080))
    header(ctx, ease(t / 0.2), "WREN'S MOVE", "Gift bag. Tissue. Bow.", "Done in 3 seconds.", 0.6, t, main_size=56)
    meter(ctx, "WREN'S WRAP TIME", "%d sec" % min(3, int(t * 1.5)) if t < 2.0 else "3 sec", col='#8be9a8' if t >= 2.0 else YEL); wm(ctx)

def s4(ctx, t, d):
    mv.vgrad(ctx, '#fff3e0', '#ffd6a5')
    pop = ease(t / 0.4)
    wren(ctx, 540, 1640, 1.0 * (0.92 + 0.08 * pop), t, "wave")
    gift_bag(ctx, 190, 1380 + 8 * math.sin(t * 2.5), t, tissue=1.0, bow_k=1.0, s=0.8)
    ctx.save(); ctx.translate(890 - TX, 1600 - TOP); ctx.translate(TX, TOP); ctx.rotate(0.05 * math.sin(t * 3)); ctx.translate(-TX, -TOP)
    lumpy(ctx, 1, 1, t, scissors=True); ctx.restore()
    a = ease(t / 0.3)
    ctext(ctx, "Wren: “It's what's inside that counts.”", 205 - (1 - a) * 20, 48, hexc('#22223b', a), maxw=1000)
    ctext(ctx, "Leo: “The scissors are inside.”", 290, 48, hexc(RED, ease((t - 0.5) / 0.3)), maxw=1000)
    a2 = ease((t - 1.0) / 0.3)
    mv.font(ctx, 54); s_ = "@wrentrips"; e = ctx.text_extents(s_)
    rrect(ctx, (W - e.x_advance) / 2 - 40, 400, e.x_advance + 80, 100, 50); ctx.set_source_rgba(*hexc(RED, a2)); ctx.fill()
    ctx.move_to((W - e.x_advance) / 2, 468); ctx.set_source_rgba(1, 1, 1, a2); ctx.show_text(s_)
    ctext(ctx, "Follow for more Leo & Wren", 560, 44, hexc('#5c2a1e', ease((t - 1.4) / 0.3)), bold=False)
    ctext(ctx, "Tag the friend who wraps like Leo", 625, 38, hexc('#5c2a1e', ease((t - 1.8) / 0.3)), bold=False, maxw=1000)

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
        picks = [(s0, 0.0), (s0, 1.5), (s0, 3.2), (s1, 1.4), (s1, 3.0), (s1, 3.8), (s2, 0.8), (s2, 2.2), (s2, 3.6), (s3, 0.5), (s3, 2.2), (s3, 3.6), (s4, 0.1), (s4, 2.6)]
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

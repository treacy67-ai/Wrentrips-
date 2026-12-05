"""ep40 - Koala sanctuary: Leo flew all this way to see a koala. It's asleep. 3 hours, 187 photos of a grey fluffy ball. Plan B: koala ears, hug a post, blend in. Leo falls asleep too. Wren does one big stretchy yawn. Yawns are contagious: the koala yawns, opens its eyes and waves for Wren's selfie. Leo sleeps through it."""
import cairo, math, random, subprocess, os, sys
import make_video as mv
from make_video import W, H, hexc, circle, rrect, ctext, ease, wren
import ep4 as e4
from ep5 import kid
from ep7 import wm, header
from ep9 import bubble_ml, burst

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep40"))
os.makedirs(OUT, exist_ok=True)
RED = '#e63946'; YEL = '#ffd166'; GREEN = '#2ecc71'; NAVY = '#141a40'
def clamp01(x): return max(0.0, min(1.0, x))
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return ease(clamp01((t - a) / (b - a)))
GY = 1700
DECK = 1470
LX, LS = 545, 0.95                               # Leo
WX, WS = 865, 0.92                               # Wren
KX, KY, KS = 262, 965, 1.0                       # koala in the tree fork
TRX = 250                                        # trunk centre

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

def zzz(ctx, x, y, t, a=1.0, size=40, col='#3d5a80', sgn=1):
    if a <= 0: return
    for k in range(3):
        ph = (t * 0.55 + k / 3.0) % 1.0
        al = (1 - ph) * min(1, ph * 6) * a
        mv.font(ctx, size * (0.55 + ph))
        ctx.save(); ctx.translate(x + sgn * (ph * 80 + 6 * math.sin(ph * 9)), y - ph * 150); ctx.rotate(sgn * 0.2)
        ctx.set_source_rgba(*hexc(col, al)); ctx.show_text("Z"); ctx.restore()

# ------------------------------------------------------------ setting: koala sanctuary boardwalk
def sanctuary(ctx, t, day=0.0):
    top = mv.mixc(hexc('#7cc8f2'), hexc('#f4a261'), day); bot = mv.mixc(hexc('#d9f1ff'), hexc('#ffe1b8'), day)
    g = cairo.LinearGradient(0, 0, 0, 1300); g.add_color_stop_rgb(0, *top[:3]); g.add_color_stop_rgb(1, *bot[:3]); ctx.set_source(g); ctx.rectangle(0, 0, W, 1300); ctx.fill()
    sx = lerp(980, 640, day); sy = lerp(700, 760, day) - 80 * math.sin(math.pi * day)
    circle(ctx, sx, sy, 60, hexc('#fff3b0') if day < 0.5 else hexc('#ffd27a'))
    for cx, cy, r, c in ((180, 1330, 380, '#8fbf7f'), (640, 1360, 440, '#7fb070'), (1010, 1320, 330, '#8fbf7f')):
        circle(ctx, cx, cy, r, hexc(c))
    for k, (x0, y0) in enumerate(((620, 1060), (760, 1020), (930, 1070))):            # distant gum trees
        ctx.set_line_width(12); ctx.set_source_rgba(*hexc('#d8d2c4')); ctx.move_to(x0, 1300); ctx.line_to(x0, y0 + 40); ctx.stroke()
        for dx, dy, r in ((-40, 0, 48), (30, -20, 56), (0, -60, 50)): circle(ctx, x0 + dx, y0 + dy, r, hexc('#6a9a63'))
    ctx.rectangle(0, 1290, W, DECK - 1290); ctx.set_source_rgba(*hexc('#a7c58e')); ctx.fill()
    # boardwalk deck
    ctx.rectangle(0, DECK, W, H - DECK); ctx.set_source_rgba(*hexc('#b98352')); ctx.fill()
    ctx.set_line_width(4); ctx.set_source_rgba(*hexc('#9c6b3f'))
    for y in range(DECK + 40, H, 56): ctx.move_to(0, y); ctx.line_to(W, y); ctx.stroke()
    # railing
    ctx.set_source_rgba(*hexc('#8a5a2b'))
    for px in range(40, W, 150): rrect(ctx, px, 1330, 22, DECK - 1330 + 10, 6); ctx.fill()
    rrect(ctx, 0, 1336, W, 18, 8); ctx.fill(); rrect(ctx, 0, 1400, W, 14, 7); ctx.fill()

def gum_tree(ctx, t):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgba(*hexc('#e7e1d3'))
    ctx.move_to(TRX - 46, DECK + 10); ctx.curve_to(TRX - 40, 1250, TRX - 30, 1100, TRX - 34, 1000)
    ctx.line_to(TRX + 40, 1000); ctx.curve_to(TRX + 36, 1100, TRX + 44, 1250, TRX + 50, DECK + 10); ctx.close_path(); ctx.fill()
    for (x0, y0), (x1, y1), w in ((((TRX - 10, 1010)), (110, 700), 40), (((TRX + 20, 1010)), (420, 690), 36), (((TRX - 5, 1000)), (TRX - 10, 640), 30)):
        ctx.set_line_width(w); ctx.move_to(x0, y0); ctx.line_to(x1, y1); ctx.set_source_rgba(*hexc('#e7e1d3')); ctx.stroke()
    for px, py, r in ((TRX - 20, 1200, 18), (TRX + 18, 1320, 14), (TRX - 8, 1410, 16)): e4.ell(ctx, px, py, r, r * 1.6, hexc('#c9c0ac'))
    rnd = random.Random(40)
    for cx, cy in ((110, 690), (420, 680), (TRX - 10, 630), (40, 760), (500, 760)):
        for k in range(14):
            a = rnd.uniform(0, 6.283); d = rnd.uniform(0, 80); sw = 0.06 * math.sin(t * 1.5 + k)
            ctx.save(); ctx.translate(cx + math.cos(a) * d, cy + math.sin(a) * d * 0.7); ctx.rotate(a + sw)
            ctx.scale(46, 12); circle(ctx, 0, 0, 1, hexc(rnd.choice(('#5e8f5a', '#7aa66f', '#4f7d4d')))); ctx.restore()

def koala(ctx, x, y, s, t, awake=0.0, yawn=0.0, wave=0.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    br = 1 + 0.025 * math.sin(t * 2.2) * (1 - awake)
    GREY, DARK, LIGHT = hexc('#9aa1a8'), hexc('#7b838c'), hexc('#e9ecef')
    # arms gripping the fork
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(38); ctx.set_source_rgba(*DARK)
    ctx.move_to(-60, 20); ctx.line_to(-112, 20); ctx.stroke()
    if wave > 0:
        wa = 0.5 * math.sin(t * 12) * wave
        ctx.move_to(60, 20); ctx.line_to(60 + math.cos(-1.2 - wa) * 120 * wave + 50 * (1 - wave), 20 + math.sin(-1.2 - wa) * 120 * wave - 40 * (1 - wave)); ctx.stroke()
    else:
        ctx.move_to(60, 20); ctx.line_to(112, 20); ctx.stroke()
    # body
    ctx.save(); ctx.scale(br, br)
    e4.ell(ctx, 0, 40, 86, 100, GREY); e4.ell(ctx, 0, 62, 50, 62, LIGHT)
    # head (droops when asleep)
    ctx.save(); ctx.translate(0, -62 + 10 * (1 - awake)); ctx.rotate(0.18 * (1 - awake) * (1 - yawn))
    for sg in (-1, 1):
        circle(ctx, sg * 66, -48, 42, GREY); circle(ctx, sg * 68, -46, 26, LIGHT)
    circle(ctx, 0, 0, 74, GREY)
    e4.ell(ctx, 0, 14, 21, 28, hexc('#3a3f46')); circle(ctx, -6, 4, 5, (1, 1, 1, 0.5))
    ink = hexc('#2b2d42')
    for sg in (-1, 1):
        ex, ey = sg * 34, -12
        if awake > 0.5:
            circle(ctx, ex, ey, 10, ink); circle(ctx, ex - 3, ey - 3, 3.5, (1, 1, 1, 1))
        else:
            ctx.set_line_width(5); ctx.set_source_rgba(*ink); ctx.arc(ex, ey - 4, 11, 0.3, math.pi - 0.3); ctx.stroke()
    if yawn > 0:
        e4.ell(ctx, 0, 54, 14 + 6 * yawn, 4 + 20 * yawn, hexc('#7a1f2b')); e4.ell(ctx, 0, 60 + 10 * yawn, 8 * yawn, 5 * yawn, hexc('#ff8fa3'))
    elif awake > 0.5:
        ctx.set_line_width(5); ctx.set_source_rgba(*ink); ctx.arc(0, 40, 14, 0.4, math.pi - 0.4); ctx.stroke()
    ctx.restore(); ctx.restore()
    ctx.restore()

def phone(ctx, x, y, ang=0.0, s=1.0, flash=0.0, screen='#9ad1f5'):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    rrect(ctx, -30, -52, 60, 104, 12); ctx.set_source_rgba(*hexc('#22223b')); ctx.fill()
    rrect(ctx, -24, -44, 48, 84, 8); ctx.set_source_rgba(*hexc(screen)); ctx.fill()
    if flash > 0: rrect(ctx, -24, -44, 48, 84, 8); ctx.set_source_rgba(1, 1, 1, flash); ctx.fill()
    ctx.restore()

def kid_bob(t): return math.sin(t * 2 * math.pi * 1.6) * 3
def kid_pt(x, gy, s, t, lx, ly): return x + lx * s, gy + (ly + kid_bob(t)) * s

def leo_ears(ctx, x, gy, s, t):
    ctx.save(); ctx.translate(x, gy); ctx.scale(s, s); ctx.translate(0, kid_bob(t))
    ctx.set_line_width(8); ctx.set_source_rgba(*hexc('#7b838c')); ctx.arc(0, -318, 62, math.radians(200), math.radians(340)); ctx.stroke()
    for sg in (-1, 1): circle(ctx, sg * 58, -372, 32, hexc('#9aa1a8')); circle(ctx, sg * 59, -370, 18, hexc('#e9ecef'))
    ctx.restore()

def leo_sleep(ctx, x, gy, s, t, k=1.0):
    """Paint droopy / closed eyes over Leo's face (k 0..1)."""
    if k <= 0: return
    ctx.save(); ctx.translate(x, gy); ctx.scale(s, s); ctx.translate(0, kid_bob(t))
    for ex in (-20, 20):
        circle(ctx, ex, -306, 10, hexc('#c68642'))
        ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgba(*hexc('#2b2d42'))
        if k < 1:
            ctx.save(); ctx.translate(ex, -306); ctx.scale(1, 1 - 0.85 * k); circle(ctx, 0, 0, 6, hexc('#2b2d42')); ctx.restore()
        else:
            ctx.arc(ex, -310, 9, 0.3, math.pi - 0.3); ctx.stroke()
    ctx.restore()

def wren_bob(t): return math.sin(t * 2 * math.pi * 1.1) * 5
def wren_pt(t, lx, ly, x=WX, s=WS): return x + lx * s, GY + (ly + wren_bob(t)) * s

def wren_yawn(ctx, t, k):
    """Closed eyes + big open mouth painted over Wren's face."""
    if k <= 0: return
    ctx.save(); ctx.translate(WX, GY); ctx.scale(WS, WS); ctx.translate(0, wren_bob(t))
    hy = -545; skin = hexc('#f2c9a5'); ink = hexc('#2b2d42')
    for ex in (-33, 33):
        circle(ctx, ex, hy + 2, 15, skin)
        ctx.set_line_width(6); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgba(*ink); ctx.arc(ex, hy - 2, 11, 0.3, math.pi - 0.3); ctx.stroke()
    e4.ell(ctx, 0, hy + 46, 30, 16, skin)
    e4.ell(ctx, 0, hy + 44 + 6 * k, 15 + 5 * k, 6 + 22 * k, hexc('#7a1f2b')); e4.ell(ctx, 0, hy + 52 + 14 * k, 10 * k, 6 * k, hexc('#ff8fa3'))
    ctx.restore()

# ------------------------------------------------------------ scenes
def s0(ctx, t, d):
    sanctuary(ctx, t, 0.0); gum_tree(ctx, t)
    koala(ctx, KX, KY, KS, t)
    zzz(ctx, KX + 70, KY - 120, t, 1.0)
    hands = (-40, -360)
    kid(ctx, LX, GY, LS, t, "smile" if t < 1.0 else "flat", hands)
    px, py = kid_pt(LX, GY, LS, t, -40, -380); phone(ctx, px, py, -0.35)
    wren(ctx, WX, GY, WS, t, "point", expr="happy", hand=(-30, -260))
    bubble_ml(ctx, 520, 1120, ["Wake up,", "buddy!"], 46, ramp(t, 0.9, 1.05) * (1 - ramp(t, 2.25, 2.4)), (LX - 10, 1340))
    bubble_ml(ctx, 790, 930, ["Koalas nap", "all day, dear."], 42, ramp(t, 2.4, 2.55), (WX - 30, 1110))
    header(ctx, 1.0, "KOALA SANCTUARY", "Leo flew 14 hours to see one.", "It's asleep.", -0.3, t, main_size=56)
    meter(ctx, "KOALA ACTIVITY", "0%", col=RED); wm(ctx)

def s1(ctx, t, d):
    u = ramp(t, 0.2, 3.6)
    sanctuary(ctx, t, u); gum_tree(ctx, t)
    koala(ctx, KX, KY, KS, t)
    zzz(ctx, KX + 70, KY - 120, t, 1.0)
    n = int(187 * u)
    jump = t > 2.6
    jy = -abs(math.sin(t * 9)) * 50 if jump else 0
    hands = (0, -420 + 20 * math.sin(t * 14)) if jump else (-40, -360)
    kid(ctx, LX, GY + jy, LS, t, "flat" if not jump else "shock", hands)
    if not jump:
        px, py = kid_pt(LX, GY, LS, t, -40, -380)
        snap = 1.0 if (0.2 < t < 3.6 and int(t * 18) % 3 == 0) else 0.0
        phone(ctx, px, py, -0.35, flash=0.8 * snap)
    wren(ctx, WX, GY, WS, t, "point", expr="happy", hand=(-30, -260))
    if u > 0.05:                                               # Wren knitting a tiny scarf while she waits
        hx, hy = wren_pt(t, -30, -260)
        rrect(ctx, hx - 30, hy - 14, 60, 18 + 50 * u, 6); ctx.set_source_rgba(*hexc(RED)); ctx.fill()
        ctx.set_line_width(5); ctx.set_source_rgba(*hexc('#c0c6cf')); ctx.move_to(hx - 40, hy - 40); ctx.line_to(hx + 10, hy + 10); ctx.stroke(); ctx.move_to(hx + 40, hy - 40); ctx.line_to(hx - 10, hy + 10); ctx.stroke()
    bubble_ml(ctx, 520, 1100, ["Do ONE", "thing!"], 48, ramp(t, 2.7, 2.85), (LX - 10, 1320))
    header(ctx, ease(t / 0.2), "PLAN A: WAIT", "3 hours. 187 photos.", "All of a grey fluffy ball.", 0.8, t, main_size=56)
    meter(ctx, "PHOTOS OF A FLUFFY BALL", "%d" % n, col=YEL if n < 187 else RED); wm(ctx)

PX = LX + 80                                     # Leo's hugging post
def s2(ctx, t, d):
    sanctuary(ctx, t, 1.0); gum_tree(ctx, t)
    koala(ctx, KX, KY, KS, t)
    zzz(ctx, KX + 70, KY - 120, t, 1.0)
    rrect(ctx, PX - 22, GY - 470, 44, 490, 10); ctx.set_source_rgba(*hexc('#8a5a2b')); ctx.fill()
    ctx.set_line_width(3); ctx.set_source_rgba(*hexc('#6b4423'))
    for y in range(GY - 440, GY, 70): ctx.move_to(PX - 14, y); ctx.line_to(PX - 4, y + 30); ctx.stroke()
    sl = ramp(t, 2.0, 2.6)
    kid(ctx, LX, GY, LS, t, "smug" if t < 2.0 else "flat", (62, -205))
    leo_ears(ctx, LX, GY, LS, t)
    leo_sleep(ctx, LX, GY, LS, t, sl)
    zzz(ctx, LX + 70, GY - 360, t + 0.4, ramp(t, 2.6, 2.9), 38, '#e63946')
    wren(ctx, WX, GY, WS, t, "point", expr="happy" if t < 2.6 else "shock", hand=(-30, -260))
    bubble_ml(ctx, 560, 1080, ["I am one", "of you."], 46, ramp(t, 0.5, 0.65) * (1 - ramp(t, 1.9, 2.05)), (LX - 10, 1290))
    bubble_ml(ctx, 790, 930, ["Now I've got", "two of them."], 42, ramp(t, 3.0, 3.15), (WX - 30, 1110))
    header(ctx, ease(t / 0.2), "PLAN B: BLEND IN", "Koala ears. Hug a post.", "Leo out-sleeps the koala.", 1.2, t, main_size=56)
    meter(ctx, "KOALAS ASLEEP", "2" if t > 2.6 else "1", col=RED if t > 2.6 else YEL); wm(ctx)

def s3(ctx, t, d):
    sanctuary(ctx, t, 1.0); gum_tree(ctx, t)
    ky = ramp(t, 1.15, 1.6) * (1 - ramp(t, 1.75, 1.95))       # koala yawn
    aw = 1.0 if 1.75 < t < 3.05 else 0.0
    wv = ramp(t, 1.9, 2.1) * (1 - ramp(t, 2.8, 3.0))
    koala(ctx, KX, KY, KS, t, awake=aw, yawn=ky, wave=wv)
    if aw == 0: zzz(ctx, KX + 70, KY - 120, t, 1.0 if t > 3.05 else (1 - ramp(t, 1.0, 1.2)))
    rrect(ctx, PX - 22, GY - 470, 44, 490, 10); ctx.set_source_rgba(*hexc('#8a5a2b')); ctx.fill()
    asleep = t < 3.05
    kid(ctx, LX, GY, LS, t, "flat" if asleep else "shock", (62, -205))
    leo_ears(ctx, LX, GY, LS, t)
    if asleep:
        leo_sleep(ctx, LX, GY, LS, t, 1.0); zzz(ctx, LX + 70, GY - 360, t + 0.4, 1.0, 38, '#e63946')
    wy = ramp(t, 0.3, 0.6) * (1 - ramp(t, 1.15, 1.35))         # Wren's stretchy yawn
    if t < 1.35:
        wren(ctx, WX, GY, WS, t, "cheer", expr="happy"); wren_yawn(ctx, t, wy)
    else:
        hl = (200, -690)
        wren(ctx, WX, GY, WS, t, "point", expr="happy", hand=hl)
        hx, hy = wren_pt(t, *hl); fl = 1 - ramp(t, 2.25, 2.6) if t > 2.25 else 0
        phone(ctx, hx - 4, hy - 30, 0.25, 0.95, flash=fl)
        if 2.25 < t < 2.55: burst(ctx, hx, hy - 30, 1 - (t - 2.25) / 0.3, 90)
    sfx(ctx, "YAAAWN", 820, 900, ramp(t, 0.35, 0.45) * (1 - ramp(t, 1.0, 1.15)), '#3d5a80', 48, 0.08)
    sfx(ctx, "yawn!", 470, 820, ramp(t, 1.2, 1.3) * (1 - ramp(t, 1.8, 1.95)), '#3d5a80', 40, -0.08)
    sfx(ctx, "click!", 730, 760, ramp(t, 2.25, 2.35) * (1 - ramp(t, 2.85, 3.0)), RED, 40, 0.1)
    bubble_ml(ctx, 760, 1010, ["Yawns are", "contagious, dear."], 40, ramp(t, 1.45, 1.6) * (1 - ramp(t, 2.85, 3.0)), (WX - 40, 1150))
    bubble_ml(ctx, 540, 1090, ["Did it", "move?!"], 48, ramp(t, 3.1, 3.25), (LX - 10, 1300))
    header(ctx, ease(t / 0.2), "WREN'S FIX", "One big stretchy yawn.", "The koala catches it.", 0.8, t, main_size=56)
    meter(ctx, "AWAKE KOALA PHOTOS", "WREN 1  ·  LEO 0" if t > 2.3 else "0", col=GREEN if t > 2.3 else YEL); wm(ctx)

def s4(ctx, t, d):
    mv.vgrad(ctx, '#fff3e0', '#ffd6a5')
    pop = ease(t / 0.4)
    wren(ctx, 540, 1640, 1.0 * (0.92 + 0.08 * pop), t, "wave")
    koala(ctx, 850, 1450 + 6 * math.sin(t * 2), 0.75, t, awake=1.0, wave=1.0)
    a = ease(t / 0.3)
    ctext(ctx, "Wren: “Just yawn, dear.”", 205 - (1 - a) * 20, 60, hexc('#22223b', a), maxw=940)
    ctext(ctx, "Leo: “I slept through it!”", 290, 60, hexc(RED, ease((t - 0.5) / 0.3)), maxw=940)
    a2 = ease((t - 1.0) / 0.3)
    mv.font(ctx, 54); s_ = "@wrentrips"; e = ctx.text_extents(s_)
    rrect(ctx, (W - e.x_advance) / 2 - 40, 400, e.x_advance + 80, 100, 50); ctx.set_source_rgba(*hexc(RED, a2)); ctx.fill()
    ctx.move_to((W - e.x_advance) / 2, 468); ctx.set_source_rgba(1, 1, 1, a2); ctx.show_text(s_)
    ctext(ctx, "Follow for more Leo & Wren", 560, 44, hexc('#5c2a1e', ease((t - 1.4) / 0.3)), bold=False)
    ctext(ctx, "Did you yawn too? Comment below", 625, 38, hexc('#5c2a1e', ease((t - 1.8) / 0.3)), bold=False, maxw=980)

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
        picks = [(s0, 0.0), (s0, 1.5), (s0, 3.2), (s1, 1.5), (s1, 3.2), (s2, 1.2), (s2, 3.5), (s3, 0.7), (s3, 1.45), (s3, 2.0), (s3, 2.35), (s3, 3.6), (s4, 0.1), (s4, 2.6)]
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

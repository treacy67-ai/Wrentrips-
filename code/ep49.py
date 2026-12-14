"""ep49 - Paris pavement cafe: Leo needs the Wi-Fi. The password on the sticker is 31 characters. Wrong. Plan A: type it slower: is that an O or a zero, an l, an I or a 1? 6 tries, 5 coffees. Plan B: stand on the chair and hunt for a signal: one bar... then a pigeon lands on the phone. Wren smiles at the waiter: 'Bonjour! Wi-Fi, s'il vous plait?' He writes it on a napkin: the password is 'bonjour'. Connected first try. 'Say bonjour first, love.'"""
import cairo, math, random, subprocess, os, sys
import make_video as mv
from make_video import W, H, hexc, circle, rrect, ctext, ease, wren
import ep4 as e4
from ep5 import kid
from ep7 import wm, header
from ep9 import bubble_ml, burst

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep49"))
os.makedirs(OUT, exist_ok=True)
RED = '#e63946'; YEL = '#ffd166'; GREEN = '#2a9d4b'; LGREEN = '#8be9a8'; NAVY = '#22223b'
def clamp01(x): return max(0.0, min(1.0, x))
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return ease(clamp01((t - a) / (b - a)))

GY = 1700
LX, LS = 640, 1.05          # Leo, s0-s2
WX, WS = 900, 1.0           # Wren, s0-s2
TBX, TBY = 420, 1440        # bistro table top centre
PW1, PW2 = "xK7#qO0!mZl2$wP4", "&vRI1@8|tY5^eQ9"   # 16 + 15 = 31 characters

def wbob(t): return math.sin(t * 2 * math.pi * 1.1) * 5
def kbob(t): return math.sin(t * 2 * math.pi * 1.6) * 3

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
    rrect(ctx, -e.x_advance / 2 - 18, -size * 0.95, e.x_advance + 36, size * 1.3, 18); ctx.set_source_rgba(1, 1, 1, 0.94 * a); ctx.fill()
    txt(ctx, s, 0, 0, size, hexc(col, a)); ctx.restore()

def wifi_icon(ctx, x, y, s, lvl, col, dim=(0.75, 0.75, 0.75, 1)):
    """lvl 0..3 arcs lit; (x, y) is the dot"""
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(9 * s)
    for k in range(3):
        r = (22 + k * 20) * s
        ctx.set_source_rgba(*(col if lvl > k else dim)); ctx.arc(x, y, r, math.radians(225), math.radians(315)); ctx.stroke()
    circle(ctx, x, y, 7 * s, col if lvl > 0 else dim)

# ------------------------------------------------------------ set
def cafe(ctx, t):
    g = cairo.LinearGradient(0, 0, 0, 700); g.add_color_stop_rgb(0, *hexc('#9fd3f5')[:3]); g.add_color_stop_rgb(1, *hexc('#d9effc')[:3])
    ctx.set_source(g); ctx.paint()
    # cream Haussmann facade with tall windows and iron balconies
    ctx.rectangle(0, 0, W, 760); ctx.set_source_rgba(*hexc('#efe0c2')); ctx.fill()
    for row, wy in enumerate((20, 330)):
        for wx in (70, 330, 590, 850):
            rrect(ctx, wx, wy, 160, 230, 10); ctx.set_source_rgba(*hexc('#5b7a99')); ctx.fill()
            ctx.set_line_width(6); ctx.set_source_rgba(1, 1, 1, 0.9); ctx.move_to(wx + 80, wy); ctx.line_to(wx + 80, wy + 230); ctx.stroke()
            ctx.rectangle(wx - 14, wy + 186, 188, 8); ctx.set_source_rgba(*hexc('#2b2d42')); ctx.fill()
            for k in range(9): ctx.rectangle(wx - 10 + k * 22, wy + 194, 4, 44); ctx.fill()
            ctx.rectangle(wx - 14, wy + 236, 188, 8); ctx.fill()
    ctx.rectangle(0, 586, W, 22); ctx.set_source_rgba(*hexc('#e2cfa9')); ctx.fill()
    # green shopfront fascia
    ctx.rectangle(0, 608, W, 112); ctx.set_source_rgba(*hexc('#1f4d3a')); ctx.fill()
    txt(ctx, "CAFÉ  LUMIÈRE", 540, 690, 54, hexc('#f2c14e'))
    # striped awning
    for k in range(12):
        x0 = k * 90
        ctx.move_to(x0, 720); ctx.line_to(x0 + 90, 720); ctx.line_to(x0 + 90, 790); ctx.arc(x0 + 45, 790, 45, 0, math.pi); ctx.close_path()
        ctx.set_source_rgba(*hexc(RED if k % 2 == 0 else '#fdf6ec')); ctx.fill()
    # shop windows
    ctx.rectangle(0, 790, W, 640); ctx.set_source_rgba(*hexc('#1f4d3a')); ctx.fill()
    for (x, w_) in ((40, 470), (570, 470)):
        ctx.save(); rrect(ctx, x, 840, w_, 560, 12); ctx.clip()
        g = cairo.LinearGradient(0, 840, 0, 1400); g.add_color_stop_rgb(0, *hexc('#ffe6b0')[:3]); g.add_color_stop_rgb(1, *hexc('#f3c37a')[:3])
        ctx.set_source(g); ctx.paint()
        for lx in (x + 110, x + 360):                                       # hanging lamps
            ctx.set_line_width(3); ctx.set_source_rgba(*hexc('#6b4423')); ctx.move_to(lx, 840); ctx.line_to(lx, 900); ctx.stroke()
            ctx.arc(lx, 930, 34, math.pi, 0); ctx.close_path(); ctx.set_source_rgba(*hexc('#6b4423')); ctx.fill()
            circle(ctx, lx, 936, 12, hexc('#fff3c4'))
        ctx.rectangle(x, 1180, w_, 20); ctx.set_source_rgba(*hexc('#8a5a2b')); ctx.fill()  # counter shelf
        for k in range(4): rrect(ctx, x + 40 + k * 110, 1130, 40, 50, 8); ctx.set_source_rgba(*hexc(['#7b2cbf', '#e63946', '#2a9d8f', '#ffb703'][k], 0.8)); ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.16)
        for x0 in (x + 60, x + 260):
            ctx.move_to(x0, 840); ctx.line_to(x0 + 70, 840); ctx.line_to(x0 - 150, 1400); ctx.line_to(x0 - 220, 1400); ctx.close_path(); ctx.fill()
        ctx.restore()
    # Wi-Fi sticker on the left window
    ctx.save(); ctx.translate(275, 980); ctx.rotate(-0.03)
    rrect(ctx, -215, -105, 430, 210, 16); ctx.set_source_rgba(1, 1, 1, 0.97); ctx.fill()
    ctx.set_line_width(4); ctx.set_source_rgba(*hexc('#1f4d3a')); rrect(ctx, -205, -95, 410, 190, 12); ctx.stroke()
    wifi_icon(ctx, -160, -40, 0.7, 3, hexc('#1f4d3a'))
    txt(ctx, "FREE WI-FI", 30, -48, 34, hexc('#1f4d3a'))
    mv.font(ctx, 26, True)
    txt(ctx, PW1, 0, 10, 29, hexc(NAVY)); txt(ctx, PW2, 0, 52, 29, hexc(NAVY))
    ctx.restore()
    # pavement
    ctx.rectangle(0, 1430, W, H - 1430); ctx.set_source_rgba(*hexc('#cfc6b8')); ctx.fill()
    ctx.set_source_rgba(*hexc('#bdb3a3'))
    for r, yy in enumerate(range(1450, H, 56)):
        for xx in range(-60, W + 60, 96):
            rrect(ctx, xx + (48 if r % 2 else 0), yy, 86, 46, 14); ctx.fill()

def cups(ctx, n):
    for k in range(n):
        x = TBX - 80 + (k % 3) * 80; y = TBY - 4 - (k // 3) * 44
        e4.ell(ctx, x, y, 36, 8, (1, 1, 1, 1))
        rrect(ctx, x - 20, y - 38, 40, 36, 10); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
        ctx.set_line_width(5); ctx.set_source_rgba(1, 1, 1, 1); ctx.arc(x + 22, y - 22, 9, -1.4, 1.4); ctx.stroke()
        e4.ell(ctx, x, y - 36, 17, 4, hexc('#6b3e26'))

def table(ctx, n_cups=0):
    ctx.rectangle(TBX - 10, TBY + 10, 20, GY - TBY - 30); ctx.set_source_rgba(*hexc('#2b2d42')); ctx.fill()
    e4.ell(ctx, TBX, GY - 16, 70, 12, hexc('#2b2d42'))
    e4.ell(ctx, TBX, TBY + 6, 150, 22, hexc('#9aa3b5'))
    e4.ell(ctx, TBX, TBY, 150, 22, hexc('#e9ecef'))
    cups(ctx, n_cups)

def bistro_chair(ctx, x, seat_y, s=1.0):
    ctx.set_line_width(10 * s); ctx.set_source_rgba(*hexc('#2b2d42'))
    for dx in (-60, 60): ctx.move_to(x + dx * s, seat_y); ctx.line_to(x + dx * 1.15 * s, GY - 6); ctx.stroke()
    rrect(ctx, x - 80 * s, seat_y - 18 * s, 160 * s, 30 * s, 12 * s); ctx.set_source_rgba(*hexc('#c0392b')); ctx.fill()
    for k in range(5): ctx.rectangle(x - 76 * s + k * 32 * s, seat_y - 16 * s, 14 * s, 26 * s); ctx.set_source_rgba(*hexc('#e8d5b0')); ctx.fill()

def phone(ctx, x, y, ang=0.0, glow=None):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    rrect(ctx, -24, -46, 48, 92, 10); ctx.set_source_rgba(*hexc('#1a1c2e')); ctx.fill()
    rrect(ctx, -19, -38, 38, 74, 6); ctx.set_source_rgba(*hexc(glow or '#8ecae6')); ctx.fill()
    ctx.restore()

def phone_ui(ctx, t, dots=0, status=None, scol=RED, bars=None, net="CAFE_LUMIERE", a=1.0, pw_text=None, x=560):
    """big phone-screen card, top right of the set"""
    if a <= 0: return
    y, w_, h_ = 690, 470, 300
    ctx.save(); ctx.translate(0, (1 - a) * 30)
    rrect(ctx, x + 6, y + 8, w_, h_, 34); ctx.set_source_rgba(0, 0, 0, 0.25 * a); ctx.fill()
    rrect(ctx, x, y, w_, h_, 34); ctx.set_source_rgba(*hexc('#1a1c2e', a)); ctx.fill()
    rrect(ctx, x + 14, y + 14, w_ - 28, h_ - 28, 24); ctx.set_source_rgba(*hexc('#f8f9fb', a)); ctx.fill()
    wifi_icon(ctx, x + 70, y + 92, 0.75, 3 if bars is None else bars, hexc('#1d6fd6', a), (0.78, 0.8, 0.85, a))
    txt(ctx, "Wi-Fi", x + 130, y + 72, 26, hexc('#8b93a7', a), center=False)
    txt(ctx, net, x + 130, y + 106, 30, hexc(NAVY, a), center=False)
    if bars is None:
        rrect(ctx, x + 40, y + 132, w_ - 80, 66, 16); ctx.set_source_rgba(*hexc('#e9ecef', a)); ctx.fill()
        if pw_text: txt(ctx, pw_text, x + 64, y + 178, 34, hexc(NAVY, a), center=False)
        else:
            for k in range(dots): circle(ctx, x + 66 + k * 14, y + 165, 5, hexc(NAVY, a))
            if int(t * 3) % 2 == 0 and dots < 26: ctx.rectangle(x + 60 + dots * 14, y + 146, 4, 38); ctx.set_source_rgba(*hexc('#1d6fd6', a)); ctx.fill()
    else:
        for k in range(4):
            bh = 30 + k * 22; on = bars > k
            rrect(ctx, x + 40 + k * 62, y + 200 - bh, 42, bh, 8); ctx.set_source_rgba(*hexc(GREEN if on else '#d5d9e0', a)); ctx.fill()
        txt(ctx, "SIGNAL", x + 375, y + 190, 28, hexc('#8b93a7', a))
    if status:
        txt(ctx, status, x + w_ / 2, y + 252, 32, hexc(scol, a))
    ctx.restore()

def wren_cup(ctx, t, expr="happy"):
    hand = (150, -330)
    wren(ctx, WX, GY, WS, t, "point", expr=expr, hand=hand)
    cx, cy = WX + hand[0] * WS, GY + (hand[1] + wbob(t)) * WS
    rrect(ctx, cx - 24, cy - 44, 48, 44, 12); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    ctx.set_line_width(6); ctx.set_source_rgba(1, 1, 1, 1); ctx.arc(cx + 26, cy - 24, 11, -1.4, 1.4); ctx.stroke()
    e4.ell(ctx, cx, cy + 2, 40, 8, (1, 1, 1, 1))
    for k in range(2):
        ph = (t * 0.9 + k * 0.5) % 1
        ctx.set_line_width(5); ctx.set_source_rgba(1, 1, 1, 0.7 * (1 - ph))
        ctx.move_to(cx - 8 + k * 16, cy - 52 - ph * 50); ctx.curve_to(cx - 18 + k * 16, cy - 68 - ph * 50, cx + 2 + k * 16, cy - 82 - ph * 50, cx - 8 + k * 16, cy - 98 - ph * 50); ctx.stroke()

def leo_std(ctx, t, expr, x=LX, s=LS, glow=None):
    h = (-30, -215)
    kid(ctx, x, GY, s, t, expr, h)
    px, py = x + h[0] * s, GY + (h[1] + kbob(t)) * s
    phone(ctx, px, py - 30, 0.0, glow)

def pigeon(ctx, x, y, s=1.0, flap=0.0, facing=-1):
    ctx.save(); ctx.translate(x, y); ctx.scale(s * facing, s)
    e4.ell(ctx, 0, 0, 52, 34, hexc('#8d99ae'))
    ctx.move_to(-46, -6); ctx.line_to(-86, -20); ctx.line_to(-84, 8); ctx.close_path(); ctx.set_source_rgba(*hexc('#6c7a91')); ctx.fill()   # tail
    circle(ctx, 40, -34, 22, hexc('#8d99ae'))
    e4.ell(ctx, 30, -14, 16, 12, hexc('#7fb59c'))                       # iridescent neck
    circle(ctx, 46, -38, 5, hexc('#ff8c42')); circle(ctx, 46, -38, 2.5, hexc('#2b2d42'))
    ctx.move_to(60, -36); ctx.line_to(76, -30); ctx.line_to(60, -26); ctx.close_path(); ctx.set_source_rgba(*hexc('#3d405b')); ctx.fill()
    ctx.set_line_width(4); ctx.set_source_rgba(*hexc('#e07a8f'))
    for fx in (-8, 12): ctx.move_to(fx, 30); ctx.line_to(fx, 46); ctx.stroke()
    ang = -0.3 - 1.1 * flap                                              # wing
    ctx.save(); ctx.translate(-6, -10); ctx.rotate(ang); e4.ell(ctx, -20, 0, 46, 18, hexc('#6c7a91')); ctx.restore()
    ctx.restore()

def waiter(ctx, x, gy, t, note=False):
    b = 4 * math.sin(t * 6)
    for dx in (-26, 26): rrect(ctx, x + dx - 18, gy - 260, 36, 250, 14); ctx.set_source_rgba(*hexc('#1d1d2c')); ctx.fill()
    for dx in (-30, 30): e4.ell(ctx, x + dx, gy - 6, 36, 16, hexc('#111111'))
    rrect(ctx, x - 78, gy - 520 + b, 156, 290, 40); ctx.set_source_rgba(*hexc('#1d1d2c')); ctx.fill()
    rrect(ctx, x - 70, gy - 380 + b, 140, 170, 20); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()        # long apron
    ctx.move_to(x - 34, gy - 520 + b); ctx.line_to(x + 34, gy - 520 + b); ctx.line_to(x, gy - 400 + b); ctx.close_path(); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    ctx.move_to(x - 24, gy - 500 + b); ctx.line_to(x, gy - 488 + b); ctx.line_to(x - 24, gy - 476 + b); ctx.close_path(); ctx.set_source_rgba(*hexc(RED)); ctx.fill()
    ctx.move_to(x + 24, gy - 500 + b); ctx.line_to(x, gy - 488 + b); ctx.line_to(x + 24, gy - 476 + b); ctx.close_path(); ctx.fill()
    circle(ctx, x, gy - 600 + b, 76, hexc('#e0ac85'))
    ctx.arc(x, gy - 618 + b, 78, math.pi, 0); ctx.close_path(); ctx.set_source_rgba(*hexc('#2a1a10')); ctx.fill()
    for dx in (-26, 26): circle(ctx, x + dx, gy - 600 + b, 8, hexc('#1d1d2c'))
    ctx.set_line_width(6); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgba(*hexc('#2a1a10'))  # moustache
    ctx.move_to(x - 30, gy - 572 + b); ctx.curve_to(x - 12, gy - 584 + b, x - 4, gy - 580 + b, x, gy - 574 + b)
    ctx.move_to(x + 30, gy - 572 + b); ctx.curve_to(x + 12, gy - 584 + b, x + 4, gy - 580 + b, x, gy - 574 + b); ctx.stroke()
    ctx.set_source_rgba(*hexc('#1d1d2c')); ctx.arc(x, gy - 562 + b, 16, 0.3, math.pi - 0.3); ctx.stroke()
    ctx.set_line_width(40); ctx.set_source_rgba(*hexc('#1d1d2c'))
    if note:
        ctx.move_to(x - 70, gy - 480 + b); ctx.line_to(x - 150, gy - 520 + b); ctx.stroke(); circle(ctx, x - 156, gy - 522 + b, 22, hexc('#e0ac85'))
    # tea towel over the other arm
    ctx.move_to(x + 70, gy - 480 + b); ctx.line_to(x + 96, gy - 330 + b); ctx.stroke()
    rrect(ctx, x + 80, gy - 420 + b, 40, 110, 8); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()

# ------------------------------------------------------------ scenes
def s0(ctx, t, d):
    cafe(ctx, t)
    table(ctx, 1)
    wren_cup(ctx, t, "happy")
    fail = t >= 1.9
    leo_std(ctx, t, "smug" if t < 1.9 else ("shock" if t < 3.0 else "flat"), glow='#ffb3b8' if fail else None)
    dots = int(26 * clamp01((t - 0.2) / 1.6))
    phone_ui(ctx, t, dots, "INCORRECT PASSWORD" if fail and (t > 2.3 or int(t * 8) % 2 == 0) else None)
    if 1.9 < t < 2.25: burst(ctx, LX - 32, 1420, 1 - (t - 1.9) / 0.35, 120)
    bubble_ml(ctx, 520, 1190, ["Is that an O", "or a zero?!"], 42, ramp(t, 2.5, 2.7), (LX - 20, GY - 395 * LS))
    header(ctx, ease(t / 0.2 + 1), "PARIS. CAFÉ WI-FI.", "The password:", "31 characters.", -0.3, t, main_size=58)
    meter(ctx, "ATTEMPTS", "1", col=RED if fail else YEL); wm(ctx)

S1_F = [0.95, 1.65, 2.35, 3.05, 3.75]          # 5 more fails
def s1(ctx, t, d):
    cafe(ctx, t)
    nf = sum(1 for f in S1_F if t >= f)
    table(ctx, 1 + nf)
    wren_cup(ctx, t, "happy")
    last = max([f for f in S1_F if t >= f], default=-9)
    flashing = t - last < 0.45
    nxt = min([f for f in S1_F if f > t], default=None)
    dots = 26 if flashing else (int(26 * clamp01(1 - (nxt - t) / 0.5)) if nxt else 26)
    leo_std(ctx, t, "shock" if flashing else "flat", glow='#ffb3b8' if flashing else None)
    phone_ui(ctx, t, 0 if t < 0.45 else dots, "INCORRECT PASSWORD" if flashing or t > 3.75 else None)
    if flashing: burst(ctx, LX - 32, 1420, 1 - (t - last) / 0.45, 100)
    bubble_ml(ctx, 520, 1190, ["An l, an I", "or a 1?!"], 44, ramp(t, 0.2, 0.35) * (1 - ramp(t, 1.5, 1.6)), (LX - 20, GY - 395 * LS))
    bubble_ml(ctx, 560, 1090, ["Another café", "crème, love?"], 40, ramp(t, 1.8, 1.95) * (1 - ramp(t, 3.0, 3.1)), (WX - 95, GY - 600 * WS))
    bubble_ml(ctx, 520, 1190, ["Oui. Merci.", "Help."], 46, ramp(t, 3.4, 3.55), (LX - 20, GY - 395 * LS))
    header(ctx, ease(t / 0.2), "PLAN A: TYPE IT SLOWER", "Squint. Retype. Squint.", "6 tries. 6 coffees.", 1.4, t, main_size=52)
    meter(ctx, "ATTEMPTS", "%d" % (1 + nf), col=RED); wm(ctx)

S2_CLIMB, S2_LAND = 0.7, 2.3
def s2(ctx, t, d):
    cafe(ctx, t)
    table(ctx, 6)
    wren_cup(ctx, t, "shock" if 2.3 < t < 3.0 else "happy")
    up = ramp(t, 0.2, S2_CLIMB)
    seat = 1520
    bistro_chair(ctx, LX, seat + 20, 1.0)
    gy = lerp(GY, seat, up)
    h = (lerp(-30, 40, up), lerp(-215, -470, up))
    sway = 10 * math.sin(t * 5) * up
    kid(ctx, LX + sway, gy, LS, t, "smug" if 1.3 < t < S2_LAND else ("shock" if t >= S2_LAND and t < 3.2 else "flat"), h)
    px, py = LX + sway + h[0] * LS, gy + (h[1] + kbob(t)) * LS - 40
    phone(ctx, px, py, 0.0, '#ffb3b8' if t > S2_LAND else '#8be9a8' if t > 1.3 else None)
    # pigeon flies in from the right and lands on the phone
    k = clamp01((t - 1.7) / (S2_LAND - 1.7))
    if t > 1.7:
        bx = lerp(1150, px, ease(k)); by = lerp(820, py - 70, ease(k)) - 120 * math.sin(math.pi * k)
        flap = (math.sin(t * 30) * 0.5 + 0.5) if k < 1 else 0.0
        pigeon(ctx, bx, by, 0.9, flap, -1)
        if S2_LAND < t < S2_LAND + 0.35: burst(ctx, px, py - 60, 1 - (t - S2_LAND) / 0.35, 110)
    bars = 0 if t < 0.9 else (1 if t < S2_LAND else 0)
    phone_ui(ctx, t, bars=bars, net="searching..." if bars == 0 else "HOTEL_LOBBY_5G", status="1 BAR!" if 1.3 < t < S2_LAND else ("NO SIGNAL" if t >= S2_LAND else None), scol=GREEN if t < S2_LAND else RED, a=1.0, x=50)
    sfx(ctx, "COO.", 830, 860, ramp(t, 2.45, 2.55), '#6c7a91', 48, 0.12)
    bubble_ml(ctx, 300, 1110, ["Pigeon. Off.", "My. Wi-Fi."], 44, ramp(t, 2.9, 3.05), (LX - 50, gy - 330 * LS))
    header(ctx, ease(t / 0.2), "PLAN B: FIND A SIGNAL", "Up on the chair.", "One bar... one pigeon.", 1.4, t, main_size=56)
    meter(ctx, "SIGNAL", ["0 bars", "1 bar"][bars], col=GREEN if bars else RED); wm(ctx)

# s3: Wren asks the waiter nicely; Leo steps aside
S3X, S3S = 580, 1.0
L3X, L3S = 385, 0.9
T_NOTE, T_OK = 1.55, 2.15
def s3(ctx, t, d):
    cafe(ctx, t)
    wx = lerp(1250, 920, ramp(t, 0.0, 0.6))
    has_note = t >= T_NOTE
    waiter(ctx, wx, GY, t if t < 0.6 else 0, note=(1.15 < t < T_NOTE + 0.1))
    # note travels from waiter's hand to Wren's hand
    hand = (150, -330)
    whx, why = S3X + hand[0] * S3S, GY + (hand[1] + wbob(t)) * S3S
    if 1.15 < t:
        k = ramp(t, 1.15, T_NOTE)
        nx, ny = lerp(wx - 156, whx + 20, k), lerp(GY - 540, why - 60, k)
        rrect(ctx, nx - 50, ny - 34, 100, 68, 8); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
        ctx.set_line_width(4); ctx.set_source_rgba(*hexc('#1d6fd6'))
        for j in range(3): ctx.move_to(nx - 34, ny - 14 + j * 14); ctx.line_to(nx + 30 - j * 14, ny - 14 + j * 14); ctx.stroke()
    wren(ctx, S3X, GY, S3S, t, "point", expr="happy", hand=hand)
    if T_OK < t < T_OK + 0.4: burst(ctx, L3X - 27, 1477, 1 - (t - T_OK) / 0.4, 140)
    leo_std(ctx, t, "shock" if T_OK < t < 3.1 else "flat", x=L3X, s=L3S, glow='#8be9a8' if t > T_OK else None)
    # big phone card: password filled in, connected
    if t >= T_NOTE: phone_ui(ctx, t, pw_text="bonjour", status="CONNECTED" if t >= T_OK else None, scol=GREEN)
    wtop = (S3X + 20, GY - 705 * S3S)
    bubble_ml(ctx, 780, 860, ["Bonjour! Wi-Fi,", "s'il vous plaît?"], 42, ramp(t, 0.45, 0.6) * (1 - ramp(t, 1.4, 1.5)), (S3X + 60, GY - 700))
    bubble_ml(ctx, 290, 1120, ["THAT'S the", "password?!"], 44, ramp(t, 2.25, 2.4) * (1 - ramp(t, 3.05, 3.15)), (L3X, GY - 395 * L3S))
    bubble_ml(ctx, 270, 1130, ["Say bonjour", "first, love."], 44, ramp(t, 3.15, 3.3), (S3X - 60, GY - 640))
    header(ctx, ease(t / 0.2), "WREN'S TURN", "One word for the waiter.", "First try.", 1.0, t, main_size=56)
    meter(ctx, "WREN'S ATTEMPTS", "1", col=LGREEN if t >= T_OK else YEL); wm(ctx)

def s4(ctx, t, d):
    mv.vgrad(ctx, '#fff3e0', '#ffd6a5')
    pop = ease(t / 0.4)
    wren(ctx, 540, 1640, 1.0 * (0.92 + 0.08 * pop), t, "wave")
    wifi_icon(ctx, 850, 1560 - 14 * abs(math.sin(t * 3)), 1.6, 1 + int(t * 3) % 3, hexc(RED), hexc('#f4b6a0'))
    a = ease(t / 0.3)
    ctext(ctx, "Wren: “Say bonjour first.”", 205 - (1 - a) * 20, 58, hexc('#22223b', a), maxw=1000)
    ctext(ctx, "Leo: “I drank SIX coffees.”", 290, 58, hexc(RED, ease((t - 0.5) / 0.3)), maxw=1000)
    a2 = ease((t - 1.0) / 0.3)
    mv.font(ctx, 54); s_ = "@wrentrips"; e = ctx.text_extents(s_)
    rrect(ctx, (W - e.x_advance) / 2 - 40, 400, e.x_advance + 80, 100, 50); ctx.set_source_rgba(*hexc(RED, a2)); ctx.fill()
    ctx.move_to((W - e.x_advance) / 2, 468); ctx.set_source_rgba(1, 1, 1, a2); ctx.show_text(s_)
    ctext(ctx, "Follow for more Leo & Wren", 560, 44, hexc('#5c2a1e', ease((t - 1.4) / 0.3)), bold=False)
    ctext(ctx, "Tag a friend who forgets to say bonjour", 625, 36, hexc('#5c2a1e', ease((t - 1.8) / 0.3)), bold=False, maxw=1000)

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
        picks = [(s0, 0.0), (s0, 1.2), (s0, 3.0), (s1, 1.0), (s1, 2.4), (s1, 4.0), (s2, 1.0), (s2, 2.0), (s2, 3.4), (s3, 0.9), (s3, 1.4), (s3, 2.6), (s3, 3.6), (s4, 2.6)]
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

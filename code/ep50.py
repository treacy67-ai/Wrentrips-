"""ep50 - Bowling alley: Leo: 'I'm a natural.' First ball: gutter. Plan A: spin it like the pros: hook left, gutter; hook right, gutter; gutter again. 'This lane is crooked!' Plan B: full power run-up... he forgets to let go and slides down the lane with the ball, stops 1 m short of the pins. They wobble. None fall. FOUL. Wren wheels over the kids' ramp, one gentle nudge: the ball crawls down the lane at 2 km/h... and all ten pins go down. STRIKE. 'Slow and steady, love.'"""
import cairo, math, random, subprocess, os, sys
import make_video as mv
from make_video import W, H, hexc, circle, rrect, ctext, ease, wren
import ep4 as e4
from ep5 import kid
from ep7 import wm, header
from ep9 import bubble_ml, burst

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep50"))
os.makedirs(OUT, exist_ok=True)
RED = '#e63946'; YEL = '#ffd166'; GREEN = '#2a9d4b'; LGREEN = '#8be9a8'; NAVY = '#22223b'
PINK = '#ff4fa3'; CYAN = '#38e1ff'
def clamp01(x): return max(0.0, min(1.0, x))
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return ease(clamp01((t - a) / (b - a)))

GY = 1700
LX, LS = 610, 1.0           # Leo, s0-s1
WX, WS = 900, 1.0           # Wren, s0-s2
LEO_BALL = '#3a86ff'; WREN_BALL = '#9b5de5'

def wbob(t): return math.sin(t * 2 * math.pi * 1.1) * 5
def kbob(t): return math.sin(t * 2 * math.pi * 1.6) * 3

# ------------------------------------------------------------ lane geometry (simple perspective)
LCX, NY, FY, HW = 360, 1480, 880, 200
def sc(p): return 1.0 / (1.0 + 1.5 * p)                      # 1.0 near .. 0.4 far
def ly(p): return FY + (NY - FY) * (sc(p) - 0.4) / 0.6
def lx(p, l, off=0.0): return LCX + (l + off) * HW * sc(p)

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
def pin(ctx, x, y, s, ang=0.0):
    """bowling pin standing on (x, y); rotates about its base"""
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    ctx.move_to(-12, 0); ctx.curve_to(-30, -30, -28, -52, -14, -70); ctx.curve_to(-8, -80, -8, -88, -12, -98)
    ctx.curve_to(-16, -118, 16, -118, 12, -98); ctx.curve_to(8, -88, 8, -80, 14, -70)
    ctx.curve_to(28, -52, 30, -30, 12, 0); ctx.close_path()
    ctx.set_source_rgba(1, 1, 1, 1); ctx.fill_preserve(); ctx.set_line_width(2.5); ctx.set_source_rgba(*hexc('#b8bfcc')); ctx.stroke()
    for yy in (-80, -88): ctx.rectangle(-10, yy, 20, 4); ctx.set_source_rgba(*hexc(RED)); ctx.fill()
    ctx.restore()

def ball(ctx, x, y, r, col, rot=0.0):
    circle(ctx, x, y, r, hexc(col))
    g = cairo.RadialGradient(x - r * 0.35, y - r * 0.4, r * 0.1, x, y, r)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.55); g.add_color_stop_rgba(0.5, 1, 1, 1, 0.0); g.add_color_stop_rgba(1, 0, 0, 0, 0.25)
    ctx.set_source(g); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()
    # finger holes roll over the top
    for k, (dx, dy) in enumerate(((-0.22, 0), (0.22, 0), (0, 0.32))):
        yy = math.sin(rot) * r * 0.55 + dy * r * math.cos(rot)
        if math.cos(rot) > -0.2:
            e4.ell(ctx, x + dx * r, y + yy - r * 0.15, r * 0.11, r * 0.11 * max(0.3, math.cos(rot)), hexc('#10132b', 0.85))

def scoreboard(ctx, leo_marks, wren_mark="", flash=0.0):
    x, y, w_, h_ = 610, 612, 420, 214
    ctx.set_line_width(6); ctx.set_source_rgba(*hexc('#2b2d42'))
    for dx in (90, 330): ctx.move_to(x + dx, 600); ctx.line_to(x + dx, y); ctx.stroke()
    rrect(ctx, x, y, w_, h_, 18); ctx.set_source_rgba(*hexc('#14162b')); ctx.fill()
    ctx.set_line_width(4); ctx.set_source_rgba(*hexc(CYAN, 0.8)); rrect(ctx, x + 8, y + 8, w_ - 16, h_ - 16, 12); ctx.stroke()
    for row, (name, marks, total, col) in enumerate((("LEO", leo_marks, "0", '#ff8fa3'), ("WREN", [wren_mark] if wren_mark else [], "X" if wren_mark else "", LGREEN))):
        yy = y + 30 + row * 92
        txt(ctx, name, x + 26, yy + 44, 30, hexc(col), center=False)
        for k in range(6):
            bx = x + 124 + k * 40
            rrect(ctx, bx, yy + 8, 36, 46, 6); ctx.set_source_rgba(1, 1, 1, 0.1); ctx.fill()
            if k < len(marks):
                m = marks[k]
                c = RED if m in ("-", "F") else LGREEN
                if m == "X" and flash > 0: rrect(ctx, bx - 4, yy + 4, 44, 54, 8); ctx.set_source_rgba(*hexc(YEL, flash)); ctx.fill()
                txt(ctx, m, bx + 18, yy + 44, 30, hexc(c))
        rrect(ctx, x + 370 - 6, yy + 8, 44, 46, 6); ctx.set_source_rgba(1, 1, 1, 0.18); ctx.fill()
        txt(ctx, total, x + 386, yy + 44, 30, hexc(YEL))

def alley(ctx, t, leo_marks=(), wren_mark="", flash=0.0):
    # dark neon wall
    g = cairo.LinearGradient(0, 0, 0, FY); g.add_color_stop_rgb(0, *hexc('#1b1040')[:3]); g.add_color_stop_rgb(1, *hexc('#3a1d6e')[:3])
    ctx.set_source(g); ctx.paint()
    for k, (yy, c) in enumerate(((640, PINK), (690, CYAN))):
        glow = 0.75 + 0.25 * math.sin(t * 4 + k * 2)
        ctx.set_line_width(14); ctx.set_source_rgba(*hexc(c, 0.25 * glow)); ctx.move_to(0, yy); ctx.line_to(W, yy); ctx.stroke()
        ctx.set_line_width(5); ctx.set_source_rgba(*hexc(c, glow)); ctx.move_to(0, yy); ctx.line_to(W, yy); ctx.stroke()
    # stars on the wall
    r = random.Random(50)
    for _ in range(14):
        sx, sy = r.uniform(20, W - 20), r.uniform(590, 760)
        tw = 0.5 + 0.5 * math.sin(t * 5 + sx)
        circle(ctx, sx, sy, 3 + 2 * tw, hexc('#ffffff', 0.5 + 0.4 * tw))
    # masking unit over the pin decks
    ctx.rectangle(0, 760, W, FY - 760 + 6); ctx.set_source_rgba(*hexc('#0e0b24')); ctx.fill()
    for k in range(7):
        cx = LCX + (k - 3) * 2.6 * HW * 0.4
        ctx.set_line_width(5); ctx.set_source_rgba(*hexc(PINK if k % 2 else CYAN, 0.9))
        ctx.arc(cx, 880, 70, math.pi, 2 * math.pi); ctx.stroke()
    # lanes (centre lane + neighbours)
    for off in (-2.6, 0.0, 2.6):
        # gutters + capping
        ctx.move_to(lx(0, -1.35, off), NY); ctx.line_to(lx(0, 1.35, off), NY); ctx.line_to(lx(1, 1.35, off), FY); ctx.line_to(lx(1, -1.35, off), FY); ctx.close_path()
        ctx.set_source_rgba(*hexc('#3a3d52')); ctx.fill()
        for sg in (-1, 1):
            ctx.move_to(lx(0, sg * 1.0, off), NY); ctx.line_to(lx(0, sg * 1.25, off), NY); ctx.line_to(lx(1, sg * 1.25, off), FY); ctx.line_to(lx(1, sg * 1.0, off), FY); ctx.close_path()
            ctx.set_source_rgba(*hexc('#23253a')); ctx.fill()
        # wood
        ctx.move_to(lx(0, -1, off), NY); ctx.line_to(lx(0, 1, off), NY); ctx.line_to(lx(1, 1, off), FY); ctx.line_to(lx(1, -1, off), FY); ctx.close_path()
        g = cairo.LinearGradient(0, FY, 0, NY); g.add_color_stop_rgb(0, *hexc('#c98f4f')[:3]); g.add_color_stop_rgb(1, *hexc('#f1c27d')[:3])
        ctx.set_source(g); ctx.fill()
        ctx.set_line_width(1.5); ctx.set_source_rgba(*hexc('#a86d35', 0.45))
        for k in range(1, 10):
            l = -1 + k * 0.2; ctx.move_to(lx(0, l, off), NY); ctx.line_to(lx(1, l, off), FY); ctx.stroke()
        # shine
        ctx.move_to(lx(0, -0.2, off), NY); ctx.line_to(lx(0, 0.3, off), NY); ctx.line_to(lx(1, 0.1, off), FY); ctx.line_to(lx(1, -0.05, off), FY); ctx.close_path()
        ctx.set_source_rgba(1, 1, 1, 0.13); ctx.fill()
        # arrows
        for k in range(5):
            l = -0.6 + k * 0.3; p = 0.28
            ax, ay = lx(p, l, off), ly(p)
            ctx.move_to(ax, ay - 16 * sc(p)); ctx.line_to(ax - 8 * sc(p), ay + 8 * sc(p)); ctx.line_to(ax + 8 * sc(p), ay + 8 * sc(p)); ctx.close_path()
            ctx.set_source_rgba(*hexc('#7a3e2b', 0.7)); ctx.fill()
    # approach floor + foul line
    ctx.rectangle(0, NY, W, 120); ctx.set_source_rgba(*hexc('#e8b673')); ctx.fill()
    ctx.rectangle(0, NY, W, 8); ctx.set_source_rgba(*hexc('#10132b')); ctx.fill()
    for k in range(5):
        circle(ctx, LCX - 160 + k * 80, NY + 40, 5, hexc('#7a3e2b', 0.6))
    # retro carpet
    ctx.rectangle(0, NY + 120, W, H - NY - 120); ctx.set_source_rgba(*hexc('#2d1b5e')); ctx.fill()
    r = random.Random(7)
    for _ in range(40):
        cx, cy = r.uniform(0, W), r.uniform(NY + 135, H)
        c = r.choice((PINK, CYAN, YEL))
        ctx.save(); ctx.translate(cx, cy); ctx.rotate(r.uniform(0, 3))
        if r.random() < 0.5: ctx.rectangle(-14, -4, 28, 8)
        else: ctx.arc(0, 0, 9, 0, 2 * math.pi)
        ctx.set_source_rgba(*hexc(c, 0.55)); ctx.fill(); ctx.restore()
    # neighbour pins (decor)
    for off in (-2.6, 2.6): draw_pins(ctx, t, off=off)
    scoreboard(ctx, list(leo_marks), wren_mark, flash)

PINS = [(r, (k - r / 2) * 0.32) for r in range(4) for k in range(r + 1)]    # (row, lateral)
def pin_p(row): return 0.9 + 0.035 * row
def draw_pins(ctx, t, off=0.0, fall=None, wobble=0.0):
    """fall: function(i) -> 0..1 fall progress (None = standing)"""
    order = sorted(range(len(PINS)), key=lambda i: -PINS[i][0])
    for i in order:
        row, l = PINS[i]; p = pin_p(row)
        x, y, s = lx(p, l, off), ly(p), sc(p) * 1.15
        ang = 0.0; dx = dy = 0.0
        if wobble: ang = wobble * math.sin(t * 22 + i * 1.7)
        if fall:
            f = fall(i)
            if f > 0:
                d = 1 if (l > 0 or (l == 0 and i % 2)) else -1
                ang = d * 1.45 * ease(f); dx = d * 26 * f * s; dy = -18 * math.sin(math.pi * min(f, 1)) * s
        pin(ctx, x + dx, y + dy, s, ang)

def ball_on_lane(ctx, p, l, col, rot):
    s = sc(p); r = 40 * s
    e4.ell(ctx, lx(p, l), ly(p) + 2, r * 0.9, r * 0.25, (0, 0, 0, 0.25))
    ball(ctx, lx(p, l), ly(p) - r, r, col, rot)

def gutter_l(raw):
    """lateral that falls into the gutter and stays there"""
    if raw > 1.0: return 1.12
    if raw < -1.0: return -1.12
    return raw

def roll(ctx, t, t0, dur, lat, col):
    """ball rolls p 0->1 over dur; lat(p) gives lateral. returns p (or None when not on lane)"""
    if t < t0: return None
    p = (t - t0) / dur
    if p > 1.0: return None
    ball_on_lane(ctx, p, lat(p), col, p * 30)
    return p

def wren_cup(ctx, t, expr="happy", x=WX, s=WS):
    hand = (150, -330)
    wren(ctx, x, GY, s, t, "point", expr=expr, hand=hand)
    cx, cy = x + hand[0] * s, GY + (hand[1] + wbob(t)) * s
    rrect(ctx, cx - 24, cy - 44, 48, 44, 12); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    ctx.set_line_width(6); ctx.set_source_rgba(1, 1, 1, 1); ctx.arc(cx + 26, cy - 24, 11, -1.4, 1.4); ctx.stroke()
    e4.ell(ctx, cx, cy + 2, 40, 8, (1, 1, 1, 1))
    for k in range(2):
        ph = (t * 0.9 + k * 0.5) % 1
        ctx.set_line_width(5); ctx.set_source_rgba(1, 1, 1, 0.7 * (1 - ph))
        ctx.move_to(cx - 8 + k * 16, cy - 52 - ph * 50); ctx.curve_to(cx - 18 + k * 16, cy - 68 - ph * 50, cx + 2 + k * 16, cy - 82 - ph * 50, cx - 8 + k * 16, cy - 98 - ph * 50); ctx.stroke()

HOLD, SWING = (-10, -215), (-120, -110)
def leo_throw(ctx, t, t_sw, expr, x=LX, s=LS, has_ball=True):
    """Leo swings at t_sw (0.3 s) and releases; returns hand position"""
    k = ramp(t, t_sw, t_sw + 0.3)
    back = ramp(t, t_sw + 0.6, t_sw + 1.0)
    h = (lerp(lerp(HOLD[0], SWING[0], k), HOLD[0], back), lerp(lerp(HOLD[1], SWING[1], k), HOLD[1], back))
    kid(ctx, x, GY, s, t, expr, h)
    hx, hy = x + h[0] * s, GY + (h[1] + kbob(t)) * s
    if has_ball: ball(ctx, hx, hy - 4 * s, 40 * s, LEO_BALL, 0.3)
    return hx, hy

def release_arc(ctx, t, t_rel, l0, x0, y0):
    """ball flies from Leo's hand to the foul line in 0.18 s"""
    k = clamp01((t - t_rel) / 0.18)
    if 0 <= t - t_rel <= 0.18:
        bx = lerp(x0, lx(0, l0), k); by = lerp(y0 - 4, ly(0) - 40, k)
        ball(ctx, bx, by, 40, LEO_BALL, k * 3)

def gutter_tag(ctx, t, t_hit, x, y):
    a = ramp(t, t_hit, t_hit + 0.12) * (1 - ramp(t, t_hit + 0.9, t_hit + 1.0))
    sfx(ctx, "GUTTER!", x, y, a, RED, 40, -0.08)

# ------------------------------------------------------------ scenes
S0_SW = 0.55
def s0(ctx, t, d):
    marks = ["-"] if t > 2.15 else []
    alley(ctx, t, marks)
    draw_pins(ctx, t)
    wren_cup(ctx, t, "happy")
    p = roll(ctx, t, S0_SW + 0.48, 1.15, lambda p: gutter_l(0.55 + 1.3 * p * p), LEO_BALL)
    expr = "smug" if t < 1.45 else ("shock" if t < 2.7 else "flat")
    hx, hy = leo_throw(ctx, t, S0_SW, expr, has_ball=t < S0_SW + 0.3)
    release_arc(ctx, t, S0_SW + 0.3, 0.55, hx, hy)
    gutter_tag(ctx, t, 1.4, 560, 1180)
    bubble_ml(ctx, 330, 700, ["That was a", "warm-up ball."], 42, ramp(t, 2.6, 2.75), (LX - 20, GY - 385 * LS))
    header(ctx, ease(t / 0.2 + 1), "BOWLING NIGHT", "Leo: “I'm a natural.”", "Watch his first ball.", -0.3, t, main_size=58)
    meter(ctx, "LEO'S SCORE", "0", col=RED if t > 1.4 else YEL); wm(ctx)

S1_SW = [0.25, 1.55, 2.85]
S1_LAT = [lambda p: gutter_l(0.5 - 2.4 * p * p), lambda p: gutter_l(-0.3 + 2.2 * p * p), lambda p: gutter_l(0.6 - 2.8 * p * p)]
S1_HIT = [1.25, 2.6, 3.8]
def s1(ctx, t, d):
    done = sum(1 for h in S1_HIT if t >= h + 0.3)
    alley(ctx, t, ["-"] * (1 + done))
    draw_pins(ctx, t)
    wren_cup(ctx, t, "happy")
    cur = max([i for i, sw in enumerate(S1_SW) if t >= sw], default=0)
    for i, sw in enumerate(S1_SW):
        roll(ctx, t, sw + 0.48, 1.1, S1_LAT[i], LEO_BALL)
    sw = S1_SW[cur]
    expr = "smug" if (t - sw) < 0.9 else "shock"
    hx, hy = leo_throw(ctx, t, sw, expr, has_ball=not (sw + 0.3 <= t < sw + 1.05) )
    release_arc(ctx, t, sw + 0.3, [0.5, -0.3, 0.6][cur], hx, hy)
    # spin lines on release
    if sw + 0.3 < t < sw + 0.7:
        a = 1 - (t - sw - 0.3) / 0.4
        ctx.set_line_width(6); ctx.set_source_rgba(*hexc(CYAN, a))
        for k in range(3): ctx.arc(lx(0, 0.2), ly(0) - 40, 60 + k * 16, -2.6 + k * 0.3, -1.2 + k * 0.3); ctx.stroke()
    for i, h in enumerate(S1_HIT): gutter_tag(ctx, t, h, 170 if i != 1 else 560, 1170)
    bubble_ml(ctx, 330, 700, ["This lane", "is crooked!"], 44, ramp(t, 1.55, 1.7) * (1 - ramp(t, 2.75, 2.85)), (LX - 20, GY - 385 * LS))
    bubble_ml(ctx, 330, 700, ["Course it is,", "love."], 44, ramp(t, 3.0, 3.15), (WX - 60, GY - 640 * WS))
    header(ctx, ease(t / 0.2), "PLAN A: SPIN IT LIKE A PRO", "Big hook. Lots of spin.", "Left gutter. Right gutter.", 1.4, t, main_size=54)
    meter(ctx, "GUTTER BALLS", "%d" % (1 + sum(1 for h in S1_HIT if t >= h)), col=RED); wm(ctx)

# s2: run-up, forgets to let go, slides down the lane
S2_RUN, S2_DIVE, S2_STOP, S2_DROP = 0.55, 1.15, 2.35, 3.0
def s2(ctx, t, d):
    foul = t >= S2_STOP + 0.25
    alley(ctx, t, ["-"] * 4 + (["F"] if foul else []))
    # pins wobble when Leo arrives, none fall
    wob = 0.18 * (1 - ramp(t, S2_STOP, S2_STOP + 1.1)) if t > S2_STOP else 0.0
    up = (0, -430)
    if t < S2_DIVE:
        back = ramp(t, 0.0, S2_RUN)
        x = lerp(LX, 690, back) if t < S2_RUN else lerp(690, lx(0, 0.1), ramp(t, S2_RUN, S2_DIVE))
        h = (lerp(HOLD[0], 0, back), lerp(HOLD[1], -430, back))
        draw_pins(ctx, t)
        wren_cup(ctx, t, "happy")
        kid(ctx, x, GY - 50 * math.sin(math.pi * ramp(t, S2_RUN, S2_DIVE)), LS, t * 3 if t > S2_RUN else t, "smug", h)
        bx, by = x + h[0] * LS, GY - 50 * math.sin(math.pi * ramp(t, S2_RUN, S2_DIVE)) + (h[1] + kbob(t)) * LS
        ball(ctx, bx, by - lerp(4, 36, back), 40, LEO_BALL, 0.2)
    else:
        k = clamp01((t - S2_DIVE) / (S2_STOP - S2_DIVE)); p = 0.78 * (1 - (1 - k) ** 2)
        s = sc(p) * LS; x = lx(p, 0.1); y = ly(p) + 10 * s
        draw_pins(ctx, t, wobble=wob)
        # dropped ball rolls into the gutter
        if t >= S2_DROP:
            q = p + (t - S2_DROP) / 1.6
            if q < 1.0: ball_on_lane(ctx, q, gutter_l(0.1 + 6 * (q - p) ** 1.3), LEO_BALL, q * 20)
        # skid lines
        if t < S2_STOP + 0.1:
            ctx.set_line_width(5 * s); ctx.set_source_rgba(1, 1, 1, 0.7)
            for j in (-1, 0, 1):
                ctx.move_to(x + j * 22 * s, y + 20 * s); ctx.line_to(x + j * 30 * s, y + 110 * s); ctx.stroke()
        ctx.save(); ctx.translate(x, y); ctx.rotate(-0.12 * (1 - ramp(t, S2_STOP, S2_STOP + 0.4))); ctx.translate(-x, -y)
        kid(ctx, x, y, s, t, "shock" if t < 3.4 else "flat", up)
        ctx.restore()
        if t < S2_DROP:
            ball(ctx, x, y + (up[1] - 36) * s, 40 * s, LEO_BALL, 0.2)
        wren_cup(ctx, t, "shock" if t < S2_STOP + 0.8 else "happy")
    sfx(ctx, "FOUL!", 560, 1010, ramp(t, S2_STOP + 0.25, S2_STOP + 0.4), RED, 46, -0.08)
    bubble_ml(ctx, 270, 1060, ["I'm OK!"], 42, ramp(t, 2.55, 2.7) * (1 - ramp(t, 3.4, 3.5)), (lx(0.78, 0.1) - 30, ly(0.78) - 150 * sc(0.78)))
    bubble_ml(ctx, 380, 1180, ["Love, you let", "go of the BALL."], 42, ramp(t, 3.55, 3.7), (WX - 60, GY - 640 * WS))
    header(ctx, ease(t / 0.2), "PLAN B: FULL POWER", "Big run-up. Big release...", "He forgot to let go.", 1.3, t, main_size=54)
    meter(ctx, "PINS DOWN", "0", col=RED); wm(ctx)

# s3: Wren's turn with the kids' ramp
S3X, S3S = 640, 1.0
L3X, L3S = 940, 0.92
T_PUSH, T_LANE, T_HIT = 0.7, 1.0, 2.65
RTOP, RBOT = (785, 1318), (455, 1452)
def ramp_prop(ctx, a):
    ox = (1 - a) * 500
    ctx.save(); ctx.translate(ox, 0)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(10); ctx.set_source_rgba(*hexc('#8d99ae'))
    for (fx, fy), ly_ in (((RTOP[0] - 10, RTOP[1] + 20), 1590), ((RTOP[0] - 70, RTOP[1] + 44), 1585), ((RBOT[0] + 40, RBOT[1] + 6), 1500)):
        ctx.move_to(fx, fy); ctx.line_to(fx + 6, ly_); ctx.stroke()
    ctx.set_line_width(14); ctx.set_source_rgba(*hexc('#ffd166'))
    ctx.move_to(RTOP[0], RTOP[1] - 14); ctx.line_to(RBOT[0], RBOT[1] - 14); ctx.stroke()
    ctx.set_source_rgba(*hexc('#f4a300')); ctx.move_to(RTOP[0], RTOP[1] + 14); ctx.line_to(RBOT[0], RBOT[1] + 14); ctx.stroke()
    # little smiley sticker = kids' ramp
    circle(ctx, RTOP[0] - 90, RTOP[1] + 60, 22, hexc(YEL)); circle(ctx, RTOP[0] - 97, RTOP[1] + 55, 3, hexc(NAVY)); circle(ctx, RTOP[0] - 83, RTOP[1] + 55, 3, hexc(NAVY))
    ctx.set_line_width(3); ctx.set_source_rgba(*hexc(NAVY)); ctx.arc(RTOP[0] - 90, RTOP[1] + 60, 12, 0.3, math.pi - 0.3); ctx.stroke()
    ctx.restore()

def s3(ctx, t, d):
    hit = t >= T_HIT
    alley(ctx, t, ["-"] * 4 + ["F"], "X" if t >= T_HIT + 0.35 else "", flash=ramp(t, T_HIT + 0.35, T_HIT + 0.5) * (1 - ramp(t, T_HIT + 1.0, T_HIT + 1.3)))
    def fall(i):
        row, l = PINS[i]
        return clamp01((t - T_HIT - row * 0.07 - abs(l) * 0.1) / 0.3)
    # Wren's ball: down the ramp, then a slow crawl to the pins
    bp = None
    if t >= T_LANE:
        k = clamp01((t - T_LANE) / (T_HIT - T_LANE))
        bp = 0.89 * (1 - (1 - k) ** 1.25)
    if bp is not None and bp > 0.86 and not hit: pass
    if hit:
        q = 0.89 + (t - T_HIT) * 0.15
        if q < 1.0: ball_on_lane(ctx, q, 0.0, WREN_BALL, q * 12)
        draw_pins(ctx, t, fall=fall)
    else:
        draw_pins(ctx, t)
        if bp is not None: ball_on_lane(ctx, bp, lerp(0.42, 0.0, min(1, bp / 0.6)), WREN_BALL, bp * 12)
    if T_HIT < t < T_HIT + 0.35: burst(ctx, LCX, ly(0.93) - 40, 1 - (t - T_HIT) / 0.35, 120)
    # Wren nudges
    push = ramp(t, T_PUSH - 0.15, T_PUSH) * (1 - ramp(t, T_PUSH + 0.2, T_PUSH + 0.5))
    hand = (150 - 20 * push, -330 + 20 * push)
    wren(ctx, S3X, GY, S3S, t, "cheer" if t > T_HIT + 0.4 else "point", expr="happy", hand=hand)
    ramp_prop(ctx, ramp(t, 0.0, 0.5))
    if t < T_LANE:
        k = clamp01((t - T_PUSH) / (T_LANE - T_PUSH))
        bx, by = lerp(RTOP[0] - 10, RBOT[0], k * k), lerp(RTOP[1] - 50, RBOT[1] - 50, k * k)
        bx += (1 - ramp(t, 0.0, 0.5)) * 500
        ball(ctx, bx, by, 40, WREN_BALL, k * 4)
    kid(ctx, L3X, GY, L3S, t, "shock" if (1.3 < t < 2.4 or t > T_HIT) else "flat", (-10, -190))
    sfx(ctx, "STRIKE!", LCX + 60, 800, ramp(t, T_HIT + 0.3, T_HIT + 0.45), GREEN, 64, -0.08)
    bubble_ml(ctx, 900, 1075, ["It's going", "to STOP!"], 44, ramp(t, 1.4, 1.55) * (1 - ramp(t, 2.4, 2.5)), (L3X - 30, GY - 380 * L3S))
    bubble_ml(ctx, 330, 1010, ["Slow and", "steady, love."], 44, ramp(t, 3.15, 3.3), (S3X - 50, GY - 650 * S3S))
    header(ctx, ease(t / 0.2), "WREN'S TURN", "The kids' ramp. One nudge.", "Top speed: 2 km/h.", 1.0, t, main_size=54)
    spd = "%d km/h" % max(1, int(round(lerp(4, 1, clamp01((t - T_LANE) / (T_HIT - T_LANE)))))) if T_LANE <= t < T_HIT else ("10 PINS" if hit else "...")
    meter(ctx, "WREN'S BALL" if not hit else "PINS DOWN", spd, col=LGREEN if hit else YEL); wm(ctx)

def s4(ctx, t, d):
    mv.vgrad(ctx, '#fff3e0', '#ffd6a5')
    pop = ease(t / 0.4)
    wren(ctx, 540, 1640, 1.0 * (0.92 + 0.08 * pop), t, "wave")
    pin(ctx, 820, 1600, 1.6, 0.25 * math.sin(t * 3))
    ball(ctx, 900, 1560, 46, WREN_BALL, t * 2)
    a = ease(t / 0.3)
    ctext(ctx, "Wren: “Slow and steady, love.”", 205 - (1 - a) * 20, 58, hexc('#22223b', a), maxw=1000)
    ctext(ctx, "Leo: “I got ZERO. Zero!”", 290, 58, hexc(RED, ease((t - 0.5) / 0.3)), maxw=1000)
    a2 = ease((t - 1.0) / 0.3)
    mv.font(ctx, 54); s_ = "@wrentrips"; e = ctx.text_extents(s_)
    rrect(ctx, (W - e.x_advance) / 2 - 40, 400, e.x_advance + 80, 100, 50); ctx.set_source_rgba(*hexc(RED, a2)); ctx.fill()
    ctx.move_to((W - e.x_advance) / 2, 468); ctx.set_source_rgba(1, 1, 1, a2); ctx.show_text(s_)
    ctext(ctx, "Follow for more Leo & Wren", 560, 44, hexc('#5c2a1e', ease((t - 1.4) / 0.3)), bold=False)
    ctext(ctx, "Tag a friend who bowls like Leo", 625, 38, hexc('#5c2a1e', ease((t - 1.8) / 0.3)), bold=False, maxw=1000)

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
        picks = [(s0, 0.0), (s0, 1.2), (s0, 3.0), (s1, 1.0), (s1, 2.2), (s1, 3.6), (s2, 0.9), (s2, 1.8), (s2, 2.8), (s2, 3.9), (s3, 0.8), (s3, 1.9), (s3, 3.0), (s4, 2.6)]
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

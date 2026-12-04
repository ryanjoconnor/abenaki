"""Abenaki README graphics.

Every skier, phone ending and code drawn here is invented. The day words, their colours, the pulse and its
contrast rule are the site's own, worked out by `pulse_steps`, a line-for-line port of `pulseSteps` in
excerpts/pass-rules.ts.
"""
import math
import pathlib
import sys
from kit import *  # noqa: F403

OUT = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "assets")

# The club's own colours (its stylesheet): night skiing under the lights, the yellow of its logo, snow.
NIGHT = "#101822"
NIGHT_SOFT = "#1b2734"
YELLOW = "#ffd603"
SNOW = "#f7f6f3"
SLATE = "#5b6672"
CLUB_INK = "#0a0a0a"

# The 13 day marks, as the site has them: word, band colour, the day's own ink.
DAY_MARKS = [
    ("CARVE", "#1F5C3A", "#FFFFFF"), ("SUMMIT", "#1D4ED8", "#FFFFFF"), ("GLADE", "#FFD603", "#000000"),
    ("CORDUROY", "#5C3A1E", "#FFFFFF"), ("POWDER", "#E0F2FE", "#000000"), ("MOGUL", "#6D28D9", "#FFFFFF"),
    ("CHAIRLIFT", "#A3E635", "#000000"), ("TRAIL", "#0F766E", "#FFFFFF"), ("RIDGE", "#FB923C", "#000000"),
    ("SLALOM", "#F472B6", "#000000"), ("ROPE TOW", "#000000", "#FFD603"), ("BLUEBIRD", "#38BDF8", "#000000"),
    ("WAFFLE HUT", "#C98A2E", "#000000"),
]
PULSE_SECONDS = 3

# The day drawn: Saturday 9 January 2027, whose mark is SUMMIT (dayMark("2027-01-09")).
DAY_LABEL = "Saturday, January 9"
MARK = DAY_MARKS[1]


def day_mark(day):
    """dayMark: days since 1970, so consecutive days never share a mark."""
    import datetime as dt
    n = (dt.date.fromisoformat(day) - dt.date(1970, 1, 1)).days
    return DAY_MARKS[n % len(DAY_MARKS)]


# ---------------------------------------------------------------- the pulse (a port of pulseSteps)

def _rgb(h):
    n = int(h[1:], 16)
    return [(n >> 16) & 255, (n >> 8) & 255, n & 255]


def _to_white(c, f):
    return [v + (255 - v) * f for v in c]


def luminance(c):
    def lin(v):
        s = v / 255
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4
    r, g, b = c
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def contrast(a, b):
    hi, lo = sorted([luminance(a), luminance(b)], reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def pulse_steps(bg_hex, ink_hex, n=48):
    bg = _rgb(bg_hex)
    whiteness = lambda at: (1 - math.cos(2 * math.pi * at)) / 2
    band = lambda at: _to_white(bg, whiteness(at))
    times = [i / n for i in range(n + 1)]
    tie = math.sqrt(1.05 * 0.05) - 0.05
    if luminance(bg) < tie:
        lo, hi = 0.0, 0.5
        for _ in range(60):
            mid = (lo + hi) / 2
            if luminance(band(mid)) < tie:
                lo = mid
            else:
                hi = mid
        times += [hi, 1 - hi]
        times.sort()
    own = _rgb(ink_hex)
    others = [[255, 255, 255], [0, 0, 0]]
    out = []
    for i, at in enumerate(times):
        frm, to = band(at), band(times[min(i + 1, len(times) - 1)])
        worst = lambda ink: min(contrast(ink, frm), contrast(ink, to))
        if worst(own) >= 4.5:
            ink = own
        else:
            ink = others[0]
            for c in others[1:]:
                if worst(c) > worst(ink):
                    ink = c
        out.append((at, frm, ink))
    return out


def _pct(at):
    return f"{float(f'{at * 100:.3f}'):g}%"


def _css_rgb(c):
    return "rgb(" + ",".join(str(math.floor(v + 0.5)) for v in c) + ")"  # Math.round, not Python's round-half-even


def pulse_css(mark, name):
    """The site's two keyframes for one mark, with `fill` where the page has background-color and color."""
    steps = pulse_steps(mark[1], mark[2])
    bg = "".join(f"{_pct(at)}{{fill:{_css_rgb(b)}}}" for at, b, _ in steps)
    ink = "".join(f"{_pct(at)}{{fill:{_css_rgb(k)}}}" for at, _, k in steps)
    return (f"@keyframes {name}-bg{{{bg}}}@keyframes {name}-ink{{{ink}}}"
            f".{name}-bg{{animation:{name}-bg {PULSE_SECONDS}s linear infinite}}"
            f".{name}-ink{{animation:{name}-ink {PULSE_SECONDS}s step-end infinite}}")


# ---------------------------------------------------------------- shared drawing

def odometer(x, y, *, size, fill, cls, lh=None, start=7):
    """The seconds of a live clock: two digit strips stepping, clipped to one line. `x` is the tens digit's left."""
    lh = lh or round(size * 1.3)
    w = size * 0.6
    cid = f"odo{abs(hash((x, y))) % 9999}"
    top = y - size
    css = (f"@keyframes {cid}u{{to{{transform:translateY(-{10 * lh}px)}}}}@keyframes {cid}t{{to{{transform:translateY(-{6 * lh}px)}}}}"
           f".{cid}u{{animation:{cid}u 10s steps(10) infinite;animation-delay:-{start}s}}"
           f".{cid}t{{animation:{cid}t 60s steps(6) infinite;animation-delay:-{start}s}}")
    tens = "".join(text(x, y + i * lh, str(i % 6), size=size, weight=600, fill=fill, cls=cls) for i in range(7))
    units = "".join(text(x + w, y + i * lh, str(i % 10), size=size, weight=600, fill=fill, cls=cls) for i in range(11))
    body = (f"<clipPath id='{cid}c'><rect x='{x - 2}' y='{top - 2}' width='{2 * w + 6}' height='{lh}'/></clipPath>"
            f"<g clip-path='url(#{cid}c)' data-odo='1'><g class='{cid}t anim'>{tens}</g><g class='{cid}u anim'>{units}</g></g>")
    return body, css, x + 2 * w


def phone_frame(x, y, w, h, *, body="#05080c", edge=None, edge_op=.22, r=40):
    edge = edge or PAPER
    return (f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='{r}' fill='{body}' stroke='{edge}' stroke-opacity='{edge_op}' stroke-width='1.5'/>")


def confirmation(sx, sy, sw, sh, *, cid, scale=1.0, details=True, start=7):
    """The confirmation screen as the site draws it, at (sx, sy). Returns (svg, css)."""
    s = scale
    word, bg, ink = MARK
    out, css = [], [pulse_css(MARK, cid)]
    out.append(f"<clipPath id='{cid}-scr'><rect x='{sx}' y='{sy}' width='{sw}' height='{sh}' rx='{30 * s}'/></clipPath>")
    out.append(f"<g clip-path='url(#{cid}-scr)'>")
    out.append(f"<rect x='{sx}' y='{sy}' width='{sw}' height='{sh}' fill='{SNOW}'/>")
    bh = 180 * s
    out.append(f"<rect class='{cid}-bg anim' x='{sx}' y='{sy}' width='{sw}' height='{bh}' fill='{bg}'/>")
    ik = f"{cid}-ink anim"
    # the status bar and the island
    out.append(text(sx + 24 * s, sy + 22 * s, "9:41", size=12 * s, weight=600, fill=ink, cls=ik))
    out.append(f"<rect x='{sx + sw / 2 - 38 * s}' y='{sy + 9 * s}' width='{76 * s}' height='{22 * s}' rx='{11 * s}' fill='#000'/>")
    bx = sx + sw - 24 * s
    out.append(f"<rect class='{ik}' x='{bx - 22 * s}' y='{sy + 13 * s}' width='{20 * s}' height='{10 * s}' rx='{2.5 * s}' fill='{ink}'/>")
    pad = 16 * s
    out.append(text(sx + pad, sy + 106 * s, "Checked in", size=31 * s, weight=700, fill=ink, ls=-.8 * s, cls=ik))
    out.append(text(sx + pad, sy + 134 * s, DAY_LABEL, size=13.5 * s, weight=700, fill=ink, cls=ik))
    ry = sy + 160 * s
    pre = text(sx + pad, ry, "9:41:", size=13.5 * s, weight=600, fill=ink, cls=ik)
    # place the seconds right after "9:41:" (its width at this size)
    odo, ocss, end = odometer(round(sx + pad + 29.5 * s, 1), ry, size=13.5 * s, fill=ink, cls=ik, start=start)
    css.append(ocss)
    out.append(pre + odo)
    out.append(text(end + 0.5 * s, ry, "am", size=13.5 * s, weight=600, fill=ink, cls=ik))
    out.append(text(sx + sw - pad, ry, word, size=13.5 * s, weight=700, fill=ink, anchor="end", ls=2.6 * s, cls=ik))
    if details:
        cx, cw = sx + 14 * s, sw - 28 * s
        y = sy + bh + 12 * s
        for name, prog, at in [("Sam Example", "Alpine Development Team", "9:38am"), ("Alex Example", "Learn to Ski", "9:38am")]:
            out.append(f"<rect x='{cx}' y='{y}' width='{cw}' height='{86 * s}' rx='{6 * s}' fill='#fff' stroke='{CLUB_INK}' stroke-width='{2 * s}'/>")
            out.append(text(cx + 12 * s, y + 26 * s, name, size=16.5 * s, weight=700, fill=CLUB_INK))
            out.append(text(cx + 12 * s, y + 44 * s, prog, size=11.5 * s, weight=500, fill=SLATE))
            out.append(f"<text x='{cx + 12 * s}' y='{y + 62 * s}' font-size='{11.5 * s}' font-weight='500' fill='{CLUB_INK}'>Checked in at "
                       f"<tspan font-weight='700'>{at}</tspan></text>")
            out.append(text(cx + 12 * s, y + 77 * s, "Season pass on file", size=11.5 * s, weight=700, fill=CLUB_INK))
            y += 94 * s
        y += 2 * s
        hw = (cw - 10 * s) / 2
        for i, (lab, val) in enumerate([("Phone ending", "0123"), ("Code", "K7M2QX")]):
            bx = cx + i * (hw + 10 * s)
            out.append(f"<rect x='{bx}' y='{y}' width='{hw}' height='{50 * s}' rx='{3 * s}' fill='{NIGHT}' fill-opacity='.06'/>")
            out.append(text(bx + 9 * s, y + 17 * s, lab, size=10.5 * s, weight=500, fill=SLATE))
            out.append(text(bx + 9 * s, y + 40 * s, val, size=18 * s, weight=700, fill=CLUB_INK, ls=2.6 * s))
        y += 72 * s
        out.append(text(sx + sw / 2, y, "Show this screen at the lodge desk", size=11.5 * s, weight=700, fill=CLUB_INK, anchor="middle"))
        out.append(text(sx + sw / 2, y + 15 * s, "by 10:38am for your pass.", size=11.5 * s, weight=700, fill=CLUB_INK, anchor="middle"))
    out.append(f"<rect x='{sx + sw / 2 - 48 * s}' y='{sy + sh - 10 * s}' width='{96 * s}' height='{4 * s}' rx='{2 * s}' fill='{CLUB_INK}' fill-opacity='.8'/>")
    out.append("</g>")
    return "".join(out), "".join(css)


# ---------------------------------------------------------------- hero

def hero():
    px, py, pw, ph = 704, 40, 264, 520
    sx, sy, sw, sh = px + 11, py + 11, pw - 22, ph - 22
    b = [phone_frame(px, py, pw, ph, r=44)]
    scr, css = confirmation(sx, sy, sw, sh, cid="hp")
    b.append(scr)
    # callouts, each led to what it names
    cx = 1004
    b.append(text(cx, 66, "PARENT CHECK-IN", size=13.5, weight=700, fill=YELLOW, ls=2.2))
    notes = [
        (112, "It breathes", ["To white and back,", "every three seconds"]),
        (215, "Word and clock", ["Today’s word on every phone;", "the seconds tick"]),
        (300, "Only their own skiers", ["The server re-checks", "every box ticked"]),
        (458, "Its own code", ["The desk can look it up"]),
        (508, "Good for one hour", ["Timed by the database,", "never by the phone"]),
    ]
    for ty, head, sub in notes:
        b.append(f"<line x1='{px + pw + 4}' y1='{ty}' x2='{cx - 14}' y2='{ty}' stroke='{PAPER}' stroke-opacity='.38' stroke-width='1.2'/>")
        b.append(f"<circle cx='{px + pw + 4}' cy='{ty}' r='3.2' fill='{YELLOW}'/>")
        b.append(text(cx, ty + 5, head, size=17, weight=700, fill=PAPER))
        b.append(lines(cx, ty + 27, sub, size=14.5, lh=19, weight=500, fill=PAPER, opacity=.66))
    return agent_hero(card=NIGHT, eyebrow_fill=YELLOW, eyebrow="BUILT WITH CODING AGENTS", label="SKI CLUB", name="Abenaki",
                      subtitle=["A real ski club runs on it.", "I built it with coding agents."], numeral="06",
                      right="\n".join(b), css=css,
                      title="Abenaki: a real ski club runs on it, and I built it with coding agents",
                      desc="On the right, a phone shows a parent's check-in confirmation as the club's site draws it, with invented "
                           "skiers. The band at the top reads Checked in, Saturday, January 9, a clock ticking to the second, and "
                           "today's word, SUMMIT, on today's colour, blue. The band breathes to white and back every three seconds, "
                           "and its text switches from white to black and back so it always reads. Below it: two skiers, each "
                           "checked in at 9:38am with a season pass on file, the phone's last four digits, a six-character code, "
                           "and Show this screen at the lodge desk by 10:38am for your pass. Callouts: it breathes; word and clock; "
                           "its own code; good for one hour, timed by the database, never by the phone.")



# ---------------------------------------------------------------- stats

def stats(theme):
    return stat_strip(theme, [
        ("43", " days", ["from first commit to", "the live site"]),
        ("780", None, ["pull requests,", "770 merged"]),
        ("1,243", None, ["changes, all but 6", "co-written with Claude"]),
        ("540", None, ["automated tests, run", "offline in 8 seconds"]),
        ("4", None, ["digits: all a parent", "types to check in"]),
    ], title="Abenaki at a glance",
        desc="43 days from first commit to the live site. 780 pull requests, 770 merged. 1,243 changes, all but 6 co-written "
             "with Claude. 540 automated tests, run offline in 8 seconds. 4 digits: all a parent types to check in.")


# ---------------------------------------------------------------- the mini screens

def club_header(w, title="Check in", s=1.0):
    return (f"<rect width='{w}' height='{86 * s}' fill='{NIGHT}'/>"
            + text(16 * s, 54 * s, "ABENAKI SKI TEAM", size=9.5 * s, weight=700, fill=YELLOW, ls=1.6 * s)
            + text(16 * s, 76 * s, title, size=22 * s, weight=700, fill=SNOW, ls=-.4 * s))


def tick_box(x, y, sz):
    return (f"<rect x='{x}' y='{y}' width='{sz}' height='{sz}' rx='3' fill='{CLUB_INK}'/>"
            f"<path d='M{x + sz * .24} {y + sz * .52} L{x + sz * .43} {y + sz * .7} L{x + sz * .77} {y + sz * .3}' fill='none' "
            f"stroke='#fff' stroke-width='{sz * .14:.2f}' stroke-linecap='round' stroke-linejoin='round'/>")


def yellow_button(x, y, w, label, h=44):
    return (f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='3' fill='{YELLOW}'/>"
            + text(x + w / 2, y + h / 2 + 5.5, label, size=15, weight=700, fill=CLUB_INK, anchor="middle"))


def fake_qr(x, y, size, seed=7):
    """A QR-like pattern that is not a code: finder squares and pseudo-random modules. Nothing to scan."""
    n = 25
    m = size / n
    out = [f"<rect x='{x}' y='{y}' width='{size}' height='{size}' fill='#fff'/>"]
    st = seed
    for r in range(n):
        for c in range(n):
            st = (st * 1103515245 + 12345) & 0x7fffffff
            in_finder = (r < 8 and c < 8) or (r < 8 and c >= n - 8) or (r >= n - 8 and c < 8)
            mid = abs(r - n // 2) <= 4 and abs(c - n // 2) <= 4
            if not in_finder and not mid and (st >> 16) % 2:
                out.append(f"<rect x='{x + c * m:.2f}' y='{y + r * m:.2f}' width='{m + .05:.2f}' height='{m + .05:.2f}' fill='{CLUB_INK}'/>")
    for fx, fy in [(0, 0), (n - 7, 0), (0, n - 7)]:
        X, Y = x + fx * m, y + fy * m
        out.append(f"<rect x='{X + m / 2:.2f}' y='{Y + m / 2:.2f}' width='{6 * m:.2f}' height='{6 * m:.2f}' fill='none' stroke='{CLUB_INK}' stroke-width='{m:.2f}'/>")
        out.append(f"<rect x='{X + 2 * m:.2f}' y='{Y + 2 * m:.2f}' width='{3 * m:.2f}' height='{3 * m:.2f}' fill='{CLUB_INK}'/>")
    c = x + size / 2
    out.append(f"<circle cx='{c}' cy='{y + size / 2}' r='{size * .16}' fill='{CLUB_INK}'/>")
    out.append(f"<circle cx='{c}' cy='{y + size / 2}' r='{size * .1}' fill='{YELLOW}'/>")
    return "".join(out)


def screen_scan(W, H):
    b = [f"<rect width='{W}' height='{H}' fill='#20252c'/>"]
    pw, ph = 168, 200
    x0, y0 = (W - pw) / 2, 120
    b.append(f"<rect x='{x0}' y='{y0}' width='{pw}' height='{ph}' rx='10' fill='{YELLOW}' transform='rotate(-4 {W / 2} {y0 + ph / 2})'/>")
    b.append(f"<g transform='rotate(-4 {W / 2} {y0 + ph / 2})'>{fake_qr(x0 + 19, y0 + 35, 130)}</g>")
    for sx_, sy_, dx, dy in [(40, 92, 1, 1), (W - 40, 92, -1, 1), (40, 352, 1, -1), (W - 40, 352, -1, -1)]:
        b.append(f"<path d='M{sx_} {sy_ + 26 * dy} V{sy_} H{sx_ + 26 * dx}' fill='none' stroke='#fff' stroke-width='4' stroke-linecap='round'/>")
    b.append(f"<rect class='scan anim' x='44' y='100' width='{W - 88}' height='3' rx='1.5' fill='{YELLOW}' opacity='.85'/>")
    b.append(f"<rect x='{W / 2 - 92}' y='392' width='184' height='34' rx='17' fill='{YELLOW}'/>")
    b.append(text(W / 2, 414, "abenakiskiteam.org", size=13.5, weight=700, fill=CLUB_INK, anchor="middle"))
    return "".join(b)


def screen_digits(W, H):
    b = [f"<rect width='{W}' height='{H}' fill='{SNOW}'/>", club_header(W)]
    b.append(text(16, 124, "Last four digits of your phone", size=13.5, weight=700, fill=CLUB_INK))
    b.append(f"<rect x='16' y='136' width='{W - 32}' height='62' rx='3' fill='#fff' stroke='{CLUB_INK}' stroke-width='2'/>")
    b.append(text(W / 2 + 6, 180, "0123", size=34, weight=600, fill=CLUB_INK, anchor="middle", ls=13))
    b.append(text(16, 218, "The phone number you registered with.", size=10.5, weight=500, fill=SLATE))
    b.append(yellow_button(16, 236, W - 32, "Find my skiers"))
    return "".join(b)


def screen_pick(W, H):
    b = [f"<rect width='{W}' height='{H}' fill='{SNOW}'/>", club_header(W)]
    b.append(text(16, 122, "Who’s skiing today?", size=15, weight=700, fill=CLUB_INK))
    y = 136
    for name, prog in [("Sam Example", "Alpine Development Team"), ("Alex Example", "Learn to Ski")]:
        b.append(f"<rect x='16' y='{y}' width='{W - 32}' height='62' rx='6' fill='#fff6c2' stroke='{CLUB_INK}' stroke-width='2'/>")
        b.append(tick_box(30, y + 19, 24))
        b.append(text(66, y + 28, name, size=14.5, weight=700, fill=CLUB_INK))
        b.append(text(66, y + 46, prog, size=10.5, weight=500, fill=SLATE))
        y += 72
    b.append(yellow_button(16, y + 6, W - 32, "Check in"))
    b.append(lines(16, y + 70, ["Confirmations close one hour after", "check in. Please pick up your passes", "before the window closes."],
                   size=10, lh=13.5, weight=500, fill=SLATE))
    return "".join(b)


def mini_phone(x, y, inner, *, w=150, h=300, edge, s):
    """A phone at (x, y), w x h, with `inner` drawn in a 242 x 498 screen scaled to fit."""
    sw, sh = w - 14, h - 14
    cid = f"mp{x}"
    return (phone_frame(x, y, w, h, r=24, edge=edge, edge_op=.3)
            + f"<clipPath id='{cid}'><rect x='{x + 7}' y='{y + 7}' width='{sw}' height='{sh}' rx='18'/></clipPath>"
            + f"<g clip-path='url(#{cid})'><g transform='translate({x + 7} {y + 7}) scale({s:.4f})'>{inner}</g></g>"
            + f"<rect x='{x + w / 2 - 20}' y='{y + 13}' width='40' height='11' rx='5.5' fill='#000'/>")


# ---------------------------------------------------------------- from the parking lot to a paper pass

def flow(theme):
    t = THEMES[theme]
    ink = t["ink"]
    W, H = 1200, 640
    b, css = [], [".scan{animation:scan 2.4s ease-in-out infinite alternate}@keyframes scan{to{transform:translateY(236px)}}"]
    b.append(text(64, 64, "PARENT CHECK-IN", size=15, weight=700, fill=RED, ls=2.4))
    b.append(f"<text x='62' y='114' font-size='38' font-weight='600' fill='{ink}' letter-spacing='-1'>From the parking lot to a paper pass."
             f"<tspan fill='{t['muted']}'> No sign-in, no app.</tspan></text>")
    cols = [64 + i * 218 for i in range(5)]
    py, pw, ph = 166, 150, 300
    s = (pw - 14) / 242
    screens = [screen_scan(242, 498), screen_digits(242, 498), screen_pick(242, 498)]
    for i, inner in enumerate(screens):
        b.append(mini_phone(cols[i] + 25, py, inner, edge=ink, s=s))
    conf, ccss = confirmation(0, 0, 242, 498, cid="fl", start=31)
    css.append(ccss)
    b.append(mini_phone(cols[3] + 25, py, conf, edge=ink, s=s))
    # the desk: a screen with today's word, and the paper pass
    dx = cols[4] + 4
    b.append(f"<rect x='{dx}' y='{py + 20}' width='192' height='128' rx='10' fill='{t['panel']}' stroke='{ink}' stroke-opacity='.5' stroke-width='2'/>")
    b.append(f"<rect x='{dx + 10}' y='{py + 30}' width='172' height='108' rx='4' fill='#fff'/>")
    b.append(text(dx + 22, py + 54, "CHECK-INS · TODAY", size=10, weight=700, fill=SLATE, ls=1.2))
    b.append(text(dx + 22, py + 74, DAY_LABEL, size=12.5, weight=700, fill=CLUB_INK))
    b.append(text(dx + 22, py + 116, MARK[0], size=34, weight=700, fill=CLUB_INK, ls=1))
    b.append(f"<path d='M{dx + 76} {py + 148} L{dx + 70} {py + 170} H{dx + 122} L{dx + 116} {py + 148}' fill='{t['panel']}' stroke='{ink}' stroke-opacity='.5' stroke-width='2'/>")
    # a paper pass, handed over
    tx, ty = dx + 28, py + 196
    b.append(f"<g transform='rotate(-6 {tx + 68} {ty + 40})'>"
             f"<rect x='{tx}' y='{ty}' width='136' height='82' rx='6' fill='#fffdf4' stroke='{ink}' stroke-opacity='.55' stroke-width='1.6'/>"
             f"<line x1='{tx + 98}' y1='{ty + 6}' x2='{tx + 98}' y2='{ty + 76}' stroke='{CLUB_INK}' stroke-opacity='.35' stroke-dasharray='3 4'/>"
             f"<circle cx='{tx + 117}' cy='{ty + 41}' r='6' fill='none' stroke='{CLUB_INK}' stroke-opacity='.45' stroke-width='1.4'/>"
             + text(tx + 12, ty + 30, "DAY PASS", size=13, weight=700, fill=CLUB_INK, ls=1.6)
             + f"<rect x='{tx + 12}' y='{ty + 44}' width='70' height='5' rx='2.5' fill='{CLUB_INK}' fill-opacity='.18'/>"
             + f"<rect x='{tx + 12}' y='{ty + 56}' width='52' height='5' rx='2.5' fill='{CLUB_INK}' fill-opacity='.18'/></g>")
    # arrows between the steps
    for i in range(4):
        ax0, ax1 = cols[i] + 25 + pw + 10, cols[i + 1] + 25 - 12 if i < 3 else cols[4] - 6
        ay = py + ph / 2
        b.append(f"<line x1='{ax0}' y1='{ay}' x2='{ax1 - 4}' y2='{ay}' stroke='{ink}' stroke-opacity='.45' stroke-width='2'/>")
        b.append(f"<polygon points='{ax1},{ay} {ax1 - 9},{ay - 5.5} {ax1 - 9},{ay + 5.5}' fill='{ink}' fill-opacity='.6'/>")
    steps = [
        ("Scan the sign", ["A QR code on the hill", "opens the page"]),
        ("Four digits", ["The last four of a phone", "the club has. No sign-in"]),
        ("Tick who’s skiing", ["The family’s skiers come", "up already ticked"]),
        ("Show the screen", ["Today’s colour and word,", "breathing; the clock ticks"]),
        ("Get the pass", ["The desk matches the", "word and hands it over"]),
    ]
    for i, (head, sub) in enumerate(steps):
        x = cols[i] + 4
        y = py + ph + 46
        b.append(f"<circle cx='{x + 13}' cy='{y - 6}' r='13' fill='{RED if i == 0 else ink}'/>")
        b.append(text(x + 13, y - 1, str(i + 1), size=14, weight=700, fill=t["bg"], anchor="middle"))
        b.append(text(x + 36, y, head, size=18, weight=700, fill=ink))
        b.append(lines(x, y + 30, sub, size=14.5, lh=20, weight=500, fill=t["muted"]))
    b.append(f"<line x1='64' y1='{H - 62}' x2='{W - 64}' y2='{H - 62}' stroke='{ink}' stroke-opacity='.14'/>")
    b.append(text(64, H - 30, "From the second day the phone remembers the family for the season, so the scan opens straight on step 3.",
                  size=15, weight=500, fill=t["muted"]))
    return svg(W, H, "\n".join(b), css="".join(css) + REDUCED_MOTION,
               title="Parent check-in, from the parking lot to a paper pass",
               desc="Five steps, drawn with invented skiers. 1, scan the sign: a QR code on the hill opens the check-in page. 2, "
                    "four digits: the parent types the last four digits of a phone the club has for the family; there is no "
                    "sign-in. 3, tick who's skiing: the family's skiers come up already ticked, with a Check in button and the "
                    "line Confirmations close one hour after check in. 4, show the screen: the confirmation, in today's colour "
                    "and word, breathing, with the clock ticking. 5, get the pass: the desk's screen shows today's word, the desk "
                    "matches it and hands over a paper day pass. From the second day the phone remembers the family for the "
                    "season, so the scan opens straight on step 3.")


# ---------------------------------------------------------------- hard to fake

def fake(theme):
    t = THEMES[theme]
    ink = t["ink"]
    W, H = 1200, 760
    b = []
    b.append(text(64, 64, "HARD TO FAKE", size=15, weight=700, fill=RED, ls=2.4))
    b.append(f"<text x='62' y='114' font-size='38' font-weight='600' fill='{ink}' letter-spacing='-1'>A screenshot stands still."
             f"<tspan fill='{t['muted']}'> A real check-in keeps moving.</tspan></text>")
    # the thirteen marks
    b.append(text(64, 178, "TODAY’S WORD AND COLOUR", size=12.5, weight=700, fill=t["muted"], ls=1.8))
    for i, (word, bg, wink) in enumerate(DAY_MARKS):
        cx, cy = 64 + (i % 2) * 182, 194 + (i // 2) * 50
        b.append(f"<rect x='{cx}' y='{cy}' width='172' height='40' rx='6' fill='{bg}' stroke='{ink}' stroke-opacity='.14'/>")
        b.append(text(cx + 86, cy + 25.5, word, size=14, weight=700, fill=wink, anchor="middle", ls=2))
    b.append(lines(64, 568, ["Thirteen words, one a day. Consecutive", "days never share one, so yesterday’s",
                             "screenshot shows the wrong word. No red:", "red reads as an error."], size=15, lh=21, weight=500, fill=t["muted"]))
    # one breath of the band, SUMMIT's
    word, bg, wink = MARK
    steps = pulse_steps(bg, wink)
    X0, X1, Y0, Y1 = 528, 1104, 300, 512
    xs = lambda u: X0 + (X1 - X0) * u
    ys = lambda c: Y1 - (math.log(c) / math.log(21)) * (Y1 - Y0)
    b.append(text(480, 178, f"ONE BREATH OF THE BAND, {PULSE_SECONDS} SECONDS", size=12.5, weight=700, fill=t["muted"], ls=1.8))
    band = lambda u: _to_white(_rgb(bg), (1 - math.cos(2 * math.pi * u)) / 2)
    def ink_at(u):
        cur = steps[0][2]
        for at, _, k in steps:
            if at <= u + 1e-9:
                cur = k
        return cur
    for k in range(9):
        u = k / 8
        fx = xs(u) - 31
        b.append(f"<rect x='{fx:.1f}' y='196' width='62' height='50' rx='5' fill='{_css_rgb(band(u))}' stroke='{ink}' stroke-opacity='.18'/>")
        b.append(text(round(fx + 31, 1), 226, word, size=10.5, weight=700, fill=_css_rgb(ink_at(u)), anchor="middle", ls=1))
        b.append(f"<line x1='{xs(u):.1f}' y1='252' x2='{xs(u):.1f}' y2='{Y1}' stroke='{ink}' stroke-opacity='.07'/>")
    # axes
    for c, lab in [(21, "21:1"), (4.5, "4.5:1"), (1, "1:1")]:
        b.append(text(X0 - 12, ys(c) + 5, lab, size=12.5, weight=700 if c == 4.5 else 600, fill=ink if c == 4.5 else t["muted"], anchor="end"))
    b.append(f"<line x1='{X0}' y1='{ys(4.5):.1f}' x2='{X1}' y2='{ys(4.5):.1f}' stroke='{ink}' stroke-opacity='.55' stroke-dasharray='5 5'/>")
    b.append(f"<line x1='{X0}' y1='{Y1}' x2='{X1}' y2='{Y1}' stroke='{ink}' stroke-opacity='.3'/>")
    for u, lab in [(0, "0 s"), (.5, "1.5 s"), (1, "3 s")]:
        b.append(text(xs(u), Y1 + 22, lab, size=12.5, weight=600, fill=t["muted"], anchor="middle"))
    N = 240
    def path(f):
        return "M" + " L".join(f"{xs(i / N):.1f} {ys(f(i / N)):.1f}" for i in range(N + 1))
    white, black = [255, 255, 255], [0, 0, 0]
    b.append(f"<path d='{path(lambda u: contrast(white, band(u)))}' fill='none' stroke='{ink}' stroke-opacity='.45' stroke-width='1.6'/>")
    b.append(f"<path d='{path(lambda u: contrast(black, band(u)))}' fill='none' stroke='{ink}' stroke-opacity='.45' stroke-width='1.6' stroke-dasharray='2 4'/>")
    # what the band shows: the chosen ink, held from step to step
    pts = []
    for i in range(N + 1):
        u = i / N
        pts.append((xs(u), ys(contrast(ink_at(u), band(u)))))
    chosen = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    b.append(f"<path d='{chosen}' fill='none' stroke='{RED}' stroke-width='3.4' stroke-linejoin='round'/>")
    lx = X0
    for lab, stroke in [("what the band shows", f"stroke='{RED}' stroke-width='3.4'"),
                        ("white text", f"stroke='{ink}' stroke-opacity='.45' stroke-width='1.6'"),
                        ("black text", f"stroke='{ink}' stroke-opacity='.45' stroke-width='1.6' stroke-dasharray='2 4'")]:
        b.append(f"<line x1='{lx}' y1='277' x2='{lx + 26}' y2='277' {stroke}/>")
        b.append(text(lx + 34, 282, lab, size=13.5, weight=700 if lab.startswith("what") else 600,
                      fill=RED if lab.startswith("what") else t["muted"]))
        lx += 34 + (158 if lab.startswith("what") else 96)
    # a playhead, in step with a three-second breath
    lit = [f"<g class='lit'><g class='ph'>",
           f"<line x1='{X0}' y1='252' x2='{X0}' y2='{Y1}' stroke='{RED}' stroke-opacity='.55' stroke-width='1.5'/>",
           "</g></g>"]
    b.append("".join(lit))
    b.append(lines(480, 568, ["On a dark colour the text switches from white to black where both read equally, about",
                              "4.6 to 1, and back again, so it never drops below 4.5 to 1. A test blends every step the",
                              "way a browser does, for all thirteen colours."], size=15, lh=21, weight=500, fill=t["muted"]))
    # four more guards
    tiles = [("A live clock", ["It ticks to the second.", "A screenshot’s clock stands still."]),
             ("Good for one hour", ["From the first check-in of the", "day, on the database’s clock."]),
             ("One a day", ["Pressing again later", "opens no new hour."]),
             ("Another day says so", ["An old screen reads", "Not today’s check-in."])]
    tw = (W - 128 - 3 * 16) / 4
    for i, (head, sub) in enumerate(tiles):
        x = 64 + i * (tw + 16)
        b.append(f"<rect x='{x:.1f}' y='650' width='{tw:.1f}' height='86' rx='12' fill='{t['panel']}' stroke='{ink}' stroke-opacity='.12'/>")
        b.append(text(round(x + 18, 1), 680, head, size=16.5, weight=700, fill=ink))
        b.append(lines(round(x + 18, 1), 703, sub, size=13.5, lh=18, weight=500, fill=t["muted"]))
    css = (f".ph{{animation:ph {PULSE_SECONDS}s linear infinite}}@keyframes ph{{to{{transform:translateX({X1 - X0}px)}}}}")
    return svg(W, H, "\n".join(b), css=css + REDUCED_MOTION,
               title="Hard to fake: a screenshot stands still, a real check-in keeps moving",
               desc="Left: the thirteen day words and colours, one a day: Carve, Summit, Glade, Corduroy, Powder, Mogul, Chairlift, "
                    "Trail, Ridge, Slalom, Rope Tow, Bluebird and Waffle Hut, none of them red. Consecutive days never share one. "
                    "Right: one three-second breath of the band on a Summit day, from blue to white and back, drawn as nine "
                    "frames and as a chart of contrast. White text reads well on blue and fades out as the band whitens; black "
                    "text does the reverse. What the band shows switches between them where both read equally, about 4.6 to 1, "
                    "so it never drops below the 4.5 to 1 line. Below: a live clock that ticks to the second; good for one hour "
                    "from the first check-in of the day, on the database's clock; one a day, so pressing again opens no new "
                    "hour; and an old screen reads Not today's check-in.")


# ---------------------------------------------------------------- the timeline

def timeline(theme):
    t = THEMES[theme]
    ink = t["ink"]
    W, H = 1200, 470
    b = []
    b.append(text(64, 64, "HOW IT GREW", size=15, weight=700, fill=RED, ls=2.4))
    b.append(f"<text x='62' y='114' font-size='38' font-weight='600' fill='{ink}' letter-spacing='-1'>Live on the club’s site since 2 November."
             f"<tspan fill='{t['muted']}'> Then hardened by use.</tspan></text>")
    stops = [
        ("2 Nov", "First version", ["Four digits, ticked skiers,", "the confirmation, the desk’s", "log, guessing limits"]),
        ("3 Nov", "Hardened", ["No red: thirteen new words.", "QR logo cut to 45% after", "23 of 301 test codes failed"]),
        ("7 Nov", "Harder to fake", ["The band breathes, and a", "check-in is good for an hour,", "said before the press"]),
        ("11 Nov", "Reused", ["Volunteers check themselves", "in with the same four", "digits, on their own door"]),
        ("24 to 28 Nov", "Made a product", ["Ported into Base Lodge,", "my product for ski clubs,", "as an add-on"]),
    ]
    ly = 236
    xs = [64 + i * 222 for i in range(5)]
    b.append(f"<line x1='{xs[0] + 8}' y1='{ly}' x2='{W - 64}' y2='{ly}' stroke='{ink}' stroke-opacity='.25' stroke-width='3'/>")
    b.append(f"<line class='grow anim' x1='{xs[0] + 8}' y1='{ly}' x2='{W - 64}' y2='{ly}' stroke='{RED}' stroke-width='3' pathLength='1' stroke-dasharray='1 1'/>")
    for i, (date, head, sub) in enumerate(stops):
        x = xs[i]
        b.append(text(x, ly - 26, date, size=28, weight=600, fill=ink, ls=-.8))
        b.append(f"<circle cx='{x + 8}' cy='{ly}' r='8' fill='{t['panel']}' stroke='{RED if i == 0 else ink}' stroke-width='3'/>")
        b.append(text(x, ly + 44, head, size=18, weight=700, fill=ink))
        b.append(lines(x, ly + 72, sub, size=14.5, lh=20, weight=500, fill=t["muted"]))
    b.append(f"<line x1='64' y1='{H - 62}' x2='{W - 64}' y2='{H - 62}' stroke='{ink}' stroke-opacity='.14'/>")
    b.append(text(64, H - 30, "Each step came from trying it for real: a code a phone could not scan, a colour that read as an error, a screenshot risk.",
                  size=15, weight=500, fill=t["muted"]))
    css = ".grow{stroke-dashoffset:1;animation:grow 6s ease-out infinite}@keyframes grow{60%,100%{stroke-dashoffset:0}}"
    return svg(W, H, "\n".join(b), css=css + REDUCED_MOTION,
               title="How parent check-in grew: live on the club's site since 2 November, then hardened by use",
               desc="A line of five dates. 2 November, first version: four digits, ticked skiers, the confirmation, the desk's "
                    "log and guessing limits. 3 November, hardened: no red, with thirteen new words; the QR code's logo cut to "
                    "45 percent after 23 of 301 test codes failed to scan. 7 November, harder to fake: the band breathes, and a "
                    "check-in is good for an hour, said before the press. 11 November, reused: volunteers check themselves in "
                    "with the same four digits, on their own door. 24 to 28 November, made a product: ported into Base Lodge, my "
                    "product for ski clubs, as an add-on. Each step came from trying it for real.")


# ---------------------------------------------------------------- how it is built

def lanes(theme):
    t = THEMES[theme]
    ink = t["ink"]
    W, H = 1200, 640
    b = []
    b.append(text(64, 64, "HOW I BUILD WITH AGENTS", size=15, weight=700, fill=RED, ls=2.4))
    b.append(f"<text x='62' y='114' font-size='38' font-weight='600' fill='{ink}' letter-spacing='-1'>Many sessions at once."
             f"<tspan fill='{t['muted']}'> One gate to the live site.</tspan></text>")
    def box(x, y, w, h, head, rows, *, accent=None):
        out = [f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='14' fill='{t['panel']}' stroke='{accent or ink}' stroke-opacity='{1 if accent else .14}' stroke-width='{2 if accent else 1}'/>",
               text(x + 18, y + 32, head, size=17, weight=700, fill=ink),
               lines(x + 18, y + 56, rows, size=14, lh=19, weight=500, fill=t["muted"])]
        return "".join(out)
    # me, and the rulebook
    b.append(box(64, 168, 236, 112, "Me", ["What to build, what it must", "refuse, and why, in my own", "words, dated"]))
    b.append(box(64, 316, 236, 150, "The rulebook", ["A short file every session", "reads, under 200 lines, and", "23 rules files, each loaded", "only for the code it covers"]))
    b.append(f"<line x1='182' y1='282' x2='182' y2='308' stroke='{ink}' stroke-opacity='.45' stroke-width='2'/>"
             f"<polygon points='182,314 177,305 187,305' fill='{ink}' fill-opacity='.6'/>")
    # the lanes
    lx0, lx1 = 352, 744
    lys = [200, 266, 332, 398]
    b.append(text(lx0, 166, "PARALLEL SESSIONS, EACH IN ITS OWN COPY", size=12.5, weight=700, fill=t["muted"], ls=1.8))
    for i, y in enumerate(lys):
        b.append(f"<path d='M300 391 C326 391 326 {y} {lx0} {y}' fill='none' stroke='{ink}' stroke-opacity='.25' stroke-width='1.6'/>")
        b.append(f"<rect x='{lx0}' y='{y - 20}' width='{lx1 - lx0}' height='40' rx='20' fill='none' stroke='{ink}' stroke-opacity='.16'/>")
        b.append(text(lx0 + 18, y + 5, f"Lane {i + 1}", size=14, weight=700, fill=ink))
        b.append(text(lx0 + 86, y + 5, ["a new feature", "a bug, from its issue", "a design fix", "a data import"][i], size=13.5, weight=500, fill=t["muted"]))
        b.append(f"<rect x='{lx1 - 70}' y='{y - 13}' width='56' height='26' rx='13' fill='{ink}'/>")
        b.append(text(lx1 - 42, y + 5, "PR", size=12.5, weight=700, fill=t["bg"], anchor="middle", ls=1))
        b.append(f"<path d='M{lx1} {y} C{lx1 + 24} {y} {lx1 + 20} 315 {lx1 + 44} 315' fill='none' stroke='{ink}' stroke-opacity='.25' stroke-width='1.6'/>")
    b.append(lines(lx0, 452, ["One lane, one pull request; nobody works on the main", "branch. A lane check refuses two open pull requests",
                              "that touch the same file."], size=14, lh=19, weight=500, fill=t["muted"]))
    # the gate
    gx, gw = 788, 220
    b.append(box(gx, 168, gw, 298, "The gate", [], accent=RED))
    checks = [["Lint and 540 tests"], ["A production build"], ["Every outside link", "checked"], ["Current with main"], ["No bypass, for anyone"]]
    yy = 222
    for rows in checks:
        b.append(check_icon(gx + 30, yy - 5, 10, ring=RED, tick=t["bg"]))
        b.append(lines(gx + 50, yy, rows, size=14.5, lh=19, weight=600, fill=ink))
        yy += 26 + 19 * len(rows)
    # live
    vx = 1052
    b.append(f"<line x1='{gx + gw}' y1='315' x2='{vx - 8}' y2='315' stroke='{ink}' stroke-opacity='.45' stroke-width='2'/>"
             f"<polygon points='{vx - 2},315 {vx - 11},309.5 {vx - 11},320.5' fill='{ink}' fill-opacity='.6'/>")
    b.append(f"<rect x='{vx}' y='262' width='84' height='106' rx='14' fill='{ink}'/>")
    b.append(lines(vx + 42, 304, ["Live", "site"], size=17, lh=21, weight=700, fill=t["bg"], anchor="middle"))
    b.append(text(vx + 42, 352, "on merge", size=12, weight=600, fill=t["bg"], anchor="middle", opacity=.7))
    # the loop back
    for d in [f"M{vx + 42} 370 V528 H862", "M398 528 H182 V474"]:
        b.append(f"<path d='{d}' fill='none' stroke='{RED}' stroke-width='2' stroke-dasharray='6 6' class='back anim'/>")
    b.append(f"<polygon points='182,468 176.5,478 187.5,478' fill='{RED}'/>")
    b.append(text(630, 533, "Something went wrong: a new rule, dated", size=15, weight=700, fill=RED, anchor="middle"))
    # work in flight
    lit = ["<g class='lit'>"]
    T = 6.0
    for i, y in enumerate(lys):
        # Each run of the path is open space. The moves in between (M) are instant, so the dot hops over
        # the lane's own words, the PR pill and the gate's list instead of sliding across their text.
        p0 = (f"M300 391 C326 391 326 {y} {lx0} {y} M596 {y} H{lx1 - 82} "
              f"M{lx1} {y} C{lx1 + 24} {y} {lx1 + 20} 315 {gx} 315 M{gx + gw} 315 H{vx - 8}")
        off = i * 1.5
        lit.append(f"<circle r='6' fill='{RED}' opacity='0'><animateMotion dur='{T}s' begin='-{off}s' repeatCount='indefinite' path='{p0}'/>"
                   f"<animate attributeName='opacity' dur='{T}s' begin='-{off}s' repeatCount='indefinite' values='0;1;1;0' keyTimes='0;.08;.9;1'/></circle>")
    lit.append("</g>")
    b.append("".join(lit))
    b.append(f"<line x1='64' y1='{H - 62}' x2='{W - 64}' y2='{H - 62}' stroke='{ink}' stroke-opacity='.14'/>")
    b.append(text(64, H - 30, "Every bug is an issue with a label, fixed by a pull request that names it. Rulings are written down with who said them and when.",
                  size=15, weight=500, fill=t["muted"]))
    css = ".back{animation:back 1.2s linear infinite}@keyframes back{to{stroke-dashoffset:-12}}"
    return svg(W, H, "\n".join(b), css=css + REDUCED_MOTION,
               title="How I build with agents: many sessions at once, one gate to the live site",
               desc="On the left, me: what to build, what it must refuse and why, in my own words, dated. That feeds the rulebook: "
                    "a short file every session reads, under 200 lines, and 23 rules files, each loaded only for the code it "
                    "covers. In the middle, four lanes run at once, each a coding session in its own copy of the code: a new "
                    "feature, a bug from its issue, a design fix, a data import. Each ends in a pull request. One lane, one pull "
                    "request; nobody works on the main branch, and a lane check refuses two open pull requests that touch the "
                    "same file. All of them pass one gate: lint and 540 tests, a production build, every outside link checked, "
                    "current with main, and no bypass for anyone. Then the live site deploys on merge. When something goes "
                    "wrong, a new rule is written, dated, and goes back into the rulebook.")


if __name__ == "__main__":
    out = pathlib.Path(OUT)
    write(out / "hero.svg", hero())
    for th in ("light", "dark"):
        write(out / f"stats-{th}.svg", stats(th))
        write(out / f"flow-{th}.svg", flow(th))
        write(out / f"fake-{th}.svg", fake(th))
        write(out / f"timeline-{th}.svg", timeline(th))
        write(out / f"lanes-{th}.svg", lanes(th))
    print("wrote", sorted(p.name for p in out.glob("*.svg")))

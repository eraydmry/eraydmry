"""Extra profile cards: showcase, contribution city, holo card, code pet, chess replay, ASCII signature."""
import base64, datetime as dt, urllib.request

from build import CFG, FONT, LOOP, PORTRAIT, W, at, days_of, esc, heading, sq, streaks, svg, text

GOLD, CLAY = "#d4af37", "#c95f35"  # Lokive accents
GROW = f".g{{transform-box:fill-box;transform-origin:50% 100%;animation:g {LOOP}s ease-out infinite both}}@keyframes g{{0%{{transform:scaleY(0)}}4%,94%{{transform:scaleY(1)}}97%,100%{{transform:scaleY(0)}}}}"


def skin(t):
    dark = t["fg"].startswith("#f")
    return dict(panel="#101a15" if dark else "#f1f7f3", deep="#0b2118" if dark else "#dcebe2",
                edge="#2a6145" if dark else "#a9cdb8", night="#0c2a20" if dark else "#d3e8dc")


def avatar(u):
    with urllib.request.urlopen(u["avatarUrl"], timeout=30) as r:
        return f"data:{r.headers.get_content_type()};base64,{base64.b64encode(r.read()).decode()}"


def numbers(u):
    return dict(stars=sum(r["stargazerCount"] for r in u["repositories"]["nodes"]), followers=u["followers"]["totalCount"],
                repos=u["repositories"]["totalCount"],
                contributions=u["contributionsCollection"]["contributionCalendar"]["totalContributions"],
                active=sum(c > 0 for _, c in days_of(u)), streak=streaks(days_of(u))[0])


def box(x, y, w, h, fill, stroke="none", r=8, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}"{extra}/>'


def showcase(t, u, img, langs):
    s, n = skin(t), numbers(u)
    out = [heading(t, "showcase", "cat ~/README.md"),
           f'<defs><linearGradient id="bg" x2="1" y2="1"><stop stop-color="{s["edge"]}"/><stop offset=".5" stop-color="{s["deep"]}"/><stop offset="1" stop-color="{s["edge"]}"/></linearGradient><clipPath id="c"><circle cx="92" cy="112" r="42"/></clipPath></defs>',
           box(8, 40, W - 16, 170, "url(#bg)", s["edge"], 14), box(24, 56, W - 48, 138, s["panel"], s["edge"], 10),
           f'<image href="{img}" x="50" y="70" width="84" height="84" clip-path="url(#c)"/><circle cx="92" cy="112" r="43" fill="none" stroke="{t["acc"]}" stroke-width="2.500"/>',
           text(156, 86, "@" + CFG["login"], "a h", 13), text(156, 117, "Eray", "f h", 28), text(156, 140, f"{CFG['tagline']} / {CFG['subline']}", "m", 13)]
    x = 156
    for i, (name, _) in enumerate(langs[:4]):
        w = len(name) * 7.4 + 26
        out.append(at(box(f"{x:.0f}", 154, f"{w:.0f}", 26, s["deep"], s["edge"], 13) + text(x + w / 2, 171, name, "f h", 12, "middle"), .5 + i * .25))
        x += w + 10
    out.append(at(text(738, 120, n["contributions"], "a h", 42, "middle") + text(738, 142, "contributions", "m", 12, "middle"), 1.2))
    for i, (k, lab) in enumerate((("followers", "Followers"), ("repos", "Repositories"), ("stars", "Stars"), ("active", "Active days"))):
        X = 8 + i * 209.5
        out.append(at(box(X, 222, 201.5, 52, s["panel"], t["line"], 6) + text(X + 16, 254, n[k], "f h", 20) + text(X + 186, 253, lab, "m", 12, "end"), 1.4 + i * .2))
    return svg(t, W, 290, f"Eray, {CFG['tagline']}. {n['contributions']} contributions", "".join(out))


def city(t, u):
    s, n, weeks = skin(t), numbers(u), u["contributionsCollection"]["contributionCalendar"]["weeks"]
    hw, hh, ox, oy = 9, 4.5, 330, 118
    top = max(1, max(c for _, c in days_of(u)))
    ground, blds = [], []
    for w, wk in enumerate(weeks):
        for d in wk["contributionDays"]:
            r = (dt.date.fromisoformat(d["date"]).weekday() + 1) % 7
            x, y, c = ox + (w - r) * hw, oy + (w + r) * hh, d["contributionCount"]
            ground.append(f"M{x} {y+.6}l{hw-.9} {hh-.5}l{-hw+.9} {hh-.5}l{-hw+.9} {-hh+.5}z")
            if c:
                blds.append((w + r, w, x, y, 22 + 68 * (c / top) ** .6))
    out = [heading(t, "city", "every building is a day, taller means more contributions"), box(8, 40, W - 16, 366, s["panel"], s["edge"], 12),
           f'<path d="{"".join(ground)}" fill="{s["edge"]}" opacity=".55"/>']
    a = hw - .9
    for _, w, x, y, h in sorted(blds):
        b = hh - .5
        out.append(f'<g class="g" style="animation-delay:{.3+w*.05:.2f}s"><path d="M{x-a} {y+hh-h:.1f}v{h:.1f}l{a} {b}v{-h:.1f}z" fill="{t["lv"][1]}"/>'
                   f'<path d="M{x+a} {y+hh-h:.1f}v{h:.1f}l{-a} {b}v{-h:.1f}z" fill="{t["lv"][2]}"/>'
                   f'<path d="M{x} {y+hh-h-b:.1f}l{a} {b}l{-a} {b}l{-a} {-b}z" fill="{t["lv"][3] if t["fg"].startswith("#f") else t["lv"][0]}"/></g>')
    out += [text(30, 76, "CONTRIBUTION CITY", "a h", 12), text(30, 116, n["contributions"], "f h", 36), text(30, 138, "contributions this year", "m", 12),
            text(30, 350, f"{n['active']} active days", "f h", 13), text(30, 370, f"Busiest day: {top}", "f h", 13), text(30, 390, "@" + CFG["login"], "m", 12)]
    return svg(t, W, 414, f"Contribution city: {n['contributions']} contributions on {n['active']} days", "".join(out), GROW)


def holo(t, u, img, langs):
    s, n = skin(t), numbers(u)
    stops = "".join(f'<stop offset="{i/4}" stop-color="{c}"/>' for i, c in enumerate(("#4fa873", "#7fe3d0", GOLD, CLAY, "#4fa873")))
    out = [heading(t, "holo card", "founder edition"),
           f'<defs><linearGradient id="h" x2="1" y2="1">{stops}</linearGradient><linearGradient id="s"><stop stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".38"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
           '<clipPath id="k"><rect width="300" height="350" rx="18"/></clipPath><clipPath id="p"><rect x="22" y="58" width="256" height="156" rx="8"/></clipPath></defs>',
           box(8, 40, W - 16, 410, s["panel"], t["line"], 12),
           '<g transform="translate(52 66) rotate(1.500 150 175)"><g class="tilt" clip-path="url(#k)">', box(0, 0, 300, 350, "url(#h)", r=18), box(9, 9, 282, 332, "#0e1b15", r=12),
           f'<text x="22" y="43" font-size="20" font-weight="700" fill="#f0f6fc">Eray</text><text x="278" y="42" font-size="13" font-weight="700" text-anchor="end" fill="{GOLD}">{n["contributions"]} XP</text>',
           f'<image href="{img}" x="22" y="8" width="256" height="256" preserveAspectRatio="xMidYMid slice" clip-path="url(#p)"/>',
           f'<text x="22" y="238" font-size="11" fill="#9fc9b1">FOUNDER / {n["repos"]} REPOS / SINCE {u["createdAt"][:4]}</text>']
    for i, (name, share) in enumerate(langs[:3]):
        y = 264 + i * 25
        out.append(sq(22, y - 11, 13, ("#4fa873", GOLD, CLAY)[i], r=3) + f'<text x="44" y="{y}" font-size="14" font-weight="700" fill="#f0f6fc">{esc(name)}</text><text x="278" y="{y}" font-size="13" text-anchor="end" fill="#9fc9b1">{share:.0%} PWR</text>')
    out.append('<g class="shine"><rect x="-150" y="-80" width="110" height="520" transform="rotate(18)" fill="url(#s)"/></g></g></g>')
    X = 410
    out += [text(X, 104, f"COLLECTOR'S EDITION / {dt.date.today().year}", "a h", 12), text(X, 146, "@" + CFG["login"], "f h", 32), text(X, 172, CFG["tagline"], "m", 15)]
    for i, (k, lab) in enumerate((("stars", "STARS"), ("followers", "FOLLOWERS"), ("contributions", "CONTRIBUTIONS"), ("streak", "DAY STREAK"))):
        x, y = X + i % 2 * 200, 204 + i // 2 * 98
        out.append(at(box(x, y, 186, 84, s["deep"], s["edge"], 8) + text(x + 18, y + 42, n[k], "a h", 28) + text(x + 18, y + 66, lab, "m", 11), .6 + i * .3))
    css = (".shine{animation:sh 7s ease-in-out infinite}@keyframes sh{0%,25%{transform:translateX(0)}75%,100%{transform:translateX(620px)}}"
           ".tilt{transform-origin:150px 175px;animation:ti 9s ease-in-out infinite}@keyframes ti{0%,100%{transform:rotate(-2deg)}50%{transform:rotate(1.5deg) scale(1.015)}}")
    return svg(t, W, 460, f"Collector card for {CFG['login']}", "".join(out), css)


def pet_state(week_counts, total):
    """A streak of 13 active weeks fills the meter; two quiet weeks put the pet to sleep."""
    recent, run = week_counts[-13:], 0
    for c in reversed(recent[:-1] if recent and not recent[-1] else recent):
        if not c:
            break
        run += 1
    return dict(asleep=not any(week_counts[-2:]), run=run, stage="kitten" if total < 100 else "young" if total < 1000 else "adult")


def pet(t, u, langs):
    s, n, cal = skin(t), numbers(u), u["contributionsCollection"]["contributionCalendar"]
    st = pet_state([sum(d["contributionCount"] for d in w["contributionDays"]) for w in cal["weeks"]], n["contributions"])
    import random
    rnd, cx, out = random.Random(4), W / 2, [heading(t, "code pet", "grows with every commit"), box(8, 40, W - 16, 252, s["night"], s["edge"], 12)]
    for i in range(34):
        x, y = rnd.randrange(30, W - 40), rnd.randrange(84, 250)
        if abs(x - cx) > 120:
            out.append(sq(x, y, rnd.choice((3, 4, 6)), rnd.choice((GOLD, t["acc"], t["lv"][3])), "tw", rnd.random() * 4, 1))
    body, light, dark = "#4fa873", "#a9e5c0", "#1e3a2f"
    if st["asleep"]:
        eyes = f'<path d="M-32 -8q9 8 18 0M14 -8q9 8 18 0" stroke="{dark}" stroke-width="3.500" fill="none" stroke-linecap="round"/>'
        out.append(f'<g class="zz">{text(cx+76, 104, "z z Z", "a h", 20)}</g>')
    else:
        eyes = f'<g class="blink"><circle cx="-23" cy="-8" r="13" fill="#fff"/><circle cx="23" cy="-8" r="13" fill="#fff"/><circle cx="-20" cy="-7" r="7" fill="{dark}"/><circle cx="20" cy="-7" r="7" fill="{dark}"/><circle cx="-17" cy="-10" r="2.500" fill="#fff"/><circle cx="23" cy="-10" r="2.500" fill="#fff"/></g>'
    filled = 2 * 3.14159 * 92 * min(1, st["run"] / 13)
    out.append(f'<circle cx="{cx}" cy="156" r="92" fill="none" stroke="{s["edge"]}" stroke-width="4" opacity=".5"/><circle cx="{cx}" cy="156" r="92" fill="none" stroke="{GOLD}" stroke-width="4" stroke-linecap="round" stroke-dasharray="{filled:.0f} 999" transform="rotate(-90 {cx} 156)"/>'
               f'<ellipse cx="{cx}" cy="224" rx="52" ry="7" fill="{dark}" opacity=".35"/><g transform="translate({cx} 164)"><g class="bob">'
               f'<path class="tail" d="M46 34q38 2 32-30q-3-16-15-11" fill="none" stroke="{body}" stroke-width="13" stroke-linecap="round"/>'
               f'<path d="M-52-28L-47-74L-14-50zM52-28L47-74L14-50z" fill="{body}"/><path d="M-43-44L-41-62L-26-50zM43-44L41-62L26-50z" fill="{GOLD}"/>'
               f'<path d="M0-56C42-56 62-28 60 8C58 42 34 56 0 56S-58 42-60 8C-62-28-42-56 0-56z" fill="{body}"/><ellipse cy="28" rx="36" ry="25" fill="{light}"/>'
               f'<ellipse cx="-24" cy="55" rx="16" ry="7" fill="{dark}"/><ellipse cx="24" cy="55" rx="16" ry="7" fill="{dark}"/>{eyes}'
               f'<ellipse cx="-42" cy="10" rx="8" ry="5" fill="{CLAY}" opacity=".6"/><ellipse cx="42" cy="10" rx="8" ry="5" fill="{CLAY}" opacity=".6"/>'
               f'<path d="M-4 5h8l-4 5zM0 10q-6 8-12 2M0 10q6 8 12 2" fill="{dark}" stroke="{dark}" stroke-width="2.200" stroke-linecap="round" stroke-linejoin="round" fill-opacity="0"/>'
               f'<path d="M-50 18l-22-4M-50 25l-22 4M50 18l22-4M50 25l22 4" stroke="{light}" stroke-width="2"/></g></g>')
    out += [text(30, 70, f"CODE PET / @{CFG['login']}", "a h", 12), box(W - 158, 54, 128, 25, t["acc"], r=12),
            f'<text x="{W-94}" y="71" text-anchor="middle" font-size="12" font-weight="700" fill="{"#0d1117" if t["fg"].startswith("#f") else "#fff"}">{"ASLEEP" if st["asleep"] else "AWAKE"} / {st["stage"].upper()}</text>',
            text(8, 324, n["contributions"], "a h", 22), text(16 + 13.500 * len(str(n["contributions"])), 323, "contributions this year", "m", 13), text(W - 288, 323, f"streak {st['run']}/13 weeks", "m", 12, "end")]
    for i in range(13):
        out.append(box(W - 276 + i * 20.7, 311, 17, 14, t["empty"], r=2))
        if i < st["run"]:
            out.append(at(box(W - 276 + i * 20.7, 311, 17, 14, t["acc"], r=2), .5 + i * .15))
    css = (".bob{animation:bo 3.6s ease-in-out infinite}@keyframes bo{50%{transform:translateY(-6px)}}.tail{transform-origin:46px 34px;animation:ta 2.4s ease-in-out infinite}@keyframes ta{50%{transform:rotate(12deg)}}"
           ".blink{transform-origin:0 -8px;animation:bl 4.5s infinite}@keyframes bl{0%,93%,100%{transform:scaleY(1)}96%{transform:scaleY(.08)}}.tw{animation:tw 3.5s infinite}@keyframes tw{50%{opacity:.15}}.zz{animation:tw 4s infinite}")
    return svg(t, W, 340, f"Code pet, {st['stage']}, {'asleep' if st['asleep'] else 'awake'}", "".join(out), css)


# Morphy vs Duke Karl and Count Isouard, Paris 1858. "x" marks a capture.
GAME = "Pe2e4 pe7e5 Ng1f3 pd7d6 Pd2d4 bc8g4 Pd4e5x bg4f3x Qd1f3x pd6e5x Bf1c4 ng8f6 Qf3b3 qd8e7 Nb1c3 pc7c6 Bc1g5 pb7b5 Nc3b5x pc6b5x Bc4b5x nb8d7 Ke1c1 ra8d8 Rd1d7x rd8d7x Rh1d1 qe7e6 Bb5d7x nf6d7x Qb3b8 nd7b8x Rd1d8".split()
SAN = "e4 e5 Nf3 d6 d4 Bg4 dxe5 Bxf3 Qxf3 dxe5 Bc4 Nf6 Qb3 Qe7 Nc3 c6 Bg5 b5 Nxb5 cxb5 Bxb5+ Nbd7 O-O-O Rd8 Rxd7 Rxd7 Rd1 Qe6 Bxd7+ Nxd7 Qb8+ Nxb8 Rd8#".split()
BASE = "M9 30h18v-3H9z"
SHAPES = {
    "p": BASE + "M12 26h12l-3.500-9h-5zM18 7.500a5 5 0 1 0 .01 0z",
    "r": BASE + "M11 26h14l-1.500-12h-11zM10 6h4v3h2.500V6h3v3H22V6h4v7H10z",
    "n": BASE + "M11 26h14c1-9-1-17-8-19l-1-3-3 4c-3 3-5 6-5 9l3 2 5-3c0 4-4 5-5 10z",
    "b": BASE + "M12 26h12l-3-6c5-4 2-10-3-14c-5 4-8 10-3 14zM18 2.500a2 2 0 1 0 .01 0z",
    "q": BASE + "M11 26h14l4-16-6 6-1.500-10L18 15 14.500 6 13 16 7 10z",
    "k": BASE + "M11 26h14l3-9c1-5-6-6-8.500-2.500V9H22V6h-2.500V3h-3v3H14v3h2.500v5.500C14 11 7 12 8 17z",
}


def replay(game=GAME):
    """Follow every piece through the game: [letter, start square, [(ply, square)], captured ply]."""
    pieces, board = [], {}
    for rank, row in ((1, "RNBQKBNR"), (2, "P" * 8), (7, "p" * 8), (8, "rnbqkbnr")):
        for f, ch in zip("abcdefgh", row):
            board[f"{f}{rank}"] = len(pieces)
            pieces.append([ch, f"{f}{rank}", [], None])
    for ply, m in enumerate(game):
        ch, a, b, cap = m[0], m[1:3], m[3:5], m.endswith("x")
        i = board.pop(a)
        assert pieces[i][0] == ch and (b in board) == cap and ch.isupper() == (ply % 2 == 0), m
        if cap:
            assert pieces[board[b]][0].isupper() != ch.isupper(), m
            pieces[board[b]][3] = ply
        board[b] = i
        pieces[i][2].append((ply, b))
        if ch in "Kk" and abs(ord(a[0]) - ord(b[0])) == 2:
            ra, rb = (("a", "d") if b[0] == "c" else ("h", "f"))
            j = board.pop(ra + b[1]); board[rb + b[1]] = j
            pieces[j][2].append((ply, rb + b[1]))
    return pieces


def chess(t):
    s, C, ox, oy, T = skin(t), 42, 30, 46, 44
    dark = t["fg"].startswith("#f")
    pos = lambda q: ((ord(q[0]) - 97) * C, (8 - int(q[1])) * C)
    when = lambda ply: (1.5 + ply * 1.1) / T * 100
    out, css = [heading(t, "chess", "replay the opera game, paris 1858"), box(ox - 3, oy - 3, 8 * C + 6, 8 * C + 6, "none", s["edge"], 4)], []
    sq1, sq2 = ("#1d3a2c", "#11231b") if dark else ("#e4f0e9", "#a9cdb8")
    out += [f'<rect x="{ox+f*C}" y="{oy+r*C}" width="{C}" height="{C}" fill="{sq2 if (f+r)%2 else sq1}"/>' for f in range(8) for r in range(8)]
    out += [text(ox + f * C + C / 2, oy + 8 * C + 19, "abcdefgh"[f], "m", 11, "middle") + text(ox - 14, oy + f * C + C / 2 + 4, 8 - f, "m", 11, "middle") for f in range(8)]
    for i, (ch, start, moves, dead) in enumerate(replay()):
        x0, y0 = pos(start)
        last, k = "translate(0px,0px)", ["0%{transform:translate(0px,0px);opacity:1}"]
        for ply, q in moves:
            x, y = pos(q)
            k.append(f"{when(ply):.2f}%{{transform:{last};opacity:1}}")
            last = f"translate({x-x0}px,{y-y0}px)"
            k.append(f"{when(ply)+1.1:.2f}%{{transform:{last};opacity:1}}")
        if dead is not None:
            k.append(f"{when(dead)+.7:.2f}%{{transform:{last};opacity:1}}{when(dead)+1.1:.2f}%,97%{{transform:{last};opacity:0}}")
        else:
            k.append(f"96%{{transform:{last};opacity:1}}97%{{transform:{last};opacity:0}}")
        k.append("97.1%{transform:translate(0px,0px);opacity:0}100%{transform:translate(0px,0px);opacity:1}")
        css.append(f"#p{i}{{animation:p{i} {T}s linear infinite}}@keyframes p{i}{{{''.join(k)}}}")
        fill, line = (("#a9e5c0", "#0b1a13") if dark else ("#ffffff", "#1e3a2f")) if ch.isupper() else ((GOLD, "#0b1a13") if dark else ("#1e3a2f", "#1e3a2f"))
        out.append(f'<g transform="translate({ox+x0+3} {oy+y0+3})"><path id="p{i}" d="{SHAPES[ch.lower()]}" fill="{fill}" stroke="{line}" stroke-width="1.200"/></g>')
    X = 412
    out += [box(X, 43, W - X - 8, 342, s["panel"], s["edge"], 10), text(X + 22, 74, "Morphy vs Duke Karl & Count Isouard", "f h", 14), text(X + 22, 94, "Mate in 17, with a queen sacrifice", "m", 12)]
    for i, m in enumerate(SAN):
        no, col = i // 2, i // 2 // 9
        x, y = X + 22 + col * 202, 126 + no % 9 * 28
        if i % 2 == 0:
            out.append(text(x, y, f"{no+1}.", "m", 12))
        out.append(f'<text x="{x+34+i%2*74}" y="{y}" font-size="13" font-weight="700" class="{"a" if i % 2 == 0 else "f"}" id="m{i}">{esc(m)}</text>')
        css.append(f"#m{i}{{animation:m{i} {T}s linear infinite}}@keyframes m{i}{{0%,{when(i):.2f}%{{opacity:.22}}{when(i)+.6:.2f}%,96%{{opacity:1}}98%,100%{{opacity:.22}}}}")
    return svg(t, W, 408, "Animated chess replay: Morphy's Opera Game, 1858", "".join(out), "".join(css))


def signature(t, u, langs):
    s, n, dark = skin(t), numbers(u), t["fg"].startswith("#f")
    ramp = " .:-=+*#%@"[2:] if dark else "@%#*+=-:"
    out = [heading(t, "signature", "whoami | figlet -3d"), box(8, 40, W - 16, 410, s["panel"], s["edge"], 12), text(34, 72, "ERAY / LIVING IDENTITY", "m", 11), text(W - 34, 72, "@" + CFG["login"], "m", 11, "end"),
           text(36, 132, "HELLO, WORLD. I'M", "a h", 12)]
    tx = lambda x, y, fill, extra="": f'<text x="{x}" y="{y}" font-size="112" font-weight="800" textLength="300" lengthAdjust="spacingAndGlyphs" fill="{fill}"{extra}>Eray</text>'
    for k in range(12, 0, -1):
        out.append(at(tx(34 + k, 232 + k, t["face"][1 if dark else 6] if k > 9 else t["lv"][1]), .4 + (12 - k) * .08))
    out.append(at(tx(34, 232, t["lv"][3] if dark else t["lv"][3], f' stroke="{s["panel"]}" stroke-width="1"'), 1.5))
    out += [text(36, 296, CFG["tagline"], "f h", 17), text(36, 320, " / ".join(k for k, _ in langs[:3]), "m", 13)]
    cx, cy = 648, 218
    out.append(f'<circle cx="{cx}" cy="{cy}" r="142" fill="none" stroke="{s["edge"]}" stroke-dasharray="150 40"/>')
    for i, row in enumerate(PORTRAIT):
        line = "".join("\u00a0" if c == "." else ramp[int(c)] for c in row)
        out.append(at(f'<text x="{cx-119}" y="{cy-121+i*4.4:.1f}" font-size="6.500" font-weight="700" fill="{t["acc"]}" textLength="238" xml:space="preserve">{esc(line)}</text>', .4 + i * .05))
    out.append(f'<path d="M34 372H{W-34}" stroke="{s["edge"]}"/>')
    for i, (k, lab) in enumerate((("repos", "REPOSITORIES"), ("stars", "STARS"), ("contributions", "CONTRIBUTIONS"), ("followers", "FOLLOWERS"))):
        out.append(text(36 + i * 200, 396, lab, "m", 11) + at(text(36 + i * 200, 426, n[k], "f h", 22), 2 + i * .2))
    return svg(t, W, 460, f"Eray, {CFG['tagline']}, drawn in ASCII", "".join(out))


def cards(t, u, img, langs):
    return {"showcase": showcase(t, u, img, langs), "city": city(t, u), "holo": holo(t, u, img, langs), "pet": pet(t, u, langs), "chess": chess(t), "signature": signature(t, u, langs)}

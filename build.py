#!/usr/bin/env python3
"""Builds the animated profile cards in assets/ from live GitHub data. Standard library only."""
import datetime as dt, html, json, os, pathlib, random, subprocess, urllib.request

ROOT = pathlib.Path(__file__).parent
CFG = json.loads((ROOT / "data/config.json").read_text())
PORTRAIT = json.loads((ROOT / "data/portrait.json").read_text())
W, LOOP = 846, 24
THEMES = {  # Lokive greens: #4FA873 on dark, #1E3A2F on light
    "dark": dict(fg="#f0f6fc", mut="#9198a1", line="#3d444d", empty="#141d19", acc="#4fa873",
                 lv=["#173527", "#2a6145", "#4fa873", "#97dbb2"],
                 face=["#0f231a", "#173527", "#204a36", "#2c6448", "#3b815b", "#4fa873", "#74c795", "#a9e5c0"],
                 lang=["#4fa873", "#2a6145", "#f3efe4", "#a9e5c0", "#1c4431"]),
    "light": dict(fg="#1f2328", mut="#59636e", line="#d1d9e0", empty="#ebf1ed", acc="#1e3a2f",
                  lv=["#bfdccb", "#7dba96", "#3b7d59", "#1e3a2f"],
                  face=["#12261e", "#1e3a2f", "#2a5341", "#386e54", "#4f8f6e", "#74ae8e", "#a0ccb3", "#cbe4d5"],
                  lang=["#3b7d59", "#1e3a2f", "#b9b19c", "#7dba96", "#bfdccb"]),
}
FONT = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
GLYPHS = {
    "A": "01110 10001 10001 11111 10001 10001 10001", "E": "11111 10000 10000 11110 10000 10000 11111",
    "R": "11110 10001 10001 11110 10100 10010 10001", "Y": "10001 10001 01010 00100 00100 00100 00100",
}
esc = html.escape

QUERY = """query($login:String!){user(login:$login){createdAt avatarUrl(size:320) followers{totalCount}
contributionsCollection{totalCommitContributions restrictedContributionsCount
 contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}
repositories(privacy:PUBLIC,ownerAffiliations:OWNER,isFork:false,first:100){totalCount
 nodes{name stargazerCount languages(first:20){edges{size node{name}}}}}}}"""


def fetch():
    token = os.environ.get("GITHUB_TOKEN") or subprocess.check_output(["gh", "auth", "token"], text=True).strip()
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": QUERY, "variables": {"login": CFG["login"]}}).encode(),
        {"Authorization": f"bearer {token}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if body.get("errors") or not body.get("data", {}).get("user"):
        raise SystemExit(f"GitHub API error: {body.get('errors')}")
    return body["data"]["user"]


def text(x, y, s, cls="", size=13, anchor="", extra=""):
    a = f' text-anchor="{anchor}"' if anchor else ""
    return f'<text x="{x:g}" y="{y:g}" font-size="{size}" class="{cls}"{a}{extra}>{esc(str(s))}</text>'


def sq(x, y, s, fill, cls="", delay=None, r=1.5):
    d = f' style="animation-delay:{delay:.2f}s"' if delay is not None else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{s:g}" height="{s:g}" rx="{r}" fill="{fill}" class="{cls}"{d}/>'


def at(body, delay, cls="b"):
    return f'<g class="{cls}" style="animation-delay:{delay:.2f}s">{body}</g>'


def heading(t, title, cmd, x=8, y=22):
    return (sq(x, y - 11, 11, t["acc"]) + text(x + 20, y, title, "f h", 15)
            + text(x + 20 + len(title) * 9.1 + 12, y, cmd, "m", 12))


def svg(t, w, h, label, body, css=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(label)}">
<style>text{{font-family:{FONT}}}.f{{fill:{t["fg"]}}}.m{{fill:{t["mut"]}}}.a{{fill:{t["acc"]}}}.h{{font-weight:700}}
.b{{animation:b {LOOP}s linear infinite both}}@keyframes b{{0%{{opacity:0}}1.5%,94%{{opacity:1}}96%,100%{{opacity:0}}}}
{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}.n{{opacity:0}}}}</style>
{body}</svg>'''


def hero(t):
    rnd, out, c = random.Random(7), [], 5.2
    groups = {}
    for y, row in enumerate(PORTRAIT):
        for x, v in enumerate(row):
            if v != ".":
                groups.setdefault((int(v), rnd.randrange(12)), []).append(f"M{x*c+8:.1f} {y*c+8:.1f}h4.4v4.4h-4.4z")
    for (v, g), cells in sorted(groups.items()):
        out.append(f'<path class="b" style="animation-delay:{g*.14:.2f}s" fill="{t["face"][v]}" d="{"".join(cells)}"/>')
    # name drawn on a contribution grid that starts as noise
    name = CFG["name"]
    cols, rows, p = len(name) * 6 + 3, 9, 17.5
    ox, oy = W - cols * p - 6, 34
    lit = {(i * 6 + 2 + gx, gy + 1) for i, ch in enumerate(name)
           for gy, bits in enumerate(GLYPHS[ch].split()) for gx, b in enumerate(bits) if b == "1"}
    for x in range(cols):
        for y in range(rows):
            X, Y = ox + x * p, oy + y * p
            if rnd.random() < .6:
                out.append(sq(X, Y, 15, rnd.choice(t["lv"]), f"n n{rnd.randrange(4)}", rnd.random() * .8, 2))
            if (x, y) in lit:
                out.append(sq(X, Y, 15, t["lv"][2] if rnd.random() < .8 else t["acc"], "b", 2.3 + x * .05 + rnd.random() * .25, 2))
    tx = ox + 2 * p
    out.append(at(text(tx, 234, CFG["tagline"], "f h", 15), 4))
    out.append(at(sq(tx, 251, 9, t["acc"]) + text(tx + 18, 260, CFG["subline"], "m", 13), 4.4))
    css = f".n{{animation:n0 {LOOP}s steps(1) infinite both}}"
    for i in range(4):
        k = "".join(f"{q*1.4+.4:.1f}%{{opacity:{[1, .25, .7, 0][(q*(i+1)+i) % 4]}}}" for q in range(7))
        css += f".n{i}{{animation-name:n{i}}}@keyframes n{i}{{0%{{opacity:0}}{k}10.5%,100%{{opacity:0}}}}"
    return svg(t, W, 308, f"{name}. {CFG['tagline']}", "".join(out), css)


def about(t):
    rows, out = CFG["about"], [heading(t, "about", "git log --graph")]
    for i, (sha, msg, when) in enumerate(rows):
        y, d = 58 + i * 31, .4 + i * .45
        g = ""
        if i < len(rows) - 1:
            g += f'<path d="M20 {y+2}v23" stroke="{t["acc"]}" stroke-width="2"/>'
        g += (f'<rect x="15" y="{y-9}" width="10" height="10" rx="1.5" fill="{"none" if i == 0 else t["acc"]}" stroke="{t["acc"]}" stroke-width="2"/>')
        x = 44
        g += text(x, y, sha, "m"); x += (len(sha) + 1) * 7.85
        if i == 0:
            g += text(x, y, "(HEAD -> main)", "a h"); x += 15 * 7.85
        g += text(x, y, msg, "f h") + text(W - 8, y, when, "m", 12, "end")
        out.append(at(g, d))
    return svg(t, W, 58 + len(rows) * 31, "About: " + "; ".join(r[1] for r in rows), "".join(out))


def icon(name, t):
    """48x48 hand-drawn marks."""
    def tile(bg, fg, s, size=20):
        return f'<rect x="3" y="3" width="42" height="42" rx="4" fill="{bg}"/>' + f'<text x="41" y="40" text-anchor="end" font-size="{size}" font-weight="700" fill="{fg}">{s}</text>'
    def shield(a, b, s):
        return (f'<path d="M5 3h38l-3.5 37L24 45 8.5 40z" fill="{a}"/><path d="M24 6.500h15.500L36.500 37.500 24 41.500z" fill="{b}"/>'
                f'<text x="24" y="32" text-anchor="middle" font-size="25" font-weight="700" fill="#fff">{s}</text>')
    return {
        "Flutter": '<path d="M29 3h13L15 30l-6.500-6.500z" fill="#54c5f8"/><path d="M29 22h13L30 34l-6.500-6.500z" fill="#54c5f8"/><path d="M23.500 27.500 30 34l-6.500 6.500L17 34z" fill="#29b6f6"/><path d="M23.500 40.500 30 34l12 12H29z" fill="#01579b"/>',
        "Dart": '<path d="M12 12 24 3h7l14 14v20h-9z" fill="#40c4ff"/><path d="M12 12 3 25l8 8 1 4z" fill="#01579b"/><path d="M12 12v25l8 8h16v-8z" fill="#29b6f6"/>',
        "Firebase": '<path d="M9 37 14 5q.6-2 2-.4L22 15z" fill="#ffa000"/><path d="M9 37 26 11q1-1.400 2 0l4 8z" fill="#f57c00"/><path d="M9 37 35 13q1.600-1.200 2 .6L41 37 27 45q-2.500 1.200-5 0z" fill="#ffca28"/>',
        "JavaScript": tile("#f7df1e", "#111", "JS"),
        "Three.js": f'<g fill="none" stroke="{t["fg"]}" stroke-width="2" stroke-linejoin="round"><path d="M4 5 44 15 15 44z"/><path d="M24 10 29.500 29.500 9.500 24.500z"/><path d="M14 7.500 17 17.200 26.700 19.700M34 12.500 26.700 19.700 36.700 22.200M6.800 14.700 17 17.200 9.500 24.500M12.200 34.200 19.500 27 22.200 36.700M19.500 27 26.700 19.700"/></g>',
        "GLSL": tile("#5686a5", "#fff", "GL"),
        "HTML5": shield("#e44d26", "#f16529", "5"),
        "CSS3": shield("#1572b6", "#33a9dc", "3"),
        "Python": '<path d="M24 3c-9 0-10 3-10 7v5h11v2H9c-5 0-7 4-7 9s2 8 6 8h4v-6c0-4 3-6 7-6h10c3 0 5-2 5-5v-7c0-5-4-7-11-7z" fill="#3776ab"/><path d="M24 46c9 0 10-3 10-7v-5H23v-2h16c5 0 7-4 7-9s-2-8-6-8h-4v6c0 4-3 6-7 6H19c-3 0-5 2-5 5v7c0 5 4 7 10 7z" fill="#ffd43b"/><circle cx="19" cy="9" r="2" fill="#fff"/><circle cx="29" cy="40" r="2" fill="#fff"/>',
        "Git": '<rect x="9" y="9" width="30" height="30" rx="3" transform="rotate(45 24 24)" fill="#f05133"/><path d="M18 12l6 6v17M24 19l8 7" stroke="#fff" stroke-width="2.600" fill="none"/><g fill="#fff"><circle cx="24" cy="18" r="3.400"/><circle cx="24" cy="34" r="3.400"/><circle cx="32" cy="26" r="3.400"/></g>',
    }[name]


def stack(t):
    items, out = CFG["stack"], [heading(t, "stack", f"ls ~/stack | wc -l  {len(CFG['stack'])}")]
    step = W / len(items)
    for i, n in enumerate(items):
        cx = step * (i + .5)
        out.append(at(f'<g transform="translate({cx-20:.1f} 48) scale(.84)">{icon(n, t)}</g>' + text(cx, 112, n, "f", 12, "middle"), .4 + i * .15))
    return svg(t, W, 130, "Stack: " + ", ".join(items), "".join(out))


def days_of(u):
    return [(d["date"], d["contributionCount"]) for w in u["contributionsCollection"]["contributionCalendar"]["weeks"] for d in w["contributionDays"]]


def languages(u):
    """Top five languages as (name, share)."""
    langs = dict(CFG["extra_languages"])
    for r in u["repositories"]["nodes"]:
        for e in r["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    ranked = sorted(((k, v) for k, v in langs.items() if k not in CFG["exclude_languages"] and v), key=lambda kv: -kv[1])[:5]
    total = sum(v for _, v in ranked) or 1
    return [(k, v / total) for k, v in ranked]


def stats(t, u):
    repos, cc = u["repositories"], u["contributionsCollection"]
    vals = [("Commits", cc["totalCommitContributions"] + cc["restrictedContributionsCount"]),
            ("Active days", sum(c > 0 for _, c in days_of(u))), ("Repos", repos["totalCount"]),
            ("Followers", u["followers"]["totalCount"]), ("Stars", sum(r["stargazerCount"] for r in repos["nodes"]))]
    out, top = [heading(t, "stats", "gh api user")], max(1, max(v for _, v in vals))
    for i, (n, v) in enumerate(vals):
        x, blocks = 12 + i * 84, max(1 if v else 0, round((v / top) ** .5 * 14))
        for b in range(14):
            y = 172 - b * 8
            out.append(f'<rect x="{x}" y="{y}" width="58" height="6.500" rx="1" fill="{t["empty"]}"/>')
            if b < blocks:
                out.append(f'<rect x="{x}" y="{y}" width="58" height="6.500" rx="1" fill="{t["lv"][min(3, 1 + b * 3 // 14)]}" class="b" style="animation-delay:{.4+i*.2+b*.06:.2f}s"/>')
        out.append(at(text(x + 29, 58, f"{v:,}", "f h", 15, "middle"), 1 + i * .2) + text(x + 29, 198, n, "m", 12, "middle"))
    ranked, total = languages(u), 1
    X = 470
    out.append(heading(t, "languages", "excl. HTML", X))
    cells = []
    for i, (_, v) in enumerate(ranked):
        cells += [i] * max(1, round(v / total * 100))
    cells = (cells + [0] * 100)
    cells = sorted(cells[:100]) if len(cells) >= 100 else cells
    for i, k in enumerate(cells):
        out.append(sq(X + i % 10 * 14.5, 48 + i // 10 * 14.5, 12.5, t["lang"][k], "b", .5 + i * .02))
    for i, (n, v) in enumerate(ranked):
        y = 66 + i * 27
        out.append(at(sq(X + 168, y - 10, 11, t["lang"][i]) + text(X + 188, y, n, "f h") + text(W - 8, y, f"{v/total*100:.1f}%", "m", 13, "end"), .8 + i * .25))
    return svg(t, W, 212, "Stats: " + ", ".join(f"{n} {v}" for n, v in vals) + ". Languages: " + ", ".join(f"{n} {v/total:.0%}" for n, v in ranked), "".join(out))


def streaks(days):
    """Longest run, and the current run (today may still be empty)."""
    longest = run = 0
    for _, c in days:
        run = run + 1 if c else 0
        longest = max(longest, run)
    tail = days[:-1] if days and not days[-1][1] else days
    current = 0
    for _, c in reversed(tail):
        if not c:
            break
        current += 1
    return current, longest


def streak(t, u):
    cal, days = u["contributionsCollection"]["contributionCalendar"], days_of(u)
    cur, best = streaks(days)
    top = max(1, max(c for _, c in days))
    out, last, lx, p, ox = [heading(t, "streak", "contributions, last 12 months")], None, -99, 12, 44
    for i, n in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        out.append(text(8, 74 + i * p, n, "m", 11))
    for w, week in enumerate(cal["weeks"]):
        m = week["contributionDays"][0]["date"][5:7]
        if m != last and w - lx >= 3 and w < len(cal["weeks"]) - 1:
            out.append(text(ox + w * p, 54, dt.date(2000, int(m), 1).strftime("%b"), "m", 11)); lx = w
        last = m
        for d in week["contributionDays"]:
            y = (dt.date.fromisoformat(d["date"]).weekday() + 1) % 7
            X, Y, c = ox + w * p, 64 + y * p, d["contributionCount"]
            out.append(sq(X, Y, 10, t["empty"]))
            if c:
                out.append(sq(X, Y, 10, t["lv"][min(3, max(1, -(-c * 4 // top) - 1))], "b", .4 + w * .05))
    for i, (v, n) in enumerate(((f"{cal['totalContributions']:,}", "contributions"), (f"{cur} day" + "s" * (cur != 1), "current streak"), (f"{best} day" + "s" * (best != 1), "longest streak"))):
        out.append(at(text(708, 62 + i * 38, v, "a h" if not i else "f h", 15) + text(708, 77 + i * 38, n, "m", 11), 1 + i * .4))
    return svg(t, W, 166, f"{cal['totalContributions']} contributions, current streak {cur} days, longest {best} days", "".join(out))


def project(t, u, i):
    name, l1, l2 = CFG["projects"][i]
    repo = next((r for r in u["repositories"]["nodes"] if r["name"] == name), {"stargazerCount": 0})
    rnd, out = random.Random(name), [f'<rect x="1" y="1" width="413" height="116" rx="6" fill="none" stroke="{t["line"]}"/>']
    out.append(sq(18, 20, 11, t["acc"]) + text(38, 30, name, "a h", 15))
    for k in range(15):
        out.append(sq(340 + k % 5 * 12, 18 + k // 5 * 12, 10, rnd.choice(t["lv"] + [t["empty"]]), "b", .4 + rnd.random() * 1.5))
    stars = repo["stargazerCount"]
    out.append(at(text(18, 62, l1, "f") + text(18, 81, l2, "f"), .6 + i * .3))
    out.append(text(18, 104, "Public" + (f"  /  {stars} star" + "s" * (stars != 1) if stars else ""), "m", 12))
    return svg(t, 415, 118, f"{name}: {l1} {l2}", "".join(out))


def main():
    import extras
    u = fetch()
    img, langs = extras.avatar(u), languages(u)
    (ROOT / "assets").mkdir(exist_ok=True)
    for theme, t in THEMES.items():
        cards = {"hero": hero(t), "about": about(t), "stack": stack(t), "stats": stats(t, u), "streak": streak(t, u),
                 "projects": svg(t, W, 34, "Projects", heading(t, "projects", "gh repo list --public"))}
        cards.update({f"project-{i+1}": project(t, u, i) for i in range(len(CFG["projects"]))})
        cards.update(extras.cards(t, u, img, langs))
        for n, s in cards.items():
            (ROOT / f"assets/{n}-{theme}.svg").write_text(s)


if __name__ == "__main__":
    main()

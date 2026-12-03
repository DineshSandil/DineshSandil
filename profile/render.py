"""Generates the animated SVG cards used by README.md. Run: python3 profile/render.py"""
import base64, json, os, re, urllib.request
from html import escape as e
USER = "DineshSandil"
DATA = os.path.join(os.path.dirname(__file__), "stats.json")

OUT = os.path.join(os.path.dirname(__file__), "cards")
W = 1000
BG, PANEL, LINE = "#0A0F1C", "#111A2E", "#1F2C47"
CY, GR, AM, VI, TX, MU = "#22D3EE", "#34D399", "#FBBF24", "#A78BFA", "#E2E8F0", "#8B9BB8"
FONT = "font-family:'SF Mono',Menlo,Consolas,'Courier New',monospace"

def get(url, accept="application/vnd.github+json"):
    h = {"Accept": accept, "User-Agent": "profile-cards"}
    if os.environ.get("GH_TOKEN") and "api.github.com" in url:
        h["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
    return urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30).read().decode()

def fetch():
    """Pulls live numbers; on any failure the last stats.json is kept so cards never break."""
    try:
        u = json.loads(get(f"https://api.github.com/users/{USER}"))
        repos = json.loads(get(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner"))
        langs = {}
        for r in repos:
            if r["fork"]:
                continue
            for k, v in json.loads(get(r["languages_url"])).items():
                langs[k] = langs.get(k, 0) + v
        prof = get(f"https://github.com/{USER}", "text/html")
        ach = {}
        for src, name in re.findall(r'<img src="(https://github\.githubassets\.com/assets/[^"]+)"[^>]*alt="Achievement: ([^"]+)"', prof):
            ach[name] = base64.b64encode(urllib.request.urlopen(src, timeout=30).read()).decode()
        html = get(f"https://github.com/users/{USER}/contributions", "text/html")
        days = sorted(re.findall(r'data-date="([\d-]+)"[^>]*data-level="(\d)"', html))
        av = base64.b64encode(urllib.request.urlopen(u["avatar_url"] + "&s=300", timeout=30).read()).decode()
        d = dict(avatar=av, repos=u["public_repos"], followers=u["followers"], langs=langs, achievements=ach, days=[int(l) for _, l in days],
                 total=int(re.search(r"([\d,]+)\s+contributions", html).group(1).replace(",", "")))
        json.dump(d, open(DATA, "w"), indent=1)
    except Exception as ex:  # shortcut: keep stale data on API failure, upgrade if staleness matters
        print("fetch failed, using cached stats.json:", ex)
    return json.load(open(DATA))

def replay(at, cyc=14.0):
    a = at / cyc
    return f'<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;{a:.4f};{a+.03:.4f};.93;1" dur="{cyc}s" repeatCount="indefinite"/>'

def svg(name, h, body, defs=""):
    s = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}">
<defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="{CY}"/><stop offset=".5" stop-color="{GR}"/><stop offset="1" stop-color="{AM}"/></linearGradient>
<filter id="glow"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>{defs}</defs>
<style>text{{{FONT}}}@keyframes f{{from{{opacity:0}}}}.r{{animation:f .5s ease-out backwards}}@keyframes fl{{50%{{transform:translateY(-4px)}}}}.fl{{animation:fl 3.5s ease-in-out infinite}}@keyframes gw{{from{{transform:scaleX(0)}}}}.gw{{transform-origin:left;transform-box:fill-box;animation:gw 1.4s cubic-bezier(.2,.8,.2,1) backwards}}@keyframes wv{{50%{{opacity:.35}}}}.wv{{animation:wv 3s ease-in-out infinite}}@keyframes sc{{from{{transform:translateX(-120px)}}to{{transform:translateX(1100px)}}}}</style>
<rect x="1" y="1" width="{W-2}" height="{h-2}" rx="18" fill="{PANEL}" stroke="{LINE}" stroke-width="2"/>
<rect x="1" y="1" width="{W-2}" height="4" rx="2" fill="url(#g)"><animate attributeName="opacity" values=".4;1;.4" dur="4s" repeatCount="indefinite"/></rect>
{body}</svg>'''
    open(os.path.join(OUT, name), "w").write(s)

def t(x, y, s, fill=TX, size=16, weight=400, extra=""):
    return f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" font-weight="{weight}" {extra}>{e(s)}</text>'

# 1. header: photo hero with live numbers + pipeline
def header(d):
    import random
    random.seed(7)
    H = 400
    b = ''.join(f'<circle cx="{random.randint(20,980)}" cy="{y0}" r="{random.choice([1.5,2,2.5])}" fill="{random.choice([CY,GR,AM,VI])}" opacity=".5"><animate attributeName="cy" values="{y0};{y0-30};{y0}" dur="{random.randint(5,9)}s" repeatCount="indefinite"/><animate attributeName="opacity" values=".15;.8;.15" dur="{random.randint(3,6)}s" repeatCount="indefinite"/></circle>' for y0 in [random.randint(60,H-20) for _ in range(40)])
    b += f'<rect y="6" width="120" height="{H-30}" fill="url(#g)" opacity=".06" style="animation:sc 7s linear infinite"/>'
    b += t(50, 70, "$ whoami", MU, 16) + t(50, 125, "Dinesh Sandilyan", TX, 54, 700)
    roles = ["Senior DevOps Engineer", "AWS Infrastructure Builder", "Terraform & IaC Automator", "CI/CD Pipeline Craftsman"]
    for i, r in enumerate(roles):
        a = i / 4
        vals = ";".join("1" if a <= k < a + .25 else "0" for k in [x / 20 for x in range(21)])
        b += f'<text x="50" y="165" fill="{CY}" font-size="20" opacity="0">› {e(r)}<animate attributeName="opacity" values="{vals}" dur="12s" repeatCount="indefinite"/></text>'
    b += t(50, 195, "Chennai, India  ·  shipping reliable infrastructure, one pipeline at a time", MU, 14)
    for i, (n, v, c) in enumerate([("repositories", d["repos"], GR), ("followers", d["followers"], CY), ("contributions / yr", d["total"], AM)]):
        x = 50 + i * 190
        b += f'<g class="r" style="animation-delay:{i*.2}s">' + t(x, 250, f"{v:,}", c, 34, 700) + t(x, 272, n, MU, 12) + '</g>'
    # avatar with spinning rings + radar sweep
    cx, cy = 830, 140
    b += f'<defs><clipPath id="av"><circle cx="{cx}" cy="{cy}" r="68"/></clipPath><linearGradient id="rd" x1="0" x2="1"><stop offset="0" stop-color="{CY}" stop-opacity="0"/><stop offset="1" stop-color="{CY}" stop-opacity=".55"/></linearGradient></defs>'
    b += f'<image x="{cx-68}" y="{cy-68}" width="136" height="136" clip-path="url(#av)" preserveAspectRatio="xMidYMid slice" href="data:image/jpeg;base64,{d["avatar"]}"/>'
    b += f'<g><path d="M{cx},{cy} L{cx+68},{cy} A68,68 0 0 0 {cx+68*0.5:.0f},{cy-59} Z" fill="url(#rd)" clip-path="url(#av)"><animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="4s" repeatCount="indefinite"/></path></g>'
    b += f'<circle cx="{cx}" cy="{cy}" r="72" fill="none" stroke="{CY}" stroke-width="3" filter="url(#glow)"/>'
    b += f'<circle cx="{cx}" cy="{cy}" r="88" fill="none" stroke="{GR}" stroke-width="3" stroke-dasharray="6 14" stroke-linecap="round"><animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="14s" repeatCount="indefinite"/></circle>'
    b += f'<circle cx="{cx}" cy="{cy}" r="104" fill="none" stroke="{AM}" stroke-width="2" stroke-dasharray="30 22 4 22" opacity=".8"><animateTransform attributeName="transform" type="rotate" from="360 {cx} {cy}" to="0 {cx} {cy}" dur="22s" repeatCount="indefinite"/></circle>'
    b += f'<circle cx="{cx+72}" cy="{cy+50}" r="9" fill="{GR}" stroke="{PANEL}" stroke-width="3"><animate attributeName="opacity" values="1;.4;1" dur="2s" repeatCount="indefinite"/></circle>'
    # pipeline
    stages = [("PLAN", VI), ("BUILD", CY), ("TEST", GR), ("DEPLOY", AM), ("OBSERVE", "#F472B6")]
    x0, step, y = 110, 195, 340
    b += f'<line x1="{x0}" y1="{y}" x2="{x0+4*step}" y2="{y}" stroke="{LINE}" stroke-width="4"/>'
    b += f'<line x1="{x0}" y1="{y}" x2="{x0+4*step}" y2="{y}" stroke="url(#g)" stroke-width="4" stroke-dasharray="14 12"><animate attributeName="stroke-dashoffset" from="52" to="0" dur="2s" repeatCount="indefinite"/></line>'
    for i, (n, c) in enumerate(stages):
        x = x0 + i * step
        b += f'<circle cx="{x}" cy="{y}" r="15" fill="{BG}" stroke="{c}" stroke-width="3" filter="url(#glow)"><animate attributeName="r" values="13;17;13" dur="2.5s" begin="{i*0.5}s" repeatCount="indefinite"/></circle>'
        b += f'<text x="{x}" y="{y+5}" fill="{c}" font-size="14" text-anchor="middle" font-weight="700">✓</text>'
        b += f'<text x="{x}" y="{y+42}" fill="{TX}" font-size="13" text-anchor="middle" letter-spacing="2">{n}</text>'
    b += f'<circle r="7" fill="{TX}" filter="url(#glow)"><animateMotion dur="5s" repeatCount="indefinite" path="M{x0},{y} L{x0+4*step},{y}"/></circle>'
    svg("01-header.svg", H + 50, b)

# 2. about as Terraform
def about():
    lines = [
        [("resource ", VI), ('"engineer" "dinesh" ', GR), ("{", TX)],
        [("  role        ", CY), ("= ", TX), ('"Senior DevOps Engineer"', AM)],
        [("  location    ", CY), ("= ", TX), ('"Chennai, India"', AM)],
        [("  experience  ", CY), ("= ", TX), ('"10 years in infrastructure, 7 in DevOps"', AM)],
        [("  focus       ", CY), ("= ", TX), ('["AWS", "Terraform", "ECS", "CI/CD", "Observability"]', AM)],
        [("  open_to     ", CY), ("= ", TX), ('["senior DevOps roles", "consulting", "collaborations"]', AM)],
        [("  certified   ", CY), ("= ", TX), ('["AWS CCP", "AWS SysOps", "Cisco CCNA"]', AM)],
        [("}", TX)],
    ]
    b = ''.join(f'<circle cx="{40+i*22}" cy="32" r="6" fill="{c}"/>' for i, c in enumerate(["#F87171", AM, GR]))
    b += t(500, 37, "about.tf", MU, 13, extra='text-anchor="middle"')
    y = 82
    for i, ln in enumerate(lines):
        x = 40
        spans = ''
        for s, c in ln:
            spans += f'<tspan fill="{c}">{e(s)}</tspan>'
        sp = ''.join(f'<tspan fill="{c}" xml:space="preserve">{e(s)}</tspan>' for s, c in ln)
        b += f'<text x="{x}" y="{y}" font-size="16" xml:space="preserve"><tspan fill="{MU}">{i+1:>2}  </tspan>{sp}{replay(i*0.5)}</text>'
        y += 28
    b += f'<rect x="40" y="{y-14}" width="9" height="18" fill="{CY}"><animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></rect>'
    svg("02-about.svg", y + 24, b)

# orbiting tech stack
def icon(slug):
    return base64.b64encode(open(os.path.join(os.path.dirname(__file__), "icons", slug + ".svg"), "rb").read()).decode()

def orbit():
    rings = [  # (rx, ry, seconds, direction, color, label, items) — item is icon slug or ("AWS badge text", name)
        (170, 62, 26, 1, VI, "IaC & CONTAINERS", ["terraform", "ansible", "docker", ("ECS", "Amazon ECS")]),
        (300, 108, 38, 0, GR, "CI/CD & SYSTEMS", ["jenkins", "githubactions", "git", "linux", "nginx", "gnubash"]),
        (430, 154, 52, 1, AM, "OBSERVABILITY & AWS", ["grafana", "prometheus", "newrelic", ("CW", "CloudWatch"), ("WAF", "AWS WAF"), ("CP", "CodePipeline")]),
    ]
    names = {"githubactions": "GitHub Actions", "gnubash": "Bash", "newrelic": "New Relic"}
    cx, cy = 500, 215
    b = t(40, 45, "// tech_stack — always shipping", MU, 14)
    for rx, ry, dur, d, c, lab, items in rings:
        path = f"M{cx-rx},{cy} a{rx},{ry} 0 1,{d} {2*rx},0 a{rx},{ry} 0 1,{d} {-2*rx},0"
        b += f'<path d="{path}" fill="none" stroke="{c}" stroke-opacity=".35" stroke-dasharray="3 7"/>'
        n = len(items)
        for k, it in enumerate(items):
            b += f'<g><animateMotion dur="{dur}s" begin="-{k*dur/n:.1f}s" repeatCount="indefinite" path="{path}"/>'
            if isinstance(it, tuple):
                b += f'<circle r="21" fill="{BG}" stroke="{c}" stroke-width="2"/>' + t(0, 4, it[0], "#FF9900", 11, 700, 'text-anchor="middle"') + t(0, 38, it[1], MU, 10, extra='text-anchor="middle"')
            else:
                b += f'<circle r="21" fill="#E2E8F0" stroke="{c}" stroke-width="2"/><image x="-12" y="-12" width="24" height="24" href="data:image/svg+xml;base64,{icon(it)}"/>' + t(0, 38, names.get(it, it.capitalize()), MU, 10, extra='text-anchor="middle"')
            b += '</g>'
    # core
    b += f'<circle cx="{cx}" cy="{cy}" r="44" fill="{BG}" stroke="#FF9900" stroke-width="3" filter="url(#glow)"><animate attributeName="r" values="42;47;42" dur="3s" repeatCount="indefinite"/></circle>'
    b += t(cx, cy + 8, "AWS", "#FF9900", 24, 700, 'text-anchor="middle"')
    for i, (rx, ry, dur, d, c, lab, items) in enumerate(rings):
        b += f'<circle cx="{60+i*300}" cy="415" r="5" fill="{c}"/>' + t(72 + i * 300, 419, lab, MU, 12, extra='letter-spacing="1"')
    b += t(500, 450, "EC2 · S3 · VPC · IAM · Route53 · ECS/Fargate · CodePipeline · WAF · CloudWatch", TX, 13, extra='text-anchor="middle"')
    svg("03-stack.svg", 475, b)

# 4. certifications
def certs():
    cs = [("AWS", "Cloud Practitioner", AM), ("AWS", "SysOps Administrator", CY), ("CISCO", "CCNA", GR)]
    b = t(40, 50, "// certifications", MU, 14)
    for i, (v, n, c) in enumerate(cs):
        x = 40 + i * 310
        b += f'<g><rect x="{x}" y="72" width="290" height="90" rx="14" fill="{BG}" stroke="{c}" stroke-width="2"><animate attributeName="stroke-opacity" values=".35;1;.35" dur="3s" begin="{i*0.6}s" repeatCount="indefinite"/></rect>'
        b += t(x+22, 108, v, c, 13, 700, 'letter-spacing="3"') + t(x+22, 138, n, TX, 18, 700) + '</g>'
    svg("04-certs.svg", 190, b)

# terminal that loops a deploy
def terminal():
    seq = [("$ terraform apply -auto-approve", TX, 0), ("  Plan: 12 to add, 0 to change, 0 to destroy", MU, 1),
           ("  aws_ecs_service.api: Creating...", AM, 2), ("  aws_ecs_service.api: Creation complete", GR, 3.2),
           ("$ kubectl rollout status deploy/api", TX, 4.4), ("  deployment \"api\" successfully rolled out", GR, 5.6),
           ("$ ./healthcheck.sh", TX, 6.6), ("  ✔ all systems operational · uptime 99.99%", GR, 7.6)]
    b = ''.join(f'<circle cx="{40+i*22}" cy="32" r="6" fill="{c}"/>' for i, c in enumerate(["#F87171", AM, GR]))
    b += t(500, 37, "deploy.sh — live", MU, 13, extra='text-anchor="middle"')
    L = 11.0
    for i, (txt, c, at) in enumerate(seq):
        a, z = at / L, min(at / L + .02, 1)
        b += f'<text x="40" y="{85+i*27}" fill="{c}" font-size="15" xml:space="preserve" opacity="0">{e(txt)}<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;{a};{z};0.97;1" dur="{L}s" repeatCount="indefinite"/></text>'
    b += f'<rect x="40" y="{85+len(seq)*27-14}" width="9" height="17" fill="{CY}"><animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></rect>'
    svg("06-terminal.svg", 85 + len(seq) * 27 + 20, b)

# languages (live data)
def languages(d):
    tot = sum(d["langs"].values()) or 1
    top = sorted(d["langs"].items(), key=lambda kv: -kv[1])[:6]
    cols = [CY, GR, AM, VI, "#F472B6", "#60A5FA"]
    b = t(40, 50, "// top_languages", MU, 14)
    x = 40
    for i, (n, v) in enumerate(top):
        w = 920 * v / tot
        b += f'<rect class="gw" x="{x:.1f}" y="75" width="{max(w-3,3):.1f}" height="16" rx="8" fill="{cols[i]}" style="animation-delay:{i*.15}s"/>'
        x += w
    for i, (n, v) in enumerate(top):
        cx, cy = 40 + (i % 3) * 310, 130 + (i // 3) * 34
        b += f'<circle cx="{cx+6}" cy="{cy-5}" r="6" fill="{cols[i]}" class="wv" style="animation-delay:{i*.3}s"/>' + t(cx+22, cy, f"{n}  {100*v/tot:.1f}%", TX, 15)
    svg("08-languages.svg", 205, b)

BLURB = {"YOLO": "Merged a pull request without a review", "Pull Shark": "Opened pull requests that got merged",
         "Quickdraw": "Closed an issue or PR within 5 minutes", "Starstruck": "Created a repo that earned stars",
         "Galaxy Brain": "Answered discussions that were accepted", "Pair Extraordinaire": "Co-authored merged pull requests"}

def achievements(d):
    ach = d.get("achievements", {})
    if not ach:
        return
    b = t(40, 50, "// achievements", MU, 14)
    for i, (n, png) in enumerate(ach.items()):
        x = 40 + i * 310
        b += f'<g class="r" style="animation-delay:{i*.2}s"><rect x="{x}" y="72" width="290" height="132" rx="14" fill="{BG}" stroke="{LINE}" stroke-width="2"/>'
        b += f'<g class="fl" style="animation-delay:{i*.7}s"><circle cx="{x+60}" cy="132" r="44" fill="{AM}" opacity=".12" class="wv"/><image x="{x+20}" y="92" width="80" height="80" href="data:image/png;base64,{png}"/></g>'
        b += t(x+118, 125, n, TX, 18, 700)
        for j, ln in enumerate(re.findall(r".{1,19}(?:\s|$)", BLURB.get(n, "GitHub achievement"))):
            b += t(x+118, 148 + j * 18, ln.strip(), MU, 13)
        b += '</g>'
    svg("10-achievements.svg", 228, b)

# animated contribution heatmap (a wave of light sweeps across it)
def heatmap(d):
    days = d["days"]; cols = (len(days) + 6) // 7
    pal = [LINE, "#0E4F5C", "#0891B2", CY, "#A7F3D0"]
    b = t(40, 50, "// contribution_graph", MU, 14) + t(960, 50, f"{d['total']} in the last year", CY, 14, extra='text-anchor="end"')
    cs = 17.0
    ox = (W - cols * cs) / 2
    for i, lv in enumerate(days):
        c, r = divmod(i, 7)
        b += f'<rect x="{ox+c*cs:.1f}" y="{75+r*cs:.1f}" width="13" height="13" rx="3" fill="{pal[lv]}" class="wv" style="animation-delay:{c*.12:.2f}s"/>'
    svg("09-heatmap.svg", 75 + 7 * cs + 25, b)

# 5. footer
def footer():
    b = t(500, 62, "Thanks for stopping by — let's build something reliable.", TX, 22, 700, 'text-anchor="middle"')
    b += f'<rect x="300" y="82" width="400" height="3" rx="2" fill="url(#g)"><animate attributeName="width" values="40;400;40" dur="4s" repeatCount="indefinite"/><animate attributeName="x" values="480;300;480" dur="4s" repeatCount="indefinite"/></rect>'
    svg("05-footer.svg", 110, b)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    d = fetch()
    for f in (about, orbit, terminal, certs, footer):
        f()
    header(d)
    for f in (languages, achievements, heatmap):
        f(d)

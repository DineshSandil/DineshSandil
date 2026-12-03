"""Generates the animated SVG cards used by README.md. Run: python3 profile/render.py"""
import json, os, re, urllib.request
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
        q = lambda x: json.loads(get(f"https://api.github.com/search/{x}"))["total_count"]
        html = get(f"https://github.com/users/{USER}/contributions", "text/html")
        days = sorted(re.findall(r'data-date="([\d-]+)"[^>]*data-level="(\d)"', html))
        d = dict(repos=u["public_repos"], followers=u["followers"], stars=sum(r["stargazers_count"] for r in repos),
                 commits=q(f"commits?q=author:{USER}"), prs=q(f"issues?q=author:{USER}+type:pr"),
                 issues=q(f"issues?q=author:{USER}+type:issue"), langs=langs, days=[int(l) for _, l in days],
                 total=int(re.search(r"([\d,]+)\s+contributions", html).group(1).replace(",", "")))
        json.dump(d, open(DATA, "w"), indent=1)
    except Exception as ex:  # shortcut: keep stale data on API failure, upgrade if staleness matters
        print("fetch failed, using cached stats.json:", ex)
    return json.load(open(DATA))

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

# 1. header: animated CI/CD pipeline
def header():
    stages = [("PLAN", VI), ("BUILD", CY), ("TEST", GR), ("DEPLOY", AM), ("OBSERVE", "#F472B6")]
    import random
    random.seed(7)
    b = ''.join(f'<circle cx="{random.randint(20,980)}" cy="{random.randint(20,310)}" r="{random.choice([1.5,2,2.5])}" fill="{random.choice([CY,GR,AM,VI])}" opacity=".5"><animate attributeName="cy" values="{y0};{y0-30};{y0}" dur="{random.randint(5,9)}s" repeatCount="indefinite"/><animate attributeName="opacity" values=".15;.8;.15" dur="{random.randint(3,6)}s" repeatCount="indefinite"/></circle>' for y0 in [random.randint(60,310) for _ in range(40)])
    b += f'<rect y="6" width="120" height="300" fill="url(#g)" opacity=".06" style="animation:sc 7s linear infinite"/>'
    b += t(50, 70, "$ whoami", MU, 16)
    b += t(50, 125, "Dinesh Sandilyan", TX, 54, 700)
    roles = ["Senior DevOps Engineer", "AWS Infrastructure Builder", "Terraform & IaC Automator", "CI/CD Pipeline Craftsman"]
    for i, r in enumerate(roles):
        kt = [0, 0, 0, 0, 0]; a = i / 4
        vals = ";".join("1" if a <= k < a + .25 else "0" for k in [x / 20 for x in range(21)])
        b += f'<text x="50" y="165" fill="{CY}" font-size="20" opacity="0">› {e(r)}<animate attributeName="opacity" values="{vals}" dur="12s" repeatCount="indefinite"/></text>'
    b += t(50, 195, "Chennai, India  ·  shipping reliable infrastructure, one pipeline at a time", MU, 14)
    x0, step, y = 110, 195, 260
    b += f'<line x1="{x0}" y1="{y}" x2="{x0+4*step}" y2="{y}" stroke="{LINE}" stroke-width="4"/>'
    b += f'<line x1="{x0}" y1="{y}" x2="{x0+4*step}" y2="{y}" stroke="url(#g)" stroke-width="4" stroke-dasharray="14 12"><animate attributeName="stroke-dashoffset" from="52" to="0" dur="2s" repeatCount="indefinite"/></line>'
    for i, (n, c) in enumerate(stages):
        x = x0 + i * step
        b += f'<circle cx="{x}" cy="{y}" r="15" fill="{BG}" stroke="{c}" stroke-width="3" filter="url(#glow)"><animate attributeName="r" values="13;17;13" dur="2.5s" begin="{i*0.5}s" repeatCount="indefinite"/></circle>'
        b += f'<text x="{x}" y="{y+5}" fill="{c}" font-size="14" text-anchor="middle" font-weight="700">✓</text>'
        b += f'<text x="{x}" y="{y+42}" fill="{TX}" font-size="13" text-anchor="middle" letter-spacing="2">{n}</text>'
    b += f'<circle r="7" fill="{TX}" filter="url(#glow)"><animateMotion dur="5s" repeatCount="indefinite" path="M{x0},{y} L{x0+4*step},{y}"/></circle>'
    svg("01-header.svg", 330, b)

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
        b += f'<text x="{x}" y="{y}" font-size="16" xml:space="preserve" class="r" style="animation-delay:{i*0.35}s"><tspan fill="{MU}">{i+1:>2}  </tspan>{sp}</text>'
        y += 28
    b += f'<rect x="40" y="{y-14}" width="9" height="18" fill="{CY}"><animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></rect>'
    svg("02-about.svg", y + 24, b)

# 3. stack
def stack():
    groups = [
        ("CLOUD", CY, ["AWS", "EC2", "S3", "VPC", "IAM", "Route53"]),
        ("IaC", "#60A5FA", ["Terraform", "Ansible"]),
        ("CONTAINERS", VI, ["Docker", "Amazon ECS"]),
        ("CI/CD", GR, ["Jenkins", "GitHub Actions", "AWS CodePipeline"]),
        ("OBSERVABILITY", AM, ["Grafana", "Prometheus", "CloudWatch", "New Relic"]),
        ("SYSTEMS", "#F472B6", ["Linux", "Bash", "Git", "Nginx", "AWS WAF"]),
    ]
    b = t(40, 50, "// tech_stack.yaml", MU, 14)
    y = 90
    for gi, (name, c, items) in enumerate(groups):
        b += t(40, y + 22, name, c, 13, 700, 'letter-spacing="2"')
        x = 230
        for j, it in enumerate(items):
            w = len(it) * 9.5 + 32
            b += f'<g class="r" style="animation-delay:{(gi*3+j)*0.12}s"><g class="fl" style="animation-delay:{(gi+j)*0.4}s"><rect x="{x}" y="{y}" width="{w}" height="34" rx="17" fill="{BG}" stroke="{c}" stroke-opacity=".7"/>{t(x+w/2, y+22, it, TX, 14, extra="text-anchor=%smiddle%s" % (chr(34), chr(34)))}</g></g>'
            x += w + 12
        y += 56
    svg("03-stack.svg", y + 20, b)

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

# stats + languages (live data)
def stats(d):
    rows = [("Commits", d["commits"], CY), ("Pull requests", d["prs"], VI), ("Issues", d["issues"], AM),
            ("Repositories", d["repos"], GR), ("Stars", d["stars"], "#F472B6"), ("Followers", d["followers"], "#60A5FA")]
    m = max(max(v for _, v, _ in rows), 1)
    b = t(40, 50, "// github_stats", MU, 14) + t(960, 50, f"{d['total']} contributions in the last year", CY, 14, extra='text-anchor="end"')
    for i, (n, v, c) in enumerate(rows):
        y = 90 + i * 40
        w = max(8, 480 * v / m)
        b += t(40, y + 17, n, TX, 15) + f'<rect x="200" y="{y}" width="480" height="22" rx="11" fill="{BG}"/>'
        b += f'<rect class="gw" x="200" y="{y}" width="{w:.0f}" height="22" rx="11" fill="{c}" style="animation-delay:{i*.15}s"/>'
        b += t(700, y + 17, f"{v:,}", c, 18, 700)
    svg("07-stats.svg", 90 + len(rows) * 40 + 20, b)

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
    for f in (header, about, terminal, stack, certs, footer):
        f()
    for f in (stats, languages, heatmap):
        f(d)

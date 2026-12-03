"""Generates the animated SVG cards used by README.md. Run: python3 profile/render.py"""
import os
from html import escape as e

OUT = os.path.join(os.path.dirname(__file__), "cards")
W = 1000
BG, PANEL, LINE = "#0A0F1C", "#111A2E", "#1F2C47"
CY, GR, AM, VI, TX, MU = "#22D3EE", "#34D399", "#FBBF24", "#A78BFA", "#E2E8F0", "#8B9BB8"
FONT = "font-family:'SF Mono',Menlo,Consolas,'Courier New',monospace"

def svg(name, h, body, defs=""):
    s = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}">
<defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="{CY}"/><stop offset=".5" stop-color="{GR}"/><stop offset="1" stop-color="{AM}"/></linearGradient>
<filter id="glow"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>{defs}</defs>
<style>text{{{FONT}}}@keyframes f{{from{{opacity:0}}}}.r{{animation:f .5s ease-out backwards}}</style>
<rect x="1" y="1" width="{W-2}" height="{h-2}" rx="18" fill="{PANEL}" stroke="{LINE}" stroke-width="2"/>
<rect x="1" y="1" width="{W-2}" height="4" rx="2" fill="url(#g)"><animate attributeName="opacity" values=".4;1;.4" dur="4s" repeatCount="indefinite"/></rect>
{body}</svg>'''
    open(os.path.join(OUT, name), "w").write(s)

def t(x, y, s, fill=TX, size=16, weight=400, extra=""):
    return f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" font-weight="{weight}" {extra}>{e(s)}</text>'

# 1. header: animated CI/CD pipeline
def header():
    stages = [("PLAN", VI), ("BUILD", CY), ("TEST", GR), ("DEPLOY", AM), ("OBSERVE", "#F472B6")]
    b = t(50, 70, "$ whoami", MU, 16)
    b += t(50, 125, "Dinesh Sandilyan", TX, 54, 700)
    b += t(50, 165, "Senior DevOps Engineer · AWS · Terraform · CI/CD", CY, 20)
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
            b += f'<g class="r" style="animation-delay:{(gi*3+j)*0.12}s"><rect x="{x}" y="{y}" width="{w}" height="34" rx="17" fill="{BG}" stroke="{c}" stroke-opacity=".7"/>{t(x+w/2, y+22, it, TX, 14, extra="text-anchor=%smiddle%s" % (chr(34), chr(34)))}</g>'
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

# 5. footer
def footer():
    b = t(500, 62, "Thanks for stopping by — let's build something reliable.", TX, 22, 700, 'text-anchor="middle"')
    b += f'<rect x="300" y="82" width="400" height="3" rx="2" fill="url(#g)"><animate attributeName="width" values="40;400;40" dur="4s" repeatCount="indefinite"/><animate attributeName="x" values="480;300;480" dur="4s" repeatCount="indefinite"/></rect>'
    svg("05-footer.svg", 110, b)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for f in (header, about, stack, certs, footer):
        f()

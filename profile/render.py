import os,json,urllib.request,datetime,html,math
from pathlib import Path
U=os.getenv("PROFILE_USERNAME","DineshSandil"); T=os.getenv("GITHUB_TOKEN","")
O=Path("profile/cards"); O.mkdir(parents=True,exist_ok=True)
def api(url):
 r=urllib.request.Request(url,headers={"Accept":"application/vnd.github+json","User-Agent":"profile-cards","Authorization":"Bearer "+T if T else ""})
 with urllib.request.urlopen(r,timeout=25) as x:return json.load(x)
def gql(q):
 d=json.dumps({"query":q}).encode();r=urllib.request.Request("https://api.github.com/graphql",data=d,headers={"Authorization":"Bearer "+T,"Content-Type":"application/json","User-Agent":"profile-cards"})
 with urllib.request.urlopen(r,timeout=25) as x:return json.load(x)
C={"bg":"#0b1020","panel":"#111b30","edge":"#263957","text":"#edf4ff","muted":"#91a4c2","cyan":"#42e8d5","blue":"#60a5fa","amber":"#ffb547","purple":"#b69cff","green":"#70dfa6"}
def e(s):return html.escape(str(s))
def start(w,h):
 return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><defs><linearGradient id="edge"><stop stop-color="{C['amber']}"><animate attributeName="stop-color" values="{C['amber']};{C['blue']};{C['cyan']};{C['amber']}" dur="9s" repeatCount="indefinite"/></stop><stop offset=".5" stop-color="{C['blue']}"/><stop offset="1" stop-color="{C['cyan']}"/></linearGradient><linearGradient id="panel" x2="1" y2="1"><stop stop-color="#1b3150"/><stop offset="1" stop-color="{C['panel']}"/></linearGradient><filter id="glow"><feGaussianBlur stdDeviation="5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter><style>.k{{font:700 13px monospace;letter-spacing:3px;fill:{C['cyan']}}}.h{{font:700 30px Arial;fill:{C['text']}}}.b{{font:17px Arial;fill:#c8d6eb}}.m{{font:12px monospace;fill:{C['muted']}}}.n{{font:700 30px Arial;fill:{C['text']}}}.tag{{font:700 13px monospace;fill:{C['text']}}}</style></defs><rect width="{w}" height="{h}" rx="24" fill="{C['bg']}"/><rect x="1" y="1" width="{w-2}" height="5" rx="3" fill="url(#edge)"/><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="23" fill="none" stroke="{C['edge']}"/>'''
def panel(w,h):return f'<rect x="18" y="18" width="{w-36}" height="{h-36}" rx="20" fill="url(#panel)" stroke="{C["edge"]}"/>'
def t(x,y,s,cl="b",a="start"):return f'<text x="{x}" y="{y}" class="{cl}" text-anchor="{a}">{e(s)}</text>'
def save(n,b,w,h): (O/n).write_text(start(w,h)+b+"</svg>\n")
user=api(f"https://api.github.com/users/{U}"); repos=[r for r in api(f"https://api.github.com/users/{U}/repos?per_page=100&sort=updated") if not r.get("fork")]; events=api(f"https://api.github.com/users/{U}/events/public?per_page=100")
stars=sum(r.get("stargazers_count",0) for r in repos); followers=user.get("followers",0); count=user.get("public_repos",0)
langs={}
for r in repos:
 if r.get("language"):langs[r["language"]]=langs.get(r["language"],0)+max(1,r.get("size",1))
langs=sorted(langs.items(),key=lambda z:z[1],reverse=True)[:6]; denom=sum(v for _,v in langs) or 1
days=[]; total=0; streak=0; longest=0
try:
 yr=datetime.date.today().year
 q=f'query {{ user(login:"{U}") {{ contributionsCollection(from:"{yr-1}-01-01T00:00:00Z",to:"{yr}-12-31T23:59:59Z") {{ contributionCalendar {{ totalContributions weeks {{ contributionDays {{ date contributionCount }} }} }} }} }} }}'
 cal=gql(q)["data"]["user"]["contributionsCollection"]["contributionCalendar"]; total=cal["totalContributions"]; days=[d for w in cal["weeks"] for d in w["contributionDays"]]
 run=0
 for d in days:
  if d["contributionCount"]:run+=1;longest=max(longest,run)
  else:run=0
 for d in days[::-1]:
  if d["contributionCount"]:streak+=1
  else:break
except Exception as ex:
 print("GraphQL contribution data unavailable; trying public contribution endpoint:",ex)
 try:
  public=api(f"https://github-contributions-api.jogruber.de/v4/{U}?y=last")
  total=public.get("total",{}).get("lastYear",0)
  days=[{"date":d.get("date",""),"contributionCount":d.get("count",0)} for d in public.get("contributions",[])]
  run=0
  for d in days:
   if d["contributionCount"]:run+=1;longest=max(longest,run)
   else:run=0
  for d in days[::-1]:
   if d["contributionCount"]:streak+=1
   else:break
 except Exception as fallback: print("Contribution fallback unavailable:",fallback)
# Hero: profile photo, orbital rings, real profile metrics
b=panel(1200,310)+t(55,60,"CLOUD  /  AUTOMATION  /  RELIABILITY","k")+t(55,112,user.get("name") or "Dinesh Sandilyan","h")+t(55,153,"Senior DevOps Engineer  •  Chennai, India")+t(55,190,"Engineering reliable cloud platforms.")+t(55,222,"AWS  ·  TERRAFORM  ·  DOCKER  ·  ECS  ·  CI/CD  ·  CLOUD SECURITY","m")
b+=f'<circle cx="955" cy="150" r="104" fill="none" stroke="{C["blue"]}" stroke-dasharray="3 9" opacity=".8"><animateTransform attributeName="transform" type="rotate" from="0 955 150" to="360 955 150" dur="28s" repeatCount="indefinite"/></circle><circle cx="955" cy="150" r="82" fill="none" stroke="{C["cyan"]}" stroke-dasharray="2 8"><animateTransform attributeName="transform" type="rotate" from="360 955 150" to="0 955 150" dur="20s" repeatCount="indefinite"/></circle><circle cx="955" cy="150" r="63" fill="#091323" stroke="{C["amber"]}" stroke-width="2" filter="url(#glow)"/><clipPath id="p"><circle cx="955" cy="150" r="57"/></clipPath><image href="{e(user.get("avatar_url",""))}" x="898" y="93" width="114" height="114" clip-path="url(#p)"/>'
for i,(lab,val,col) in enumerate([("REPOS",count,C["amber"]),("STARS",stars,C["blue"]),("FOLLOWERS",followers,C["cyan"]),("CONTRIBUTIONS",total,C["green"])]): b+=t(55+i*275,277,f"{lab}  {val}","m")
save("01-header.svg",b,1200,330)
# About card
b=panel(1200,240)+t(55,60,"01  /  PROFILE","k")+t(55,108,"About me","h")
for y,a,c in [(150,"$ whoami","Senior DevOps Engineer with 10+ years in infrastructure and 7+ years in DevOps."),(185,"$ mission","Build secure, scalable and observable systems through automation."),(220,"$ exploring","Cloud Security  ·  DevSecOps  ·  Kubernetes  ·  Platform Engineering")]:b+=t(55,y,a,"tag")+t(210,y,c)
save("02-about.svg",b,1200,260)
# Animated tech ecosystem
b=panel(1200,285)+t(55,60,"02  /  ENGINEERING STACK","k")+t(55,108,"Technology ecosystem","h")
stack=[("AWS",C["amber"]),("Terraform",C["purple"]),("Docker",C["cyan"]),("Kubernetes",C["blue"]),("Linux",C["green"]),("GitHub Actions",C["blue"]),("PostgreSQL",C["purple"]),("CloudWatch",C["amber"]),("Grafana",C["green"]),("Prometheus",C["cyan"]),("Ansible",C["purple"]),("Jenkins",C["amber"])]
for i,(s,c) in enumerate(stack):
 x=95+(i%6)*190;y=165+(i//6)*78
 b+=f'<circle cx="{x}" cy="{y}" r="31" fill="{c}" fill-opacity=".12" stroke="{c}"><animate attributeName="r" values="27;32;27" dur="{3+i*.13}s" repeatCount="indefinite"/></circle>'+t(x,y+5,s,"tag","middle")
save("03-stack.svg",b,1200,315)
# Stats and language cards
b=panel(600,280)+t(42,60,"03  /  GITHUB SIGNALS","k")+t(42,105,"Public profile","h")
for i,(lab,val,col) in enumerate([("Repositories",count,C["amber"]),("Stars",stars,C["blue"]),("Followers",followers,C["cyan"]),("Contributions",total,C["green"])]):
 x=55+(i%2)*270;y=160+(i//2)*72;b+=t(x,y,str(val),"n")+t(x,y+23,lab,"m")
save("04-stats.svg",b,600,300)
b=panel(600,280)+t(42,60,"04  /  LANGUAGE MIX","k")+t(42,105,"Repository languages","h")
cols=[C["amber"],C["blue"],C["cyan"],C["purple"],C["green"],"#fb7185"]
for i,(lab,val) in enumerate(langs):
 y=148+i*25;p=val/denom;b+=t(42,y+3,lab,"m")+f'<rect x="165" y="{y-9}" width="330" height="10" rx="5" fill="#263650"/><rect x="165" y="{y-9}" width="{330*p:.1f}" height="10" rx="5" fill="{cols[i%6]}"><animate attributeName="width" from="0" to="{330*p:.1f}" dur="1.5s" fill="freeze"/></rect>'+t(545,y+3,f"{p*100:.0f}%","m","end")
if not langs:b+=t(42,160,"Language data will appear when public repositories contain code.")
save("04-languages.svg",b,600,300)
# Streak
b=panel(1200,190)+t(55,60,"05  /  CONTRIBUTOR CONSISTENCY","k")+t(55,110,"Contribution streak","h")
for i,(lab,val,col) in enumerate([("CURRENT STREAK",streak,C["cyan"]),("LONGEST STREAK",longest,C["amber"]),("YEAR CONTRIBUTIONS",total,C["blue"])]):
 x=90+i*380;b+=t(x,160,str(val),"n")+t(x+90,157,lab,"m")
save("05-streak.svg",b,1200,220)
# Actual contribution day cells, isometric
b=panel(1200,400)+t(55,60,"06  /  CONTRIBUTION CALENDAR","k")+t(55,110,"A year of building","h")+t(1140,105,f"{total} contributions in the last year","m","end")
pal=["#17243a","#164e63","#0e7490","#14b8a6","#5eead4"]
for idx,d in enumerate(days[-371:] if days else []):
 col=idx//7;row=idx%7;x=65+col*19+row*7;y=155+row*18-col*3;n=d["contributionCount"];lv=0 if n==0 else min(4,1+int(math.log2(n)));cl=pal[lv]
 b+=f'<path d="M{x} {y} l7 -4 h11 l-7 4Z" fill="#b5eaff" opacity=".22"/><path d="M{x+7} {y-4}h11v13l-11 4Z" fill="#071321" opacity=".65"/><rect x="{x}" y="{y-4}" width="18" height="17" rx="3" fill="{cl}"><animate attributeName="opacity" values=".65;1;.65" dur="{3+(idx%9)*.2:.1f}s" begin="{(idx%13)*.07:.2f}s" repeatCount="indefinite"/></rect>'
if not days:
 for idx in range(371):
  col=idx//7;row=idx%7;x=65+col*19+row*7;y=155+row*18-col*3;b+=f'<rect x="{x}" y="{y}" width="16" height="13" rx="3" fill="#1a2a42"/>'
b+=t(65,370,"GitHub contribution history","m")+t(1135,370,"LESS  ▪ ▪ ▪ ▪  MORE","m","end")
save("06-contributions.svg",b,1200,420)
# Public event activity
daily={}
for ev in events:
 d=ev.get("created_at","")[:10]
 if d:daily[d]=daily.get(d,0)+1
last=sorted(daily.items())[-14:];mx=max([v for _,v in last] or [1])
b=panel(1200,290)+t(55,60,"07  /  ENGINEERING ACTIVITY","k")+t(55,110,"Recent public GitHub activity","h")
for i,(d,v) in enumerate(last):
 x=75+i*76;h=105*v/mx;y=235-h;b+=f'<rect x="{x}" y="{y:.1f}" width="40" height="{h:.1f}" rx="7" fill="{C["cyan"]}" opacity=".85"><animate attributeName="opacity" values=".55;1;.55" dur="{2.5+i*.1}s" repeatCount="indefinite"/></rect>'+t(x+20,260,d[5:],"m","middle")
if not last:b+=t(60,175,"Recent public activity will appear here as GitHub events are available.")
save("07-activity.svg",b,1200,320)
# Milestone / credentials
b=panel(1200,250)+t(55,60,"08  /  ENGINEERING MILESTONES","k")+t(55,110,"Built through experience","h")
for i,(n,l,c) in enumerate([("10+","Years in infrastructure",C["amber"]),("AWS","Cloud engineering",C["blue"]),("IaC","Terraform automation",C["purple"]),("SRE","Observability",C["cyan"]),("CI/CD","Delivery automation",C["green"])]):
 x=105+i*225;b+=f'<circle cx="{x}" cy="175" r="33" fill="{c}" fill-opacity=".12" stroke="{c}"><animate attributeName="stroke-opacity" values=".4;1;.4" dur="{2.8+i*.2}s" repeatCount="indefinite"/></circle>'+t(x,181,n,"tag","middle")+t(x+48,180,l,"m")
save("08-trophies.svg",b,1200,280)
b=panel(1200,205)+t(55,60,"09  /  CREDENTIALS & LEARNING","k")+t(55,110,"Keep learning. Keep shipping.","h")
for i,(s,c) in enumerate([("AWS Cloud Practitioner",C["amber"]),("AWS SysOps Administrator",C["blue"]),("Cisco CCNA",C["cyan"]),("Cloud Security",C["purple"]),("DevSecOps",C["green"])]):
 x=55+i*220;b+=f'<rect x="{x}" y="145" width="205" height="32" rx="16" fill="{c}" fill-opacity=".13" stroke="{c}" stroke-opacity=".6"/>'+t(x+102,166,s,"tag","middle")
save("09-achievements.svg",b,1200,235)
b=panel(1200,125)+t(600,82,"Automate boldly. Build reliably. Keep learning.","h","middle");save("10-footer.svg",b,1200,150)
print(f"Rendered {len(list(O.glob('*.svg')))} animated profile cards for {U}")

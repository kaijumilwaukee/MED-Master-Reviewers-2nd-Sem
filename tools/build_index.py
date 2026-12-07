#!/usr/bin/env python3
"""Build index.html (the hub) from the reviewer files in this repo.
Run from the repo root after adding or changing any <CODE>-<N>S-<Period>.html:
    python3 tools/build_index.py
It reads every reviewer file, lists its modules, and writes index.html.
Nothing else is touched."""
import glob, json, os, re

SEM = {
 2: dict(label="2nd semester", other=("1st semester", "https://kaijumilwaukee.github.io/MED-Master-Reviewers-1st-Sem/"),
  subjects=["CE20", "MED20", "PAR20", "PATHO20", "PED20", "PHARM20", "PPR22", "PSYC20", "RAD20", "SURG20"]),
 1: dict(label="1st semester", other=("2nd semester", "https://kaijumilwaukee.github.io/MED-Master-Reviewers-2nd-Sem/"),
  subjects=["MED20", "MIC20", "PATHO20", "PED20", "PFCM21", "PHARM20", "PPR21", "SURG20"]),
}
NAMES = {"CE20": "Clinical Epidemiology", "MED20": "Medicine", "MIC20": "Microbiology", "PAR20": "Parasitology",
 "PATHO20": "Pathology", "PED20": "Pediatrics", "PHARM20": "Pharmacology", "PPR22": "Professional Practice",
 "PPR21": "Professional Practice", "PSYC20": "Psychiatry", "RAD20": "Radiology", "SURG20": "Surgery", "PFCM21": "Preventive and Family Medicine"}
COLORS = {"CE20": "#A1660F", "MED20": "#1F5FD6", "MIC20": "#7A2FD0", "PAR20": "#4E8A1E", "PATHO20": "#C2410C",
 "PED20": "#D6264F", "PHARM20": "#A62FB8", "PPR22": "#B8611A", "PPR21": "#B8611A", "PSYC20": "#6B3FD6",
 "RAD20": "#11689A", "SURG20": "#0E7C6B", "PFCM21": "#2E7D5B"}
ICONS = {  # simple line glyphs, stroke = currentColor
 "CE20": '<path d="M6 30V20M13 30V14M20 30V18"/><path d="M24 22l6-8 6 4 6-10"/>',
 "MED20": '<path d="M4 20h8l3-7 4 14 3-7h6"/><path d="M38 14a4 4 0 0 0-7-2 4 4 0 0 0-7 2c0 5 7 9 7 9s7-4 7-9z"/>',
 "MIC20": '<circle cx="14" cy="18" r="5"/><circle cx="28" cy="12" r="4"/><circle cx="30" cy="26" r="5"/>',
 "PAR20": '<path d="M4 26c6-10 10 4 16-6s10 2 14-8"/><ellipse cx="38" cy="26" rx="4" ry="2.5"/>',
 "PATHO20": '<circle cx="12" cy="20" r="6"/><circle cx="12" cy="20" r="1.5"/><circle cx="25" cy="12" r="5"/><circle cx="25" cy="12" r="1.2"/><circle cx="31" cy="26" r="5"/><circle cx="31" cy="26" r="1.2"/>',
 "PED20": '<rect x="6" y="16" width="10" height="10" rx="2"/><rect x="19" y="19" width="8" height="8" rx="2"/><path d="M34 8l1.5 3.5L39 12l-2.7 2.3.8 3.7-3.1-2-3.1 2 .8-3.7L29 12l3.5-.5z"/>',
 "PHARM20": '<rect x="5" y="14" width="22" height="10" rx="5" transform="rotate(-25 16 19)"/><circle cx="34" cy="24" r="5"/>',
 "PPR22": '<rect x="10" y="6" width="22" height="28" rx="2"/><path d="M14 14l2 2 4-4M23 14h6M14 24l2 2 4-4M23 24h6"/>',
 "PPR21": '<rect x="10" y="6" width="22" height="28" rx="2"/><path d="M14 14l2 2 4-4M23 14h6M14 24l2 2 4-4M23 24h6"/>',
 "PSYC20": '<circle cx="8" cy="26" r="2.5"/><circle cx="18" cy="10" r="2.5"/><circle cx="30" cy="16" r="2.5"/><circle cx="36" cy="30" r="2.5"/><path d="M8 26l10-16 12 6 6 14M8 26l22-10"/>',
 "RAD20": '<rect x="8" y="5" width="26" height="30" rx="3"/><path d="M21 9v22M15 14c3 2 9 2 12 0M14 20c4 2 10 2 14 0M15 26c3 2 9 2 12 0"/>',
 "SURG20": '<path d="M6 34L30 10l4 4L10 38z"/><path d="M30 10l6-6"/>',
 "PFCM21": '<path d="M20 34s-12-7-12-16a7 7 0 0 1 12-4 7 7 0 0 1 12 4c0 9-12 16-12 16z"/>',
}
PERIODS = ["prelims", "midterms", "finals"]

def scan():
    sem = None; subjects = {}
    for f in sorted(glob.glob("*-[12]S-*.html")):
        m = re.match(r"([A-Z]+\d+)-([12])S-(\w+)\.html$", f)
        if not m: continue
        code, s, period = m.group(1), int(m.group(2)), m.group(3).lower()
        sem = sem or s
        txt = open(f, encoding="utf-8", errors="ignore").read()
        meta = re.search(r"__REVIEWER_META = (\{.*?\});", txt)
        meta = json.loads(meta.group(1)) if meta else {}
        mods = []
        for sm in re.finditer(r'<script data-reviewer-file="[^"]+">(.*?)</script>', txt, re.S):
            js = sm.group(1)
            mid = re.search(r'["\']?id["\']?\s*:\s*"(m[\w.]+|c[\w.]+)"', js)
            sh = re.search(r'["\']?short["\']?\s*:\s*"([^"]+)"', js)
            if not (mid and sh): continue
            tag, _, title = sh.group(1).partition(" · ")
            mods.append({"id": mid.group(1), "tag": tag if title else mid.group(1).upper(), "title": title or tag})
        def key(x):
            n = re.findall(r"[\d.]+", x["tag"]) or ["999"]
            return [float(p) if p else 0 for p in n[0].split(".")]
        try: mods.sort(key=key)
        except Exception: pass
        subjects.setdefault(code, {})[period] = {"file": f, "mods": mods, "name": meta.get("name")}
    return sem or 2, subjects

def build():
    sem, found = scan()
    conf = SEM[sem]
    codes = sorted(set(conf["subjects"]) | set(found))
    data = []
    for c in codes:
        per = found.get(c, {})
        name = next((p["name"] for p in per.values() if p.get("name")), None) or NAMES.get(c, c)
        data.append({"code": c, "short": re.sub(r"\d+$", "", c), "name": name, "color": COLORS.get(c, "#555"),
                     "icon": ICONS.get(c, '<circle cx="20" cy="20" r="10"/>'),
                     "periods": {p: per[p] for p in per}})
    page = TEMPLATE.replace("__DATA__", json.dumps(data, ensure_ascii=False)) \
        .replace("__SEM__", str(sem)).replace("__SEMLABEL__", conf["label"]) \
        .replace("__OTHERLABEL__", conf["other"][0]).replace("__OTHERURL__", conf["other"][1])
    open("index.html", "w", encoding="utf-8").write(page)
    n = sum(len(p["mods"]) for s in data for p in s["periods"].values())
    print("index.html written:", len(data), "subjects,", n, "modules")

TEMPLATE = r"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="Reviewers">
<title>Med Reviewers · __SEMLABEL__</title>
<style>
:root{--f:system-ui,-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;--mono:ui-monospace,'SF Mono',Menlo,monospace;
--bg:#FFFFFF;--side:#F6F6F4;--ink:#1B1A1E;--soft:#4A4752;--mute:#8A8792;--line:#E7E6E3;--chip:#FFFFFF;--row:#F4F4F2}
@media(prefers-color-scheme:dark){:root{--bg:#141417;--side:#1B1B1F;--ink:#ECEAF2;--soft:#C9C6D2;--mute:#8F8C99;--line:#2C2C33;--chip:#26262C;--row:#1E1E23}}
*{box-sizing:border-box}html,body{margin:0;height:100%}body{font-family:var(--f);background:var(--bg);color:var(--ink);-webkit-font-smoothing:antialiased}
a{color:inherit;text-decoration:none}button{font:inherit;color:inherit;background:none;border:0;cursor:pointer}
.app{display:flex;min-height:100vh}
aside{width:264px;flex:none;background:var(--side);border-right:1px solid var(--line);padding:22px 14px;display:flex;flex-direction:column;position:sticky;top:0;height:100vh;overflow:auto}
.brand{display:flex;align-items:center;gap:12px;padding:0 8px 18px;font-weight:800;font-size:1.2rem;letter-spacing:-.02em}
.logo{width:34px;height:34px;border-radius:9px;background:var(--ink);color:var(--bg);display:grid;place-items:center;font-weight:800}
.terms{display:flex;background:color-mix(in srgb,var(--ink) 6%,transparent);border-radius:12px;padding:4px;margin:0 4px 20px}
.terms button{flex:1;padding:8px 0;border-radius:9px;font-weight:600;font-size:.88rem;color:var(--mute)}
.terms button.on{background:var(--chip);color:var(--ink);box-shadow:0 1px 3px rgba(0,0,0,.08)}
.lab{font-size:.8rem;font-weight:600;color:var(--mute);padding:0 12px 8px}
.sub{display:flex;align-items:center;gap:12px;padding:10px 12px;border-radius:12px;font-weight:600;font-size:.95rem}
.sub:hover{background:color-mix(in srgb,var(--ink) 5%,transparent)}
.sub.on{background:color-mix(in srgb,var(--c) 14%,transparent);color:var(--c)}
.dot{width:10px;height:10px;border-radius:50%;background:var(--c);box-shadow:0 0 0 3px color-mix(in srgb,var(--c) 20%,transparent)}
.cnt{margin-left:auto;min-width:24px;height:24px;border-radius:12px;background:var(--chip);display:grid;place-items:center;font-size:.78rem;color:var(--soft);font-weight:600}
.foot{margin-top:auto;padding:16px 12px 0;font-size:.82rem;color:var(--mute);line-height:1.7}.foot a{color:var(--soft);text-decoration:underline}
main{flex:1;min-width:0}
.top{position:sticky;top:0;z-index:5;display:flex;align-items:center;gap:12px;padding:12px 24px;background:color-mix(in srgb,var(--bg) 88%,transparent);backdrop-filter:blur(12px);border-bottom:1px solid var(--line)}
.ib{width:40px;height:40px;border:1px solid var(--line);border-radius:12px;display:grid;place-items:center;background:var(--chip)}
.crumb{font-weight:600;color:var(--mute)}.crumb b{color:var(--ink);font-weight:600}
.search{margin-left:auto;display:flex;align-items:center;gap:8px;border:1px solid var(--line);border-radius:12px;padding:0 12px;height:40px;background:var(--chip);width:min(320px,45vw)}
.search input{border:0;outline:0;background:none;font:inherit;color:var(--ink);width:100%}
.hero{position:relative;overflow:hidden;color:#fff;padding:56px 7vw 52px;background:linear-gradient(110deg,var(--h1),var(--h2))}
.hero .k{font-family:var(--mono);letter-spacing:.2em;font-size:.8rem;opacity:.75;text-transform:uppercase}
.hero h1{margin:10px 0 12px;font-size:clamp(2rem,5vw,3.4rem);letter-spacing:-.03em;line-height:1.05}
.hero p{margin:0;max-width:640px;font-size:1.05rem;opacity:.88;line-height:1.5}
.hero svg{position:absolute;right:5vw;top:50%;transform:translateY(-50%);width:180px;height:180px;opacity:.35;stroke:#fff;fill:none;stroke-width:1.6}
.wrap{max-width:1100px;margin:0 auto;padding:28px 24px 64px}
.note{font-weight:600;color:var(--soft);margin:4px 0 16px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(220px,44vw),1fr));gap:16px}
.card{position:relative;border-radius:18px;padding:20px;min-height:150px;background:color-mix(in srgb,var(--c) 10%,var(--bg));border:1px solid color-mix(in srgb,var(--c) 22%,transparent);display:flex;flex-direction:column;transition:transform .15s}
.card:hover{transform:translateY(-2px)}
.card h3{margin:0;color:var(--c);font-size:1.45rem;letter-spacing:-.02em}
.card .nm{color:var(--soft);font-size:.85rem;margin-top:2px}
.card .mc{margin-top:auto;font-weight:600;color:var(--soft)}.card .mc b{color:var(--ink)}
.card svg{position:absolute;right:16px;bottom:14px;width:74px;height:56px;stroke:var(--c);fill:none;stroke-width:2;opacity:.8}
.card.empty{opacity:.55}
.mod{display:flex;align-items:center;gap:16px;padding:14px 16px;border-radius:16px;background:var(--row);border:1px solid var(--line);margin-bottom:12px}
.mod:hover{border-color:color-mix(in srgb,var(--c) 45%,transparent)}
.num{min-width:52px;height:52px;padding:0 8px;border-radius:13px;background:var(--c);color:#fff;display:grid;place-items:center;font-weight:800;font-size:1.05rem}
.mt{font-weight:700;font-size:1.05rem;letter-spacing:-.01em}.ms{color:var(--mute);font-size:.86rem;margin-top:3px}
.chev{margin-left:auto;color:var(--c);font-size:1.4rem}
.blank{color:var(--mute);padding:20px 4px}
.res .rs{font-size:.78rem;font-weight:700;color:var(--c);letter-spacing:.06em}
@media(max-width:820px){aside{position:fixed;z-index:20;left:0;top:0;transform:translateX(-100%);transition:transform .2s;box-shadow:0 0 40px rgba(0,0,0,.25)}
 body.nav aside{transform:none}.scrim{display:none}body.nav .scrim{display:block;position:fixed;inset:0;z-index:15;background:rgba(0,0,0,.3)}
 .top{padding:10px 14px}.hero{padding:40px 22px}.hero svg{width:110px;height:110px;opacity:.25}.search{width:auto;flex:1}.crumb{display:none}}
@media(min-width:821px){.navbtn{display:none}}
</style></head><body>
<div class="app"><aside id="side"></aside><div class="scrim" onclick="document.body.classList.remove('nav')"></div>
<main><div class="top"><button class="ib navbtn" onclick="document.body.classList.toggle('nav')" aria-label="Menu"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="4" width="18" height="16" rx="3"/><path d="M9 4v16"/></svg></button>
<div class="crumb" id="crumb"></div><label class="search"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg><input id="q" placeholder="Search modules" autocomplete="off"></label></div>
<div id="view"></div></main></div>
<script>
var DATA=__DATA__, SEM=__SEM__, P=["prelims","midterms","finals"];
function cap(s){return s.charAt(0).toUpperCase()+s.slice(1)}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function route(){var h=location.hash.replace(/^#\/?/,"").split("/");var t=P.indexOf(h[0])>=0?h[0]:(localStorage.getItem("hub:term")||"prelims");return {term:t,sub:h[1]||""}}
function mods(s,t){return (s.periods[t]&&s.periods[t].mods)||[]}
function svg(i,vb){return '<svg viewBox="'+(vb||"0 0 44 40")+'">'+i+'</svg>'}
function openMod(s,t,m){try{localStorage.setItem("reviewer:"+(SEM==1?"1s-":"")+t+"-"+s.code.toLowerCase()+":lastmod",m)}catch(e){}location.href=s.periods[t].file}
function side(r){var h='<div class="brand"><span class="logo">R</span>Med Reviewers</div><div class="terms">'+P.map(function(t){return '<button class="'+(t==r.term?"on":"")+'" onclick="go(\''+t+'\')">'+cap(t)+'</button>'}).join("")+'</div><div class="lab">Subjects</div>';
 DATA.forEach(function(s){h+='<a class="sub'+(s.code==r.sub?" on":"")+'" style="--c:'+s.color+'" href="#'+r.term+'/'+s.code+'"><span class="dot"></span>'+esc(s.short)+'<span class="cnt">'+mods(s,r.term).length+'</span></a>'});
 h+='<div class="foot">__SEMLABEL__<br><a href="__OTHERURL__">Go to __OTHERLABEL__</a></div>';document.getElementById("side").innerHTML=h}
function go(t){localStorage.setItem("hub:term",t);var r=route();location.hash=t+(r.sub?"/"+r.sub:"")}
function home(r){var n=0;DATA.forEach(function(s){n+=mods(s,r.term).length});
 var h='<section class="hero" style="--h1:#121216;--h2:#3a3a44"><div class="k">'+cap(r.term)+'</div><h1>Med Reviewers</h1><p>Study view, quiz, matching and cram sheet for every module. Pick a subject to begin.</p></section><div class="wrap"><div class="note">'+n+' module'+(n==1?"":"s")+' this term</div><div class="grid">';
 DATA.forEach(function(s){var k=mods(s,r.term).length;h+='<a class="card'+(k?"":" empty")+'" style="--c:'+s.color+'" href="#'+r.term+'/'+s.code+'"><h3>'+esc(s.short)+'</h3><div class="nm">'+esc(s.name)+'</div><div class="mc"><b>'+k+'</b> module'+(k==1?"":"s")+'</div>'+svg(s.icon)+'</a>'});
 document.getElementById("view").innerHTML=h+'</div></div>';document.getElementById("crumb").innerHTML='<b>'+cap(r.term)+'</b> · all subjects'}
function subject(r,s){var L=mods(s,r.term);
 var h='<section class="hero" style="--h1:color-mix(in srgb,'+s.color+' 70%,#120a0a);--h2:color-mix(in srgb,'+s.color+' 45%,#5a4a4a)"><div class="k">'+cap(r.term)+'</div><h1>'+esc(s.short)+'</h1><p>'+esc(s.name)+(L.length?' · '+L.length+' module'+(L.length==1?"":"s")+'. Choose one below.':' · No modules yet this term.')+'</p>'+svg(s.icon)+'</section><div class="wrap" style="--c:'+s.color+'">';
 if(!L.length)h+='<div class="blank">Nothing here yet. New modules appear automatically once they are pushed.</div>';
 L.forEach(function(m,i){h+='<a class="mod" href="#" onclick="openMod(DATA['+DATA.indexOf(s)+'],\''+r.term+'\',\''+m.id+'\');return false"><span class="num">'+esc(m.tag)+'</span><div><div class="mt">'+esc(m.title)+'</div><div class="ms">Study view · Quiz · Matching · Cram sheet</div></div><span class="chev">›</span></a>'});
 document.getElementById("view").innerHTML=h+'</div>';document.getElementById("crumb").innerHTML='<b>'+esc(s.short)+'</b> · '+cap(r.term)}
function search(q){q=q.toLowerCase();var r=route(),h='<div class="wrap res"><div class="note">Results for “'+esc(q)+'”</div>',n=0;
 DATA.forEach(function(s,si){P.forEach(function(t){mods(s,t).forEach(function(m){if((s.short+" "+s.name+" "+m.tag+" "+m.title).toLowerCase().indexOf(q)<0)return;n++;
  h+='<a class="mod" style="--c:'+s.color+'" href="#" onclick="openMod(DATA['+si+'],\''+t+'\',\''+m.id+'\');return false"><span class="num">'+esc(m.tag)+'</span><div><div class="rs">'+esc(s.short)+' · '+cap(t)+'</div><div class="mt">'+esc(m.title)+'</div></div><span class="chev">›</span></a>'})})});
 document.getElementById("view").innerHTML=h+(n?"":'<div class="blank">No module matches.</div>')+'</div>'}
function render(){var r=route();localStorage.setItem("hub:term",r.term);side(r);document.body.classList.remove("nav");var q=document.getElementById("q").value.trim();if(q)return search(q);
 var s=DATA.filter(function(x){return x.code==r.sub})[0];s?subject(r,s):home(r);window.scrollTo(0,0)}
document.getElementById("q").addEventListener("input",render);window.addEventListener("hashchange",render);render();
</script></body></html>"""

if __name__ == "__main__":
    build()

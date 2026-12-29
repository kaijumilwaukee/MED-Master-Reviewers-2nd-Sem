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
COLORS = {"PATHO20": "#0F52BA", "PHARM20": "#5D3FD3", "MED20": "#C41E3A", "SURG20": "#B03A7A", "MIC20": "#EC6530",
 "PED20": "#008B8B", "CE20": "#9A8700", "PSYC20": "#4655C8", "PAR20": "#8B5A2B", "RAD20": "#454A52", "PPR22": "#4E8A1E",
 "PPR21": "#4E8A1E", "PFCM21": "#2E7D5B"}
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
# Subject order everywhere on the hub (sidebar, cards, chips). Codes not listed go last, A to Z.
ORDER = ["PATHO", "PHARM", "MED", "SURG", "PED", "MIC", "PAR", "CE", "PSYC", "RAD", "PPR", "PFCM"]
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
            secs = []
            for sid, st in re.findall(r'\{\s*["\']?id["\']?\s*:\s*"(' + re.escape(mid.group(1)) + r'-[\w.-]+)"\s*,\s*["\']?title["\']?\s*:\s*"((?:[^"\\]|\\.)*)"', js):
                try: st = json.loads('"' + st + '"')
                except Exception: pass
                st = re.sub(r"\{[A-Z]{2}\}|\*\*|__|==|`", "", st).strip()
                if re.search(r"final review", st, re.I) or sid.endswith("-summary") or any(x[0] == sid for x in secs): continue
                secs.append([sid, st])
            core = [x for x in secs if re.match(re.escape(mid.group(1)) + r"-s\d+$", x[0])]
            secs = core or [x for x in secs if not re.search(r"match|quiz", x[0])]
            mods.append({"id": mid.group(1), "tag": tag if title else mid.group(1).upper(), "title": title or tag, "secs": secs})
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
    def rank(c):
        k = re.sub(r"\d+$", "", c)
        return (ORDER.index(k) if k in ORDER else len(ORDER), c)
    codes = sorted(set(conf["subjects"]) | set(found), key=rank)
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
<title>MED YL2 Master Reviewers · __SEMLABEL__</title>
<meta name="theme-color" content="#F2F2F7" media="(prefers-color-scheme: light)"><meta name="theme-color" content="#121215" media="(prefers-color-scheme: dark)">
<style>
@font-face{font-family:Archivo;font-style:normal;font-weight:100 900;font-stretch:62% 125%;font-display:swap;src:url(https://fonts.gstatic.com/s/archivo/v19/k3k8o8UDI-1M0wlSV9XAw6lQkqWY8Q82sLydOxI.woff2) format('woff2')}
:root{--f:system-ui,-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,'Helvetica Neue',sans-serif;--mono:ui-monospace,'SF Mono',Menlo,Consolas,monospace;--disp:Archivo,var(--f);
--bg:#F2F2F7;--side:#ECECF1;--ink:#1B1A1E;--soft:#3D3A44;--mute:#8A8792;--line:#E5E5EA;--chip:#FFFFFF;--glass:rgba(242,242,247,.72)}
@media(prefers-color-scheme:dark){:root{--bg:#121215;--side:#18181C;--ink:#ECEAF2;--soft:#D2CEDC;--mute:#8F8C99;--line:#2C2C33;--chip:#1F1F24;--glass:rgba(18,18,21,.72)}}
[style*="--c"]{--paper:color-mix(in srgb,var(--c) 1%,#FFFFFF);--solid:color-mix(in srgb,var(--c) 92%,#14101C);--dk:color-mix(in srgb,var(--c) 86%,#14101C);--lt:color-mix(in srgb,var(--c) 10%,var(--paper));--cl:var(--line)}
@media(prefers-color-scheme:dark){[style*="--c"]{--paper:color-mix(in srgb,var(--c) 7%,#1F1F24);--solid:color-mix(in srgb,var(--c) 84%,#05060A);--dk:color-mix(in srgb,var(--c) 62%,#FFFFFF);--lt:color-mix(in srgb,var(--c) 14%,var(--paper));--cl:color-mix(in srgb,var(--c) 20%,#3A3A42)}}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}html,body{margin:0;min-height:100%}html{background:var(--bg)}body{font-family:var(--f);background:var(--bg);color:var(--ink);-webkit-font-smoothing:antialiased}
a{color:inherit;text-decoration:none}button{font:inherit;color:inherit;background:none;border:0;cursor:pointer}
.app{display:flex;min-height:100vh}
aside{width:256px;flex:none;background:var(--side);border-right:.5px solid color-mix(in srgb,var(--ink) 13%,transparent);padding:calc(18px + env(safe-area-inset-top)) 12px 18px;display:flex;flex-direction:column;position:sticky;top:0;height:100vh;overflow:auto}
.brand{display:flex;align-items:center;gap:11px;padding:0 8px 18px;font:700 1rem var(--disp);font-stretch:112%;letter-spacing:-.01em}
.logo{width:34px;height:34px;border-radius:10px;background:linear-gradient(135deg,#5D3FD3,#0F52BA);color:#fff;display:grid;place-items:center;font:700 .72rem var(--mono);flex:none}
.terms{display:flex;background:color-mix(in srgb,var(--ink) 8%,transparent);border-radius:11px;padding:3px;margin:0 4px 20px}
.terms button{flex:1;padding:6px 0;border-radius:8px;font-weight:600;font-size:.82rem;color:var(--soft)}
.terms button.on{background:var(--bg);color:var(--ink);box-shadow:0 1px 2px rgba(0,0,0,.12)}
.lab{font:700 .62rem var(--mono);letter-spacing:.14em;text-transform:uppercase;color:var(--mute);padding:0 12px 8px}
.sub{display:flex;align-items:center;gap:11px;padding:9px 12px;border-radius:11px;font:650 .9rem var(--disp);font-stretch:92%}
.sub:hover{background:color-mix(in srgb,var(--ink) 5%,transparent)}
.sub.on{background:var(--lt);color:var(--dk)}
.dot{width:10px;height:10px;border-radius:50%;background:var(--c)}
.cnt{margin-left:auto;font:700 .62rem var(--mono);color:var(--dk);background:var(--lt);border:1px solid color-mix(in srgb,var(--c) 30%,transparent);border-radius:99px;padding:2px 8px}
.foot{margin-top:auto;padding:16px 12px 0;font:600 .6rem var(--mono);letter-spacing:.12em;text-transform:uppercase;color:var(--mute);line-height:2}.foot a{color:var(--soft);text-decoration:underline}
main{flex:1;min-width:0}
.top{position:sticky;top:0;z-index:5;display:flex;align-items:center;gap:12px;padding:calc(10px + env(safe-area-inset-top)) 24px 10px;background:var(--glass);backdrop-filter:blur(26px) saturate(180%);-webkit-backdrop-filter:blur(26px) saturate(180%);border-bottom:.5px solid color-mix(in srgb,var(--ink) 13%,transparent)}
.ib{width:36px;height:36px;border-radius:10px;display:grid;place-items:center;background:color-mix(in srgb,var(--ink) 7%,transparent)}
.crumb{font:700 .66rem var(--mono);letter-spacing:.14em;text-transform:uppercase;color:var(--mute)}.crumb b{color:var(--ink)}
.search{margin-left:auto;display:flex;align-items:center;gap:8px;border-radius:10px;padding:0 12px;height:36px;background:color-mix(in srgb,var(--ink) 7%,transparent);width:min(260px,45vw);color:var(--mute)}
.search:focus-within{box-shadow:0 0 0 2px color-mix(in srgb,#5D3FD3 55%,transparent)}
.search input{border:0;outline:0;background:none;font:500 .85rem var(--f);color:var(--ink);width:100%}
.wrap{max-width:1040px;margin:0 auto;padding:30px 24px calc(60px + env(safe-area-inset-bottom))}
.hero{margin:6px 0 30px}
.eyebrow{font:700 .66rem var(--mono);letter-spacing:.14em;text-transform:uppercase;color:var(--mute)}
h1{margin:8px 0 14px;line-height:.8}
h1 .big{display:block;font:900 clamp(4.5rem,15vw,9rem) var(--disp);font-stretch:125%;letter-spacing:-.06em}
h1 .sm{display:block;font:500 clamp(1.3rem,3.6vw,1.9rem) var(--disp);font-stretch:75%;color:var(--soft);margin-top:-2px;line-height:1}
.lede{color:var(--soft);max-width:52ch;line-height:1.5;margin:0;font-size:.98rem}
.tally{margin:14px 0 0;color:var(--soft);font-size:.95rem}.tally b{font:800 1.5rem var(--disp);color:var(--ink);margin-right:3px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:14px}
.card{background:var(--paper);border:1px solid var(--cl);border-radius:18px;overflow:hidden;transition:transform .15s;display:block}
@media(hover:hover){.card:hover{transform:translateY(-2px)}}
.card.empty{opacity:.6}
.band{display:flex;gap:14px;align-items:center;padding:16px;color:#fff;background:linear-gradient(100deg,color-mix(in srgb,var(--c) 88%,#000) 0%,color-mix(in srgb,var(--c) 54%,#140a1c) 100%)}
.book{flex:none;width:58px;height:74px;border-radius:9px;background:linear-gradient(180deg,rgba(255,255,255,.16),transparent 45%,rgba(0,0,0,.22)),linear-gradient(165deg,color-mix(in srgb,var(--c) 75%,#fff) 0%,var(--c) 48%,color-mix(in srgb,var(--c) 62%,#000) 100%);box-shadow:5px 5px 0 -1px rgba(0,0,0,.28),0 8px 18px -8px rgba(0,0,0,.6);display:flex;flex-direction:column;justify-content:space-between;padding:6px}
.book i{align-self:flex-start;height:16px;padding:0 5px;border-radius:99px;background:#fff;color:var(--c);font:800 .46rem var(--mono);display:grid;place-items:center;font-style:normal}
.book b{font:800 1.5rem var(--mono);line-height:1;color:#fff}
.bt{min-width:0;flex:1}
.code{font:700 .62rem var(--f);letter-spacing:.14em;color:rgba(255,255,255,.82);text-transform:uppercase}
.band h2,.band h1{margin:3px 0 8px;color:#fff;font-size:1.25rem;letter-spacing:-.02em;font-weight:750;line-height:1.15}
.pill{display:inline-block;font:600 .68rem var(--f);color:#fff;background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.28);border-radius:99px;padding:3px 10px}
.cf{padding:12px 16px;font:600 .6rem var(--mono);letter-spacing:.08em;text-transform:uppercase;color:var(--dk);display:flex;justify-content:space-between}
.shead{border-radius:18px;overflow:hidden;margin:4px 0 22px}.shead .band{padding:22px 20px}.shead .book{width:70px;height:90px}.shead h1{font-size:clamp(1.5rem,4vw,2.1rem)}
.mod{display:flex;align-items:center;gap:14px;padding:12px 14px;border-radius:16px;background:var(--paper);border:1px solid var(--cl);margin-bottom:10px;transition:transform .12s}
@media(hover:hover){.mod:hover{border-color:color-mix(in srgb,var(--c) 45%,transparent)}}.mod:active{transform:scale(.985)}
.num{min-width:50px;height:50px;padding:0 8px;border-radius:12px;background:var(--solid);color:#fff;display:grid;place-items:center;font:700 .9rem var(--mono);box-shadow:0 6px 18px -10px var(--c)}
.mt{font-weight:700;font-size:1rem;letter-spacing:-.01em}.ms{color:var(--mute);font:600 .6rem var(--mono);letter-spacing:.06em;text-transform:uppercase;margin-top:4px}
.chev{margin-left:auto;color:var(--dk);font-size:1.4rem}
.blank{color:var(--mute);text-align:center;padding:40px 0;font-size:.9rem}
.note{font:700 .66rem var(--mono);letter-spacing:.14em;text-transform:uppercase;color:var(--mute);margin:0 2px 12px}
.res .rs{font:700 .6rem var(--mono);color:var(--dk);letter-spacing:.1em;text-transform:uppercase}
@media(max-width:820px){aside{position:fixed;z-index:20;left:0;top:0;transform:translateX(-100%);transition:transform .2s;box-shadow:0 0 40px rgba(0,0,0,.25)}
 body.nav aside{transform:none}.scrim{display:none}body.nav .scrim{display:block;position:fixed;inset:0;z-index:15;background:rgba(0,0,0,.3)}
 .top{padding-left:14px;padding-right:14px}.wrap{padding:22px 16px 60px}.search{width:auto;flex:1}.crumb{display:none}}
@media(min-width:821px){.navbtn{display:none}}
@media(prefers-reduced-motion:reduce){*{transition:none!important}}

h1 .big{font-size:clamp(3.6rem,10vw,6rem)!important}
.hero{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,360px);gap:28px;align-items:end;margin:0 0 26px}
.cont{display:none;align-items:center;gap:14px;padding:14px 16px;border-radius:16px;color:#fff;background:linear-gradient(110deg,color-mix(in srgb,var(--c) 88%,#000),color-mix(in srgb,var(--c) 54%,#140a1c));box-shadow:0 10px 30px -16px var(--c)}
.cont.show{display:flex}.cont:active{transform:scale(.985)}
.cont .ck{font:700 .58rem var(--mono);letter-spacing:.14em;text-transform:uppercase;opacity:.8}.cont .ct{font-weight:700;font-size:.98rem;line-height:1.25;margin-top:2px}.cont .ca{margin-left:auto;font-size:1.3rem}
.tubes{display:flex;gap:5px;margin-left:auto;align-self:flex-start}
.tube{width:11px;height:22px;border-radius:2px 2px 6px 6px;border:1.5px solid rgba(255,255,255,.45);border-top:5px solid rgba(255,255,255,.45)}
.tube.on{background:linear-gradient(transparent 40%,rgba(255,255,255,.75) 40%);border-color:#fff}
.mlist{padding:6px 8px 8px}
.mrow{display:flex;gap:10px;align-items:baseline;padding:7px 8px;border-radius:9px;font-size:.86rem;color:var(--ink)}
.mrow:hover{background:var(--lt)}
.mrow b{font:700 .66rem var(--mono);color:var(--dk);min-width:34px}
.mrow span{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.more{display:block;padding:4px 16px 10px;font:600 .6rem var(--mono);letter-spacing:.08em;text-transform:uppercase;color:var(--dk)}
.soon{margin-top:26px}.chips{display:flex;flex-wrap:wrap;gap:8px}
.chip{display:inline-flex;align-items:center;gap:8px;padding:7px 12px;border-radius:99px;background:var(--paper);border:1px solid var(--cl);font:650 .82rem var(--disp);font-stretch:92%;color:var(--soft)}
.chip i{width:8px;height:8px;border-radius:50%;background:var(--c)}
.mterms{display:none}
.shead .band{position:relative}.shead .tubes{position:absolute;right:20px;top:20px}
.shead .sub2{color:rgba(255,255,255,.82);font-size:.85rem;margin-top:8px}
.mlist2{background:var(--paper);border:1px solid var(--cl);border-radius:18px;overflow:hidden}
.mgrp{font:700 .6rem var(--mono);letter-spacing:.14em;text-transform:uppercase;color:var(--mute);padding:14px 18px 4px}
.mr{display:flex;align-items:center;gap:14px;padding:13px 18px;border-top:1px solid var(--cl);transition:background .12s}
.mlist2>.mr:first-child,.mgrp+.mr{border-top:0}
@media(hover:hover){.mr:hover{background:var(--lt)}}
.mr .tg{min-width:46px;font:700 .82rem var(--mono);color:var(--dk)}
.mr.sub .tg{padding-left:12px}
.mr .tt{font-weight:650;font-size:.98rem;letter-spacing:-.01em}
.mr .chev{margin-left:auto;color:var(--dk);font-size:1.3rem;opacity:.6}
.mr.last{background:var(--lt)}.mr.last .tg{color:#fff;background:var(--solid);border-radius:9px;padding:6px 8px;min-width:auto}
.badge{white-space:nowrap;display:inline-block;font:700 .56rem var(--mono);letter-spacing:.1em;text-transform:uppercase;color:var(--dk);border:1px solid color-mix(in srgb,var(--c) 40%,transparent);border-radius:99px;padding:2px 7px;margin-left:10px;vertical-align:2px}

@media(max-width:820px){.hero{grid-template-columns:1fr;gap:16px}.mterms{display:flex;margin:0 0 18px}}
/* progress, review queue, topic search */
.mrow{align-items:center}
.pg{margin-left:auto;flex:none;display:flex;align-items:center;gap:7px;font:700 .58rem var(--mono);color:var(--mute);letter-spacing:.04em;padding-left:8px}
.ring{width:18px;height:18px;border-radius:50%;background:conic-gradient(var(--c) calc(var(--p)*1%),color-mix(in srgb,var(--c) 16%,transparent) 0);-webkit-mask:radial-gradient(circle,transparent 5.5px,#000 6px);mask:radial-gradient(circle,transparent 5.5px,#000 6px)}
.ring.done{background:var(--c);-webkit-mask:none;mask:none;display:grid;place-items:center;color:#fff;font-size:.6rem;font-style:normal}
.cbar{display:flex;align-items:center;gap:10px;padding:2px 16px 12px;font:700 .58rem var(--mono);letter-spacing:.08em;text-transform:uppercase;color:var(--dk)}
.tr{height:5px;border-radius:99px;background:color-mix(in srgb,var(--c) 14%,transparent);overflow:hidden}.tr i{display:block;height:100%;background:var(--c);border-radius:99px}
.cbar .tr{flex:1}
.side2{display:flex;flex-direction:column;gap:10px;min-width:0}
.miss{display:block;padding:14px 16px;border-radius:16px;background:var(--chip);border:1px solid var(--line)}
.miss .mk{font:700 .58rem var(--mono);letter-spacing:.14em;text-transform:uppercase;color:var(--mute)}
.miss .mt2{font-weight:750;font-size:1rem;margin:3px 0 10px}.miss .mt2 b{font:800 1.35rem var(--disp);margin-right:4px}
.miss .mc{display:flex;flex-wrap:wrap;gap:6px}
.miss .mc a{display:inline-flex;align-items:center;gap:6px;padding:5px 10px;border-radius:99px;background:var(--lt);color:var(--dk);border:1px solid color-mix(in srgb,var(--c) 30%,transparent);font:700 .7rem var(--mono)}
.miss .mc a i{width:7px;height:7px;border-radius:50%;background:var(--c)}
.mr .pr{margin-left:auto;display:flex;flex-direction:column;align-items:flex-end;gap:5px;min-width:150px;flex:none}
.mr .pr .tr{width:150px}
.mr .pr span{font:700 .58rem var(--mono);letter-spacing:.06em;text-transform:uppercase;color:var(--mute);white-space:nowrap}
.mr .pr span em{font-style:normal;color:var(--dk)}
.mr .pr+.chev{margin-left:14px}
.res .sec .num{font-size:.7rem}
@media(max-width:820px){.mr .pr{min-width:84px}.mr .pr .tr{width:84px}.mr .pr span{font-size:.52rem}}
</style></head><body>
<div class="app"><aside id="side"></aside><div class="scrim" onclick="document.body.classList.remove('nav')"></div>
<main><div class="top"><button class="ib navbtn" onclick="document.body.classList.toggle('nav')" aria-label="Menu"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="4" width="18" height="16" rx="3"/><path d="M9 4v16"/></svg></button>
<div class="crumb" id="crumb"></div><label class="search"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg><input id="q" placeholder="Search modules and topics" autocomplete="off"></label></div>
<div id="view"></div></main></div>
<script>
var DATA=__DATA__, SEM=__SEM__, P=["prelims","midterms","finals"];
function cap(s){return s.charAt(0).toUpperCase()+s.slice(1)}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function route(){var h=location.hash.replace(/^#\/?/,"").split("/");var t=P.indexOf(h[0])>=0?h[0]:(localStorage.getItem("hub:term")||"prelims");return {term:t,sub:h[1]||""}}
function mods(s,t){return (s.periods[t]&&s.periods[t].mods)||[]}
function svg(i,vb){return '<svg viewBox="'+(vb||"0 0 44 40")+'">'+i+'</svg>'}
function pk(s,t){return "reviewer:"+(SEM==1?"1s-":"")+t+"-"+s.code.toLowerCase()+":"}
function jget(k){try{return JSON.parse(localStorage.getItem(k)||"null")}catch(e){return null}}
function prog(s,t,m){var H=jget(pk(s,t)+"hub"),st=H&&H.m&&H.m[m.id],sc=m.secs||[],r,n;
 if(st){r=st.r;n=st.n}else{var RS=jget(pk(s,t)+"readSecs")||{};n=sc.length;r=sc.filter(function(x){return RS[x[0]]}).length}
 var x=st&&st.x||{},miss=0;for(var k in x)miss+=x[k];
 return {r:r,n:n,p:n?Math.min(100,Math.round(100*r/n)):0,a:st?st.a:0,ok:st?st.ok:0,q:st?st.q:0,x:x,miss:miss}}
function acc(g){return g.a?Math.round(100*g.ok/g.a)+"%":""}
function ring(g){return g.p>=100?'<i class="ring done">✓</i>':'<i class="ring" style="--p:'+g.p+'"></i>'}
function openAt(s,t,m,o){try{localStorage.setItem(pk(s,t)+"open",JSON.stringify(o))}catch(e){}openMod(s,t,m)}
function review(si,t){var s=DATA[si],best=null;mods(s,t).forEach(function(m){var g=prog(s,t,m);if(g.miss&&(!best||g.miss>best.g.miss))best={m:m,g:g}});if(!best)return;
 var bk=null;for(var k in best.g.x)if(!bk||best.g.x[k]>best.g.x[bk])bk=k;openAt(s,t,best.m.id,{view:"quiz",bank:bk,filter:"incorrect"})}
function queue(r){var rows=[],tot=0;DATA.forEach(function(s,si){var n=0;mods(s,r.term).forEach(function(m){n+=prog(s,r.term,m).miss});if(n){tot+=n;rows.push('<a style="--c:'+s.color+'" href="#" title="Open the '+esc(s.short)+' module with the most misses" onclick="review('+si+',\''+r.term+'\');return false"><i></i>'+esc(s.short)+' · '+n+'</a>')}});
 return tot?'<div class="miss"><div class="mk">Review queue</div><div class="mt2"><b>'+tot+'</b>missed question'+(tot==1?"":"s")+'</div><div class="mc">'+rows.join("")+'</div></div>':""}
function openMod(s,t,m){try{localStorage.setItem("hub:last",JSON.stringify({t:t,c:s.code,m:m}));localStorage.setItem("reviewer:"+(SEM==1?"1s-":"")+t+"-"+s.code.toLowerCase()+":lastmod",m)}catch(e){}location.href=s.periods[t].file}
function side(r){var h='<div class="brand"><span class="logo">YL2</span>MED YL2 reviewers</div><div class="terms">'+P.map(function(t){return '<button class="'+(t==r.term?"on":"")+'" onclick="go(\''+t+'\')">'+cap(t)+'</button>'}).join("")+'</div><div class="lab">Subjects</div>';
 DATA.forEach(function(s){h+='<a class="sub'+(s.code==r.sub?" on":"")+'" style="--c:'+s.color+'" href="#'+r.term+'/'+s.code+'"><span class="dot"></span>'+esc(s.short)+'<span class="cnt">'+mods(s,r.term).length+'</span></a>'});
 h+='<div class="foot">__SEMLABEL__<br><a href="__OTHERURL__">Go to __OTHERLABEL__</a></div>';document.getElementById("side").innerHTML=h}
function go(t){localStorage.setItem("hub:term",t);var r=route();location.hash=t+(r.sub?"/"+r.sub:"")}
function book(s,k){var t=s.code.slice(0,5);return '<div class="book"><i>'+esc(t)+'</i><b>'+k+'</b></div>'}
function lastOpen(){var L=null;try{L=JSON.parse(localStorage.getItem("hub:last")||"null")}catch(e){}
 if(!L){for(var i=0;i<localStorage.length;i++){var k=localStorage.key(i),m=k.match(/^reviewer:(1s-)?(prelims|midterms|finals)-([a-z0-9]+):lastmod$/);if(m&&(!!m[1])==(SEM==1)){L={t:m[2],c:m[3].toUpperCase(),m:localStorage.getItem(k)};break}}}
 if(!L)return null;var s=DATA.filter(function(x){return x.code==L.c})[0];if(!s||!s.periods[L.t])return null;var md=mods(s,L.t).filter(function(x){return x.id==L.m})[0]||mods(s,L.t)[0];return md?{s:s,t:L.t,m:md}:null}
function home(r){var n=0,live=[],soon=[];DATA.forEach(function(s){var k=mods(s,r.term).length;n+=k;(k?live:soon).push(s)});
 var lo=lastOpen(),h='<div class="wrap"><div class="terms mterms">'+P.map(function(t){return '<button class="'+(t==r.term?"on":"")+'" onclick="go(\''+t+'\')">'+cap(t)+'</button>'}).join("")+'</div>';
 h+='<section class="hero"><div><div class="eyebrow">'+cap(r.term)+'</div><h1><span class="big">'+(SEM==1?"1st":"2nd")+'</span><span class="sm">semester</span></h1><p class="tally"><b>'+n+'</b> module'+(n==1?"":"s")+' across '+live.length+' of '+DATA.length+' subjects</p></div>';
 h+='<div class="side2">';if(lo)h+='<a class="cont show" style="--c:'+lo.s.color+'" href="#" onclick="openMod(DATA['+DATA.indexOf(lo.s)+'],\''+lo.t+'\',\''+lo.m.id+'\');return false"><div><div class="ck">Continue · '+esc(lo.s.code)+' · '+cap(lo.t)+'</div><div class="ct">'+esc(lo.m.tag)+' '+esc(lo.m.title)+'</div></div><span class="ca">→</span></a>';
 h+=queue(r)+'</div></section><div class="grid">';
 live.forEach(function(s){var L=mods(s,r.term),si=DATA.indexOf(s);h+='<div class="card" style="--c:'+s.color+'"><a class="band" href="#'+r.term+'/'+s.code+'">'+book(s,L.length)+'<div class="bt"><span class="code">'+esc(s.code)+' · '+cap(r.term)+'</span><h2>'+esc(s.name)+'</h2><span class="pill">'+L.length+' module'+(L.length==1?"":"s")+'</span></div><span class="tubes">'+P.map(function(t){return '<i class="tube'+(s.periods[t]?" on":"")+'" title="'+cap(t)+'"></i>'}).join("")+'</span></a><div class="mlist">';
  L.slice(0,3).forEach(function(m){h+='<a class="mrow" href="#" onclick="openMod(DATA['+si+'],\''+r.term+'\',\''+m.id+'\');return false"><b>'+esc(m.tag)+'</b><span>'+esc(m.title)+'</span>'+(function(g){return '<span class="pg">'+acc(g)+ring(g)+'</span>'})(prog(s,r.term,m))+'</a>'});
  var G=L.map(function(m){return prog(s,r.term,m)}),dn=G.filter(function(g){return g.p>=100}).length,av=Math.round(G.reduce(function(a,g){return a+g.p},0)/L.length);
  h+='</div><div class="cbar"><span>'+dn+'/'+L.length+' read</span><span class="tr"><i style="width:'+av+'%"></i></span><span>'+av+'%</span></div>'+(L.length>3?'<a class="more" href="#'+r.term+'/'+s.code+'">+'+(L.length-3)+' more →</a>':'')+'</div>'});
 h+='</div>';if(soon.length)h+='<div class="soon"><div class="note">Coming soon</div><div class="chips">'+soon.map(function(s){return '<a class="chip" style="--c:'+s.color+'" href="#'+r.term+'/'+s.code+'"><i></i>'+esc(s.short)+' · '+esc(s.name)+'</a>'}).join("")+'</div></div>';
 document.getElementById("view").innerHTML=h+'</div>';document.getElementById("crumb").innerHTML='<b>'+cap(r.term)+'</b> · all subjects'}
function subject(r,s){var L=mods(s,r.term),si=DATA.indexOf(s),lo=lastOpen(),lm=(lo&&lo.s==s&&lo.t==r.term)?lo.m.id:null;
 var h='<div class="wrap" style="--c:'+s.color+'"><div class="shead"><div class="band">'+book(s,L.length)+'<div class="bt"><span class="code">'+esc(s.code)+' · '+cap(r.term)+'</span><h1>'+esc(s.name)+'</h1><span class="pill">'+(L.length?L.length+' module'+(L.length==1?"":"s"):"No modules yet")+'</span>'+(L.length?'<div class="sub2">Each module has a study view, quiz, matching and cram sheet.</div>':'')+'</div><span class="tubes">'+P.map(function(t){return '<i class="tube'+(s.periods[t]?" on":"")+'" title="'+cap(t)+'"></i>'}).join("")+'</span></div></div>';
 if(!L.length)return document.getElementById("view").innerHTML=h+'<div class="blank">Nothing here yet. New modules appear automatically once they are pushed.</div></div>',crumb(s,r);
 var cnt={};L.forEach(function(m){var g=(m.tag.match(/^[A-Z]*\d+/)||[m.tag])[0];cnt[g]=(cnt[g]||0)+1});
 h+='<div class="mlist2">';var prev=null;
 L.forEach(function(m){var g=(m.tag.match(/^[A-Z]*\d+/)||[m.tag])[0],grouped=cnt[g]>1&&m.tag!=g;
  if(grouped&&prev!=g)h+='<div class="mgrp">'+esc(g)+'</div>';prev=g;
  h+='<a class="mr'+(grouped?" sub":"")+(m.id==lm?" last":"")+'" href="#" onclick="openMod(DATA['+si+'],\''+r.term+'\',\''+m.id+'\');return false"><span class="tg">'+esc(m.tag)+'</span><span class="tt">'+esc(m.title)+(m.id==lm?'<span class="badge">Last opened</span>':'')+'</span>'+(function(g){return '<span class="pr"><span class="tr"><i style="width:'+g.p+'%"></i></span><span>'+(g.p>=100?'<em>Read</em>':g.p?g.p+'% read':'Not started')+(g.a?' · quiz <em>'+acc(g)+'</em> of '+g.a:'')+'</span></span>'})(prog(s,r.term,m))+'<span class="chev">›</span></a>'});
 document.getElementById("view").innerHTML=h+'</div></div>';crumb(s,r)}
function crumb(s,r){document.getElementById("crumb").innerHTML='<b>'+esc(s.short)+'</b> · '+cap(r.term)}
function search(q){q=q.toLowerCase();var r=route(),h='<div class="wrap res"><div class="note">Results for “'+esc(q)+'”</div>',n=0;
 DATA.forEach(function(s,si){P.forEach(function(t){mods(s,t).forEach(function(m){if((s.short+" "+s.name+" "+m.tag+" "+m.title).toLowerCase().indexOf(q)<0)return;n++;
  h+='<a class="mod" style="--c:'+s.color+'" href="#" onclick="openMod(DATA['+si+'],\''+t+'\',\''+m.id+'\');return false"><span class="num">'+esc(m.tag)+'</span><div><div class="rs">'+esc(s.short)+' · '+cap(t)+'</div><div class="mt">'+esc(m.title)+'</div></div><span class="chev">›</span></a>'})})});
 var sh="",ns=0;if(q.length>1)DATA.forEach(function(s,si){P.forEach(function(t){mods(s,t).forEach(function(m){(m.secs||[]).forEach(function(x){if(ns>=60||x[1].toLowerCase().indexOf(q)<0)return;ns++;
  sh+='<a class="mod sec" style="--c:'+s.color+'" href="#" onclick="openAt(DATA['+si+'],\''+t+'\',\''+m.id+'\',{view:\'study\',sec:\''+x[0]+'\'});return false"><span class="num">'+esc(m.tag)+'</span><div><div class="rs">'+esc(s.short)+' · '+cap(t)+' · '+esc(m.title)+'</div><div class="mt">'+esc(x[1])+'</div></div><span class="chev">›</span></a>'})})})});
 if(ns)h+=(n?'<div class="note" style="margin-top:22px">Topics</div>':'')+sh;
 document.getElementById("view").innerHTML=h+(n||ns?"":'<div class="blank">No module or topic matches.</div>')+'</div>'}
function render(){var r=route();localStorage.setItem("hub:term",r.term);side(r);document.body.classList.remove("nav");var q=document.getElementById("q").value.trim();if(q)return search(q);
 var s=DATA.filter(function(x){return x.code==r.sub})[0];s?subject(r,s):home(r);window.scrollTo(0,0)}
document.getElementById("q").addEventListener("input",render);window.addEventListener("hashchange",render);render();
</script></body></html>"""

if __name__ == "__main__":
    build()

"""Title pages for the HYR (A4 portrait) and the SGD reviewer (A4 landscape).
Opaque fills and plain linear gradients only, so the PDF has no /SMask.
Print with fit() first. Fonts: Archivo (wdth 62-125) and Source Sans 3, loaded by the page."""
mix=lambda a,b,t:'#%02X%02X%02X'%tuple(round(int(a[i:i+2],16)*(1-t)+int(b[i:i+2],16)*t) for i in(1,3,5))
W,K='#FFFFFF','#000000'
CAP="font-family:Archivo;font-stretch:75%;font-weight:700;letter-spacing:.1em;text-transform:uppercase;"
DX="font-family:Archivo;font-stretch:125%;"
# run with page.evaluate(FIT) after the fonts are ready and before page.pdf()
FIT="""()=>{document.querySelectorAll('[data-fit]').forEach(e=>{const m=+e.dataset.fit,w=()=>e.getComputedTextLength?e.getComputedTextLength():e.scrollWidth;let s=parseFloat(getComputedStyle(e).fontSize);while(w()>m&&s>30){s-=1;e.style.fontSize=s+'px'}if(e.getComputedTextLength)e.setAttribute('y',205+.348*s)})}"""
_u=[0]
def card(c,w,h,inner,r=16,edge=None):
    _u[0]+=1;u=f'c{_u[0]}'
    f=lambda a,b,g:f'<polygon points="{a*w+.55*h:.0f},0 {b*w+.55*h:.0f},0 {b*w:.0f},{h} {a*w:.0f},{h}" fill="url(#{u}{g})"/>'
    g=lambda i,a,b,d:f'<linearGradient id="{u}{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset=".5" stop-color="{b}"/><stop offset="1" stop-color="{d}"/></linearGradient>'
    ice='#AEE6FF'
    return f'''<div style="position:relative;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:{r}px;overflow:hidden;border:2px solid {edge or mix(c,W,.55)}"><svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="position:absolute;inset:-2px"><defs>{g('a',mix(c,W,.3),c,mix(c,K,.5))}{g('b',mix(c,ice,.62),mix(c,ice,.3),mix(c,K,.32))}{g('d',mix(c,W,.44),mix(c,W,.14),mix(c,K,.4))}</defs><rect width="{w}" height="{h}" fill="url(#{u}a)"/>{f(-.62,-.5,'d')}{f(-.38,-.18,'b')}{f(-.1,-.05,'d')}{f(.3,.46,'b')}</svg><div style="position:absolute;inset:0;box-sizing:border-box;padding:13px;display:flex;flex-direction:column;justify-content:space-between">{inner}</div></div>'''
def field(w,h,stops,u,x1,y1,x2,y2,amt):
    """accent field with the house streaks, drawn as opaque polygons"""
    g=lambda i,t:f'<linearGradient id="{u}{i}" gradientUnits="userSpaceOnUse" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'+''.join(f'<stop offset="{o}" stop-color="{mix(c,W,t)}"/>' for o,c in stops)+'</linearGradient>'
    s=''.join(f'<polygon points="{w*k:.0f},0 {w*(k+q):.0f},0 {w*(k+q)-.27*h:.0f},{h} {w*k-.27*h:.0f},{h}" fill="url(#{u}l)"/>' for k,q in((.1,.07),(.33,.12),(.62,.05),(.84,.14),(1.14,.08)))
    return f'<defs>{g("b",0)}{g("l",amt)}</defs><rect width="{w}" height="{h}" fill="url(#{u}b)"/>{s}'
def hyr_cover(ac,code,badge,num,title,idea,desc,rows,stat,author,label='Module'):
    """title: lines split by | (1 to 3). idea: HTML, key words wrapped in hl().
    rows: (number, title, short name, section color, pages, first page, href)."""
    L=title.split('|');fs={1:92,2:51,3:46}[len(L)];bh=round(fs*.98*len(L))+34;y1=592;y0=y1-bh;xr=784;xl=680;ri=96;ro=200
    rib=f'<path d="M0 {y0} H{xl-ri} C{xl-43} {y0} {xl} {y0-43} {xl} {y0-ri} V0 H{xr} V{y1-ro} C{xr} {y1-90} {xr-110} {y1} {xr-ro} {y1} H0 Z" fill="url(#yy)"/>'
    thin='';o=14
    for c in [r[3] for r in rows if r[0]!='HY'][:4]:
        a=y0-o;x=xl-o;r=ri-o*.35
        thin+=f'<path d="M0 {a} H{x-r} C{x-r*.45} {a} {x} {a-r*.45} {x} {a-r} V0" fill="none" stroke="{mix(c,W,.18)}" stroke-width="6"/>';o+=13
    big=len(rows)<5;tight=len(rows)>7;mx=max(r[4] for r in rows);br=''
    for n,t,sh,c,pg,p,href in rows:
        br+=f'<a href="{href}" style="display:grid;grid-template-columns:54px minmax(0,1fr) 60px;align-items:center;column-gap:14px;padding:{9 if big else 2 if tight else 5}px 0;border-top:1px solid #2C3A55;color:#fff;text-decoration:none"><span style="{DX}font-weight:800;font-size:{18 if tight else 24}px;color:{mix(c,W,.42)}">{n}</span><span><span style="display:block;height:{14 if big else 6 if tight else 10}px;width:{max(60,round(400*pg/mx))}px;background:{"#7B8BA3" if n=="HY" else c};border-radius:7px;margin-bottom:{6 if big else 2}px"></span><span style="font-weight:700;font-size:{15 if tight else 17}px;line-height:1.3">{t}</span><span style="font-size:{14 if tight else 16}px;color:#C8D1DF"> · {sh}</span></span><span style="{CAP}font-size:13px;color:#DDE3EC;text-align:right">p. {p}</span></a>'
    stops=[(0,mix(ac,W,.1)),(.22,ac),(.55,mix(mix(ac,K,.6),'#080A18',.25)),(1,'#080A18')]
    c1=card(ac,172,241,f'<span style="{CAP}display:flex;align-items:center;justify-content:center;width:40px;height:40px;border-radius:50%;background:#F2F5FA;color:{ac};font-size:12px;letter-spacing:0">{badge}</span><div><div style="{CAP}font-size:12px;color:#E6ECF5;margin-bottom:5px">{label}</div><div style="font-family:Archivo;font-stretch:100%;font-weight:800;font-size:80px;line-height:.82;letter-spacing:-.05em;color:#fff">{num}</div></div>')
    return f'''<div style="position:relative;width:794px;height:1123px;overflow:hidden;background:#080A18;color:#fff;font-family:'Source Sans 3'">
<svg width="794" height="1123" viewBox="0 0 794 1123" style="position:absolute;inset:0"><defs><linearGradient id="yy" gradientUnits="userSpaceOnUse" x1="794" y1="0" x2="200" y2="592"><stop offset="0" stop-color="#FFF3A6"/><stop offset=".5" stop-color="#FFE45C"/><stop offset="1" stop-color="#FFD92E"/></linearGradient></defs>{field(794,1123,stops,'f',0,0,397,1123,.055)}{rib}{thin}</svg>
<div style="position:absolute;left:60px;top:54px">{c1}</div>
<div style="{DX}position:absolute;left:258px;top:62px;font-size:84px;line-height:.9;font-weight:900;letter-spacing:-.045em">HYR</div>
<div style="{CAP}position:absolute;left:262px;top:150px;font-size:15px">High-yield review</div>
<div style="{CAP}position:absolute;left:262px;top:175px;font-size:13px;color:#DDE3EC">{code} · {label} {num}</div>
<div style="position:absolute;left:56px;top:{y0}px;height:{bh-6}px;display:flex;align-items:center"><h1 data-fit="{590 if len(L)==1 else 600}" style="{DX}margin:0;width:{590 if len(L)==1 else 600}px;font-size:{fs}px;line-height:.98;font-weight:900;letter-spacing:-.04em;color:#0B0D16;white-space:nowrap">{'<br>'.join(L)}</h1></div>
<div style="position:absolute;left:60px;top:620px;width:650px"><div style="font-size:24px;font-weight:700;line-height:1.38">{idea}</div>{'' if tight else f'<div style="margin-top:10px;font-size:16px;line-height:1.45;color:#C8D1DF">{desc}</div>'}</div>
<div style="position:absolute;left:60px;right:60px;bottom:28px"><div style="{CAP}font-size:12px;color:#C8D1DF;margin-bottom:7px;display:flex;justify-content:space-between"><span>Inside · bar length = pages · tap to jump</span><span>{stat}</span></div>{br}<div style="border-top:1px solid #2C3A55;padding-top:12px;font-size:12.5px;color:#9AA6BA">{author}</div></div></div>'''
hl=lambda s:f'<span style="background:#FFE45C;color:#0B0D16;padding:1px 5px;border-radius:3px">{s}</span>'
def sgd_cover(no,title,idea,chapter,cases,stat,author,ac='#0F52BA',desc='Slides, the complete script, and a high-yield explanation for every question'):
    """cases: (name, diagnosis, case color, question count, first page, href)."""
    n=len(cases);step=min(206,(1020-10)/max(n,1));cw=round(step-10);big=n<6;cs=''
    for i,(a,b,c,q,p,href) in enumerate(cases):
        d=i-(n-1)/2;k=d*4/max(n-1,4);x=561.5+d*step-cw/2;y=398+k*k*12
        body=f'<span style="{DX}font-stretch:100%;font-size:54px;line-height:.82;font-weight:900;letter-spacing:-.05em;color:#fff">{i+1}</span><div style="margin:0 -13px -13px;padding:12px {14 if big else 10}px;background:#0A1024;height:{136 if big else 150}px;box-sizing:border-box;color:#fff;display:flex;flex-direction:column"><div style="font-weight:700;font-size:{20 if big else 15}px;line-height:1.1">{a}</div><div style="font-size:{13 if big else 12}px;line-height:1.25;color:#C8D1DF;margin-top:4px;text-wrap:balance">{b}</div><div style="{CAP}margin-top:auto;font-size:12px;letter-spacing:{".1em" if big else ".02em"};color:{mix(c,W,.62)};display:flex;justify-content:space-between"><span>{q} {"questions" if big else "Q"}</span><span>p. {p}</span></div></div>'
        cs+=f'<a href="{href}" style="position:absolute;display:block;text-decoration:none;left:{x:.0f}px;top:{y:.0f}px;transform:rotate({k*3.4:.2f}deg)">{card(mix(c,W,.07),cw,268,body,14,mix(c,W,.7))}</a>'
    stops=[(0,mix(ac,'#5FC0F5',.34)),(.28,mix(ac,K,.09)),(.6,mix(ac,K,.57)),(1,'#080A18')]
    return f'''<div style="position:relative;width:1123px;height:794px;overflow:hidden;background:#080A18;color:#fff;font-family:'Source Sans 3'">
<svg width="1123" height="794" viewBox="0 0 1123 794" style="position:absolute;inset:0">{field(1123,794,stops,'g',225,0,561,794,.05)}<defs><linearGradient id="tb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{mix(ac,W,.1)}"/><stop offset=".4" stop-color="{mix(ac,K,.5)}"/><stop offset="1" stop-color="#060A1A"/></linearGradient><linearGradient id="tt" x1="0" y1="0" x2="0" y2="1"><stop offset=".5" stop-color="#FFFFFF"/><stop offset=".82" stop-color="{mix(ac,"#BFE0FF",.8)}"/></linearGradient></defs>
<ellipse cx="561" cy="990" rx="880" ry="432" fill="{mix(ac,W,.62)}"/><ellipse cx="561" cy="994" rx="877" ry="432" fill="{mix(ac,K,.45)}"/><ellipse cx="561" cy="1006" rx="868" ry="431" fill="{mix(ac,W,.2)}"/><ellipse cx="561" cy="1009" rx="867" ry="431" fill="url(#tb)"/>
<path d="M60 96 H434 M689 96 H1063" stroke="{mix(ac,W,.42)}" stroke-width="2"/>
<text data-fit="1000" x="561.5" y="260" text-anchor="middle" fill="url(#tt)" style="{DX}font-weight:900;font-size:158px;letter-spacing:-.04em">{title}</text></svg>
<div style="{DX}font-stretch:112%;position:absolute;left:0;right:0;top:70px;text-align:center;font-size:52px;line-height:1;font-weight:900;letter-spacing:-.02em">SGD {no}</div>
<div style="{CAP}position:absolute;left:60px;right:60px;top:34px;display:flex;justify-content:space-between;font-size:13px;color:#DDE9FB"><span>Small group discussion</span><span>{chapter}</span></div>
<div style="position:absolute;left:60px;right:60px;top:288px;text-align:center;font-size:25px;font-weight:700;line-height:1.3">{idea}</div>
<div style="position:absolute;left:0;right:0;top:327px;text-align:center;font-size:16px;color:#C8D8F0">{desc}</div>
{cs}<div style="position:absolute;left:60px;right:60px;bottom:18px;display:flex;justify-content:space-between;font-size:12.5px;color:#DDE3EC"><span>{author}</span><span>{stat}</span></div></div>'''

#!/usr/bin/env python3
"""MR-PATCH book identity (approved Jan 2027). Gives the Master Reviewer its own look:
book card in the hero, bookmark ribbons, "Master Reviewer" label, tuned text hierarchy.
Template attributes plus static CSS only, no runtime script. Safe to run twice.
Usage: python3 mr_identity.py FILE [FILE ...]   (built reviewers or ReviewerShell.dc.html)"""
import sys, re
H1='''font-size:2.25rem;font-weight:600;letter-spacing:-.036em;color:var(--ink)">{{ subject.title }}</h1>'''
NUM='''<div style="font-family:var(--f-mono);font-size:clamp(2.6rem,6vw,3.4rem);font-weight:700;line-height:.9;letter-spacing:-.04em;text-shadow:0 2px 6px rgba(0,0,0,.35)">{{ hero.CardNum }}</div>'''
CSS='''<style id="mr-book">
/* MR-PATCH book identity: the Master Reviewer is the book (hero book card, bookmark ribbons, label) */
[data-mr-name]{display:flex;flex-direction:column;gap:3px}
[data-mr-name]{font-size:1.75rem !important;font-weight:700 !important;line-height:1.08 !important}
[data-mr-kick]{font-size:.76rem;font-weight:600;line-height:1;letter-spacing:0;color:var(--ac-dk);white-space:nowrap}
[data-hero-card]{gap:26px 38px !important}
[data-mr-book]{position:relative;border-radius:5px 10px 10px 5px !important;padding:16px 14px 16px 38px !important;box-shadow:3px 0 0 #D9D5C8,6px 0 0 #F1EEE4,9px 0 0 #D9D5C8,12px 0 0 #F1EEE4,13px 0 0 #BDB8A8,0 18px 30px -16px rgba(0,0,0,.7) !important}
[data-mr-book]::before{content:"";position:absolute;left:0;top:0;bottom:0;width:22px;border-radius:5px 0 0 5px;background:linear-gradient(180deg,transparent 34px,rgba(255,255,255,.55) 34px 36px,transparent 36px 42px,rgba(255,255,255,.55) 42px 44px,transparent 44px calc(100% - 44px),rgba(255,255,255,.55) calc(100% - 44px) calc(100% - 42px),transparent calc(100% - 42px) calc(100% - 36px),rgba(255,255,255,.55) calc(100% - 36px) calc(100% - 34px),transparent calc(100% - 34px)),color-mix(in srgb,var(--ac) 48%,#000)}
[data-mr-badge]{align-self:flex-start;width:auto !important;height:26px !important;padding:0 9px;border-radius:4px !important;background:#fff !important;color:color-mix(in srgb,var(--ac) 70%,#000) !important;font-family:var(--f-sans) !important;font-size:.72rem !important;letter-spacing:0 !important}
[data-mr-vol]{margin-bottom:5px;font-family:var(--f-sans);font-size:.84rem;font-weight:600;line-height:1}
[data-mr-num]{font-family:var(--f-sans) !important;font-size:clamp(3.2rem,7vw,4.6rem) !important;font-weight:800 !important;line-height:.82 !important}
[data-mr-label]{margin-bottom:12px;font-size:1.06rem;font-weight:700;line-height:1.1;letter-spacing:-.01em}
[data-mr-kicker]{font-size:.74rem !important;font-weight:600 !important;letter-spacing:.1em !important;opacity:1 !important}
[data-mr-title]{margin-top:5px !important;font-size:clamp(1.8rem,4.1vw,2.95rem) !important;font-weight:800 !important;line-height:1.05 !important;letter-spacing:-.032em !important}
[data-mr-meta]{margin-top:12px !important;font-size:.95rem !important;font-weight:400 !important;opacity:1 !important}
[data-mr-chips]{gap:4px 0 !important;margin-top:14px !important}
[data-mr-chips]>span{padding:0 !important;border-radius:0 !important;background:none !important;box-shadow:none !important;font-size:.84rem !important;font-weight:600 !important}
[data-mr-chips]>span+span::before{content:"";display:inline-block;width:1px;height:.8em;margin:0 12px;background:rgba(255,255,255,.5)}
.rv-sec>[data-sec-hdr]{min-height:66px;box-sizing:border-box;margin-bottom:26px !important;padding:8px 18px 8px 76px !important}
.rv-sec [data-sec-pill]{padding-left:0 !important}
.rv-sec [data-sec-tab]{position:absolute;left:-58px;top:-13px}
.rv-sec [data-sec-tab]>span{box-sizing:border-box;width:44px !important;height:80px !important;padding-bottom:12px;border:0 !important;border-radius:0 !important;background:var(--mr-rb) !important;color:var(--mr-rt) !important;text-shadow:none !important;font-weight:700 !important;clip-path:polygon(0 0,100% 0,100% 100%,50% 86%,0 100%)}
html{--mr-rb:color-mix(in srgb,var(--comp) 88%,#000);--mr-rt:#fff}
html[data-theme="dark"]{--mr-rb:var(--comp);--mr-rt:#1E1206}
.rv-rail button[data-rail-item="on"]::before{content:"";position:absolute;right:29px;top:0;width:12px;height:24px;background:var(--mr-rb);clip-path:polygon(0 0,100% 0,100% 100%,50% 76%,0 100%)}
@media (max-width:700px){[data-mr-kick]{display:none}[data-mr-label]{margin-bottom:10px}}
@media print{[data-sec-tab]>span{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
</style>'''
ED=[
 (H1, H1.replace('">{{ subject','" data-mr-name=""><span data-mr-kick="">Master Reviewer</span><span>{{ subject').replace('</h1>','</span></h1>')),
 ('<div style="{{ hero.cardStyle }}">','<div data-mr-book="" style="{{ hero.cardStyle }}">'),
 (NUM, '<div><div data-mr-vol="">Module</div>'+NUM.replace('<div style','<div data-mr-num="" style')+'</div>'),
]
def patch(t):
    if 'id="mr-book"' in t:
        return re.sub(r'<style id="mr-book">.*?</style>',lambda m:CSS,t,count=1,flags=re.S)
    a=t.index('<div data-hero-card="1"'); b=t.index('</sc-if>\n    <sc-if value="{{ heroPlainOn }}">',a); h=t[a:b]
    def one(s,o,n):
        assert s.count(o)==1,(s.count(o),o[:90]); return s.replace(o,n)
    for o,n in ED[1:]: h=one(h,o,n)
    h=re.sub(r'<div (style="[^"]*">\{\{ hero\.Mono)',r'<div data-mr-badge="" \1',h,count=1)
    i=h.index('<div style="display:flex;align-items:center;gap:9px;flex-wrap:wrap"><div style="font-size:0.66rem')
    h=h[:i]+'<div data-mr-label="">Master Reviewer</div>\n          '+h[i:].replace('flex-wrap:wrap"><div style="font-size:0.66rem','flex-wrap:wrap"><div data-mr-kicker="" style="font-size:0.66rem',1)
    h=re.sub(r'<div (style="[^"]*">\{\{ hero\.Title)',r'<div data-mr-title="" \1',h,count=1)
    h=re.sub(r'<div (style="[^"]*">\{\{ hero\.Meta)',r'<div data-mr-meta="" \1',h,count=1)
    h=one(h,'<div style="display:flex;flex-wrap:wrap;gap:6px;margin-top:16px">','<div data-mr-chips="" style="display:flex;flex-wrap:wrap;gap:6px;margin-top:16px">')
    assert len(re.findall('data-mr-',h))==10-1+0,len(re.findall('data-mr-',h))
    t=t[:a]+h+t[b:]
    t=one(t,*ED[0])
    k=t.rindex('</body>')
    return t[:k]+CSS+'\n'+t[k:]
if __name__=='__main__':
    for f in sys.argv[1:]:
        s=open(f,encoding='utf-8',newline='').read(); n=patch(s)
        if n!=s: open(f,'w',encoding='utf-8',newline='').write(n)
        print('patched' if n!=s else 'already',f)

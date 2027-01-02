#!/usr/bin/env python3
"""MR-PATCH book identity (approved Jan 2027). Gives the Master Reviewer its own look:
book card in the hero, bookmark ribbons, "Master Reviewer" label, tuned text hierarchy.
Also carries the numbered Why-card layout (why(), below). Safe to run twice.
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
# ---- Why cards (Azel, Jan 2027): in every numbered question card each answer shows its bold short
# answer with its own explanation right under the same number, never as one paragraph after the list.
# Split at render time: "1. ... 2. ..." in `answer` pairs with "1. ... 2. ..." in `rationale`; a rationale
# without numbers is shown once under the list ("For both answers"); a long answer splits after its first sentence.
WHY1=r"""      /* MR-WHY1> MR-PATCH why cards: numbered answers: bold short answer, its explanation right under the same number */
      var WHYPL = function(x){ return plainOf(x).replace(/==|~~|%%|!!/g, ""); };
      var WHYSEQ = function(t, want, gap){
        t = String(t || "").trim().replace(/^\*+\s*(?=\(?\d[.)]\s)/, "");
        var m = /^\(?(\d{1,2})[.)]\s+/.exec(t); if(!m || (!gap && m[1] !== "1") || (want && +m[1] > want)) return null;
        var out = [], n = +m[1], pos = m[0].length;
        for(;;){
          var hit = null, top = want || n + 1;
          for(var k = n + 1; k <= (gap ? top : n + 1) && k <= top && !hit; k++){ var re = new RegExp("\\s\\(?" + k + "[.)]\\s+(?=\\S)", "g"); re.lastIndex = pos; var h = re.exec(t); if(h) hit = {k:k, at:h.index, len:h[0].length}; }
          out.push({n:n, t:t.slice(pos, hit ? hit.at : t.length).trim().replace(/[,;]$/, "")});
          if(!hit) break; n = hit.k; pos = hit.at + hit.len;
        }
        return out.length > 1 || (gap && want) ? out : null;
      };
      var WHYCUT = function(x){
        var ok = function(s){ var c = function(r){ return (s.match(r) || []).length; }; return c(/\(/g) === c(/\)/g) && c(/\[/g) === c(/\]/g) && !(c(/\*\*/g) % 2) && !(c(/==/g) % 2) && !(c(/~~/g) % 2) && !(c(/%%/g) % 2) && !(c(/`/g) % 2); };
        var m, head = x, rest = "", re = /[.!?]["')\]*=~]*\s+(?=["'*`=~(\[]*[A-Z0-9\u0370-\u03ff])/g;
        while((m = re.exec(x))){ var h = x.slice(0, m.index + m[0].length).trim(); if(/(?:\b(?:Mr|Mrs|Ms|Dr|Sr|Jr|St|vs|No|Nos|Fig|approx|e\.g|i\.e|cf|Sec|spp|sp|etc)|(?:^|[\s(*~])[A-Z])\.$/.test(h) || !ok(h)) continue; head = h; rest = x.slice(h.length).trim(); break; }
        if(head.length > 90){
          var r2 = /([;:])\s+(?=\S)/g;
          while((m = r2.exec(head))){ var a = head.slice(0, m.index).trim(), z = head.slice(m.index + m[0].length).trim(); if(a.length < 12 || a.length > 130 || z.length < 30 || !ok(a) || (m[1] === ":" && /;|\b(?:two|three|four|five|both|reasons?|steps?|causes?|signs?|following|includes?|are|is|by|with|for)$/i.test(a)) || (m[1] === ":" && /\b(?:two|three|four|five)\b/i.test(a))) continue;
            head = a + "."; if(/^[a-z]+(?:\s|,|-)/.test(z)) z = z.charAt(0).toUpperCase() + z.slice(1); rest = z + (rest ? " " + rest : ""); break; }
        }
        return [head, rest];
      };
      var NQS = function(t, want){ var a = WHYSEQ(t, want); return a && a.map(function(x){ return x.t; }); };
      /* <MR-WHY1 */"""
WHY2=r"""/* MR-WHY2> */
      if(NQA){
        var WR = b.rationale ? WHYSEQ(b.rationale, NQA.length, true) : null, WS = b.rationale && !WR ? String(b.rationale).replace(/^\s*(?:Level two|Two levels):\s*([a-z]?)/i, function(_, c){ return c.toUpperCase(); }) : "";
        o.aList = NQA.map(function(x, k){ var c = WHYCUT(x), r = (WR || []).filter(function(w){ return w.n === k + 1; }).map(function(w){ return w.t; })[0] || "", more = [c[1], r].filter(Boolean).join(" ");
          return {n: k + 1, t: WHYPL(c[0]), badge: NQBADGE.replace("26px;height:26px", "24px;height:24px").replace("var(--ac-solid)", "#0F8A5F"), hasMore: !!more, moreParts: more ? rich(more) : [], row: "display:flex;gap:12px;align-items:flex-start;padding:12px 0;" + (k ? "border-top:1px dashed color-mix(in srgb, #0F8A5F 38%, transparent)" : "padding-top:6px")}; });
        o.whyShared = !!WS; o.whyLabel = NQA.length === 2 ? "For both answers" : "For all " + NQA.length + " answers"; o.whyParts = WS ? rich(WS) : [];
      }
      o.whyPlainRat = !NQA;
      /* <MR-WHY2 */"""
WHY_CSS="""<style id="mr-why">
/* MR-PATCH why cards */
[data-why-t]{display:block;color:var(--ink);font-weight:700;line-height:1.42;letter-spacing:-.005em;text-wrap:pretty}
[data-why-more]{margin-top:4px;color:color-mix(in srgb,var(--ink) 88%,var(--card));font-weight:400;line-height:1.55;text-wrap:pretty}
[data-why-all]{margin-top:2px;padding:10px 0 0;border-top:1px solid color-mix(in srgb,#0F8A5F 38%,transparent);color:color-mix(in srgb,var(--ink) 88%,var(--card));line-height:1.55;text-wrap:pretty}
[data-why-all]>b{display:block;margin-bottom:2px;color:#0B6B49;font-size:.76rem;font-weight:700}
html[data-theme="dark"] [data-why-all]>b{color:#5EE39A}
</style>"""
def why(t):
    def sub(pat,new,s):
        s,n=re.subn(pat,lambda m:new,s,count=1,flags=re.S); assert n==1,pat[:60]; return s
    if 'id="mr-why"' in t:
        t=sub(r'/\* MR-WHY1> .*?<MR-WHY1 \*/',WHY1.strip(),t); t=sub(r'/\* MR-WHY2> .*?<MR-WHY2 \*/',WHY2,t)
        return sub(r'<style id="mr-why">.*?</style>',WHY_CSS,t)
    t=sub(r'/\* MR-PATCH multi question \*/ var NQS = function\(t\)\{.*?return it\.length >= 2 \? it : null; \};','/* MR-PATCH multi question */\n      '+WHY1.strip(),t)
    def one(s,o,n):
        assert s.count(o)==1,(s.count(o),o[:90]); return s.replace(o,n)
    t=one(t,'NQA = NQS(b.answer),','NQA = NQS(b.answer, NQI && NQI.length),')
    m=re.search(r'o\.isMultiA = !!NQA;[^\n]*',t); t=t[:m.end()]+'\n      '+WHY2+t[m.end():]
    a=t.index('<div style="color:var(--ink);text-wrap:pretty" data-rationale="">'); b=t.index('</sc-for></div>',a)+15
    rat=t[a:b]; parts=rat[rat.index('<sc-for'):-6]
    t=t[:a]+'<sc-if value="{{ b.whyPlainRat }}" hint-placeholder-val="{{ true }}">'+rat+'</sc-if><sc-if value="{{ b.whyShared }}"><div data-why-all=""><b>{{ b.whyLabel }}</b>'+parts.replace('b.rationaleParts','b.whyParts')+'</div></sc-if>'+t[b:]
    a=t.index('<sc-if value="{{ b.isMultiA }}">'); b=t.index('</sc-if>',a)+8
    t=t[:a]+'<sc-if value="{{ b.isMultiA }}"><div data-why-list="" style="display:flex;flex-direction:column"><sc-for list="{{ b.aList }}" as="q" hint-placeholder-count="2"><div style="{{ q.row }}"><span style="{{ q.badge }}">{{ q.n }}</span><div style="min-width:0;flex:1"><span data-why-t="">{{ q.t }}</span><sc-if value="{{ q.hasMore }}"><div data-why-more="">'+parts.replace('b.rationaleParts','q.moreParts')+'</div></sc-if></div></div></sc-for></div></sc-if>'+t[b:]
    k=t.rindex('</body>'); return t[:k]+WHY_CSS+'\n'+t[k:]
# ---- Live rules for the med-reviewer skill (Azel, Jan 2027: no more skill uploads for small updates).
# When this runs inside a skill working copy (setup patch 29 downloads it from this repo on every build) it adds the
# rules below to references/CONTENT-SPEC.md and its checks to scripts/audit.mjs. Add a new writing rule HERE, not in the skill.
RULES="""
## Live rules (loaded from tools/mr_identity.py in the 2nd sem repo; user rules, they win over the text above)

- **Each explanation sits under its own number (user rule, Jan 2027).** In every multi-question `case` block (`Why?`,
  Question, quiz), write `prompt`, `answer` and `rationale` with the same numbers: `answer` "1. ... 2. ..." is one short,
  concise sentence per question (shown bold); `rationale` "1. ... 2. ..." is the deeper level of each (shown right under
  that answer). Never one unnumbered paragraph covering several questions, and no "Level two:" label.
"""
AUDIT_AT="      if (b.t === 'figure' && !b.slot) issues.push(where + ' figure without slot');"
AUDIT="""      /* MR-LIVE why numbers */ if (b.t === 'case' && /^\\W*1[.)]\\s[\\s\\S]*\\s\\(?2[.)]\\s/.test(b.answer || '') && b.rationale && !/^\\W*\\d[.)]\\s/.test(b.rationale)) issues.push(where + ' numbered answers need a numbered rationale: write "1. ... 2. ..." so each explanation sits under its own answer');"""
def skill_rules(shell):
    import os
    root=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(shell))))
    spec,aud=os.path.join(root,'references','CONTENT-SPEC.md'),os.path.join(root,'scripts','audit.mjs')
    if not (os.path.isfile(spec) and os.path.isfile(aud)): return
    t=open(spec,encoding='utf-8').read().split('\n## Live rules (')[0].rstrip()+'\n'
    open(spec,'w',encoding='utf-8').write(t+RULES)
    a=open(aud,encoding='utf-8').read()
    a=re.sub(r'\n      /\* MR-LIVE [^\n]*','',a)
    if a.count(AUDIT_AT)==1: a=a.replace(AUDIT_AT,AUDIT_AT+'\n'+AUDIT)
    else: print('note: audit.mjs anchor not found, live check skipped')
    open(aud,'w',encoding='utf-8').write(a)
if __name__=='__main__':
    for f in sys.argv[1:]:
        s=open(f,encoding='utf-8',newline='').read(); n=why(patch(s))
        if n!=s: open(f,'w',encoding='utf-8',newline='').write(n)
        if f.endswith('ReviewerShell.dc.html'): skill_rules(f)
        print('patched' if n!=s else 'already',f)

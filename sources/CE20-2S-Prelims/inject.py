"""Inject module scripts + figures into the live CE20 HTML. Re-runnable.
usage: inject.py <html> <figdir> <module.js>..."""
import sys,re,json,io,base64,os
from PIL import Image
html,figdir,*mods=sys.argv[1:]
s=open(html,encoding='utf-8').read()
k=s.index('window.__REVIEWER_FIGS = ')+len('window.__REVIEWER_FIGS = ')
figs,end=json.JSONDecoder().raw_decode(s[k:])
used=set()
for m in mods:
    t=open(m,encoding='utf-8').read(); assert '</script' not in t
    for x in re.findall(r'"slot":"([^"]+)"',t): used.add(x)
for x in sorted(used):
    im=Image.open(os.path.join(figdir,x+'.png')); im=im.convert('RGBA' if im.mode in('RGBA','LA','P') else 'RGB')
    if max(im.size)>2000: im.thumbnail((2000,2000),Image.LANCZOS)
    b=io.BytesIO(); im.save(b,'WEBP',quality=92,method=6)
    figs[x]='data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
s=s[:k]+json.dumps(figs,ensure_ascii=False)+s[k+end:]
for m in mods:
    n=os.path.basename(m); tag='<script data-reviewer-file="%s">'%n; body=tag+'\n'+open(m,encoding='utf-8').read()+'</script>'
    if tag in s:
        a=s.index(tag); e=s.index('</script>',a)+9
    else:
        a=s.rindex('<script data-reviewer-file='); a=e=s.index('</script>',a)+9; body='\n'+body
    s=s[:a]+body+s[e:]
open(html,'w',encoding='utf-8').write(s)
print(len(used),'figures',len(s)//1024,'KB',re.findall(r'data-reviewer-file="([^"]+)"',s))

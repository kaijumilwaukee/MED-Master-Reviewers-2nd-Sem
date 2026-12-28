// Q(lvl, stem, correct, rationale, [distractor, whyWrong] x3)
const crypto=require('crypto'),fs=require('fs');
let n=0,perm;
exports.Q=(lvl,q,ok,r,...d)=>{if(n%4===0){const h=crypto.createHash('md5').update(q).digest();perm=[0,1,2,3];for(let i=3;i>0;i--){const j=h[i]%(i+1);[perm[i],perm[j]]=[perm[j],perm[i]];}}const k=perm[n++%4];
 const o=d.map(x=>x.slice()); o.splice(k,0,[ok,""]);
 if(d.length!==3||d.some(x=>x.length!==2||!x[1])) throw new Error('bad item: '+q);
 return {q,lvl,opts:o.map(x=>x[0]),a:k,r,w:o.map(x=>x[1])};};
exports.emit=(file,head,code,mod,tables)=>{
 const L=[]; const J=x=>JSON.stringify(x);
 L.push('/* '+head+' */','(window.MODULE_PATCHES = window.MODULE_PATCHES || []).push({code: "'+code+'", module:','{');
 L.push('  id: '+J(mod.id)+',','  short: '+J(mod.short)+',','  meta: '+J(mod.meta)+',','  look: "vivid",','  sections: [');
 mod.sections.forEach((s,i)=>{L.push('    {id: '+J(s.id)+', title: '+J(s.title)+', blocks: [');s.blocks.forEach((b,j)=>L.push('      '+J(b)+(j<s.blocks.length-1?',':'')));L.push('    ]}'+(i<mod.sections.length-1?',':''));});
 L.push('  ],','  summary: [',mod.summary.map(x=>'    '+J(x)).join(',\n'),'  ],','  quiz: [');
 mod.quiz.forEach((b,i)=>{L.push('    {key: '+J(b.key)+', label: '+J(b.label)+', items: [',b.items.map(x=>'      '+J(x)).join(',\n'),'    ]}'+(i<mod.quiz.length-1?',':''));});
 L.push('  ],','  match: [',mod.match.map(x=>'    '+J(x)).join(',\n'),'  ]','}});');
 L.push('(window.SUMMARY_TABLE_PATCHES = window.SUMMARY_TABLE_PATCHES || []).push({key: "'+code+'|'+mod.id+'", value: {title: '+J(mod.short)+', tables: [',tables.map(t=>'  '+J(t)).join(',\n'),']}});');
 L.push('if (window.__dcApplyPatches) window.__dcApplyPatches();','');
 fs.writeFileSync(file,L.join('\n'));console.log(file,mod.quiz.map(b=>b.key+' '+b.items.length).join(', '));};
exports.P=text=>({t:'prose',text}); exports.H=(text,lvl)=>lvl?{t:'head',text,lvl}:{t:'head',text};
exports.L=(...items)=>({t:'list',items}); exports.N=(label,text)=>({t:'note',label,text});
exports.F=(slot,label,caption,describes)=>({slot,label,caption,describes});
exports.T=(title,head,rows,o)=>Object.assign({t:'table',title,head,rows},o||{});
exports.WHY=(...qa)=>({t:'case',label:'Why?',prompt:qa.map((x,i)=>(i+1)+'. '+x[0]).join(' '),answer:qa.map((x,i)=>(i+1)+'. '+x[1]).join(' ')});

import sys
s=open(sys.argv[1]).read()
def rep(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(a[:70],s.count(a)); s=s.replace(a,b)
rep('<button class="tab" role="tab" type="button" data-tab="rules" aria-selected="false">Rules</button>',
    '<button class="tab" role="tab" type="button" data-tab="rules" aria-selected="false">Rules</button><button class="tab" role="tab" type="button" data-tab="qbs" aria-selected="false" id="tab-qbs" hidden>QBs</button>')
rep("['today','games','standings','results','rules']","['today','games','standings','results','rules','qbs']")
css='#main[data-tab="qbs"]{--hc:#F2C94C}@media (prefers-color-scheme: light){:root:not([data-theme="dark"]) #main[data-tab="qbs"]{--hc:#8A6300}}:root[data-theme="light"] #main[data-tab="qbs"]{--hc:#8A6300}'
css+='.qbg{margin:0 0 12px;padding:12px 14px}.qbg .qgh{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:700;margin:0 0 6px}.qbg .qgh span{font-weight:500;font-size:13px;color:var(--muted)}'
css+='.qbrow{border-top:1px solid var(--line3,rgba(128,128,128,.25));padding:10px 0}.qbrow>button.qbn2{display:flex;justify-content:space-between;align-items:baseline;gap:8px;width:100%;background:none;border:0;padding:0;color:inherit;font:700 15px Inter,sans-serif;text-align:left;cursor:pointer}.qbrow>button.qbn2 small{font-weight:500;font-size:13px;color:var(--muted);text-align:right}'
css+='button.qbl{background:none;border:0;padding:0;color:inherit;font:inherit;font-weight:inherit;cursor:pointer;text-decoration:underline dotted;text-underline-offset:3px}'
css+='.qbx{margin-top:12px}.qbx-tg{display:inline-flex;gap:4px;padding:3px;border:1px solid var(--line3,rgba(128,128,128,.35));border-radius:999px;margin:0 0 12px}.qbx-tg button{border:0;background:none;color:var(--muted);font:600 13px Inter,sans-serif;padding:6px 16px;border-radius:999px;cursor:pointer}.qbx-tg button.on{background:var(--accent,#2f6f4f);color:#fff}'
css+='.qbx-m{margin:0 0 28px;font-size:14px;line-height:1.5;color:var(--muted)}.qbx-m b.up{color:var(--good)}.qbx-m b.dn{color:var(--bad)}.qbx .bx{position:relative;overflow:hidden;clear:both}.qbx .qbt2{margin-top:18px}.qbx .vals.opp span{white-space:normal;overflow:visible;line-height:1.25}.qbx td.up{color:var(--good);font-weight:700}.qbx td.dn{color:var(--bad);font-weight:700}.qbx .qbk{margin:10px 0 0;font-size:12px;color:var(--muted)}.qbrow{scroll-margin-top:12px}.qbnav{display:flex;justify-content:space-between;gap:8px;margin:14px 0 4px}.qbnav button{border:1px solid var(--line3,rgba(128,128,128,.35));background:none;color:inherit;font:600 13px Inter,sans-serif;padding:8px 14px;border-radius:999px;cursor:pointer}'
rep('<style id="sc-pop">','<style id="sc-qb">'+css+'</style>\n<style id="sc-pop">')
rep("  [].forEach.call(document.querySelectorAll('.tab'),function(b){b.setAttribute('aria-selected',b.getAttribute('data-tab')===S.tab?'true':'false');});",
    "  var qbt=document.getElementById('tab-qbs');if(qbt)qbt.hidden=S.sport!=='nfl';if(S.tab==='qbs'&&S.sport!=='nfl')S.tab='today';\n  [].forEach.call(document.querySelectorAll('.tab'),function(b){b.setAttribute('aria-selected',b.getAttribute('data-tab')===S.tab?'true':'false');});")
rep("  else if(S.tab==='results')html=renderResults(M);\n  else html=renderRules(M);",
    "  else if(S.tab==='results')html=renderResults(M);\n  else if(S.tab==='qbs')html=renderQBs(M);\n  else html=renderRules(M);")
rep("st.tlog=null;fetch('tlog/'+sport+'.json'",
    "if(sport==='nfl'){fetch('qb/nfl.json',{cache:'no-cache'}).then(function(r){return r.ok?r.json():null;}).then(function(J){if(J&&J.games){QBD=J;if(S.sport==='nfl'&&S.view!=='summary')render();}}).catch(function(){});}\n  st.tlog=null;fetch('tlog/'+sport+'.json'")
rep("function lineBars(vals,line,hit,label,subs,ticks){",open('/home/claude/season/qbjs.js').read()+"function lineBars(vals,line,hit,label,subs,ticks){")
rep("  var a=b.getAttribute('data-act');\n  if(a==='cs'){",
    "  var a=b.getAttribute('data-act');\n  if(a==='qbx'){qbToggle(b.getAttribute('data-qb'));return;}\n  if(a==='qbtop'){qbTop();return;}\n  if(a==='qbm'){var qn=b.getAttribute('data-qb');QBM[qn]=b.getAttribute('data-m');if(b.getAttribute('data-ctx')==='pop'){var qf=qbFind(qn);if(qf)popIn.innerHTML=qbPop(qf);}else render();return;}\n  if(a==='qbpop'){e.preventDefault();e.stopPropagation();var qf=qbFind(b.getAttribute('data-qb'));if(qf){if(!pop.open){L_back=null;pop.classList.remove('sheet');}pop.classList.add('wide');openPop(qbPop(qf),b,'qb');}return;}\n  if(a==='cs'){")
rep("<span class=\"qbt\">'+esc(tShort(T))+'</span><b>'+esc(q.name||'Not posted')+'</b>'",
    "<span class=\"qbt\">'+esc(tShort(T))+'</span><b>'+(q.name?qbName(q.name):'Not posted')+'</b>'")
rep("var q=g.qbs[sd];who=esc(q.name||'Not posted')+", "var q=g.qbs[sd];who=(q.name?qbName(q.name):'Not posted')+")
rep("<div class=\"pl\">'+esc(p.player||'')+", "<div class=\"pl\">'+qbName(p.player||'')+")
rep("/* ---------------- Game log (game card) ---------------- */",open('/home/claude/season/yalw.js').read()+"/* ---------------- Game log (game card) ---------------- */")
rep("'<span class=\"lgd\">'+G.length+' game'+(G.length===1?'':'s')+(B1?","'<span class=\"lgd\">'+G.length+' game'+(G.length===1?'':'s')+(B1?")
rep("+kc('Home','home','hi')+kc('Away','away','hi')+'</div>');","+kc('Home','home','hi')+kc('Away','away','hi')+'</div>');\n  h+=yaBlock(g);var YA=S.sport==='nfl',Tc=T.code||tShort(T);")
rep("<th class=\"lbl\">Line</th><th class=\"lbl\">Total</th></tr></thead>","<th class=\"lbl\">Line</th><th class=\"lbl\">Total</th>'+(YA?'<th class=\"lbl\">Pass yds allowed</th><th class=\"lbl\">Rush yds allowed</th>':'')+'</tr></thead>")
rep("+esc(String(x.ou).toUpperCase())+'</span>':'')+'</td></tr>';}).join('')+","+esc(String(x.ou).toUpperCase())+'</span>':'')+'</td>'+(YA?(function(){var y=yaGame(Tc,x.date);return '<td>'+(y&&y.py!=null?y.py:'·')+'</td><td>'+(y&&y.ry!=null?y.ry:'·')+'</td>';})():'')+'</tr>';}).join('')+")
open(sys.argv[2],'w').write(s); print('ok',len(s))

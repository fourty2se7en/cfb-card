/* Dec 6 (Trina, A108): NFL QBs tab and QB box. Last 10 games of passing or rushing yards against today's line,
   drawn with the prop chart (lineBars). Data: qb/nfl.json (season/qb_tab.py). QB names on other tabs open the same box. */
var QBD=null,QBX={},QBM={};
function qbFind(n){if(!QBD||!n)return null;var k=nrm(n),r=null;QBD.games.forEach(function(g){g.qbs.forEach(function(q){if(!r&&nrm(q.name)===k)r={q:q,g:g};});});return r;}
function qbName(n){return (S.sport==='nfl'&&qbFind(n))?'<button type="button" class="qbl" data-act="qbpop" data-qb="'+esc(n)+'">'+esc(n)+'</button>':esc(n);}
function qbMd(d){var p=String(d).split('-');return (+p[1])+'/'+(+p[2]);}
function qbBox(q,ctx){var R=(QBM[q.name]||'pass')==='rush',L=num(R?q.rline:q.line),src=String(R?q.rline_src:q.line_src||'').replace(/\s*\([^()]*\)\s*$/,''),G=q.games||[],lab=R?'rushing yards':'passing yards',
    vals=G.map(function(x){return R?x.ryds:x.yds;}),over=L==null?null:vals.filter(function(v){return v>L;}).length;
  function tb(m,t){var on=(m==='rush')===R;return '<button type="button" class="'+(on?'on':'')+'" aria-pressed="'+on+'" data-act="qbm" data-m="'+m+'" data-qb="'+esc(q.name)+'" data-ctx="'+ctx+'">'+t+'</button>';}
  var h='<div class="qbx"><div class="qbx-tg" role="group" aria-label="Stat">'+tb('pass','Passing')+tb('rush','Rushing')+'</div>';
  h+='<p class="qbx-m">'+(L!=null?'Today: '+L+' '+lab+' ('+esc(src)+').<br><b class="'+(over*2>=vals.length?'up':'dn')+'">Over in '+over+' of his last '+vals.length+'.</b>':esc(src)+'.')+'</p>';
  if(!vals.length)return h+'<div class="small">No games with 5 or more pass attempts saved yet.</div></div>';
  h+=lineBars(vals,L,L==null?null:function(v){return v>L;},q.name+' '+lab,G.map(function(x){return {s:qbMd(x.d)+' '+x.opp,t:x.d+' vs '+x.opp};}),G.map(function(x){return R?x.rline:x.line;}));
  var hd=R?['Date','Opp','Rush yds','Carries','Line then']:['Date','Opp','Yds','C/A','TD','INT','Line then'];
  h+='<div class="scroll qbt2"><table class="smt"><thead><tr>'+hd.map(function(t){return '<th>'+t+'</th>';}).join('')+'</tr></thead><tbody>'+G.slice().reverse().map(function(x){var v=R?x.ryds:x.yds,c=L==null?'':(v>L?'up':'dn'),ln=R?x.rline:x.line;
    return '<tr><td>'+qbMd(x.d)+'</td><td>'+esc(x.opp)+'</td><td class="'+c+'">'+v+'</td>'+(R?'<td>'+x.car+'</td>':'<td>'+esc(x.ca)+'</td><td>'+x.td+'</td><td>'+x.int+'</td>')+'<td>'+(ln!=null?ln:'<span class="mu">·</span>')+'</td></tr>';}).join('')+'</tbody></table></div>';
  if(ctx==='tab')h+='<p class="qbk">Newest game on the right. Green and red compare each game to today\'s line; small black ticks show the line that game had.</p><div class="qbnav"><button type="button" data-act="qbtop">↑ Back to games</button><button type="button" data-act="qbx" data-qb="'+esc(q.name)+'">Close '+esc(q.name)+'</button></div></div>';
  if(ctx==='tab')return h;
  return h+'<p class="qbk">Newest game on the right. Green and red compare each game to today\'s line; small black ticks show the line that game had.</p></div>';}
function qbSub(f){var q=f.q,g=f.g;return [q.team,q.depth,q.status,g.away+' @ '+g.home+(g.time?' '+g.time:'')].filter(Boolean).join(' · ');}
function qbPop(f){return '<div class="pop-h"><div><h3 id="pop-title">'+esc(f.q.name)+'</h3><div class="sub">'+esc(qbSub(f))+'</div></div><button class="x" type="button" data-act="close" aria-label="Close">×</button></div><div class="pop-b">'+qbBox(f.q,'pop')+'</div>';}
function renderQBs(M){if(!QBD)return '<div class="note">Loading starting QBs</div>';
  var h='<div id="qbtop" class="note">Starting QBs, last 10 games with 5 or more pass attempts. Tap a QB for passing or rushing yards against today\'s line. Lines: '+esc(QBD.source)+'. Built '+esc(QBD.built)+'.</div>';
  QBD.games.forEach(function(g){h+='<section class="panel qbg"><div class="qgh">'+esc(g.away)+' @ '+esc(g.home)+'<span>'+(g.date===QBD.date?'Today':esc(g.date))+(g.time?' · '+esc(g.time):'')+'</span></div>';
    g.qbs.forEach(function(q){var o=!!QBX[q.name],L=num(q.line);
      h+='<div class="qbrow" id="qbr-'+esc(nrm(q.name))+'"><button type="button" class="qbn2" data-act="qbx" data-qb="'+esc(q.name)+'" aria-expanded="'+o+'">'+esc(q.name)+'<small>'+esc([q.team,q.depth,q.status].filter(Boolean).join(' · '))+' · '+(L!=null?'line '+L:'no line yet')+'</small></button>'+(o?qbBox(q,'tab'):'')+'</div>';});
    h+='</section>';});
  return h;}
function qbToggle(qn){var open=!QBX[qn];if(open){var f=qbFind(qn),keep={};if(f)f.g.qbs.forEach(function(x){keep[x.name]=1;});Object.keys(QBX).forEach(function(k){if(!keep[k])delete QBX[k];});QBX[qn]=true;}else delete QBX[qn];
  render();var el=document.getElementById('qbr-'+nrm(qn));if(el&&el.scrollIntoView){try{el.scrollIntoView({block:'start',behavior:'smooth'});}catch(e){el.scrollIntoView();}}}
function qbTop(){QBX={};render();var el=document.getElementById('qbtop')||mainEl;if(el&&el.scrollIntoView){try{el.scrollIntoView({block:'start',behavior:'smooth'});}catch(e){el.scrollIntoView();}}}

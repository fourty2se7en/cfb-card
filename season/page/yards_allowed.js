/* Dec 6 (Trina): NFL passing and rushing yards allowed per game, season to date (tlog py and ry from the ESPN box scores),
   with the league rank (1 = fewest allowed). Shown under Game log on every NFL game card. */
function yaTL(code){var st=S.subs[S.sport]||{},TL=st.tlog;if(!TL||!code)return null;return TL[code]||TL[String(code).toUpperCase()]||null;}
function yaAvg(L,k){var v=(L||[]).filter(function(r){return r[k]!=null;}).map(function(r){return +r[k];});return v.length?{a:Math.round(v.reduce(function(t,x){return t+x;},0)/v.length*10)/10,n:v.length}:null;}
function yaRank(k,val){var st=S.subs[S.sport]||{},TL=st.tlog||{},seen=[],vals=[];Object.keys(TL).forEach(function(c){if(!/^[A-Z]{2,4}$/.test(c))return;var L=TL[c];if(seen.indexOf(L)>=0)return;seen.push(L);var a=yaAvg(L,k);if(a)vals.push(a.a);});
  if(!vals.length||val==null)return null;return {r:vals.filter(function(x){return x<val;}).length+1,of:vals.length};}
function yaBlock(g){if(S.sport!=='nfl')return '';var rows=['away','home'].map(function(sd){var T=teamOf(g,sd),L=yaTL(T.code||tShort(T)),p=yaAvg(L,'py'),r=yaAvg(L,'ry');return {T:T,p:p,r:r,pr:p?yaRank('py',p.a):null,rr:r?yaRank('ry',r.a):null};});
  if(!rows.some(function(x){return x.p||x.r;}))return '';
  function c(v,rk){return v?'<b>'+v.a+'</b>'+(rk?'<br><small class="mu">'+ordS(rk.r)+' of '+rk.of+'</small>':''):'<span class="mu">·</span>';}
  function kv(l,v,rk){return '<div><span class="lbl">'+esc(l)+'</span><b>'+(v?v.a:'·')+'</b>'+(rk?' <small class="mu">'+ordS(rk.r)+' of '+rk.of+'</small>':'')+'</div>';}
  return '<div class="blk"><div class="blk-h"><b>Yards allowed per game, season</b><span class="lgd">Rank: 1st = fewest allowed</span></div><div class="kv gl-kv">'+
    rows.map(function(x){var t=tShort(x.T);return kv(t+' pass yds allowed',x.p,x.pr)+kv(t+' rush yds allowed',x.r,x.rr);}).join('')+
    '</div><div class="cap">Opponent net passing yards (after sacks) and rushing yards per game this season ('+rows.map(function(x){return esc(tShort(x.T))+' '+((x.p||x.r||{}).n||0);}).join(', ')+' games), ESPN box scores.</div></div>';}
function ordS(n){var s=['th','st','nd','rd'],v=n%100;return n+(s[(v-20)%10]||s[v]||s[0]);}
function yaGame(code,date){var L=yaTL(code);if(!L)return null;for(var i=0;i<L.length;i++)if(L[i].d===date)return L[i];return null;}

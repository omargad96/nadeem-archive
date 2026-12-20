p = '/tmp/na/index.html'
s = open(p).read()
def rep(old, new):
    global s
    assert old in s, old[:80]
    s = s.replace(old, new, 1)

# ---- 1) HTML: remove top KPIs, add inline containers ----
rep('<div class="grid g4 mt" id="ovKpi"></div>\n', '')
rep('<div class="grid g4" id="ovYt"></div>\n', '<div class="grid g4" id="ovYt"></div>\n  <div id="ovYtInline" class="mt"></div>\n')
rep('<div class="grid g3" id="ovNl"></div>\n', '<div class="grid g3" id="ovNl"></div>\n  <div id="ovNlInline" class="mt"></div>\n')

# ---- 2) header filters next to search ----
rep('''<label class="search"><span aria-hidden="true">⌕</span><input id="q" type="search" placeholder="ابحث في كل الفيديوهات والنشرات: عنوان، مقدّم، برنامج" autocomplete="off"></label>''',
    '''<label class="search"><span aria-hidden="true">⌕</span><input id="q" type="search" placeholder="ابحث في كل الفيديوهات والنشرات: عنوان، مقدّم، برنامج" autocomplete="off"></label>
        <select class="sel hsel" id="hCh" aria-label="القناة"><option value="">كل القنوات والنشرات</option><option value="m">منصت</option><option value="h">المحصّل</option><option value="n">نمير</option><option value="d">نديم</option><option value="nl">النشرات البريدية</option></select>
        <select class="sel hsel" id="hGr" aria-label="المجموعة"></select>''')

# ---- 3) overview render: new cards + inline ----
a = s.index("function renderOv(){")
b = s.index("  $('#ovBars').innerHTML=")
s = s[:a] + """var OV={ch:'',nl:''};
function renderOv(){
  var tv=sum(VID,function(v){return v.v});
  var h=DB.nl.h.camp.length,tL=DB.nl.t.camp||[],iL=DB.nl.i.camp||[];
  var nlOpen=function(L){return sum(L.filter(function(x){return x[5]!=null&&x[6]!=null}),function(x){return Math.round(x[5]*x[6])})};
  $('#ovYt').innerHTML=CHK.map(function(k){
    var l=VID.filter(function(v){return v.ch===k});
    return '<div class="card oc platcard'+(OV.ch===k?' on':'')+'" style="--pc:'+COL[k]+'" data-ch="'+k+'"><h3 style="margin:0;font-size:18px">'+CH[k]+'</h3><div class="pc-total n" style="font-size:26px;font-weight:700">'+fmt(l.length)+' <small style="font-size:13px;font-weight:500;color:var(--muted)">فيديو</small></div><div class="pc-acc n">'+fmt(sum(l,function(v){return v.v}))+' مشاهدة</div><div class="go">'+(OV.ch===k?'إخفاء الحلقات ←':'افتح الحلقات ←')+'</div></div>';
  }).join('');
  $('#ovNl').innerHTML=
   '<div class="card oc nl'+(OV.nl==='h'?' on':'')+'" style="--nc:'+COL.h+'" data-nl="h"><h3>المحصّل</h3><div class="aud">عدد الرسائل <b class="n">'+fmt(h)+'</b></div><div class="pc-total n" style="font-size:24px;font-weight:700;margin-top:6px">'+fmt(nlOpen(DB.nl.h.camp))+'</div><div class="note">مجموع مرات الفتح</div><div class="go">'+(OV.nl==='h'?'إخفاء ←':'افتح ←')+'</div></div>'
  +'<div class="card oc nl'+(OV.nl==='t'?' on':'')+'" style="--nc:'+COL.t+'" data-nl="t"><h3>ثلث</h3><div class="aud">عدد الرسائل <b class="n">'+fmt(tL.length)+'</b></div><div class="pc-total n" style="font-size:24px;font-weight:700;margin-top:6px">'+fmt(nlOpen(tL))+'</div><div class="note">مجموع مرات الفتح</div><div class="go">'+(OV.nl==='t'?'إخفاء ←':'افتح ←')+'</div></div>'
  +'<div class="card oc nl'+(OV.nl==='i'?' on':'')+'" style="--nc:'+COL.i+'" data-nl="i"><h3>إشعار</h3><div class="aud">عدد الرسائل <b class="n">'+fmt(iL.length)+'</b></div><div class="pc-total n" style="font-size:24px;font-weight:700;margin-top:6px">'+fmt(nlOpen(iL))+'</div><div class="note">مجموع مرات الفتح</div><div class="go">'+(OV.nl==='i'?'إخفاء ←':'افتح ←')+'</div></div>';
  renderOvInline();
""" + s[b:]

# ---- 4) inline rendering functions ----
rep("/* ---------- youtube ---------- */", r"""/* ---------- overview inline ---------- */
function renderOvInline(){
  var yi=$('#ovYtInline');
  if(!OV.ch){yi.innerHTML=''}else{
    var k=OV.ch,l=VID.filter(function(v){return v.ch===k}),gs=grpStats(l).slice(0,14);
    var top=l.slice().sort(function(a,b){return b.v-a.v}).slice(0,30);
    yi.innerHTML=card(CH[k],'<span class="n">'+fmt(l.length)+'</span> فيديو','<div class="fset mb">'+gs.map(function(g){return '<button class="chip" data-g="'+esc(g.name)+'">'+esc(g.name)+' <span class="n">'+fmt(g.n)+'</span></button>'}).join('')+'</div><div class="vlist mt">'+top.map(function(v,i){return srow({k:'v',ch:v.ch,tag:CH[v.ch],title:v.t,sub:v.gr,pr:v.p,d:v.d,dur:v.dur,vis:v.vis,views:v.v,url:v.vis==='خاص'?'':fq(v)},i+1,[])}).join('')+'</div><button class="more" id="ovMore">كل فيديوهات '+CH[k]+' ←</button>');
    $$('[data-g]',yi).forEach(function(b){b.onclick=function(){openList(k,b.dataset.g)}});
    $('#ovMore').onclick=function(){openList(k,'')};
  }
  var ni=$('#ovNlInline');
  if(!OV.nl){ni.innerHTML=''}else{
    var nm=OV.nl,L=(DB.nl[nm].camp)||[];
    ni.innerHTML=card('كل رسائل '+NLN[nm],'<span class="n">'+fmt(L.length)+'</span> رسالة','<div class="frow"><input id="oqn" type="search" class="sel" style="min-width:220px;flex:1" placeholder="ابحث في العناوين"><select class="sel" id="oyn"><option value="">كل السنوات</option>'+Object.keys(L.reduce(function(o,x){o[x[3]]=1;return o},{})).sort().reverse().map(function(y){return '<option>'+y+'</option>'}).join('')+'</select></div><div class="tbl mt" id="otn"></div><button class="more" id="ovNlMore">فتح الصفحة الكاملة ←</button>');
    var n=40;
    var draw=function(){
      var tk=toks($('#oqn').value),y=$('#oyn').value;
      var r=L.filter(function(x){return (!y||String(x[3])===y)&&tk.every(function(t){return norm(x[1]).indexOf(t)>-1})});
      $('#otn').innerHTML='<table><thead><tr><th>التاريخ</th><th>العنوان</th><th>المستلمون</th><th>الفتح</th><th>النقر</th></tr></thead><tbody>'+r.slice(0,n).map(function(x){return '<tr><td class="sm n">'+esc(x[0])+'</td><td class="t">'+(x[8]?'<a href="'+esc(x[8])+'" target="_blank" rel="noopener">'+hl(x[1],tk)+'</a>':hl(x[1],tk))+'</td><td class="n">'+(x[5]!=null?fmt(x[5]):'—')+'</td><td class="n">'+(x[6]!=null?pct(x[6]):'—')+'</td><td class="n">'+(x[7]!=null?pct(x[7],2):'—')+'</td></tr>'}).join('')+'</tbody></table>';
    };
    $('#oqn').oninput=function(){n=40;draw()};$('#oyn').onchange=function(){n=40;draw()};draw();
    $('#ovNlMore').onclick=function(){openNl(nm)};
  }
}

/* ---------- youtube ---------- */""")

# ---- 5) overview click handlers: inline instead of jumping ----
rep("""$('#ovYt').onclick=function(e){var c=e.target.closest('[data-ch]');if(c){S.home=c.dataset.ch;renderYtHome();$('#ytHome').hidden=false;$('#ytList').hidden=true;go('yt')}};""",
    """$('#ovYt').onclick=function(e){var c=e.target.closest('[data-ch]');if(c){OV.ch=OV.ch===c.dataset.ch?'':c.dataset.ch;renderOv();var t=$('#ovYtInline');if(OV.ch)t.scrollIntoView({behavior:'smooth',block:'start')}};""")

# ---- 6) youtube list KPIs: videos, views, available, private ----
rep("""$('#ytKpi').innerHTML=kpi('الفيديوهات',fmt(l.length))+kpi('إجمالي المشاهدات',fmt(tv))+kpi('متوسط المشاهدات',l.length?fmt(Math.round(tv/l.length)):'—')+kpi('أعلى فيديو',tp?fmt(tp.v):'—',tp?'<span>'+esc(tp.t)+'</span>':'');""",
    """var av=l.filter(function(v){return v.vis!=='خاص'}).length;
  $('#ytKpi').innerHTML=kpi('عدد الفيديوهات',fmt(l.length),nm)+kpi('عدد المشاهدات',fmt(tv))+kpi('الفيديوهات المتاحة',fmt(av),'عام أو غير مدرج')+kpi('الفيديوهات المقفولة',fmt(l.length-av),'خاص');""")

# ---- 7) header filters: feed global search ----
rep("var SQ={q:'',f:'all',n:60};", "var SQ={q:'',f:'all',gr:'',n:60};")
rep("""  if(!t.length){box.classList.remove('on');return}
  var res=IDX.filter(function(it){return t.every(function(x){return it.h.indexOf(x)>-1})});""",
    """  if(!t.length&&!SQ.f&&!SQ.gr){box.classList.remove('on');return}
  var res=IDX.filter(function(it){return t.every(function(x){return it.h.indexOf(x)>-1})&&(!SQ.gr||(it.k==='v'&&it.ch+'|'+it.sub===SQ.gr))});""")

open(p, 'w').write(s)
print('ok')

import json, datetime, re
from openpyxl import load_workbook

# ---------- build camp data ----------
def iso(v):
    if isinstance(v, datetime.datetime): return v.strftime('%Y-%m-%d')
    return str(v or '')

camp = []
ws = load_workbook('/home/ubuntu/upload/مقالات_نشرة_إشعار.xlsx', read_only=True, data_only=True)['المقالات']
for r in list(ws.iter_rows(values_only=True))[1:]:
    if not r or not r[1]: continue
    d = iso(r[4])
    camp.append([d, str(r[1]), str(r[8] or ''), int(d[:4]) if d else None, '', r[7], r[5], r[6], r[2] or '', None])
camp.sort(key=lambda x: x[0], reverse=True)

extra = (";(function(D){D.nl.i.camp=%s;"
         "})(window.DB);\n") % json.dumps(camp, ensure_ascii=False)
open('/tmp/na/data/db.js', 'a').write(extra)
print('camp rows', len(camp))

# ---------- patch index.html ----------
p = '/tmp/na/index.html'
s = open(p).read()

# 1) newsletter comparison cards
a = s.index("function renderNlCmp(){")
b = s.index("function openNl(k)")
s = s[:a] + """function nlStats(k){var L=DB.nl[k].camp||[];if(!L.length)return null;var o=L.filter(function(x){return x[6]!=null}),c=L.filter(function(x){return x[7]!=null});
  var avg=function(a,i){return a.reduce(function(t,x){return t+x[i]},0)/(a.length||1)};
  return {n:L.length,o:avg(o,6),c:avg(c,7),rec:L[0][5]};}
function renderNlCmp(){
  var t=nlStats('t'),i=nlStats('i'),hh=DB.nl.h,hs={};hh.summary.forEach(function(r){hs[r[0]]=r[1]});
  var items=[['h','المحصّل',fmt(hh.camp.length)+' حملة','متوسط الفتح '+pct(hs['متوسط نسبة الفتح (كل الحملات)'])],
   ['t','ثلث',t?fmt(t.n)+' حملة':'لم تُرفع البيانات',t?'متوسط الفتح '+pct(t.o):''],
   ['i','إشعار',i?fmt(i.n)+' مقال':'لم تُرفع البيانات',i?'متوسط الفتح '+pct(i.o):'']];
  $('#nlCmp').innerHTML=items.map(function(x){return '<div class="card oc nl'+(curNl===x[0]?' on':'')+'" style="--nc:'+COL[x[0]]+'" data-nl="'+x[0]+'"><h3>'+x[1]+'</h3><div class="aud n">'+x[2]+'</div><div class="note">'+x[3]+'</div><div class="go">افتح التفاصيل ←</div></div>'}).join('');
}
""" + s[b:]

# 2) generic newsletter section: same as المحصّل for h, t, i
a = s.index("function renderNl(k){")
b = s.index("  $$('input[data-slot]'")
new = r"""function renderNl(k){
  var el=$('#nlBody'),h='',hh=DB.nl[k],L=(hh&&hh.camp)||[];
  if(!L.length){
    h+='<div class="slot mt"><h3>'+esc(NLN[k])+'</h3><p>لم تُرفع بعد بيانات أعداد '+esc(NLN[k])+'.</p></div>';
    el.innerHTML=h;return;
  }
  var uni={},re=0;L.forEach(function(x){if(uni[x[1]])re++;uni[x[1]]=1});
  var avg=function(a,i){return a.length?a.reduce(function(t,x){return t+x[i]},0)/a.length:null};
  var ops=L.filter(function(x){return x[6]!=null}),clk=L.filter(function(x){return x[7]!=null});
  var mo=avg(ops,6),mc=avg(clk,7);
  var by={};L.forEach(function(x){var y=x[3];by[y]=by[y]||{n:0,o:0,k:0};by[y].n++;by[y].o+=x[6]||0;by[y].k++});
  var ys=Object.keys(by).sort().map(function(y){var n=L.filter(function(x){return String(x[3])===y&&x[6]!=null});return {y:+y,n:by[y].n,o:avg(n,6)}});
  h+='<div class="grid g4">'+kpi('عدد الأعداد المرسلة',fmt(L.length),(re?'منها '+fmt(re)+' أُعيد إرساله':'الكل مميز'))+kpi('متوسط نسبة الفتح',pct(mo),'من كل ١٠٠ شخص وصلتهم الرسالة، فتحها نحو '+fmt(Math.round((mo||0)*100)))+kpi('متوسط نسبة النقر',pct(mc,2),'من كل ١٠٠ شخص وصلتهم الرسالة، ضغط نحو '+pct(mc,2).replace('%','')+' على رابط فيها')+kpi('المستلمون في آخر عدد',fmt(L[0][5]))+'</div>';
  h+=card('الفتح حسب السنة','متوسط نسبة الفتح وعدد الحملات','<div class="bars">'+bars(ys.map(function(x){return {n:String(x.y),v:x.o,t:pct(x.o),s:fmt(x.n)+' حملة'}}),COL[k])+'</div>');
  var cats={},yrs={};L.forEach(function(c){if(c[2])cats[c[2]]=1;yrs[c[3]]=1});
  var hasC=Object.keys(cats).length>0;
  h+=card('كل الحملات','<span class="n">'+fmt(L.length)+'</span> حملة','<div class="frow"><input id="'+k+'q" type="search" class="sel" style="min-width:220px;flex:1" placeholder="ابحث في العناوين"><select class="sel" id="'+k+'y"><option value="">كل السنوات</option>'+Object.keys(yrs).sort().reverse().map(function(y){return '<option>'+y+'</option>'}).join('')+'</select>'+(hasC?'<select class="sel" id="'+k+'c"><option value="">كل التصنيفات</option>'+Object.keys(cats).sort().map(function(c){return '<option>'+esc(c)+'</option>'}).join('')+'</select>':'')+'<select class="sel" id="'+k+'s"><option value="d">الأحدث</option><option value="o">الأعلى فتحًا</option><option value="c">الأعلى نقرًا</option></select><span class="count" id="'+k+'n"></span></div><div class="tbl mt" id="'+k+'t"></div><button class="more" id="'+k+'m">اعرض المزيد</button>');
  el.innerHTML=h;
  var n=60;
  var draw=function(){
    var tk=toks($('#'+k+'q').value),y=$('#'+k+'y').value,c=hasC?$('#'+k+'c').value:'',so=$('#'+k+'s').value;
    var l=L.filter(function(x){return (!y||String(x[3])===y)&&(!c||x[2]===c)&&tk.every(function(t){return norm(x[1]).indexOf(t)>-1})});
    l.sort(function(a,b){return so==='o'?(b[6]||0)-(a[6]||0):so==='c'?(b[7]||0)-(a[7]||0):(b[0]||'').localeCompare(a[0]||'')});
    $('#'+k+'n').textContent=fmt(l.length)+' حملة';
    $('#'+k+'t').innerHTML='<table><thead><tr><th>التاريخ</th><th>العنوان</th>'+(hasC?'<th>التصنيف</th>':'')+'<th>المستلمون</th><th>الفتح</th><th>النقر</th></tr></thead><tbody>'+l.slice(0,n).map(function(x){return '<tr><td class="sm n">'+esc(x[0])+'</td><td class="t">'+(x[8]?'<a href="'+esc(x[8])+'" target="_blank" rel="noopener">'+hl(x[1],tk)+'</a>':hl(x[1],tk))+'</td>'+(hasC?'<td class="sm">'+esc(x[2])+'</td>':'')+'<td class="n">'+fmt(x[5])+'</td><td class="n">'+(x[6]!=null?pct(x[6]):'—')+'</td><td class="n">'+(x[7]!=null?pct(x[7],2):'—')+'</td></tr>'}).join('')+'</tbody></table>';
    $('#'+k+'m').style.display=l.length>n?'block':'none';
  };
  [k+'q',k+'y',k+'c',k+'s'].forEach(function(id){var e=$('#'+id);if(e)e.oninput=function(){n=60;draw()}});
  $('#'+k+'m').onclick=function(){n+=60;draw()};draw();
}
"""
s = s[:a] + new + s[b:]

# 3) global search: include thulth and ishaar campaigns
s = s.replace("['t','i'].forEach(function(nk){(DB.nl[nk].camp||[])", "['t','i'].forEach(function(nk){((DB.nl[nk]||{}).camp||[])")

# 4) header count of newsletters = h + t + i
open(p, 'w').write(s)
print('patched')

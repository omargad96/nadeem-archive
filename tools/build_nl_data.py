import json, datetime, re
from openpyxl import load_workbook

def iso(v):
    if isinstance(v, datetime.datetime): return v.strftime('%Y-%m-%d')
    return str(v or '')

def num(v):
    try: return float(v)
    except: return None

# ثلث = نشرات نديم: [date, title, category, year, '', recipients, open, click, url, null]
camp_t = []
ws = load_workbook('/home/ubuntu/upload/نشراتنديم-الروابطوعددالفتح(1).xlsx', read_only=True, data_only=True)['النشرات']
for r in list(ws.iter_rows(values_only=True))[1:]:
    if not r or not r[1]: continue
    d = iso(r[2])
    rec, op, cl = num(r[6]), num(r[4]), num(r[3])
    camp_t.append([d, str(r[1]).strip(), '', int(d[:4]) if d else None, '',
                   int(rec) if rec is not None else None, op, (cl / rec) if (cl is not None and rec) else None,
                   r[3 + 0] and (str(r[3]) if str(r[3]).startswith('http') else None), None])
# column check: r = (#, title, date, url, opened, clicks, recipients, open_rate)
camp_t = []
for r in list(ws.iter_rows(values_only=True))[1:]:
    if not r or not r[1] or not str(r[1]).startswith('http') and not str(d if False else r[2] or '').startswith(('20','19')): continue
    _, title, d, url, opened, clicks, rec, rate = (list(r) + [None]*8)[:8]
    d = iso(d)
    rec, opened, clicks = num(rec), num(opened), num(clicks)
    camp_t.append([d, str(title).strip(), '', int(d[:4]) if d[:4].isdigit() else None, '',
                   int(rec) if rec is not None else None, (opened / rec) if (opened is not None and rec) else None,
                   (clicks / rec) if (clicks is not None and rec) else None,
                   url if isinstance(url, str) and url.startswith('http') else None, None])
camp_t.sort(key=lambda x: x[0], reverse=True)

# إشعار: [date, name, edition, year, '', audience, open, click, url, null]
camp_i = []
ws = load_workbook('/home/ubuntu/upload/مقالات_نشرة_إشعار.xlsx', read_only=True, data_only=True)['المقالات']
for r in list(ws.iter_rows(values_only=True))[1:]:
    if not r or not r[1]: continue
    d = iso(r[4])
    camp_i.append([d, str(r[1]), str(r[8] or ''), int(d[:4]) if d else None, '', r[7], r[5], r[6], r[2] or '', None])
camp_i.sort(key=lambda x: x[0], reverse=True)

p = '/tmp/na/data/db.js'
s = open(p).read()
i = s.find(';(function(D){D.nl.')
if i > -1: s = s[:i]
if not s.endswith('\n'): s += '\n'
s += ';(function(D){D.nl.t.camp=%s;D.nl.i.camp=%s;})(window.DB);\n' % (
    json.dumps(camp_t, ensure_ascii=False), json.dumps(camp_i, ensure_ascii=False))
open(p, 'w').write(s)
print('t', len(camp_t), 'i', len(camp_i))
print(camp_t[:2])

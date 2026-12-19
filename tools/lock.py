#!/usr/bin/env python3
"""يقفل بيانات اللوحة بكلمة مرور تكتبها أنت على جهازك (لا تُرسل لأحد).
الاستخدام:  pip install cryptography  ثم  python tools/lock.py
ينتج data/vault.json (مشفّر AES-256-GCM) ويحذف data/db.js وملفات data/issues/*.csv من المجلد.
"""
import base64, getpass, json, os, sys
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')
src = open(os.path.join(root, 'db.js'), encoding='utf-8').read().strip()
db = json.loads(src[len('window.DB='):].rstrip(';'))
db['issues'] = {}
for k in ('thulth', 'ishaar'):
    p = os.path.join(root, 'issues', k + '.csv')
    if os.path.exists(p):
        db['issues'][k] = open(p, encoding='utf-8').read()
pw = getpass.getpass('كلمة المرور: ')
if len(pw) < 10 or pw != getpass.getpass('أعدها للتأكيد: '):
    sys.exit('كلمة المرور قصيرة (أقل من 10 أحرف) أو غير متطابقة')
salt, iv, it = os.urandom(16), os.urandom(12), 300000
key = PBKDF2HMAC(hashes.SHA256(), 32, salt, it).derive(pw.encode())
ct = AESGCM(key).encrypt(iv, json.dumps(db, ensure_ascii=False, separators=(',', ':')).encode(), None)
b = lambda x: base64.b64encode(x).decode()
json.dump({'salt': b(salt), 'iv': b(iv), 'iter': it, 'ct': b(ct)}, open(os.path.join(root, 'vault.json'), 'w'))
os.remove(os.path.join(root, 'db.js'))
for k in ('thulth', 'ishaar'):
    p = os.path.join(root, 'issues', k + '.csv')
    if os.path.exists(p): os.remove(p)
print('تم: data/vault.json. ارفع المجلد كله على جيت هاب.')

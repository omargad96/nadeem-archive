import hashlib, sys
p = '/tmp/na/index.html'
s = open(p).read()

CODE_OLD = """async function boot(){
  var vault=null;"""
CODE_NEW = """async function boot(){
  if(sessionStorage.getItem('ul')!=='1'){
    var g=$('#gate');g.classList.add('on');
    var sha=async function(t){var b=await crypto.subtle.digest('SHA-256',new TextEncoder().encode('eshaar:'+t));return Array.prototype.map.call(new Uint8Array(b),function(x){return x.toString(16).padStart(2,'0')}).join('')};
    var ok=async function(){
      var pw=$('#gpw').value;if(!pw)return;
      $('#ger').textContent='';
      if(await sha(pw)===GATE_HASH){sessionStorage.setItem('ul','1');g.classList.remove('on');boot()}
      else $('#ger').textContent='كلمة المرور غير صحيحة';
    };
    $('#gbtn').onclick=ok;
    $('#gpw').addEventListener('keydown',function(e){if(e.key==='Enter')ok()});
    $('#gpw').focus();return;
  }
  var vault=null;"""

if 'GATE_HASH' not in s:
    assert CODE_OLD in s
    s = s.replace(CODE_OLD, CODE_NEW)
    s = s.replace("var curNl='';", "var GATE_HASH='__GATE_HASH__';\nvar curNl='';", 1)
    if '__GATE_HASH__' not in s:
        s = s.replace("var ISS={thulth:[],ishaar:[]};", "var GATE_HASH='__GATE_HASH__';\nvar ISS={thulth:[],ishaar:[]};", 1)
    open(p, 'w').write(s)

if len(sys.argv) > 1:
    h = hashlib.sha256(('eshaar:' + sys.argv[1]).encode()).hexdigest()
    import re
    s = re.sub(r"GATE_HASH='(?:__GATE_HASH__|[a-f0-9]{64})'", "GATE_HASH='%s'" % h, open(p).read())
    open(p, 'w').write(s)
    print('password set')
else:
    print('gate added')

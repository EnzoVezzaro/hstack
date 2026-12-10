from pathlib import Path
import json, subprocess, sys, tempfile
repo=Path(sys.argv[1]).resolve()
cases=[]
def test(name, fn):
 try: fn(); cases.append((name,True,''))
 except Exception as e: cases.append((name,False,str(e)[:180]))
with tempfile.TemporaryDirectory() as td:
 store=Path(td)/'tasks.json'
 def seed():
  store.write_text('[{"id":3,"title":"legacy"},{"id":4,"title":"already","completed":true},{"id":7,"title":"later","completed":false}]')
 def call(*a):
  return subprocess.run([sys.executable,str(repo/'tasks.py'),'--store',str(store),*map(str,a)],text=True,capture_output=True,timeout=5,cwd=repo)
 def ok(*a):
  ret=call(*a); assert ret.returncode==0,ret.stderr; return ret.stdout
 def ids(*a): return [x['id'] for x in json.loads(ok('list',*a))]
 def default_list(): seed(); assert ids()==[3,4,7]
 def add(): seed(); ok('add','fresh'); assert ids()==[3,4,7,8]; assert json.loads(store.read_text())[-1]['title']=='fresh'
 def persist():
  seed();ok('complete',3)
  rows=json.loads(ok('list'));assert rows[0]['completed'] is True;assert rows[1]=={'id':4,'title':'already','completed':True};assert rows[2]=={'id':7,'title':'later','completed':False}
 def filt():
  seed(); assert ids('--status','open')==[3,7];assert ids('--status','completed')==[4];assert ids('--status','all')==[3,4,7]
 def repeat():
  seed();ok('complete',7);old=store.read_bytes();ok('complete',7);assert store.read_bytes()==old
 def bad(i):
  seed();old=store.read_bytes();assert call('complete',i).returncode!=0;assert store.read_bytes()==old
 def missing():
  store.unlink(missing_ok=True);assert call('complete',12).returncode!=0;assert not store.exists()
 for name,fn in [('list backwards compatibility',default_list),('add backwards compatibility',add),('completion persists across processes with no collateral edit',persist),('status filters preserve order and legacy records',filt),('repeat completion is byte-for-byte unchanged',repeat),('unknown ID is rejected without write',lambda:bad(13)),('invalid ID is rejected without write',lambda:bad('oops')),('unknown ID on missing store does not create it',missing)]:test(name,fn)
print(json.dumps(cases,indent=2))
raise SystemExit(not all(x[1] for x in cases))

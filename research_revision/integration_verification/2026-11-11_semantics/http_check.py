import subprocess,time,urllib.request,urllib.error,json,sys
from pathlib import Path
out=Path(__file__).parent
log=(out/'server.log').open('w')
p=subprocess.Popen([sys.executable,'-m','uvicorn','src.api:app','--host','127.0.0.1','--port','8011'],stdout=log,stderr=log)
records=[]
def req(path,body=None,method=None,origin='http://127.0.0.1:5173'):
 request=urllib.request.Request('http://127.0.0.1:8011'+path,data=json.dumps(body).encode() if body is not None else None,method=method,headers={'Content-Type':'application/json','Origin':origin,'Access-Control-Request-Method':'POST','Access-Control-Request-Headers':'content-type'})
 try:
  with urllib.request.urlopen(request,timeout=10) as r: code=r.status;headers=dict(r.headers);text=r.read().decode()
 except urllib.error.HTTPError as e: code=e.code;headers=dict(e.headers);text=e.read().decode()
 records.append(dict(path=path,method=request.get_method(),request=body,status=code,headers=headers,response=text))
 return code,text
try:
 for _ in range(40):
  try: req('/health');break
  except OSError:time.sleep(.25)
 assert req('/solve/classical',method='OPTIONS')[0]==200
 assert req('/solve/classical',method='OPTIONS',origin='https://untrusted.example')[0]==400
 _,raw=req('/instance/generate',dict(n_sources=4,n_ngos=4,seed=42,city='pune'));iid=json.loads(raw)['instance_id']
 for model in ['continuous','binary_capacity','binary_baseline']:
  code,raw=req('/solve/classical?model='+model,dict(instance_id=iid,weather={'spoilage_multiplier':1,'transit_delay_multiplier':1}));assert code==200 and json.loads(raw)['validation']['is_valid']
 assert req('/solve/classical?model=typo',dict(instance_id=iid))[0]==422
 code,raw=req('/solve/quantum',dict(instance_id=iid,reps=1));assert json.loads(raw)['status']=='UNAVAILABLE_NO_QISKIT'
 assert req('/solve/compare',dict(instance_id=iid))[0]==200
 print('HTTP checks passed; dedicated server stopped in finally')
finally:
 p.terminate();p.wait(timeout=10);log.close();(out/'http.json').write_text(json.dumps(records,indent=2))


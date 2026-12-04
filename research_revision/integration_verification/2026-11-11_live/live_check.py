import json,urllib.request,urllib.error,time,concurrent.futures
from pathlib import Path
out=Path('research_revision/integration_verification/2026-11-11_live')
records=[]
def request(path,payload=None,method=None):
 data=None if payload is None else json.dumps(payload).encode()
 req=urllib.request.Request('http://127.0.0.1:8000'+path,data=data,method=method,headers={'Content-Type':'application/json','Origin':'http://127.0.0.1:5173','Access-Control-Request-Method':'POST'})
 t=time.perf_counter()
 try:
  with urllib.request.urlopen(req,timeout=30) as r: status=r.status;headers=dict(r.headers);body=json.loads(r.read() or b'{}')
 except urllib.error.HTTPError as e: status=e.code;headers=dict(e.headers);body=e.read().decode()
 records.append(dict(path=path,request=payload,status=status,response=body,headers=headers,elapsed=time.perf_counter()-t))
 return body
try:
 assert request('/health')['status']=='ok'
 inst=request('/instance/generate',{'n_sources':4,'n_ngos':4,'seed':42,'city':'pune'})
 iid=inst['instance_id']
 for model in ['continuous','binary_capacity','binary_baseline']:
  r=request('/solve/classical?model='+model,{'instance_id':iid,'weather':{'spoilage_multiplier':1,'transit_delay_multiplier':1}})
  assert r['status']=='Optimal'
 request('/solve/quantum',{'instance_id':iid,'reps':1,'weather':{'spoilage_multiplier':1,'transit_delay_multiplier':1}})
 request('/solve/compare',{'instance_id':iid,'weather':{'spoilage_multiplier':1,'transit_delay_multiplier':1}})
 request('/solve/classical',{'instance_id':'missing'})
 request('/instance/generate',{'n_sources':0,'n_ngos':4})
 with concurrent.futures.ThreadPoolExecutor() as pool:
  future=pool.submit(request,'/solve/classical',{'instance_id':iid,'weather':{'spoilage_multiplier':1,'transit_delay_multiplier':1}})
  request('/health');future.result()
 with urllib.request.urlopen('http://127.0.0.1:5173',timeout=10) as r: print('Frontend HTTP',r.status)
 print([(r['path'],r['status']) for r in records])
finally: (out/'http_evidence.json').write_text(json.dumps(records,indent=2))

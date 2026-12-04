import os,sys,time,json,subprocess,urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path.cwd(); OUT=Path(__file__).parent.resolve()/'recheck'; OUT.mkdir(exist_ok=True); records=[];logs=[];children=[]; saved={p:p.read_bytes() for p in (ROOT/"data").glob("*.json")}
def start_backend(interpreter="C:/Python313/python.exe"):
 f=(OUT/'backend.log').open('a');p=subprocess.Popen([interpreter,'-m','uvicorn','src.api:app','--host','127.0.0.1','--port','8012'],stdout=f,stderr=f);children.append(p)
 for _ in range(60):
  try:urllib.request.urlopen('http://127.0.0.1:8012/health');return p
  except OSError:time.sleep(.2)
 raise RuntimeError('backend unavailable')
try:
 backend=start_backend();env=os.environ.copy();env['VITE_API_BASE_URL']='http://127.0.0.1:8012'
 f=(OUT/'frontend.log').open('w');front=subprocess.Popen(['cmd','/c','npm run dev -- --host 127.0.0.1 --port 5174 --strictPort'],cwd=ROOT/'frontend',env=env,stdout=f,stderr=f);children.append(front)
 for _ in range(60):
  try:urllib.request.urlopen('http://127.0.0.1:5174');break
  except OSError:time.sleep(.2)
 with sync_playwright() as pw:
  browser=pw.chromium.launch(channel='chrome',headless=True);page=browser.new_page(viewport={'width':1440,'height':1100})
  page.on('console',lambda msg:logs.append({'type':msg.type,'text':msg.text}))
  def record(r):
   if r.url.startswith('http://127.0.0.1:8012'):
    try:records.append({'url':r.url,'status':r.status,'body':r.json()})
    except Exception:pass
  page.on('response',record)
  page.goto('http://127.0.0.1:5174');page.get_by_role('button',name='Seva Sahayog Foundation • Kothrud Login →').click()
  page.get_by_role('button',name='Generate Pune Instance',exact=True).click();page.get_by_role('button',name='Quantum Solver',exact=True).click()
  for model in ['continuous','binary_capacity','binary_baseline']:
   page.locator('select').select_option(model)
   with page.expect_response(lambda r:'/solve/classical?' in r.url) as response:page.get_by_role('button',name='Solve with Classical',exact=True).click()
   result=response.value.json();assert result['status']=='Optimal';page.get_by_text(f"{result['objective_value']:.2f}",exact=True).first.wait_for()
   page.screenshot(path=str(OUT/(model+'.png')),full_page=True)
  count=[0]
  def delayed(route):
   count[0]+=1;time.sleep(2);route.continue_()
  page.route('**/solve/classical?*',delayed)
  page.get_by_role('button',name='Solve with Classical',exact=True).dblclick(force=True)
  page.wait_for_timeout(2500)
  assert count[0]==1, count
  page.unroute('**/solve/classical?*',delayed)
  (OUT/'repeated_submission.json').write_text(json.dumps({'requests':count[0],'delay_seconds':2,'method':'browser intercepted delay, real API response'}))
  with page.expect_response(lambda r:'/solve/compare' in r.url) as response:page.get_by_role('button',name='Run Full Solver Comparison',exact=True).click()
  result=response.value.json();assert result['qaoa']['status']=='UNAVAILABLE_NO_QISKIT'
  page.get_by_text('Unavailable (Qiskit missing)',exact=True).wait_for();page.screenshot(path=str(OUT/'comparison.png'),full_page=True)
  backend.terminate();backend.wait(timeout=10);backend=start_backend(sys.executable)
  generated=page.request.post('http://127.0.0.1:8012/instance/generate',data={'n_sources':1,'n_ngos':1,'seed':42,'city':'pune'}).json()
  smoke=page.request.post('http://127.0.0.1:8012/solve/quantum',data={'instance_id':generated['instance_id'],'reps':1,'maxiter':5,'weather':{'spoilage_multiplier':1,'transit_delay_multiplier':1}},timeout=60000)
  (OUT/'qaoa_smoke.json').write_text(json.dumps(smoke.json(),indent=2));assert smoke.json()['status']=='SUCCESS'
  def small(route):route.continue_(post_data=json.dumps({'n_sources':1,'n_ngos':1,'seed':42,'city':'pune'}))
  def bounded(route):
   body=route.request.post_data_json;body['reps']=1;body['maxiter']=5;route.continue_(post_data=json.dumps(body))
  page.route('**/instance/generate',small);page.route('**/solve/quantum',bounded)
  page.get_by_role('button',name='Scenario Setup',exact=True).click();page.get_by_role('button',name='Regenerate Pune Scenario',exact=True).click();page.get_by_role('button',name='Quantum Solver',exact=True).click()
  with page.expect_response(lambda r:'/solve/quantum' in r.url) as response:page.get_by_role('button',name='Run Quantum QAOA (Simulated)',exact=True).click()
  result=response.value.json();assert result['status']=='SUCCESS';page.get_by_text(f"{result['objective_value']:.2f}",exact=True).first.wait_for();page.screenshot(path=str(OUT/'qaoa_browser.png'),full_page=True)
  page.unroute('**/instance/generate',small);page.unroute('**/solve/quantum',bounded)
  backend.terminate();backend.wait(timeout=10)
  page.get_by_role('button',name='Solve with Classical',exact=True).click();page.get_by_text('Something went wrong',exact=True).wait_for();page.screenshot(path=str(OUT/'backend_loss.png'),full_page=True)
  backend=start_backend();page.get_by_role('button',name='Scenario Setup',exact=True).click();page.get_by_role('button',name='Regenerate Pune Scenario',exact=True).click();page.get_by_role('button',name='Quantum Solver',exact=True).click();page.get_by_role('button',name='Solve with Classical',exact=True).click();page.get_by_text('mass flow score (kg basis)',exact=True).wait_for();page.screenshot(path=str(OUT/'recovery.png'),full_page=True)
  browser.close()
finally:
 for path,data in saved.items():path.write_bytes(data)
 (OUT/'browser_network.json').write_text(json.dumps(records,indent=2));(OUT/'console.json').write_text(json.dumps(logs,indent=2))
 for p in children:
  if p.poll() is None:subprocess.run(['taskkill','/PID',str(p.pid),'/T','/F'],capture_output=True)

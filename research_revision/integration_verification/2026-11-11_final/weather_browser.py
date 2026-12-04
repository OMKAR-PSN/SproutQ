import os,sys,time,json,subprocess,urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path.cwd(); OUT=Path(__file__).parent.resolve()/'weather_recheck'; OUT.mkdir(exist_ok=True); records=[];logs=[];children=[]; saved={p:p.read_bytes() for p in (ROOT/"data").glob("*.json")}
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
  page.get_by_text('API connected',exact=True).wait_for()
  page.screenshot(path=str(OUT/'connected.png'),full_page=True)
  def stale(route):
   response=route.fetch();body=response.json();body.update(source_label='Recorded synthetic stale test fixture',observed_at=1000,age_seconds=4000,stale=True);route.fulfill(response=response,json=body)
  page.route('**/weather/analysis*',stale);page.reload();page.get_by_role('button',name='Generate Pune Instance',exact=True).click();page.get_by_role('button',name='Quantum Solver',exact=True).click();page.get_by_text('age 4000s',exact=False).wait_for();page.screenshot(path=str(OUT/'stale_weather.png'),full_page=True)
  page.unroute('**/weather/analysis*',stale)
  page.route('**/weather/analysis*',lambda route:route.abort());page.route('**/weather/current*',lambda route:route.abort());page.reload();page.get_by_role('button',name='Generate Pune Instance',exact=True).click();page.get_by_role('button',name='Quantum Solver',exact=True).click();page.get_by_text('Weather unavailable',exact=False).first.wait_for();page.screenshot(path=str(OUT/'missing_weather.png'),full_page=True)
  browser.close()
finally:
 for path,data in saved.items():path.write_bytes(data)
 (OUT/'browser_network.json').write_text(json.dumps(records,indent=2));(OUT/'console.json').write_text(json.dumps(logs,indent=2))
 for p in children:
  if p.poll() is None:subprocess.run(['taskkill','/PID',str(p.pid),'/T','/F'],capture_output=True)

import sys,json,time,csv,hashlib,platform,os,importlib.metadata as md,subprocess,shutil
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from src.classical_solver import solve
R=Path(__file__).resolve().parents[1]
for p in Path('data').glob('*.json'): shutil.copy2(p,R/'data/original'/p.name)
meta={'python':sys.version,'platform':platform.platform(),'logical_cpus':os.cpu_count(),'commit':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'working_tree':subprocess.check_output(['git','status','--short'],text=True),'versions':{}}
for p in ['numpy','scipy','pulp','matplotlib','qiskit','qiskit-aer','qiskit-algorithms','qiskit-optimization']:
 try: meta['versions'][p]=md.version(p)
 except md.PackageNotFoundError: meta['versions'][p]='not installed'
rows=[]
for p in (R/'data/original').glob('*.json'):
 inst=json.loads(p.read_text()); t=time.perf_counter(); result=solve(inst); elapsed=time.perf_counter()-t
 row={'instance':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'sources':len(inst['sources']),'ngos':len(inst['ngos']),'end_to_end_sec':elapsed,**{k:v for k,v in result.items() if k!='assignments'}}
 rows.append(row)
 (R/'results/raw'/f'{p.stem}_lp.json').write_text(json.dumps(result,indent=2))
with (R/'results/raw/lp_preliminary.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
(R/'results/raw/environment.json').write_text(json.dumps(meta,indent=2))
print(json.dumps(rows,indent=2))

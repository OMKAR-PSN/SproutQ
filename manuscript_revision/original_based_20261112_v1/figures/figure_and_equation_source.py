from pathlib import Path
import json, csv, re, copy, hashlib, sys
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'manuscript_revision/original_based_20261112_v1'
for sub in ('figures','equations','tables','rendered'): (OUT/sub).mkdir(parents=True,exist_ok=True)
B=json.loads((ROOT/'sanket_2026/results/02_classical_baselines.json').read_text())
Q=json.loads((ROOT/'sanket_2026/results/03_qubo_verification.json').read_text())
RUNS=Q['qaoa']['p1_multiseed']+[Q['qaoa']['p2_seed42']]
EQS=[['S=\\operatorname{round}_2[\\operatorname{clip}(A,0.85,3.5)]', 'A=1+0.075\\max(T-24,0)', '\\quad+0.006\\max(H-60,0)'], ['\\phi=\\operatorname{round}_2[\\operatorname{clip}(B,1,2.2)]', 'B=1+0.018\\min(R,60)+0.10\\mathbf{1}_{W>40}'], ['u_i=\\max\\left(0.1,1-\\frac{e_i}{48\\max(0.5,1+(S-1)a_i)}\\right)'], ['\\max_y\\ \\sum_{(i,j)\\in E}y_{ij}[10+5u_i p_j-0.1D_{ij}\\phi]'], ['\\sum_j y_{ij}\\leq s_i,\\quad\\sum_i y_{ij}\\leq\\min(d_j,b_j),', '0\\leq y_{ij}\\leq150\\quad ((i,j)\\in E)'], ['g_{ij}=10s_i/100+5u_i p_j-0.1D_{ij}\\phi,', 'U(x)=\\sum_{(i,j)\\in E}g_{ij}x_{ij}'], ['\\sum_jx_{ij}\\leq1,\\quad x_{ij}\\in\\{0,1\\}'], ['\\mathcal{E}_0(x)=-U(x)+P\\sum_i\\sum_{j<k}x_{ij}x_{ik}'], ['M=\\max_{(i,j)\\in E}|g_{ij}|,', 'P=3Mm\\ (M>0),\\qquad P=1\\ (M=0)'], ['U_0^*=\\sum_i\\max\\left(0,\\max_{j\\in J_i}g_{ij}\\right)'], ['\\sum_i s_i x_{ij}\\leq b_j\\quad (\\mathrm{each\\ recipient}\\ j)'], ['\\mathcal{E}(x,z)=-U(x)+P_1\\sum_i\\sum_{j<k}x_{ij}x_{ik}', '\\quad+P_2\\sum_j\\left(\\sum_iq_ix_{ij}+z_j-C_j\\right)^2'], ['x_k=(1-Z_k)/2,', '\\mathcal{E}=\\alpha+\\sum_kh_kZ_k+\\sum_{k<\\ell}J_{k\\ell}Z_kZ_\\ell'], ['\\operatorname{Gap}(\\%)=100\\,\\frac{U^*-U(\\hat{x})}{|U^*|}']]
def csvsave(name,rows):
 with (OUT/'tables'/name).open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def selected():
 specs=[('instance_4x4','lp_fixed_urgency_nominal'),('instance_4x4','lp_weather_urgency_only_heatwave_forecast'),('instance_bottleneck','lp_fixed_urgency_nominal'),('instance_bottleneck','lp_weather_urgency_only_heatwave_forecast'),('synth_capacity_binding_small','lp_fixed_urgency_nominal'),('synth_capacity_binding_small','binary_separable_nominal'),('synth_capacity_binding_small','binary_capacity_constrained_nominal')]
 specs += [(i,m) for i in ['pune_12x16_tight_heatwave_forecast','delaware_10x10_july_heat_forecast'] for m in ['lp_fixed_urgency_nominal','binary_capacity_constrained_nominal']]
 return [next(r for r in B['results'] if (r['instance'],r['baseline'])==s) for s in specs]
def assets():
 import matplotlib
 matplotlib.use('Agg')
 import matplotlib.pyplot as plt
 from matplotlib.patches import FancyBboxPatch
 plt.rcParams.update({'font.family':'DejaVu Serif','font.size':8,'mathtext.fontset':'stix','svg.fonttype':'none'})
 def save(fig,name,folder='figures'):
  for ext in ['png','svg','pdf']:fig.savefig(OUT/folder/f'{name}.{ext}',dpi=600,bbox_inches='tight',pad_inches=.025,facecolor='white')
  plt.close(fig)
 for n,lines in enumerate(EQS,1):
  fig=plt.figure(figsize=(3.0,.23*len(lines)+.08));ax=fig.add_axes([0,0,1,1]);ax.axis('off')
  for k,line in enumerate(lines):ax.text(.01,1-(k+.5)/len(lines),'$'+line+'$',fontsize=10,va='center')
  save(fig,f'eq_{n:02d}','equations')
 (OUT/'equations/equations.tex').write_text('\\documentclass{article}\n\\usepackage{amsmath,amssymb}\n\\begin{document}\n'+'\n'.join('\\begin{equation}\\begin{aligned}'+r'\\'.join(lines)+'\\end{aligned}\\tag{'+str(i)+'}\\end{equation}' for i,lines in enumerate(EQS,1))+'\n\\end{document}',encoding='utf-8')
 defs=['T degrees C; H percent; S dimensionless','R mm/h, W km/h; friction dimensionless','e expiry hours; a category sensitivity','y kg; D km; p priority; weighted utility','s,d,b kg; 150-kg per-edge bound','g batch reward; U original atomic utility','binary x; source exclusivity','baseline minimized energy; P exclusivity penalty','M maximum absolute reward; m recipient count','source-wise exact baseline optimum; empty J contributes zero','shared storage b kg; whole-batch s kg','q=s/40; C=b/40 integer units; z exact slack; P1,P2 penalties','Z spin; alpha constant offset; h,J Ising coefficients','decoded feasible utility; nonzero exact reference U*']
 index=['# Equation index','Images are not native editable Word math. PNG exports are 600 dpi with vector masters.']
 for i,lines in enumerate(EQS,1):
  section='III' if i<=5 else 'IV' if i<=13 else 'V'
  code='src/weather_service.py' if i<=2 else 'src/classical_solver.py' if i<=7 or i in [10,11] else 'src/quantum_solver.py' if i in [8,9] else 'sanket_2026/scripts/03_qubo_verification.py' if i in [12,13] else 'research_revision/scripts/05c_postprocess_distribution.py'
  index.append(f'## ({i}) Section {section}\n{defs[i-1]}\n\nLaTeX: `'+r'\\'.join(lines)+f'`\n\nCode: `{code}`')
 (OUT/'equations/EQUATION_INDEX.md').write_text('\n\n'.join(index),encoding='utf-8')
 fig,ax=plt.subplots(figsize=(3.3,3.6));ax.set(xlim=(0,10),ylim=(0,11));ax.axis('off')
 def box(x,y,w,h,t,dashed=False):
  ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.05',facecolor='white',edgecolor='black',linestyle='--' if dashed else '-',lw=.7,clip_on=False));ax.text(x+w/2,y+h/2,t,ha='center',va='center',fontsize=7)
 def arrow(a,b):ax.annotate('',b,a,arrowprops={'arrowstyle':'->','lw':.7})
 box(.1,9.4,4.5,1.2,'Source + recipient\nrecords');box(5.2,9.4,4.6,1.2,'Weather + source\nand timestamp')
 box(1.3,7.6,7.4,1.1,'Eligibility, expiry, urgency, friction')
 arrow((2.3,9.4),(3.5,8.7));arrow((7.5,9.4),(6.5,8.7))
 box(.1,5.8,3.4,1.1,'Continuous LP\n(divisible kg)');box(4.2,5.8,5.6,1.1,'Atomic model\n(whole source)')
 arrow((3,7.6),(1.8,6.9));arrow((7,7.6),(7,6.9))
 box(3.9,3.8,2.8,1.3,'Classical\nbaseline /\nstorage');box(7,3.8,2.8,1.3,'Baseline\nQAOA app\n(simulator)')
 arrow((6,5.8),(5.2,5.1));arrow((8.2,5.8),(8.4,5.1))
 box(.2,1.9,9.6,1,'Independent feasibility + original utility')
 arrow((1.8,5.8),(1.8,2.9));arrow((5.3,3.8),(5.3,2.9));arrow((8.4,3.8),(8.4,2.9))
 box(.2,.3,4.0,.9,'Allocation / status');arrow((2.2,1.9),(2.2,1.2))
 box(4.7,0,5.1,1.6,'Research only:\ncapacity-QUBO / QAOA\n(not integrated)',True)
 save(fig,'architecture')
 pairs=[r for r in B['baseline_comparisons'] if r['comparison_type']=='heatwave_forecast_urgency_only_transit_fixed_1.0' and r['instance'] in ['instance_4x4','instance_bottleneck']]
 csvsave('weather_pairs.csv',pairs)
 fig,axs=plt.subplots(1,2,figsize=(3.3,2.15))
 for ax,key,label in zip(axs,['delta_high_perishable_kg','delta_distance_weighted_allocation_km_kg'],['Highly perishable mass (kg)','Transport (kg km)']):
  vals=[r[key] for r in pairs];ax.bar([0,1],vals,color=['.7','.3']);ax.set_xticks([0,1],['Canonical','Scarcity'],rotation=15);ax.set_title(label,fontsize=7.5);ax.set_ylim(0,max(vals)*1.25 if max(vals)>0 else 1)
  for x,v in enumerate(vals):ax.text(x,v+max(vals)*.03,f'{v:,.0f}',ha='center',fontsize=8)
 fig.suptitle('Change from nominal urgency (fixed friction)',fontsize=8);fig.tight_layout(pad=.6);save(fig,'weather_pairs')
 fig,axs=plt.subplots(2,1,figsize=(3.3,2.5),gridspec_kw={'height_ratios':[2,1]})
 xs=[0,1,2,3,4,6];labels=['42','43','44','45','46','42']
 for key,offset,lab,c in [('x_feasible_probability_shots',-.16,'Allocation feasible','.3'),('feasible_subspace_probability_shots',.16,'Encoding feasible','.7')]:axs[0].bar([x+offset for x in xs],[r[key]*100 for r in RUNS],width=.30,label=lab,color=c)
 axs[0].set_ylabel('Frequency (%)');axs[0].legend(fontsize=7);axs[0].set_xticks(xs,labels);axs[0].set_ylim(0,9)
 counts=[round(r['ground_state_probability_shots']*r['shots']) for r in RUNS];axs[1].bar(xs,counts,color='.3');axs[1].set_ylim(0,8);axs[1].set_ylabel('GS count');axs[1].set_xticks(xs,labels)
 for x,c in zip(xs,counts):axs[1].text(x,c+.15,str(c),ha='center',fontsize=8)
 for ax in axs:ax.axvline(5,ls='--',lw=.6,color='gray')
 axs[1].set_xlabel('Seed: p = 1 (42–46)          p = 2 (42)');fig.tight_layout(pad=.5);save(fig,'capacity_sampling')
 csvsave('classical_weather.csv',selected())
 rows=[]
 for r in RUNS:
  row={k:r[k] for k in ['p_layers','seed','maxiter','shots','optimizer_evals','optimizer_success','runtime_sec']}
  for k in ['x_feasible_probability_shots','feasible_subspace_probability_shots','ground_state_probability_shots','optimal_x_probability_shots']:row[k]=r[k];row[k+'_count']=round(r[k]*r['shots'])
  rows.append(row)
 csvsave('capacity_qaoa.csv',rows)
 summary={'executions':len(B['results']),'instances':len({r['instance'] for r in B['results']}),'cases':len({(r['instance'],r['weather_condition'],r['is_oracle']) for r in B['results']}),'p1_counts':{k:sum(r[k] for r in rows[:5]) for k in rows[0] if k.endswith('_count')}}
 (OUT/'recalculated_statistics.json').write_text(json.dumps(summary,indent=2))
def build():
 from docx import Document
 from docx.shared import Inches,Pt
 from docx.oxml import OxmlElement
 from docx.oxml.ns import qn
 from docx.enum.text import WD_ALIGN_PARAGRAPH
 from docx.enum.section import WD_SECTION_START
 d=Document(ROOT/'manuscript_revision/IEEE_template_normalized.docx')
 body=d._element.body
 for el in list(body):
  if el.tag!=qn('w:sectPr'):body.remove(el)
 for st in ['Normal','Body Text','Abstract','Keywords','Author','Heading 1','Heading 2','paper title']:
  d.styles[st].font.name='Times New Roman'
 d.styles['Normal'].font.size=Pt(10)
 d.styles['Body Text'].font.size=Pt(10)
 for st in ['Body Text','Normal']:
  pf=d.styles[st].paragraph_format;pf.space_after=Pt(2);pf.line_spacing=1;pf.first_line_indent=Inches(.14)
 def geom(s,cols):
  s.top_margin=Inches(.75);s.bottom_margin=Inches(1);s.left_margin=Pt(45.35);s.right_margin=Pt(45.35)
  c=s._sectPr.find(qn('w:cols'));c.set(qn('w:num'),str(cols));c.set(qn('w:space'),'360')
  for tag in ['w:footerReference','w:headerReference']:
   for el in s._sectPr.findall(qn(tag)):s._sectPr.remove(el)
 geom(d.sections[0],1)
 p=d.add_paragraph('SproutQ: Weather-Aware Surplus Food Redistribution Using Continuous Allocation and Binary Quadratic Optimization',style='paper title');p.paragraph_format.space_after=Pt(10)
 names=['Pradnya Narkhede','Pallavi Nikumbh','Pranita Chaudhary','Omkar Nikam','Atharva Gonde','Dishan Shaikh']
 mails=['pradnya.narkhede@pccoepune.org','pallavi.dhade@pccoepune.org','pranita.chaudhary@pccoepune.org','omkar.nikam3016@gmail.com','atharvagonde21506@gmail.com','dishanshaikh775@gmail.com']
 t=d.add_table(rows=2,cols=3);t.autofit=False
 for idx,cell in enumerate([c for r in t.rows for c in r.cells]):
  p=cell.paragraphs[0];p.alignment=1;p.paragraph_format.first_line_indent=Pt(0);p.paragraph_format.space_after=Pt(6)
  for j,line in enumerate([names[idx],'Dept. Computer Science and Engineering (AI&ML)','Pimpri Chinchwad College of Engineering','Pune, India',mails[idx]]):
   r=p.add_run(line+('\n' if j<4 else ''));r.font.size=Pt(9 if j!=0 else 11)
 geom(d.add_section(WD_SECTION_START.CONTINUOUS),2)
 def plain(text,size=10,align=None):
  p=d.add_paragraph(text,style='Body Text')
  if align is not None:p.alignment=align
  for r in p.runs:r.font.size=Pt(size)
  return p
 def fig(name,caption,width=3.25):
  p=plain('',align=1);p.paragraph_format.first_line_indent=Pt(0);p.paragraph_format.keep_with_next=True
  s=p.add_run().add_picture(str(OUT/'figures'/f'{name}.png'),width=Inches(width));s._inline.docPr.set('descr',caption)
  p=plain(caption,8);p.paragraph_format.first_line_indent=Pt(0);p.paragraph_format.space_after=Pt(6)
 def table(title,headers,rows,widths,note):
  p=plain(title,8,1);p.paragraph_format.first_line_indent=Pt(0);p.paragraph_format.keep_with_next=True;p.paragraph_format.space_before=Pt(6)
  t=d.add_table(rows=1,cols=len(headers));t.autofit=False
  for col,w in zip(t.columns,widths):col.width=Inches(w)
  for i,row in enumerate([headers]+rows):
   cells=t.rows[0].cells if i==0 else t.add_row().cells
   for cell,val,w in zip(cells,row,widths):
    cell.width=Inches(w);p=cell.paragraphs[0];p.paragraph_format.first_line_indent=Pt(0);p.paragraph_format.space_after=Pt(2);p.paragraph_format.space_before=Pt(2);p.paragraph_format.keep_with_next=True
    r=p.add_run(str(val));r.font.size=Pt(8);r.bold=i==0
    mar=OxmlElement('w:tcMar')
    for side in ['left','right']:e=OxmlElement('w:'+side);e.set(qn('w:w'),'45');e.set(qn('w:type'),'dxa');mar.append(e)
    cell._tc.get_or_add_tcPr().append(mar)
   trpr=t.rows[i]._tr.get_or_add_trPr();trpr.append(OxmlElement('w:cantSplit'))
  p=plain(note,8);p.paragraph_format.first_line_indent=Pt(0);p.paragraph_format.space_after=Pt(5)
 text=(OUT/'manuscript.md').read_text(encoding='utf-8')
 for block in text.split('\n\n'):
  block=block.strip()
  if not block:continue
  if block.startswith('# '):continue
  if block.startswith('ABSTRACT:'):
   p=d.add_paragraph('Abstract—'+block[9:].strip(),style='Abstract');p.paragraph_format.first_line_indent=Pt(0)
  elif block.startswith('KEYWORDS:'):d.add_paragraph('Keywords—'+block[9:].strip(),style='Keywords')
  elif block.startswith('## '):
   txt=block[3:];p=d.add_paragraph(txt,style='Heading 1');p.paragraph_format.keep_with_next=True
   if txt=='REFERENCES':np=OxmlElement('w:numPr');ni=OxmlElement('w:numId');ni.set(qn('w:val'),'0');np.append(ni);p._p.get_or_add_pPr().append(np)
  elif block.startswith('### '):
   p=d.add_paragraph(block[4:],style='Heading 2')
   np=OxmlElement('w:numPr');ni=OxmlElement('w:numId');ni.set(qn('w:val'),'0');np.append(ni);p._p.get_or_add_pPr().append(np)
  elif block.startswith('EQ '):
   n=int(block[3:]);p=plain('',align=1);p.paragraph_format.first_line_indent=Pt(0);p.paragraph_format.keep_together=True;p.paragraph_format.space_before=Pt(4);p.paragraph_format.space_after=Pt(4)
   s=p.add_run().add_picture(str(OUT/'equations'/f'eq_{n:02d}.png'),width=Inches(2.95));s._inline.docPr.set('descr',f'Equation {n}: '+ '; '.join(EQS[n-1]));p.add_run(f' ({n})').font.size=Pt(9)
  elif block=='FIG1':fig('architecture','Fig. 1. Implemented allocation paths and separate capacity-QUBO research. Weather provenance accompanies model inputs; validation applies to each decoded allocation.')
  elif block=='FIG2':fig('weather_pairs','Fig. 2. Saved urgency-only comparisons in constructed scenarios. The canonical case is unchanged; scarcity shifts 100 kg toward highly perishable food at an added 2,989 kg km of transport.')
  elif block=='FIG3':fig('capacity_sampling','Fig. 3. Categorical QAOA runs, with 10,000 shots each. The lower panel gives explicit ground-state (GS) counts, including zeros. The separated depth-two run is exploratory.')
  elif block=='TABLE1':
   rows=[['Farhi et al. [3]','QAOA','Alternating cost/mixer layers','Binary ansatz; no food study'],['Lucas [4]','Ising / QUBO','Constraint penalties','Encoding foundation'],['PuLP [5]','LP/MILP toolkit','Objectives and constraints','Continuous allocation'],['Clarke–Wright [6]','Routing heuristic','Capacity-aware depot routes','Routing context; not implemented'],['Zhou et al. [7]','QAOA study','Initialization and optimization','Settings; different structure'],['Blackburn–Scudder [8]','Perishable logistics','Marginal value of time','Urgency motivation']]
   table('TABLE I. COMPARISON OF RELATED OPTIMIZATION STUDIES',['Study','Method','Contribution','Relevance / scope'],rows,[.75,.63,.91,.96],'The studies supply complementary foundations. SproutQ applies a separate weather-priority heuristic and compares divisible and atomic allocations.')
   csvsave('related_studies.csv',[dict(zip(['study','method','contribution','relevance_scope'],r)) for r in rows])
  elif block=='TABLE2':
   labels=['4×4 / N','4×4 / H','Scarcity / N','Scarcity / H','3×3 / LP','3×3 / base','3×3 / cap.','12×16 / LP','12×16 / cap.','10×10 / LP','10×10 / cap.'];rows=[]
   for label,r in zip(labels,selected()):rows.append([label,f"{r['total_shipped_kg']:.0f}",f"{r['urgency_weighted_mass_PROXY']:.2f}",f"{r['distance_weighted_allocation_km_kg']:.1f}",f"{r['ngo_overload_kg']:.0f}"])
   table('TABLE II. CLASSICAL AND WEATHER RESULTS',['Case / policy','Mass kg','Proxy kg','Transport kg km','Over kg'],rows,[.85,.48,.58,.84,.50],'N: nominal LP; H: heatwave urgency-only LP (friction = 1); base: separable binary; cap.: storage binary. 12×16: tight Pune; 10×10: Delaware. All model-comparison rows use nominal weather. Over is storage overload; LP and capacity rows pass saved validation. Proxy = urgency-weighted mass, not waste avoided.')
  elif block=='TABLE3':
   rows=[]
   for r in RUNS:rows.append([f"{r['p_layers']}/{r['seed']}",str(r['optimizer_evals'])+('' if r['optimizer_success'] else '*'),str(round(r['x_feasible_probability_shots']*10000)),str(round(r['feasible_subspace_probability_shots']*10000)),str(round(r['ground_state_probability_shots']*10000)),f"{r['runtime_sec']:.3f}"])
   table('TABLE III. CAPACITY-QAOA SHOT COUNTS',['p/seed','Evals','Alloc.','Enc.','GS','Time s'],rows,[.58,.49,.55,.50,.43,.70],'10,000 shots/run; COBYLA budget 200. Alloc.: allocation-feasible; Enc.: valid allocation and slack; GS: ground state. *Budget reached without optimizer success. Time covers optimization and final sampling, after Ising construction.')
  elif re.match(r'^\[\d+\]',block):
   p=plain(block,8);p.paragraph_format.first_line_indent=Inches(-.13);p.paragraph_format.left_indent=Inches(.13);p.paragraph_format.space_after=Pt(3)
  else:
   p=plain(block)
   if block.endswith(':'):p.paragraph_format.keep_with_next=True
 geom(d.add_section(WD_SECTION_START.CONTINUOUS),2)
 d.paragraphs[-1].paragraph_format.space_after=Pt(0)
 d.save(OUT/'SproutQ_Revised_Original_Based.docx')
 print('saved',OUT)
if __name__=='__main__':
 if '--assets' in sys.argv:assets()
 else:build()

from pathlib import Path
import json,statistics,copy
from docx import Document
from docx.shared import Inches,Pt
from docx.enum.section import WD_SECTION_START
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
R=Path(__file__).parent
hist=json.loads(Path('research_revision/results/raw/qaoa_20seeds_20261105T111128Z.json').read_text());runs=hist['runs'];vals=[r['reeval_obj'] for r in runs];times=[r['wall_sec'] for r in runs];gaps=[r['optimality_gap_pct'] for r in runs]
stats={'n':len(runs),'utility_mean':statistics.mean(vals),'utility_sd':statistics.stdev(vals),'gap_mean':statistics.mean(gaps),'gap_sd':statistics.stdev(gaps),'gap_median':statistics.median(gaps),'runtime_mean':statistics.mean(times),'runtime_median':statistics.median(times),'runtime_sd':statistics.stdev(times),'runtime_mean_excluding_run11':statistics.mean([r['wall_sec'] for r in runs if r['run_index']!=11]),'hits':sum(abs(v-hist['exact_optimum'])<=.001 for v in vals)}
(R/'historical_recalculated.json').write_text(json.dumps(stats,indent=2))
text=(R/'REFERENCE_CONTENT_DRAFT.md').read_text(encoding='utf-8')
text=text.replace('Historical statistics, threshold and runtime sensitivity must be recomputed from original run records before the final numeric table is inserted.',f"Recalculation of all 20 saved runs gives extracted utility {stats['utility_mean']:.4f} ± {stats['utility_sd']:.4f} (sample standard deviation), {stats['hits']}/20 optimum hits within 0.001, and mean gap {stats['gap_mean']:.4f}% (median {stats['gap_median']:.2f}%). Mean wall time is {stats['runtime_mean']:.2f} s and median {stats['runtime_median']:.2f} s. Excluding the anomalous run 11 changes the mean to {stats['runtime_mean_excluding_run11']:.2f} s; this sensitivity calculation is not a replacement for the full result. Initialization uses one NumPy generator seeded 42, drawing four angles uniformly on [0,π]; algorithm seeds span 0–19. The nominal setting is p=2, COBYLA maxiter=100 and exact Sampler probabilities without shot noise.")
text=text.replace('The final related-work section requires completion of verified food-supply-chain, perishability, software and data-source references; this reference draft must not be submitted with that gap.','The present study focuses on constraint and extraction semantics rather than a new circuit family. Domain-specific comparison and independent operational calibration remain necessary to establish practical benefit.')
(R/'SproutQ_Reference_Draft.md').write_text(text,encoding='utf-8')
d=Document(R/'IEEE_template_normalized.docx');body=d._element.body
for child in list(body):
 if child.tag!=qn('w:sectPr'):body.remove(child)
sec=d.sections[0];cols=sec._sectPr.find(qn('w:cols'));cols.set(qn('w:num'),'1')
# Preserve template page geometry and style definitions.
def para(t,style='Body Text'):
 p=d.add_paragraph(t,style=style);return p
lines=text.splitlines();para(lines[0][2:],'paper title')
names=['Pradnya Narkhede','Pallavi Nikumbh','Pranita Chaudhary','Omkar Nikam','Atharva Gonde','Dishan Shaikh']
emails=['pradnya.narkhede@pccoepune.org','pallavi.dhade@pccoepune.org','pranita.chaudhary@pccoepune.org','omkar.nikam3016@gmail.com','atharvagonde21506@gmail.com','dishanshaikh775@gmail.com']
t=d.add_table(rows=2,cols=3)
for i,(name,email) in enumerate(zip(names,emails)):
 p=t.cell(i//3,i%3).paragraphs[0];p.style=d.styles['Author'];p.add_run(name+'\nDepartment of Computer Science and Engineering (AI&ML)\nPimpri Chinchwad College of Engineering\nPune, India\n'+email)
sec=d.add_section(WD_SECTION_START.CONTINUOUS);cols=sec._sectPr.find(qn('w:cols'));cols.set(qn('w:num'),'2');cols.set(qn('w:space'),'360')
abstract=False
for line in lines[1:]:
 if not line:continue
 if line=='## Abstract':abstract=True;continue
 if abstract:para('Abstract—'+line,'Abstract');abstract=False;continue
 if line.startswith('Keywords'):para(line,'Keywords');continue
 if line.startswith('## '):para(__import__('re').sub(r'^[IVX]+\. ', '', line[3:]),'Heading 1');continue
 if line.startswith('FIGURE: '):
  name,caption=line[8:].split(' | ');p=d.add_paragraph();p.add_run().add_picture(str(R/'figures'/name),width=Inches(3.3));para(caption,'Body Text');continue
 if line.startswith('EQ: '):
  p=d.add_paragraph();math=OxmlElement('m:oMath');r=OxmlElement('m:r');t=OxmlElement('m:t');t.text=line[4:];r.append(t);math.append(r);p._p.append(math);continue
 para(line)
d.save(R/'SproutQ_Reference_Draft.docx')
print(stats)


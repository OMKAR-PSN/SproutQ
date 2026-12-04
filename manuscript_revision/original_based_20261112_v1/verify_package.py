"""Read saved evidence and inspect final artifacts; never invoke a solver."""
from pathlib import Path
from docx import Document
from pypdf import PdfReader
from PIL import Image
import json,re,statistics,hashlib,shutil
P=Path(__file__).resolve().parent
R=P.parent.parent
d=Document(P/'SproutQ_Revised_Original_Based.docx')
pdf=PdfReader(P/'SproutQ_Revised_Original_Based.pdf')
s=(P/'manuscript.md').read_text(encoding='utf-8')
body,refs=s.split('## REFERENCES')
citations=[int(x) for x in re.findall(r'\[(\d+)\]',body)]
refnums=[int(x) for x in re.findall(r'^\[(\d+)\]',refs,re.M)]
assert list(dict.fromkeys(citations))==refnums==list(range(1,13))
assert len(pdf.pages)==6
assert len(d.inline_shapes)==17
assert len(d.tables)==4 # six-author block + three research tables
assert all(x._inline.docPr.get('descr') for x in d.inline_shapes)
abstract=body.split('ABSTRACT: ')[1].split('\n\n')[0]
keywords=body.split('KEYWORDS: ')[1].split('\n\n')[0].split(';')
for n in range(1,15):
 im=Image.open(P/'equations'/f'eq_{n:02d}.png')
 assert im.info['dpi'][0]>599
for text in ['89.30','0.18 s','All six runs must remain visible','This must be reported']:
 assert text not in s
hist=json.loads((R/'research_revision/results/raw/qaoa_20seeds_20261105T111128Z.json').read_text())
runs=hist['runs'];u=[r['reeval_obj'] for r in runs];t=[r['wall_sec'] for r in runs]
out={'n':len(runs),'utility_mean':statistics.mean(u),'utility_sample_sd':statistics.stdev(u),'optimum_hits_tolerance_0.001':sum(abs(x-hist['exact_optimum'])<=.001 for x in u),'gap_mean_pct':statistics.mean(r['optimality_gap_pct'] for r in runs),'gap_median_pct':statistics.median(r['optimality_gap_pct'] for r in runs),'wall_mean_sec':statistics.mean(t),'wall_median_sec':statistics.median(t),'wall_mean_excluding_index11_sec':statistics.mean(r['wall_sec'] for r in runs if r['run_index']!=11)}
(P/'historical_recalculated.json').write_text(json.dumps(out,indent=2))
(P/'page_count.txt').write_text(str(len(pdf.pages)))
limitations=body.split('### D. Limitations')[1].split('## Conclusion')[0].strip()
assert len(limitations.split())==164
assert len(limitations.split('\n\n'))==2
assert len(list((P/'rendered').glob('page-*.png')))==6
stats={'limitations_paragraphs':2,'limitations_words':len(limitations.split()),'pdf_pages':len(pdf.pages),'abstract_words_whitespace_count':len(abstract.split()),'keywords':len(keywords),'figures':3,'equation_images':14,'native_results_tables':3,'references_in_first_citation_order':refnums,'inline_images_with_alt_text':17,'body_font_pt':d.styles['Body Text'].font.size.pt,'body_font':d.styles['Body Text'].font.name,'historical_recalculation':out}
(P/'structural_qa.json').write_text(json.dumps(stats,indent=2))
shutil.copy2(R/'manuscript_revision/build_original_based.py',P/'figures/figure_and_equation_source.py')
files=['sanket_2026/results/02_classical_baselines.json','sanket_2026/results/03_qubo_verification.json','research_revision/results/raw/qaoa_20seeds_20261105T111128Z.json','manuscript_revision/submission_candidate/SproutQ_Submission_Candidate.docx','manuscript_revision/submission_candidate/SproutQ_Submission_Candidate.pdf','manuscript_revision/IEEE_template_normalized.docx']
(P/'source_checksums.json').write_text(json.dumps({f:hashlib.sha256((R/f).read_bytes()).hexdigest() for f in files},indent=2))
print(json.dumps(stats,indent=2))

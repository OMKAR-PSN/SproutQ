from pathlib import Path
from docx import Document
from docx.shared import Pt
from copy import deepcopy
import shutil,re,json,hashlib
R=Path(__file__).resolve().parent
S=R/'original_based_20261112_v1'
P=R/'targeted_revision_20261113'
P.mkdir(exist_ok=True)
for name in ['supplementary','figures','equations']:
    shutil.copytree(S/name,P/name,dirs_exist_ok=True)
old='Shared storage changes that separability, making matched capacity comparisons the relevant next step.'
new='Shared storage couples source decisions, as demonstrated by the matched capacity comparisons reported here.'
ref='[10] State of Delaware, “Food Bank of Delaware Agency Partners,” Delaware Open Data, dataset drmh-cny3. Retrieved: Nov. 10, 2026. [Online]. Available: https://data.delaware.gov/d/drmh-cny3'
def change(t):
    t=re.sub(r'\[(10|11|12)\]',lambda m:f'[{int(m[1])+1}]',t)
    return t.replace(old,new).replace('partner dataset drmh-cny3.','partner dataset drmh-cny3 [10].')
d=Document(S/'SproutQ_Revised_Original_Based.docx')
assert any(old in p.text for p in d.paragraphs)
assert any('partner dataset drmh-cny3.' in p.text for p in d.paragraphs)
beforelimits=[p.text for p in d.paragraphs if p.text.startswith(('Operational quantities,','Capacity-QAOA evaluation covers'))]
for p in d.paragraphs:
    for r in p.runs:
        if not r._r.xpath('.//w:drawing'):r.text=change(r.text)
    if p.style.name=='Body Text' and not p._p.xpath('.//w:drawing'):
        p.paragraph_format.space_after=Pt(1)
    if re.match(r'^\[\d+\]',p.text):p.paragraph_format.space_after=Pt(1)
p=next(p for p in d.paragraphs if p.text.startswith('[11]'))
el=deepcopy(p._p)
p._p.addprevious(el)
from docx.text.paragraph import Paragraph
rp=Paragraph(el,p._parent)
for r in rp.runs:r.text=''
rp.runs[0].text=ref
assert beforelimits==[p.text for p in d.paragraphs if p.text.startswith(('Operational quantities,','Capacity-QAOA evaluation covers'))]
d.save(P/'SproutQ_Revised_Original_Based_Targeted.docx')
s=change((S/'manuscript.md').read_text(encoding='utf-8'))
s=s.replace('[11] Open-Meteo,',ref+'\n\n[11] Open-Meteo,',1)
(P/'manuscript.md').write_text(s,encoding='utf-8')
assert '[10].' in s
(P/'input_sha256.json').write_text(json.dumps({str(S/'SproutQ_Revised_Original_Based.docx'):hashlib.sha256((S/'SproutQ_Revised_Original_Based.docx').read_bytes()).hexdigest()},indent=2))
print(P)

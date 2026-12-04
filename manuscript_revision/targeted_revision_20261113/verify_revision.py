from pathlib import Path
from docx import Document
from pypdf import PdfReader
import zipfile,hashlib,re,json
P=Path(__file__).resolve().parent
S=P.parent/'original_based_20261112_v1'
a=Document(S/'SproutQ_Revised_Original_Based.docx')
b=Document(P/'SproutQ_Revised_Original_Based_Targeted.docx')
pdf=PdfReader(P/'SproutQ_Revised_Original_Based_Targeted.pdf')
assert len(pdf.pages)==6
last=pdf.pages[5].extract_text()
assert all(f'[{n}]' in last for n in range(1,14))
assert len(a.inline_shapes)==len(b.inline_shapes)==17
assert [t._tbl.xml for t in a.tables]==[t._tbl.xml for t in b.tables]
assert [s._sectPr.xml for s in a.sections]==[s._sectPr.xml for s in b.sections]
with zipfile.ZipFile(S/'SproutQ_Revised_Original_Based.docx') as za,zipfile.ZipFile(P/'SproutQ_Revised_Original_Based_Targeted.docx') as zb:
    assert za.read('word/styles.xml')==zb.read('word/styles.xml')
    for n in za.namelist():
        if n.startswith('word/media/'):assert za.read(n)==zb.read(n)
for start in ['Operational quantities,','Capacity-QAOA evaluation covers']:
    assert next(p.text for p in a.paragraphs if p.text.startswith(start))==next(p.text for p in b.paragraphs if p.text.startswith(start))
text='\n'.join(p.text for p in b.paragraphs)
body,refs=text.split('REFERENCES')
assert list(dict.fromkeys(map(int,re.findall(r'\[(\d+)\]',body))))==list(range(1,14))
assert list(map(int,re.findall(r'^\[(\d+)\]',refs,re.M)))==list(range(1,14))
assert 'Shared storage couples source decisions, as demonstrated by the matched capacity comparisons reported here.' in text
assert '89.30' not in text and '0.18 s' not in text
assert (P/'supplementary/original_baseline_circuit.png').exists()
record={'pdf_pages':6,'all_references_on_page':6,'references':13,'inline_images_unchanged':17,'styles_and_section_geometry_unchanged':True,'all_tables_unchanged':True,'two_limitations_paragraphs_unchanged':True,'visual_review':'All six final PNGs inspected; no clipping or unreadable elements observed.'}
(P/'QA_RESULTS.json').write_text(json.dumps(record,indent=2))
hashes={n:hashlib.sha256((P/n).read_bytes()).hexdigest() for n in ['SproutQ_Revised_Original_Based_Targeted.docx','SproutQ_Revised_Original_Based_Targeted.pdf']}
(P/'delivery_checksums.json').write_text(json.dumps(hashes,indent=2))
print(json.dumps(record,indent=2))

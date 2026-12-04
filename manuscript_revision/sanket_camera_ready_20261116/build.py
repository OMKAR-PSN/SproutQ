from pathlib import Path
from docx import Document
from docx.shared import Pt
from zipfile import ZipFile
P=Path(__file__).resolve().parent
root=Path(r'C:\Users\Omkar\.codex\attachments')
def read(id):
    return (root/id/'Pasted text.txt').read_text(encoding='utf-8-sig').splitlines()
a=read('464fc8c0-3784-4d9c-932d-b217fb6e3cb0')
b=read('44a5492a-adca-4e75-90b4-f4e77839de76')
src=Path(r'C:\Users\Omkar\Downloads\SproutQ_Sanket_26.docx')
d=Document(src)
ps=d.paragraphs
def setp(i,t):
    p=ps[i]
    assert not p._p.xpath('.//w:drawing')
    assert t.strip()
    assert p.runs
    p.runs[0].text=t.strip()
    for r in p.runs[1:]:r.text=''
m1={2:0,3:2,5:6,6:8,7:10,8:12,10:16,11:18,12:20,13:22,15:42,16:44,
    18:46,19:48,20:50,22:54,23:56,24:58,25:60,26:62,29:68,31:72,32:74,34:78,
    36:82,37:84,38:86,39:88,40:90,42:94,44:98,45:100,46:102,51:108,53:112,
    54:114,55:116,57:120,58:122,60:126,61:128,62:130,63:132,65:136}
m2={66:0,67:1,71:4,72:5,74:6,75:7,76:8,77:9,78:10,80:12,82:14,84:77,85:78,
    87:79,88:80,89:81,90:82,91:83,94:129,96:131,97:132,98:133,99:134,100:135,106:139}
for i,l in m1.items():setp(i,a[l])
for i,l in m2.items():setp(i,b[l])
# Keep original mathematical statement where the pasted proof lost symbols.
setp(22,a[54].replace('Figure 1 shows the allocation solutions that have been implemented.','Fig. 1. Implemented allocation paths.'))
setp(2, a[0].replace('The storage capacity was extended to include a per source coupling constraint. The storage capacity could then be found using classic methods. A QUBO was used for research purposes.', 'Shared recipient storage couples source decisions. It was evaluated with a classical binary model and a separate research QUBO.').replace('The classic solution had 166 runs with 15 instances and 53 instance weather oracle.','The classical evaluation comprised 166 runs across 15 instances and 53 instance–weather–oracle cases.').replace('Depth 2 was ran', 'Depth 2 was run'))
setp(23,a[56].replace('As quantum computation was not available, comparisons were made to the backend solutions.','Comparison was tested with the quantum result unavailable.'))
setp(26,a[62].replace('A linear relationship between the weather factors and the allocation was applied.','The weather factors use clipped linear expressions.'))
parts=b[2].split('The historical weather data')[0]
setp(68,parts.replace('6 cases of 4x4 cities from Pune, 3 cases of tight capacity 12x16 cities from Pune, and 1 case of a 10x10 city from Delaware','six 4×4 Pune cases, three tight-capacity 12×16 Pune cases, and one 10×10 Delaware case'))
# The base paragraph 69 preserves the forecast/ERA5 source distinction.
setp(70,b[2][b[2].index('The policies evaluated'):])
setp(72,b[5].split('The historical case uses')[0].replace('The capacity problem has a cost of','The capacity circuit uses'))
setp(77,b[9].replace('An optimal solution must have a ground state.','A ground state requires an optimal full encoding.'))
setp(80,b[12].replace('However this doesn’t represent the hit rate for the optimum as it was extracted.','An extracted optimum hit is distinct from the probability of sampling an optimum.'))
setp(97,b[132].replace('exceeded the evaluation budget','reached the evaluation budget').replace('so it doesn’t mean there were none','despite zero observed ground-state shots'))
setp(99,b[134].replace('13/20 cases had a hit rate within 0.001 of the optimum','13 of 20 extracted solutions were within 0.001 of the optimum'))
setp(100,b[135].split('The main contribution')[0].replace('Run 11 was an anomaly so the mean time changed to 154.35s.','Excluding anomalous run 11 gives a mean of 154.35 s.').replace('2 n complex amplitudes','2ⁿ complex amplitudes'))
setp(101,'The main contribution'+b[135].split('The main contribution',1)[1])
limitations=b[137].split('The capacity QAOA was',1)
setp(103,limitations[0])
setp(104,('The capacity QAOA was'+limitations[1]).replace('The historical results had to be recreated.','Historical distribution reconstruction used optimizer reruns.'))
setp(106,b[139].replace('Controlled comparisons show no changes to the allocation. However there was a shift of 100kg due to scarcity.','The canonical control showed no allocation change. Under scarcity, weather urgency shifted 100 kg toward highly perishable food.'))
# Preserve native tables and captions/notes needed for reading the saved results.
setp(84, b[77].replace('Over = Over storage.', 'Over = storage overload.'))
for i,p in enumerate(ps):
    if p.style.name=='Body Text' and not p._p.xpath('.//w:drawing'):
        p.paragraph_format.space_after=min(p.paragraph_format.space_after or Pt(1),Pt(1))
setp(6,a[8].replace('Urgency is determined using weather factors and transfer distance between the source and NGOs. It defines how food should be allocated between the available sources.', 'Weather adjusts urgency, and distance contributes to transport cost. Together these inputs guide allocation from sources to NGOs.'))
setp(53, 'An empty Jᵢ contributes zero. The exact source-wise scan is linear in the number of eligible pairs. Exhaustive enumeration verifies the encoding. The penalty proof applies to global minima, so returned QAOA assignments are checked independently.')
setp(69,ps[69].text.replace('valid time [12]', 'valid time [12]').replace('oracle weather [12]', 'oracle weather [13]'))
setp(73,ps[73].text.replace('uses 13 qubits along with four slack qubits','uses 13 qubits, including four slack qubits,'))
setp(89,b[81].split('The tight Pune case')[0]+'Under common realised-weather coefficients, the tight Pune monsoon forecast and fixed policies tie. The oracle improves utility by 0.0216.')
setp(97,'The single exploratory p = 2 run produced 698 allocation-feasible shots, 78 encoding-feasible shots and zero ground-state shots. Its exact ground-state probability was approximately 0.000109. Two p = 1 runs reached the evaluation budget without optimizer success.')
setp(100,ps[100].text.replace('However the shared storage causes the sources to compete with each other. This is shown in the matching capacity comparisons.', 'Shared storage couples source decisions, as demonstrated by the matched capacity comparisons reported here.'))
from copy import deepcopy
from docx.text.paragraph import Paragraph
setp(119,ps[119].text.replace('[12]','[13]',1))
ref=deepcopy(ps[119]._p)
ps[119]._p.addprevious(ref)
refp=Paragraph(ref,ps[119]._parent)
refp.runs[0].text='[12] Open-Meteo, “Previous runs API.” Accessed: Nov. 12, 2026. [Online]. Available: https://open-meteo.com/en/docs/previous-runs-api'
for run in refp.runs[1:]:run.text=''
# Preserve the IEEE reference formatting already present in the input.
dst=P/'SproutQ_Sanket_26_Updated.docx'
d.save(dst)
with ZipFile(src) as x, ZipFile(dst) as y:
    from lxml import etree
    assert etree.tostring(etree.fromstring(x.read('word/styles.xml')),method='c14n')==etree.tostring(etree.fromstring(y.read('word/styles.xml')),method='c14n')
    assert all(x.read(n)==y.read(n) for n in x.namelist() if n.startswith('word/media/'))
assert len(d.inline_shapes)==len(Document(src).inline_shapes)
print(dst)


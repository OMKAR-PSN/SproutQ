from pathlib import Path
import json, hashlib
R=Path(__file__).resolve().parent.parent
P=R/'manuscript_revision/original_based_20261112_v1'
OLD=R/'manuscript_revision/submission_candidate_final_20261112_2130'
s=(OLD/'verify_package.py').read_text(encoding='utf-8')
s=s.replace('SproutQ_Submission_Candidate','SproutQ_Revised_Original_Based')
s=s.replace('range(1,12)','range(1,13)').replace('range(1,11)','range(1,15)')
s=s.replace('len(d.inline_shapes)==13','len(d.inline_shapes)==17')
s=s.replace("'equation_images':10","'equation_images':14").replace("'inline_images_with_alt_text':13","'inline_images_with_alt_text':17")
s=s.replace('manuscript_revision/revise_candidate.py','manuscript_revision/build_original_based.py')
s=s.replace("manuscript_revision/submission_candidate/SproutQ_Revised_Original_Based", "manuscript_revision/submission_candidate/SproutQ_Submission_Candidate")
s=s.replace("stats={'pdf_pages'", "limitations=body.split('### D. Limitations')[1].split('## Conclusion')[0].strip()\nassert len(limitations.split())==164\nassert len(limitations.split('\\n\\n'))==2\nassert len(list((P/'rendered').glob('page-*.png')))==6\nstats={'limitations_paragraphs':2,'limitations_words':len(limitations.split()),'pdf_pages'")
(P/'verify_package.py').write_text(s,encoding='utf-8')
e=(OLD/'CLAIM_EVIDENCE_MAP.md').read_text(encoding='utf-8')
e=e.replace('Abstract; IV-B','Abstract; V-A').replace('III; equations 1–8; Table I','III–IV; equations 1–13')
e=e.replace('IV-A: 13 bits','IV-C: 13 bits').replace('V-B: 11 full','VI-B: 11 full').replace('V-C historical','VI-C historical')
e=e.replace('manuscript_revision/revise_candidate.py','manuscript_revision/build_original_based.py')
e=e.replace('first-citation order, 1–11','first-citation order, 1–12')
e+='''

## Original-based revision additions

- Old narrative base: attached `C:/Users/Omkar/Downloads/SproutQ_IEEE (1) (2).pdf`, corresponding `SproutQ_IEEE (1) (1).docx`; revised methods/results source: `SproutQ_Submission_Candidate (1).pdf` and prior editable candidate. See `OLD_TO_REVISED_CHANGE_MAP.md` for section-level retention.
- Equation (9), all-zero rewards: `src/quantum_solver.py`, penalty assignment uses `3 * max_coeff * num_ngos` when the maximum absolute reward is positive, otherwise 1. Equation (8) is the minimizing equivalent of the code's maximizing QUBO, with each conflicting pair counted once.
- Table I retains the six original optimization studies; bibliography [1]–[12] follows the new first-appearance order. The numbered source list above is a verification inventory, not the manuscript's reference numbering.
- EPA report metadata: https://www.epa.gov/land-research/quantifying-methane-emissions-landfilled-food-waste (October 2023, EPA-600-R-23-064).
- Clarke–Wright metadata: https://doi.org/10.1287/opre.12.4.568 (Operations Research 12(4), 568–581, 1964).
- Capacity penalty sufficiency is an analytical argument under positive integer mass units and complete slack coverage: removing an assignment cannot increase an optimally reselected slack penalty; an overload removal reduces integer squared residual by at least one. Both penalties exceed the maximum positive edge reward. Exhaustive verification concerns the saved small instance, not a new universal empirical test.
- Six-page acceptance is independently recorded in `structural_qa.json` and the six final PNGs. Word is the actual exporter; equation sources are supplied for subsequent author replacement.
'''
(P/'CLAIM_EVIDENCE_MAP.md').write_text(e,encoding='utf-8')
inputs=[Path('C:/Users/Omkar/Downloads')/n for n in ['SproutQ_IEEE (1) (2).pdf','SproutQ_IEEE (1) (1).docx','SproutQ_Submission_Candidate (1).pdf','conference-template-a4 (2).docx','Camera Ready Paper Submission Guidelines_SANKET2026.pdf','Qubit-review_SANKET_2026.pdf']]
(P/'input_checksums.json').write_text(json.dumps({str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in inputs},indent=2))

# Final QA — 13 November 2026

**Complete six-page author-review candidate. Not submitted or published.**

| Check | Outcome |
|---|---|
| Page count / matching files | PASS: Word 16.0 export reports six pages; independent PDF check records six. PDF exported directly from final DOCX after the source-set notation repair. |
| Template | A4, two body columns, 18 pt gap; margins top 54, bottom 72, sides 45.35 pt. Times New Roman 10 pt body, 24 pt title, template-based compact author block. |
| Authorship | Approved title and all six authors/emails retained in order; common institution retained. Department abbreviated Dept. |
| Abstract / keywords | 242 words by whitespace count; five keywords. |
| Old narrative | Introduction, literature survey/Table I, architecture explanation, LP, baseline penalty proof, exact reference, Ising mapping and cost/mixer explanations substantially preserved with targeted corrections. See change map. |
| Limitations | Exactly one dedicated subsection near end of VI: two paragraphs, 164 words. Experimental definitions remain in their appropriate sections. |
| Equations | Fourteen sequential high-resolution image equations; 600-dpi PNG metadata, LaTeX source, SVG/PDF masters; editable equation numbers. Checked for clipping. |
| Figures and tables | Three main figures, three native Word research tables with captions above and explanatory notes below. SVG/PDF/PNG assets and underlying table CSVs included. Original circuit plus labeled redraw in supplement. |
| Citations | Twelve references in first-appearance order, all cited; REFERENCES unnumbered. Useful original references retained, metadata repaired and data references added. |
| Evidence | Raw saved records used; no new experiments. 166 executions, 15 instances, 53 cases. Capacity runs counted once each; historical support extraction separated from finite-shot frequencies. One-qubit smoke test used only as integration evidence. |
| Obsolete claims | 89.30 s, 0.18 s, unidentified 100.67 and estimated scaling table removed. No measured environmental benefit, quantum advantage or deployment claim. |
| Preservation | Separate output directory; scientific evidence, original inputs and earlier candidate packages not overwritten. Source hashes recorded. No research environment changes. |
| Render verification | All six final page PNGs opened and visually inspected after final export. No clipped math, broken figure borders, overflow, blank page or duplicate subsection letters observed. |

## Visual record

- Page 1: title and six-author grid, readable emails, abstract, keywords, introduction and opening of literature survey.
- Page 2: retained study narrative and Table I; architecture and caption; sets, weather explanation and equation (1).
- Page 3: equations (2)–(11), LP explanation, baseline proof, exact solution and start of storage extension; all fit the columns.
- Page 4: equations (12)–(14), capacity and Ising explanations, setup, QAOA configuration and decoding. No clipped subscripts or equation numbers.
- Page 5: classical Table II and weather Figure 2; capacity Table III and categorical Figure 3, including rare GS counts and zeros.
- Page 6: historical results, two-paragraph limitations, conclusion and twelve references. Columns balanced without filler.
- Supplement: labeled 15-qubit p=2 baseline redraw opened and checked; original extracted diagram also preserved.

Microsoft Word/Poppler is the successful rendering path. The bundled `render_docx.py` workflow encountered point-valued template geometry and unavailable soffice in the earlier workflow; no LibreOffice success is claimed. `rendered/` contains exactly six current page images. `earlier_layout/` preserves the obsolete seventh-page image from the first layout attempt and is not part of the delivered PDF.

## Author decisions and external checks

- Approve scientific interpretation, authorship and final wording before submission.
- Resolve the supplied conference instruction “AI content Must be Zero” with the organizers. This assisted candidate cannot be certified as zero-AI or detector-proof text.
- Perform required similarity screening and IEEE PDF eXpress validation; neither service was used here.
- Recheck six-page pagination after replacing equation images with native equations or making other author edits.

Six pages is the user's output requirement, not a claimed conference page limit. No unverified seven-reference cap was imposed.

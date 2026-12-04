# Final QA checklist — 2026-11-12

**Verdict: complete six-page author-review candidate.** Submission, conference-policy compliance, similarity screening and IEEE PDF eXpress validation are not certified.

| Acceptance check | Actual outcome |
|---|---|
| Exactly six pages | PASS. Microsoft Word 16.0 export reports 6; `pypdf` independently reads 6 pages from the delivered PDF. `page_count.txt` and `structural_qa.json` record this. Six pages is the user's requirement, not a claimed conference limit. |
| DOCX and matching PDF | PASS. PDF exported directly from final DOCX after last figure-border repair. No PDF-only text edits. |
| Original preservation | Supplied manuscripts, template, research JSONs and original `submission_candidate` package retained. This timestamped directory is the delivery package. No solver experiments or environment modifications performed. |
| Authors | PASS. Six authors in supplied order; names, institution and all six supplied emails retained. “Department” is abbreviated “Dept.” for the author block. No name inferred from an email. |
| Template geometry / type | A4; two body columns, 18-pt gap; top 54 pt, bottom 72 pt, sides 45.35 pt. Times New Roman, 10-pt body, 24-pt title; compact author grid. No margin/font shrinking to force page count. |
| Abstract / keywords | 231 words by whitespace count; 5 semicolon-separated keywords. Approximately 250-word target, no claimed conference word limit. |
| Equations | PASS. Ten distinct numbered image equations, no duplicated storage/exclusivity equation; numbers editable separately. All equations visible on pages 2–3. PNGs have 600-dpi metadata; SVG/PDF masters, complete LaTeX and equation index included. These are not native editable Word math. |
| Figures | PASS. Three grayscale figures with source, SVG/PDF/PNG. Portrait architecture includes baseline app QAOA and clearly separate capacity research. QAOA categorical chart includes distinct rare-event count panel with true zeros. |
| Tables | PASS. Three native Word research tables, all cross-referenced; captions above; CSV extraction from saved records. Table II distinguishes nominal model comparisons from weather ablations. |
| References | PASS. Eleven references, first-citation order 1–11; no unmatched entries; unnumbered REFERENCES. Publisher/author metadata links recorded in claim map. Incorrect input-candidate Blackburn/Scudder and Zhou metadata corrected. |
| Original scientific evidence | PASS. Recomputed aggregate counts and original historical run statistics agree with paper; no new measurements. Original utility, penalized energy, support extraction and finite-shot events remain distinct. |
| Unsupported claims | Obsolete runtime numbers and field/quantum advantage claims absent. Oracle weather and synthetic operations labeled. One-qubit integration output excluded from research tables. |
| Visual review | PASS. Opened all six final page PNGs after the last Word export. No clipped equations, text overflow, duplicate subheading letters, broken table words or clipped diagram border remains. Captions stay with assets; final page is balanced without padding or forced page breaks. |
| Rendering environment | Word 16.0 on Windows; Poppler rasterization at 1700-pixel long edge. Bundled `render_docx.py` failed on point-valued template geometry and missing soffice; Word/Poppler was the successful fallback, not a claimed LibreOffice pass. |

## Page-by-page visual record

- Page 1: title and six-author grid; all emails visible; abstract, keywords, introduction and start of related work.
- Page 2: related work; Table I; architecture and caption; weather equations (1)–(2). Complete dashed research boundary visible.
- Page 3: equations (3)–(10), distinct atomic/storage constraints, penalty argument and data section; all math fits column width.
- Page 4: data/configuration; Table II with readable nominal comparisons; Fig. 2 and transport caveat.
- Page 5: common-score oracle comparison; Table III and all six runs; Fig. 3 with explicit GS counts; separate historical results.
- Page 6: discussion, limitations, conclusion and complete unnumbered references; columns balanced.

## Outstanding author/external checks

- Confirm authorship and all scientific interpretations before submission.
- Resolve the conference instruction “AI content Must be Zero”; this assisted revision does not claim zero-AI text or detector-proof content.
- Run the required similarity and IEEE PDF eXpress checks. Neither service was accessed and no upload/submission occurred.
- Recheck pagination after any author edits or replacement of equation images with native math. Other rendering environments may change DOCX pagination.

Reproduction: `REPRODUCE.md`. Automated structural checks: `verify_package.py`. Evidence and source checksums: `CLAIM_EVIDENCE_MAP.md`, `source_checksums.json`.

# Targeted revision — 13 November 2026

- Preserved the input in `../original_based_20261112_v1/`; edited the DOCX directly into a separate revision.
- Replaced the outdated capacity-comparison sentence with the exact requested wording.
- Added direct Delaware dataset reference [10], using the saved primary metadata `sanket_2026/raw_data/candidates/de_drmh_cny3_meta.json` and recorded 10 November retrieval. Renumbered the three weather references to [11]–[13] and updated their citations. Live metadata retrieval through the web tool failed; bibliographic identity is supported by the preserved source metadata and data audit.
- Reduced non-image body paragraph spacing after from 2 pt to 1 pt and reference spacing from 3 pt to 1 pt. No text cuts were needed. Fonts, template margins, section geometry, tables, equation images, figures, authors and both limitations paragraphs were preserved.
- Confirmed the original circuit exists and supplied `supplementary/original_baseline_circuit.png`, plus the explicitly labeled 15-qubit p=2 baseline redraw in SVG/PDF/PNG. The supplementary claim remains valid.
- Kept the architecture and evidence-based result figures. Did not restore the obsolete runtime chart.

## Final checks

Microsoft Word 16.0 exported the final DOCX directly to PDF. Word and pypdf both report **exactly six pages**. All references [1]–[13] are on page 6. Poppler rendered every page at a 1700-pixel long edge; all six were visually inspected. Equations, captions, table text and references fit without observed clipping or unreadable text. Structural verification additionally confirms identical image bytes, tables, section geometry and styles, and unchanged limitations text. See `QA_RESULTS.json` and `verify_revision.py`.

The locally saved input PDF already had six pages; the seven-page rendering reported by the author was not reproduced here. The delivered PDF's six-page count is verified independently. DOCX pagination can differ by renderer; re-export after any author edits.

This is an author-review candidate. External conference-policy, similarity and PDF eXpress checks are not certified. No submission or publication was performed.

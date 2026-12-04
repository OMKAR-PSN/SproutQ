# Current reference draft status — 12 November 2026

Editable Word and matching Word-exported PDF now exist: SproutQ_Reference_Draft.docx and SproutQ_Reference_Draft.pdf. Built using supplied official A4 template, normalized from Strict OOXML in a separate working copy. All three rendered pages were inspected; duplicate section labels and chart-label crowding were corrected. Original author order/details preserved.

This remains a CONTENT AND LAYOUT WORKING DRAFT, not the completed publication-quality package requested. Equations are editable Word math but still have linear notation/underscores and require professional subscript/fraction construction. The two-column layout has unused space before a figure. Missing work includes architecture diagram, complete related-work/data-source bibliography, remaining model/classical/QAOA tables and detailed extraction-threshold/source verification. Do not submit this version.

Historical statistics were recalculated directly from qaoa_20seeds_20261105T111128Z.json, not copied from its summary. historical_recalculated.json preserves the results. 13/20 extracted hits; utility mean 100.6495083, sample SD 0.5830449; mean runtime 927.8109 s, median 157.9375 s; excluding run_index 11 gives mean 154.3494737 s. These timings include a major anomaly and are not directly comparable to the separate capacity campaign.

Template-download blocker is resolved by the user-supplied template. Earlier README/checklist statements saying no DOCX/PDF exists are superseded by this status file. AI-assistance policy review remains an author responsibility.

Build: run build_evidence.py using Python with Matplotlib, then build_manuscript.py using the bundled document Python runtime. PDF export used installed Microsoft Word because render_docx.py could not find LibreOffice. Poppler pdftoppm generated inspected page PNGs in rendered/revised-*.png. No experiments rerun, no scientific outputs or original manuscripts changed.

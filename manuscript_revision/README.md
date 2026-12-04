# SproutQ reference revision — work in progress

Read AUTHOR_REVIEW_CHECKLIST.md before using this package. REFERENCE_CONTENT_DRAFT.md is an incomplete content draft, not camera-ready. Official template acquisition was blocked by IEEE's HTTP 202 WAF challenge; an empty .docx download is not a document deliverable. No final DOCX/PDF has been built or visually verified.

Rebuild evidence figures and CSV tables from project root:

    python manuscript_revision/build_evidence.py

Uses installed Matplotlib; reads saved research JSON only. Outputs SVG, PDF and 300 dpi PNG. recalculated_statistics.json records independently recomputed aggregates. Source PDF and DOCX text extracts are working files, not layout-verification evidence.

Missing next work: official template, full citation/source verification, historical-run reaggregation, architecture and remaining tables, editable Word equations, final reference DOCX/PDF and visual page inspection.

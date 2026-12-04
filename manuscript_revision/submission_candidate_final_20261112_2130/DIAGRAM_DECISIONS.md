# Diagram decisions

Inspected both embedded images in the earlier editable manuscript `Downloads/SproutQ_IEEE (1) (1).docx`, and both images in the earlier six-page PDF `SproutQ_IEEE (1) (2).pdf` (pages 3 and 5). They are the architecture and generic 15-qubit circuit. Read-only extraction/contact sheet is in `source_review/`.

| Prior asset | Decision | Reason / replacement |
|---|---|---|
| Start/End-heavy architecture (DOCX image2, PDF page 3) | Redraw | Fig. 1 retains independent continuous and atomic paths, adds classical storage and independent decoded-utility validation, includes baseline application QAOA, and separates capacity research. Weather labels include provenance rather than asserting all inputs are observations. |
| Generic two-layer, 15-qubit circuit (DOCX image1, PDF page 5) | Omit from main paper | It illustrates the historical baseline rather than the new 13-qubit experiment and is not generated from that actual circuit. Configuration and mixer are described in prose. Original retained in source review, not represented as new evidence. |
| Input candidate landscape architecture | Rebuild | Removed literal backslash-n labels, corrected missing application QAOA and unconnected LP output. New diagram is portrait and readable at column width. |
| Saved weather paired chart | Rebuild from JSON | Fig. 2 reports allocation and transport changes for no-effect and constructed scarcity cases; fixed friction is explicit. |
| Earlier connected-seed chart / input grouped chart | Rebuild | Fig. 3 uses categorical runs, a gap between depths, and a separate explicit ground-state count panel. Zeros stay zero. |
| Obsolete runtime illustrations | Exclude | No 89.30-s/0.18-s comparison or unsupported speedup is retained. |

All final charts have SVG, PDF and 600-dpi PNG exports. Editable deterministic plotting source is `figures/figure_and_equation_source.py` (a copy of the revision builder); `--assets` generates assets and CSVs without solving an optimization problem. No AI-generated scientific artwork was used.

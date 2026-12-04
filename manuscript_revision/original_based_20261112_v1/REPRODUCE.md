# Reproduction and package contents

Run from `C:\Users\Omkar\Desktop\Hack4Hummanity`. This workflow reads saved results; it does not launch research experiments.

```powershell
# Build DOCX from the preserved narrative source and existing images.
& 'C:\Users\Omkar\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' manuscript_revision/build_original_based.py
# Optional figure/equation regeneration (existing matplotlib installation).
& C:\Python313\python.exe manuscript_revision/build_original_based.py --assets
& C:\Python313\python.exe manuscript_revision/original_based_20261112_v1/figures/draw_supplement.py
```

`figures/figure_and_equation_source.py` archives the canonical builder. Run the canonical path above because its repository-relative paths depend on its location. Equations are rendered from the LaTeX expressions in that builder, also preserved in `equations/equations.tex`.

PDF was exported with Microsoft Word 16.0 on Windows:

```powershell
$taskDir='C:\Users\Omkar\Desktop\Hack4Hummanity\manuscript_revision\original_based_20261112_v1'
$word=New-Object -ComObject Word.Application
$word.Visible=$false
$word.DisplayAlerts=0
try {
  $doc=$word.Documents.Open((Join-Path $taskDir 'SproutQ_Revised_Original_Based.docx'))
  $doc.ExportAsFixedFormat((Join-Path $taskDir 'SproutQ_Revised_Original_Based.pdf'),17)
  $doc.ComputeStatistics(2)
  $doc.Close(0)
} finally { $word.Quit() }
& 'C:\Users\Omkar\.cache\codex-runtimes\codex-primary-runtime\dependencies\native\poppler\Library\bin\pdftoppm.exe' -scale-to 1700 -png "$taskDir\SproutQ_Revised_Original_Based.pdf" "$taskDir\rendered\page"
& 'C:\Users\Omkar\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' "$taskDir\verify_package.py"
```

The final command checks page count, image/figure counts, equation DPI, references, tables and historical aggregates. Visual QA is separate and documented in `FINAL_QA_CHECKLIST.md`; successful structural checks alone do not establish good layout. All six current page PNGs are retained. Any editing requires a new export and pagination check.

`input_checksums.json` identifies supplied inputs. `source_checksums.json` identifies saved scientific sources. `delivery_checksums.json` identifies final DOCX/PDF. The supplementary circuit is outside the six-page manuscript.

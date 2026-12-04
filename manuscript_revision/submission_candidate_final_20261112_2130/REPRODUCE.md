# Reproduction and scope

Run from `C:\Users\Omkar\Desktop\Hack4Hummanity`. The canonical revision script is `manuscript_revision/revise_candidate.py`; editable manuscript content is `manuscript.md` in this package. The builder points to this timestamped output directory and reads frozen results; it does not run experiments.

```powershell
# Scientific asset generation only (existing plotting environment)
& C:\Python313\python.exe manuscript_revision/revise_candidate.py --assets

# DOCX authoring with bundled document dependencies
& 'C:\Users\Omkar\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' manuscript_revision/revise_candidate.py

# Export the DOCX using an isolated, hidden Word automation instance
$taskDir = 'C:\Users\Omkar\Desktop\Hack4Hummanity\manuscript_revision\submission_candidate_final_20261112_2130'
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
  $doc = $word.Documents.Open((Join-Path $taskDir 'SproutQ_Submission_Candidate.docx'))
  $doc.ExportAsFixedFormat((Join-Path $taskDir 'SproutQ_Submission_Candidate.pdf'),17)
  $doc.Close(0)
} finally { $word.Quit() }

# Render the delivered PDF for visual checks
& 'C:\Users\Omkar\.cache\codex-runtimes\codex-primary-runtime\dependencies\native\poppler\Library\bin\pdftoppm.exe' -scale-to 1700 -png "$taskDir\SproutQ_Submission_Candidate.pdf" "$taskDir\rendered\page"
```

Rendering used Microsoft Word 16.0 on Windows. The bundled `render_docx.py` was attempted: it rejected the template's point-valued page-size attributes (`595.30pt`), then could not find `soffice.exe`; temporary-folder cleanup also reported access denied. Word export and Poppler were the successful fallback. This was not counted as a LibreOffice pass.

No application services, solver campaign or new environment were started. Word automation instances created for export were closed. Scientific JSONs, original manuscripts, supplied template, and the original `submission_candidate` package were used read-only. Earlier layout iterations remain outside this final timestamped package.

The authoring source is also copied into `figures/figure_and_equation_source.py` for inspection; run the canonical script above because its root resolution is repository-relative.

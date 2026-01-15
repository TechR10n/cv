# Project Context for Claude Code

## What This Is

A CV/resume generator that uses YAML as the single source of truth and outputs:
- **Markdown** (.md) - For GitHub rendering and copy/paste to web forms
- **DOCX** (.docx) - For traditional resume submissions
- **PDF** (.pdf) - For formal applications (requires pandoc + texlive)

## Key Files

- `cv.yaml` - **THE SOURCE OF TRUTH** - All resume data lives here
- `build.py` - Generator script (Python 3.10+)
- `output/` - Generated files with ISO date in filename
- `templates/` - Customizable templates for styling output
  - `resume.tex` - LaTeX template for PDF (fonts, colors, spacing)
  - `resume_template.docx` - DOCX template (styles for headings, body text)

## Design Decisions

1. **YAML over Markdown** - Structured data is unambiguous, no markdown dialect issues
2. **ASCII for LaTeX** - Uses `-` bullets and `---` em dashes so pandoc PDF works without font issues
3. **ISO dates in filenames** - `cv_hammang_ryan_2026_01_15.md` for version tracking
4. **python-docx for DOCX** - Direct generation, no pandoc dependency
5. **pandoc for PDF** - Best quality, requires LaTeX (texlive-xetex)

## Common Tasks

### Add a new job
```yaml
experience:
  - company: New Company
    title: New Title
    start: 2026-02
    end: present
    # ... see schema in README.md
```

### Add a new project to existing job
Add to the `projects:` list under the relevant company in `experience:`

### Update contact info
Edit the `contact:` section at the top of cv.yaml

### Generate outputs
```bash
python build.py        # All formats
python build.py md     # Markdown only
python build.py docx   # DOCX only
```

## Customizing Templates

### DOCX Template
1. Open `templates/resume_template.docx` in Word/LibreOffice
2. Modify styles via Format > Styles:
   - **Title** - Your name at top
   - **Heading 1** - Section headers (Experience, Education)
   - **Heading 2** - Company names
   - **Heading 3** - Project names
   - **Normal** - Body text
3. Save the file (build.py will use it automatically)

### PDF/LaTeX Template
Edit `templates/resume.tex` to customize:
- Colors: `\definecolor{headercolor}{RGB}{0,51,102}`
- Fonts: `\setmainfont{Calibri}` (must be installed)
- Margins: `\usepackage[margin=0.75in]{geometry}`
- Section spacing: `\titlespacing*{\section}{...}`

## Dependencies

```bash
pip install pyyaml python-docx
# Optional for PDF:
# sudo apt-get install pandoc texlive-xetex texlive-latex-recommended
```

## Extension Ideas

1. Add `build.py linkedin` - Plain text output optimized for LinkedIn paste
2. Add `build.py ats` - Stripped-down version for ATS parsing
3. Add `build.py html` - Web portfolio version
4. Add schema validation with pydantic
5. Add JSON Resume export for ecosystem compatibility

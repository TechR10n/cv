# CV Generator

Generate resume outputs (Markdown, DOCX, PDF) from a single YAML data source.

## Quick Start

```bash
# Install dependencies
pip install pyyaml python-docx

# For PDF generation (optional)
sudo apt-get install pandoc texlive-xetex

# Generate all outputs
python build.py
```

## Files

```
cv-repo/
├── cv.yaml          ← Edit this (source of truth)
├── build.py         ← Generator script
├── output/
│   ├── cv_hammang_ryan_YYYY_MM_DD.md
│   ├── cv_hammang_ryan_YYYY_MM_DD.docx
│   └── cv_hammang_ryan_YYYY_MM_DD.pdf
└── README.md
```

## Commands

| Command | Output |
|---------|--------|
| `python build.py` | All formats |
| `python build.py md` | Markdown only |
| `python build.py docx` | DOCX only |
| `python build.py pdf` | PDF only |
| `python build.py clean` | Remove outputs |

## YAML Schema

```yaml
meta:
  author_first: ryan
  author_last: hammang

contact:
  name: Ryan Hammang
  headline: Solution Architect | ...
  location: Atlanta, GA
  email: ryan@example.com
  linkedin: linkedin.com/in/...
  github: github.com/...

about: |
  First-person narrative for LinkedIn About section...

experience:
  - company: Company Name
    title: Job Title
    start: 2024
    end: present
    location: City, ST
    summary: |
      Brief company/role description.
    
    sections:
      - name: Section Name
        bullets:
          - Achievement or responsibility
        certifications:
          - Cert Name
    
    projects:
      - name: Project Name
        industry: Industry / Vertical
        date: 2024
        context: |
          Business problem description.
        approach: |
          What you did.
        outcome: |
          What you delivered.
        skills:
          - Skill 1
        technologies:
          - Tech 1
    
    technologies:
      - Tech used across role

other_experience:
  - name: Project Name
    industry: Industry
    date: 2023
    context: ...
    approach: ...
    outcome: ...

early_career:
  - company: Company
    title: Title
    start: 2001
    end: 2002
    description: |
      Role description.
    bullets:
      - Achievement
    sections:
      - name: Section
        bullets:
          - Item

education:
  - institution: University
    degree: Degree Name
    minor: Optional minor
    capstone:
      title: Project Title
      description: |
        Description.
    highlights:
      - Highlight item

certifications:
  - name: Certification Name
    issuer: Issuing Organization

skills:
  platforms:
    - Skill 1
  cloud:
    - Skill 2
  languages:
    - Python
```

## Characters

The generator uses ASCII for LaTeX compatibility:

| Output | Source | LaTeX Result |
|--------|--------|--------------|
| Bullet | `-` | `\item` (proper list) |
| Em dash | `---` | Proper em dash |
| Quotes | `"` | Smart quotes via pandoc |

This ensures `pandoc` can generate PDFs without Unicode/font issues.

## LinkedIn Workflow

1. Edit `cv.yaml` with your updates
2. Run `python build.py md`
3. Open `output/cv_*.md` 
4. Copy relevant sections to LinkedIn
5. Adjust tone (third-person → first-person for About)

The `about:` field is already written in first person for direct use.

---

## Continuing with Claude Code

To extend this project with Claude Code, start with these prompts:

### Add Features

```
Add a LinkedIn-optimized text output that:
- Strips markdown formatting
- Uses plain dashes instead of em dashes
- Outputs separate files for each section (about.txt, experience.txt, skills.txt)
```

### Improve PDF Output

```
Replace pandoc PDF generation with reportlab for:
- No LaTeX dependency
- Better control over styling
- Custom header with contact info
```

### Add Validation

```
Add YAML schema validation using jsonschema or pydantic:
- Required fields
- Date format validation
- Warn on missing technologies
```

### Add HTML Output

```
Add HTML output with:
- Responsive CSS for web portfolio
- Print stylesheet for PDF fallback
- SEO meta tags from contact info
```

### Project-Specific Updates

```
Replace "[Governance Tool]" placeholder in cv.yaml with the 
actual product name when rebranding is complete. The placeholder
appears in the Mementropy Labs open source section.
```

### Recommended Improvements

1. **JSON Resume export** - Add `build.py jsonresume` for compatibility with jsonresume.org ecosystem

2. **ATS optimization** - Generate a plain-text version stripped of all formatting for ATS parsing

3. **Diff tracking** - Git hook to auto-generate outputs on commit

4. **LinkedIn API** - Research whether LinkedIn's Profile Edit API could accept programmatic updates (spoiler: requires partner approval)

---

## Dependencies

**Required:**
- Python 3.10+
- pyyaml
- python-docx

**Optional (for PDF):**
- pandoc
- texlive-xetex (or texlive-full)

## License

Personal use only.

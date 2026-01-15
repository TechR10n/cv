#!/usr/bin/env python3
"""
CV Generator

Generates Markdown, DOCX, and PDF outputs from cv.yaml.
Output filenames include ISO date: cv_lastname_firstname_YYYY_MM_DD.{md,docx,pdf}

Usage:
    python build.py              # Build all outputs
    python build.py md           # Markdown only
    python build.py docx         # DOCX only
    python build.py pdf          # PDF only
    python build.py clean        # Remove output files

Requirements:
    pip install pyyaml python-docx

    For PDF: pandoc, texlive-xetex

Notes:
    Uses ASCII for LaTeX compatibility:
    - Bullets: - (pandoc converts to itemize)
    - Em dash: --- (pandoc converts to proper em dash)
    - Quotes: straight " (pandoc handles smart conversion)
"""

import subprocess
import sys
from datetime import date
from pathlib import Path
from typing import Any

import yaml

# Configuration
SOURCE_FILE = Path("cv.yaml")
OUTPUT_DIR = Path("output")
TEMPLATE_DIR = Path("templates")
DOCX_TEMPLATE = TEMPLATE_DIR / "resume_template.docx"
LATEX_TEMPLATE = TEMPLATE_DIR / "resume.tex"

# ASCII characters for LaTeX compatibility
# pandoc converts these to proper typographic output
BULLET = "-"      # pandoc converts to \item in LaTeX
EM_DASH = "---"   # pandoc converts to em dash
# Use straight quotes - pandoc smart quotes handles conversion


def load_cv() -> dict[str, Any]:
    """Load CV data from YAML file."""
    with open(SOURCE_FILE, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def get_output_basename(cv: dict) -> str:
    """Generate output filename with ISO date."""
    meta = cv.get("meta", {})
    last = meta.get("author_last", "author")
    first = meta.get("author_first", "")
    today = date.today().strftime("%Y_%m_%d")
    return f"cv_{last}_{first}_{today}"


def format_date_range(start: Any, end: Any) -> str:
    """Format start/end dates for display."""
    start_str = str(start) if start else ""
    end_str = str(end) if end else ""
    
    if end_str.lower() == "present":
        end_str = "Present"
    
    if start_str and end_str:
        return f"{start_str} {EM_DASH} {end_str}"
    return start_str or end_str


# =============================================================================
# MARKDOWN GENERATOR
# =============================================================================

def generate_markdown(cv: dict, include_about: bool = False) -> str:
    """Generate Markdown from CV data.

    Args:
        cv: CV data dictionary
        include_about: Include About section (for LinkedIn). Resumes should set False.
    """
    lines = []
    contact = cv.get("contact", {})
    
    # Header
    lines.append(f"# {contact.get('name', 'Name')}")
    lines.append("")
    
    # Contact line
    contact_parts = []
    if loc := contact.get("location"):
        contact_parts.append(loc)
    if email := contact.get("email"):
        contact_parts.append(email)
    if li := contact.get("linkedin"):
        contact_parts.append(f"[LinkedIn]({li})")
    if gh := contact.get("github"):
        contact_parts.append(f"[GitHub]({gh})")
    
    if contact_parts:
        lines.append(" | ".join(contact_parts))
        lines.append("")
    
    if headline := contact.get("headline"):
        lines.append(f"**{headline}**")
        lines.append("")
    
    # About (LinkedIn only, not for resumes)
    if include_about and (about := cv.get("about")):
        lines.append("## About")
        lines.append("")
        lines.append(about.strip())
        lines.append("")

    # Experience
    if experience := cv.get("experience"):
        lines.append("## Consulting Experience")
        lines.append("")
        
        for job in experience:
            lines.extend(_md_job(job))
    
    # Other Experience
    if other := cv.get("other_experience"):
        lines.append("## Other Professional Experience")
        lines.append("")
        
        for project in other:
            lines.extend(_md_project(project))
    
    # Early Career
    if early := cv.get("early_career"):
        lines.append("## Industry and Military Experience")
        lines.append("")
        
        for job in early:
            lines.extend(_md_early_career(job))
    
    # Education
    if education := cv.get("education"):
        lines.append("## Education")
        lines.append("")
        
        for edu in education:
            lines.extend(_md_education(edu))
    
    # Certifications
    if certs := cv.get("certifications"):
        lines.append("## Certifications")
        lines.append("")
        for cert in certs:
            name = cert.get("name", "")
            issuer = cert.get("issuer", "")
            lines.append(f"{BULLET} {name}" + (f" ({issuer})" if issuer else ""))
        lines.append("")
    
    # Skills
    if skills := cv.get("skills"):
        lines.append("## Skills")
        lines.append("")
        
        for category, items in skills.items():
            label = category.replace("_", " ").title()
            lines.append(f"**{label}:** {', '.join(items)}")
            lines.append("")
    
    return "\n".join(lines)


def _md_job(job: dict) -> list[str]:
    """Format a job entry for Markdown."""
    lines = []
    
    company = job.get("company", "")
    title = job.get("title", "")
    date_range = format_date_range(job.get("start"), job.get("end"))
    location = job.get("location", "")
    
    lines.append(f"### {company}")
    title_line = f"**{title}**"
    if date_range:
        title_line += f" | {date_range}"
    if location:
        title_line += f" | {location}"
    lines.append(title_line)
    lines.append("")
    
    if summary := job.get("summary"):
        lines.append(summary.strip())
        lines.append("")
    
    # Sections (named groups of bullets)
    for section in job.get("sections", []):
        if name := section.get("name"):
            lines.append(f"**{name}**")
            lines.append("")

        for bullet in section.get("bullets", []):
            lines.append(f"{BULLET} {bullet}")
        lines.append("")

        if certs := section.get("certifications"):
            lines.append(f"*Certifications:* {', '.join(certs)}")
            lines.append("")
    
    # Projects
    for project in job.get("projects", []):
        lines.extend(_md_project(project))
    
    # Technologies
    if tech := job.get("technologies"):
        lines.append(f"**Core Technologies:** {', '.join(tech)}")
        lines.append("")
    
    return lines


def _md_project(project: dict) -> list[str]:
    """Format a project entry for Markdown."""
    lines = []

    name = project.get("name", "")
    industry = project.get("industry", "")
    proj_date = project.get("date", "")

    # Use bold text instead of #### heading for cleaner hierarchy
    header_parts = [f"**{name}**"]
    if industry:
        header_parts.append(industry)
    if proj_date:
        header_parts.append(str(proj_date))
    lines.append(" | ".join(header_parts))
    lines.append("")

    if context := project.get("context"):
        lines.append(f"{BULLET} *Context:* {context.strip()}")
    if approach := project.get("approach"):
        lines.append(f"{BULLET} *Approach:* {approach.strip()}")
    if outcome := project.get("outcome"):
        lines.append(f"{BULLET} *Outcome:* {outcome.strip()}")
    if skills := project.get("skills"):
        lines.append(f"{BULLET} *Skills:* {', '.join(skills)}")
    if tech := project.get("technologies"):
        lines.append(f"{BULLET} *Stack:* {', '.join(tech)}")
    lines.append("")

    return lines


def _md_early_career(job: dict) -> list[str]:
    """Format early career entry for Markdown."""
    lines = []
    
    company = job.get("company", "")
    title = job.get("title", "")
    note = job.get("note", "")
    job_type = job.get("type", "")
    date_range = format_date_range(job.get("start"), job.get("end"))
    
    company_line = company
    if note:
        company_line += f" [{note}]"
    lines.append(f"### {company_line}")
    
    title_line = f"**{title}**"
    if job_type:
        title_line += f" ({job_type})"
    if date_range:
        title_line += f" | {date_range}"
    lines.append(title_line)
    lines.append("")
    
    if desc := job.get("description"):
        lines.append(desc.strip())
        lines.append("")
    
    for highlight in job.get("highlights", []):
        lines.append(f"{BULLET} {highlight}")
    if job.get("highlights"):
        lines.append("")
    
    for bullet in job.get("bullets", []):
        lines.append(f"{BULLET} {bullet}")
    if job.get("bullets"):
        lines.append("")
    
    # Sections
    for section in job.get("sections", []):
        if name := section.get("name"):
            lines.append(f"**{name}**")
        for bullet in section.get("bullets", []):
            lines.append(f"{BULLET} {bullet}")
        lines.append("")
    
    if tech := job.get("technologies"):
        lines.append(f"**Technologies:** {', '.join(tech)}")
        lines.append("")
    
    return lines


def _md_education(edu: dict) -> list[str]:
    """Format education entry for Markdown."""
    lines = []
    
    institution = edu.get("institution", "")
    degree = edu.get("degree", "")
    
    lines.append(f"### {institution}")
    lines.append(f"**{degree}**")
    lines.append("")
    
    if minor := edu.get("minor"):
        lines.append(f"Minor: {minor}")
        lines.append("")
    
    if capstone := edu.get("capstone"):
        lines.append(f"**Capstone: {capstone.get('title', '')}**")
        if desc := capstone.get("description"):
            lines.append(desc.strip())
        lines.append("")
    
    for highlight in edu.get("highlights", []):
        lines.append(f"{BULLET} {highlight}")
    if edu.get("highlights"):
        lines.append("")
    
    return lines


# =============================================================================
# DOCX GENERATOR
# =============================================================================

def generate_docx(cv: dict, output_path: Path) -> bool:
    """Generate DOCX from CV data using python-docx."""
    try:
        from docx import Document
        from docx.shared import Pt, Inches, RGBColor
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        from docx.enum.style import WD_STYLE_TYPE
    except ImportError:
        print("  ✗ python-docx not installed")
        print("    Install with: pip install python-docx")
        return False

    # Use template if it exists, otherwise create blank document
    if DOCX_TEMPLATE.exists():
        doc = Document(DOCX_TEMPLATE)
        # Clear template sample content
        for para in doc.paragraphs[:]:
            para._element.getparent().remove(para._element)
        print(f"  Using template: {DOCX_TEMPLATE}")
    else:
        doc = Document()
    contact = cv.get("contact", {})
    
    # Set up styles
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(10)
    
    # Margins
    for section in doc.sections:
        section.top_margin = Inches(0.5)
        section.bottom_margin = Inches(0.5)
        section.left_margin = Inches(0.6)
        section.right_margin = Inches(0.6)
    
    # Name header
    name_para = doc.add_paragraph()
    name_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    name_run = name_para.add_run(contact.get("name", ""))
    name_run.bold = True
    name_run.font.size = Pt(18)
    
    # Contact line
    contact_parts = []
    if loc := contact.get("location"):
        contact_parts.append(loc)
    if email := contact.get("email"):
        contact_parts.append(email)
    if li := contact.get("linkedin"):
        contact_parts.append(li)
    
    if contact_parts:
        contact_para = doc.add_paragraph()
        contact_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        contact_run = contact_para.add_run(" | ".join(contact_parts))
        contact_run.font.size = Pt(9)
    
    # Headline
    if headline := contact.get("headline"):
        hl_para = doc.add_paragraph()
        hl_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        hl_run = hl_para.add_run(headline)
        hl_run.font.size = Pt(10)
        hl_run.italic = True
    
    # About
    if about := cv.get("about"):
        _docx_heading(doc, "About", level=1)
        doc.add_paragraph(about.strip())
    
    # Experience
    if experience := cv.get("experience"):
        _docx_heading(doc, "Consulting Experience", level=1)
        for job in experience:
            _docx_job(doc, job)
    
    # Other Experience
    if other := cv.get("other_experience"):
        _docx_heading(doc, "Other Professional Experience", level=1)
        for project in other:
            _docx_project(doc, project)
    
    # Early Career
    if early := cv.get("early_career"):
        _docx_heading(doc, "Industry and Military Experience", level=1)
        for job in early:
            _docx_early_career(doc, job)
    
    # Education
    if education := cv.get("education"):
        _docx_heading(doc, "Education", level=1)
        for edu in education:
            _docx_education(doc, edu)
    
    # Certifications
    if certs := cv.get("certifications"):
        _docx_heading(doc, "Certifications", level=1)
        for cert in certs:
            name = cert.get("name", "")
            issuer = cert.get("issuer", "")
            text = f"{BULLET} {name}" + (f" ({issuer})" if issuer else "")
            doc.add_paragraph(text)
    
    # Skills
    if skills := cv.get("skills"):
        _docx_heading(doc, "Skills", level=1)
        for category, items in skills.items():
            label = category.replace("_", " ").title()
            para = doc.add_paragraph()
            para.add_run(f"{label}: ").bold = True
            para.add_run(", ".join(items))
    
    doc.save(output_path)
    return True


def _docx_heading(doc, text: str, level: int = 1):
    """Add a styled heading to the document."""
    from docx.shared import Pt, RGBColor
    
    para = doc.add_paragraph()
    run = para.add_run(text)
    run.bold = True
    
    if level == 1:
        run.font.size = Pt(14)
        run.font.color.rgb = RGBColor(0, 51, 102)
        para.space_before = Pt(12)
        para.space_after = Pt(4)
    elif level == 2:
        run.font.size = Pt(12)
        para.space_before = Pt(10)
        para.space_after = Pt(2)
    elif level == 3:
        run.font.size = Pt(11)
        para.space_before = Pt(8)
        para.space_after = Pt(2)


def _docx_job(doc, job: dict):
    """Add a job entry to the document."""
    from docx.shared import Pt
    
    company = job.get("company", "")
    title = job.get("title", "")
    date_range = format_date_range(job.get("start"), job.get("end"))
    location = job.get("location", "")
    
    # Company heading
    _docx_heading(doc, company, level=2)
    
    # Title line
    title_parts = [title]
    if date_range:
        title_parts.append(date_range)
    if location:
        title_parts.append(location)
    
    title_para = doc.add_paragraph()
    title_run = title_para.add_run(" | ".join(title_parts))
    title_run.bold = True
    title_run.font.size = Pt(10)
    
    if summary := job.get("summary"):
        doc.add_paragraph(summary.strip())
    
    # Sections
    for section in job.get("sections", []):
        if name := section.get("name"):
            section_para = doc.add_paragraph()
            section_para.add_run(name).bold = True
        
        for bullet in section.get("bullets", []):
            doc.add_paragraph(f"{BULLET} {bullet}")
        
        if certs := section.get("certifications"):
            cert_para = doc.add_paragraph()
            cert_para.add_run("Certifications: ").bold = True
            cert_para.add_run(", ".join(certs))
    
    # Projects
    for project in job.get("projects", []):
        _docx_project(doc, project)
    
    # Technologies
    if tech := job.get("technologies"):
        tech_para = doc.add_paragraph()
        tech_para.add_run("Core Technologies: ").bold = True
        tech_para.add_run(", ".join(tech))


def _docx_project(doc, project: dict):
    """Add a project entry to the document."""
    from docx.shared import Pt
    
    name = project.get("name", "")
    industry = project.get("industry", "")
    proj_date = project.get("date", "")
    
    # Project heading
    header_parts = [name]
    if industry:
        header_parts.append(industry)
    if proj_date:
        header_parts.append(str(proj_date))
    
    _docx_heading(doc, " | ".join(header_parts), level=3)
    
    if context := project.get("context"):
        para = doc.add_paragraph()
        para.add_run("Context: ").bold = True
        para.add_run(context.strip())
    
    if approach := project.get("approach"):
        para = doc.add_paragraph()
        para.add_run("Approach: ").bold = True
        para.add_run(approach.strip())
    
    if outcome := project.get("outcome"):
        para = doc.add_paragraph()
        para.add_run("Outcome: ").bold = True
        para.add_run(outcome.strip())
    
    if skills := project.get("skills"):
        para = doc.add_paragraph()
        para.add_run("Skills: ").bold = True
        para.add_run(", ".join(skills))
    
    if tech := project.get("technologies"):
        para = doc.add_paragraph()
        para.add_run("Stack: ").bold = True
        para.add_run(", ".join(tech))


def _docx_early_career(doc, job: dict):
    """Add early career entry to the document."""
    from docx.shared import Pt
    
    company = job.get("company", "")
    note = job.get("note", "")
    title = job.get("title", "")
    job_type = job.get("type", "")
    date_range = format_date_range(job.get("start"), job.get("end"))
    
    company_text = company
    if note:
        company_text += f" [{note}]"
    _docx_heading(doc, company_text, level=2)
    
    title_parts = [title]
    if job_type:
        title_parts[0] += f" ({job_type})"
    if date_range:
        title_parts.append(date_range)
    
    title_para = doc.add_paragraph()
    title_para.add_run(" | ".join(title_parts)).bold = True
    
    if desc := job.get("description"):
        doc.add_paragraph(desc.strip())
    
    for highlight in job.get("highlights", []):
        doc.add_paragraph(f"{BULLET} {highlight}")
    
    for bullet in job.get("bullets", []):
        doc.add_paragraph(f"{BULLET} {bullet}")
    
    for section in job.get("sections", []):
        if name := section.get("name"):
            sec_para = doc.add_paragraph()
            sec_para.add_run(name).bold = True
        for bullet in section.get("bullets", []):
            doc.add_paragraph(f"{BULLET} {bullet}")
    
    if tech := job.get("technologies"):
        para = doc.add_paragraph()
        para.add_run("Technologies: ").bold = True
        para.add_run(", ".join(tech))


def _docx_education(doc, edu: dict):
    """Add education entry to the document."""
    institution = edu.get("institution", "")
    degree = edu.get("degree", "")
    
    _docx_heading(doc, institution, level=2)
    
    degree_para = doc.add_paragraph()
    degree_para.add_run(degree).bold = True
    
    if minor := edu.get("minor"):
        doc.add_paragraph(f"Minor: {minor}")
    
    if capstone := edu.get("capstone"):
        cap_para = doc.add_paragraph()
        cap_para.add_run(f"Capstone: {capstone.get('title', '')}").bold = True
        if desc := capstone.get("description"):
            doc.add_paragraph(desc.strip())
    
    for highlight in edu.get("highlights", []):
        doc.add_paragraph(f"{BULLET} {highlight}")


# =============================================================================
# PDF GENERATOR (via Markdown → pandoc, or reportlab)
# =============================================================================

def generate_pdf(cv: dict, output_path: Path, md_path: Path) -> bool:
    """Generate PDF from Markdown via pandoc."""
    # First ensure we have markdown
    if not md_path.exists():
        md_content = generate_markdown(cv)
        md_path.write_text(md_content, encoding="utf-8")

    # Build pandoc command
    cmd = [
        "pandoc",
        str(md_path),
        "-o", str(output_path),
        "--pdf-engine=xelatex",
    ]

    # Use custom template if it exists
    if LATEX_TEMPLATE.exists():
        cmd.extend(["--template", str(LATEX_TEMPLATE)])
        print(f"  Using template: {LATEX_TEMPLATE}")
    else:
        # Fallback to inline variables
        cmd.extend([
            "-V", "geometry:margin=0.75in",
            "-V", "fontsize=10pt",
            "-V", "mainfont=DejaVu Sans",
        ])
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return True
    except subprocess.CalledProcessError as e:
        print(f"  ✗ pandoc failed: {e.stderr[:200]}")
        return False
    except FileNotFoundError:
        print("  ✗ pandoc not found")
        print("    Install with: sudo apt-get install pandoc texlive-xetex")
        return False


# =============================================================================
# MAIN
# =============================================================================

def build_all():
    """Build all output formats."""
    OUTPUT_DIR.mkdir(exist_ok=True)
    
    print("📂 Loading cv.yaml...")
    cv = load_cv()
    basename = get_output_basename(cv)
    
    # Markdown
    print(f"\n📝 Building Markdown...")
    md_path = OUTPUT_DIR / f"{basename}.md"
    md_content = generate_markdown(cv)
    md_path.write_text(md_content, encoding="utf-8")
    print(f"  ✓ {md_path}")
    
    # DOCX
    print(f"\n📄 Building DOCX...")
    docx_path = OUTPUT_DIR / f"{basename}.docx"
    if generate_docx(cv, docx_path):
        print(f"  ✓ {docx_path}")
    
    # PDF
    print(f"\n📕 Building PDF...")
    pdf_path = OUTPUT_DIR / f"{basename}.pdf"
    if generate_pdf(cv, pdf_path, md_path):
        print(f"  ✓ {pdf_path}")
    
    print("\n" + "=" * 40)
    print("✓ Build complete!")


def clean():
    """Remove output files."""
    print("🧹 Cleaning output directory...")
    if OUTPUT_DIR.exists():
        for f in OUTPUT_DIR.iterdir():
            if f.is_file():
                f.unlink()
                print(f"  Removed: {f}")
    print("  Done")


def main():
    args = sys.argv[1:]
    
    if not SOURCE_FILE.exists():
        print(f"✗ Source file not found: {SOURCE_FILE}")
        sys.exit(1)
    
    OUTPUT_DIR.mkdir(exist_ok=True)
    cv = load_cv()
    basename = get_output_basename(cv)
    
    if not args:
        build_all()
    
    elif args[0] == "md":
        md_path = OUTPUT_DIR / f"{basename}.md"
        md_content = generate_markdown(cv)
        md_path.write_text(md_content, encoding="utf-8")
        print(f"✓ {md_path}")
    
    elif args[0] == "docx":
        docx_path = OUTPUT_DIR / f"{basename}.docx"
        if generate_docx(cv, docx_path):
            print(f"✓ {docx_path}")
    
    elif args[0] == "pdf":
        md_path = OUTPUT_DIR / f"{basename}.md"
        pdf_path = OUTPUT_DIR / f"{basename}.pdf"
        if generate_pdf(cv, pdf_path, md_path):
            print(f"✓ {pdf_path}")
    
    elif args[0] == "clean":
        clean()
    
    elif args[0] in ["-h", "--help", "help"]:
        print(__doc__)
    
    else:
        print(f"Unknown command: {args[0]}")
        print("Use: python build.py [md|docx|pdf|clean|help]")
        sys.exit(1)


if __name__ == "__main__":
    main()

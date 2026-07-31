from pathlib import Path
from datetime import datetime

from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

ROOT = Path(__file__).resolve().parents[1]
SCHEMAS_DIR = ROOT / "data" / "schemas"
MARKDOWN_DIR = ROOT / "data" / "knowledge" / "markdown"
PDF_DIR = ROOT / "data" / "knowledge" / "pdfs"

MARKDOWN_DIR.mkdir(parents=True, exist_ok=True)
PDF_DIR.mkdir(parents=True, exist_ok=True)


def build_markdown_documents() -> list[tuple[Path, str]]:
    schema_files = [
        ("database_schema.md", "Credit Risk Database Schema"),
        ("model_variables.md", "Credit Risk Model Variable Reference"),
        ("data_generation_rules.md", "Credit Risk Data Generation Rules"),
    ]

    generated_files = []

    for schema_name, title in schema_files:
        source_path = SCHEMAS_DIR / schema_name
        if not source_path.exists():
            continue

        content = source_path.read_text(encoding="utf-8")
        output_path = MARKDOWN_DIR / f"{Path(schema_name).stem}.md"
        output_path.write_text(f"# {title}\n\n{content}\n", encoding="utf-8")
        generated_files.append((output_path, title))

    overview_text = """# Credit Risk Intelligence Knowledge Pack

This document summarizes the core knowledge assets for the credit risk intelligence agent.

## What the project contains
- A DuckDB-backed credit risk data mart for customer and account information.
- A synthetic model dataset for credit risk scoring and downstream analytics.
- A retrieval-augmented knowledge store used to explain model variables and data rules.

## Key assets
- Database schema definitions describe the customer, account, and model tables.
- Model variable documentation explains the target and feature families used in the risk model.
- Data generation rules capture how the synthetic dataset is created and why it is useful for demos.

## Usage notes
Use these documents alongside the app to explain the schema, model variables, and data lineage in a natural-language workflow.
"""

    overview_path = MARKDOWN_DIR / "credit_risk_intelligence_knowledge_pack.md"
    overview_path.write_text(overview_text, encoding="utf-8")
    generated_files.append((overview_path, "Credit Risk Intelligence Knowledge Pack"))

    return generated_files


def build_pdf_documents(markdown_files: list[tuple[Path, str]]) -> list[Path]:
    styles = getSampleStyleSheet()
    body_style = ParagraphStyle(
        "BodyStyle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=10,
        leading=14,
        alignment=TA_LEFT,
    )

    generated_pdfs = []

    for markdown_path, title in markdown_files:
        content = markdown_path.read_text(encoding="utf-8")
        lines = [line.strip() for line in content.splitlines() if line.strip()]

        story = [Paragraph(title, styles["Title"]), Spacer(1, 12)]
        for line in lines:
            if line.startswith("# "):
                story.append(Paragraph(line[2:], styles["Heading2"]))
            elif line.startswith("## "):
                story.append(Paragraph(line[3:], styles["Heading3"]))
            elif line.startswith("- "):
                story.append(Paragraph(line[2:], body_style))
            else:
                story.append(Paragraph(line, body_style))
            story.append(Spacer(1, 6))

        output_path = PDF_DIR / f"{markdown_path.stem}.pdf"
        doc = SimpleDocTemplate(str(output_path), pagesize=letter, title=title)
        doc.build(story)
        generated_pdfs.append(output_path)

    return generated_pdfs


def main() -> None:
    markdown_files = build_markdown_documents()
    pdf_files = build_pdf_documents(markdown_files)

    print(f"Created {len(markdown_files)} markdown documents")
    print(f"Created {len(pdf_files)} PDF documents")
    print("Generated files:")
    for path in [path for path, _ in markdown_files] + pdf_files:
        print(f"- {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

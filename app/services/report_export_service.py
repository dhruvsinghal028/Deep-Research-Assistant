"""Report export service supporting multiple formats."""

# TODO: Implement report export to Markdown, PDF, JSON

"""
Report export service.

This module contains helper functions for exporting generated reports.

MVP:
- Basic Markdown export helper.

Future:
- PDF export
- DOCX export
- HTML export
"""

from pathlib import Path

from app.utils.id_utils import generate_id


def export_report_as_markdown(
    report_markdown: str,
    output_dir: str = "exports",
    filename: str | None = None,
) -> str:
    """
    Save a report as a Markdown file.

    Args:
        report_markdown:
            Final report content in Markdown.
        output_dir:
            Directory where the report should be saved.
        filename:
            Optional filename. If not provided, one is generated.

    Returns:
        Path to the saved Markdown file as a string.
    """

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    if filename is None:
        filename = f"{generate_id('report')}.md"

    if not filename.endswith(".md"):
        filename = f"{filename}.md"

    file_path = output_path / filename
    file_path.write_text(report_markdown, encoding="utf-8")

    return str(file_path)


def export_report_as_pdf(*args, **kwargs) -> str:
    """
    Placeholder for future PDF export.
    """

    raise NotImplementedError(
        "PDF export is not implemented in MVP. "
        "This will be added as a future enhancement."
    )


def export_report_as_docx(*args, **kwargs) -> str:
    """
    Placeholder for future DOCX export.
    """

    raise NotImplementedError(
        "DOCX export is not implemented in MVP. "
        "This will be added as a future enhancement."
    )

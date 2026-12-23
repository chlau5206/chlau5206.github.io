""" lib/report_utils.py
Reusable functions for generating markdown reports.
"""

from pathlib import Path
from datetime import datetime

def add_heading(text: str) -> str:
    """Add a markdown heading to a report."""
    return f"# {text}\n"

def add_bullet(text: str) -> str:
    """Add a markdown bullet point to a report."""
    return f"- {text}\n"

def report_section(title: str, content: list[str]) -> list[str]:
    """Create a section in a report with a title and content lines."""
    section_lines = []
    section_lines.append(f"## {title}\n")
    for line in content:
        section_lines.append(line)
    return section_lines

def create_report_header(now: datetime, title:str, threshold: int) -> list[str]:
    """Create report header with generation details."""
    return [
        f"# {title}",
        "",
        f"Generated: {now.strftime('%Y-%m-%d_%H:%M')}",
        "",
        f"Threshold: {threshold}%",
        ""
    ]

def save_report(output_file: Path, content: list[str]):
    """Save report content to a file."""
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text("\n".join(content), encoding="utf-8")

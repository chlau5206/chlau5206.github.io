#!/usr/bin/env python3
""" Duplicate_Detector.py

Purpose:
    Scan a MkDocs / Obsidian vault for potential duplicate notes.

Detects:
    - Similar filenames
    - Similar content
    - Exact duplicates

Output:
    docs/reports/Duplicate_Report.md

Usage:
    python Duplicate_Detector.py
    python Duplicate_Detector.py --docs docs
    python Duplicate_Detector.py --threshold 85

Author:
    Charles AI Librarian Project
"""

from pathlib import Path
from difflib import SequenceMatcher
import argparse
from datetime import datetime
import hashlib
from lib.file_utils import *
from lib.markdown_utils import * 
from lib.metadata_utils import * 
from lib.report_utils import * 

# =====================================================================
# CONFIG
# =====================================================================
SKIP_CONFIG = Path("Scripts/supporting/skip_config.yml")

DEFAULT_SKIP_FOLDERS = ({"Reports", "Archive"})
DEFAULT_SKIP_FILES = ({"index.md", "README.md"})
DEFAULT_THRESHOLD = 85
NOW = datetime.now()
MODULE_NAME = "Duplicate_Detector"

# =====================================================================
# HELPERS
# =====================================================================

def similarity(a: str, b: str) -> float:
    """Calculate string similarity percentage"""
    return SequenceMatcher(None, a, b).ratio() * 100

# def md5_hash(text: str) -> str:
#     """Generate MD5 hash of text"""
#     return hashlib.md5(text.encode()).hexdigest()

# =====================================================================
# MAIN LOGIC
# =====================================================================

def analyze_duplicates(files: list[Path], threshold: int) -> tuple[list[list[Path]], list[tuple[float, Path, Path]], list[tuple[float, Path, Path]]]:
    """
    Analyze files for duplicates and similar content
    
    Args:
        files: List of Path objects to analyze
        threshold: Minimum similarity percentage for matches
    
    Returns:
        (exact_duplicates, filename_matches, content_matches)
    """
    # Pre-read all files to avoid repeated I/O
    file_data = []
    for file in files:
        text = read_markdown(file)
        file_data.append((file, text, file.stem))
    
    # Step 1: Identify exact duplicates
    content_hashes = {}
    for file, text, stem in file_data:
        file_hash = md5_hash(text)
        if file_hash not in content_hashes:
            content_hashes[file_hash] = []
        content_hashes[file_hash].append(file)
    
    exact_duplicates = [
        matching_files 
        for matching_files in content_hashes.values()
        if len(matching_files) > 1
    ]
    
    # Step 2: Find filename and content matches
    filename_matches = []
    content_matches = []
    
    for i, (file_a, text_a, stem_a) in enumerate(file_data):
        name_a = stem_a.lower()
        for j, (file_b, text_b, stem_b) in enumerate(file_data[i+1:], start=i+1):
            name_b = stem_b.lower()
            
            # Calculate filename similarity
            name_score = similarity(name_a, name_b)
            if name_score >= threshold:
                filename_matches.append((name_score, file_a, file_b))
            
            # Calculate content similarity
            content_score = similarity(text_a, text_b)
            if content_score >= threshold:
                content_matches.append((content_score, file_a, file_b))
    
    # Sort matches by score descending
    filename_matches.sort(key=lambda x: x[0], reverse=True)
    content_matches.sort(key=lambda x: x[0], reverse=True)
    
    return (exact_duplicates, filename_matches, content_matches)

def generate_report(
    output_file,
    exact_duplicates,
    filename_matches,
    content_matches,
    threshold,
):

    # now = datetime.now().strftime("%Y-%m-%d %H:%M")

    lines = []

    title = "Duplicate Report"
    lines.append(create_report_header(NOW, MODULE_NAME, threshold))
    # lines.append("# Duplicate Report")
    # lines.append("")
    # lines.append(f"Generated: {NOW}.strftime('%Y-%m-%d_%H:%M')")  
    # lines.append("")
    # lines.append(f"Threshold: {threshold}%")
    # lines.append("")

    # ---------------------------------------------------------
    # Exact duplicates
    # ---------------------------------------------------------

    lines.append("## Exact Duplicate Files")
    lines.append("")

    if exact_duplicates:

        for group in exact_duplicates:

            lines.append("### Duplicate Group")
            lines.append("")

            for file in group:
                lines.append(f"- {file}")

            lines.append("")

    else:

        lines.append("No exact duplicates found.")
        lines.append("")

    # ---------------------------------------------------------
    # Similar filenames
    # ---------------------------------------------------------

    lines.append("## Similar Filenames")
    lines.append("")

    if filename_matches:

        for score, file_a, file_b in filename_matches:

            lines.append(
                f"- **{score:.1f}%** : "
                f"`{file_a.name}` ↔ `{file_b.name}`"
            )

    else:

        lines.append("No similar filenames found.")

    lines.append("")

    # ---------------------------------------------------------
    # Similar content
    # ---------------------------------------------------------

    lines.append("## Similar Content")
    lines.append("")

    if content_matches:

        for score, file_a, file_b in content_matches:

            lines.append(
                f"- **{score:.1f}%** : "
                f"`{file_a.name}` ↔ `{file_b.name}`"
            )

    else:

        lines.append("No similar content found.")

    lines.append("")

    output_file.parent.mkdir(parents=True, exist_ok=True)

    output_file.write_text(
        "\n".join(lines),
        encoding="utf-8",
    )


# =====================================================================
# MAIN EXECUTION
# =====================================================================

def main():
    parser = argparse.ArgumentParser(
        description="Detect duplicate markdown notes"
    )
    parser.add_argument(
        "--docs", "-s",
        default="docs",
        help="Docs root directory"
    )
    parser.add_argument(
        "--threshold",
        type=int,
        default=DEFAULT_THRESHOLD,
        help="Minimum similarity percentage for matches"
    )
    args = parser.parse_args()
    
    docs_root = Path(args.docs)
    files = get_markdown_files(docs_root, DEFAULT_SKIP_FOLDERS, DEFAULT_SKIP_FILES)
    
    # Analyze duplicates
    exact_duplicates, filename_matches, content_matches = analyze_duplicates(files, args.threshold)
    
    # Generate report file
    report_file = docs_root / "reports" / f"{MODULE_NAME}_Report_{NOW.strftime('%Y-%m-%d_%H-%M')}.md"
    
    # Generate report
    generate_report(
        report_file,
        exact_duplicates,
        filename_matches,
        content_matches,
        args.threshold
    )
    
    print(f"\nDuplicate Report Generated")
    print(f"Report: {report_file}")

if __name__ == "__main__":
    main()
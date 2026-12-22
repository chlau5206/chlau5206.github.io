#!/usr/bin/env python3
""" metadata_classifier.py

Author: Charles H Lau

MkDocs Metadata Auto Classifier

Automatically adds YAML front matter metadata to Markdown files
within a MkDocs documentation repository.

Features:
- Processes Markdown (*.md) files only
- Skips index.md files
- Skips files that already contain YAML front matter
- Generates titles from filenames
- Derives category from the first-level folder
- Generates tags from the folder hierarchy
- Populates created and updated dates from file timestamps
- Supports single-file or recursive processing
- Provides a dry-run mode for safe previewing

Generated Metadata:
    title      Human-readable title from filename
    category   First folder under docs root
    tags       Folder hierarchy as tag list
    status     Default value: completed
    created    File creation date
    updated    File last modified date

Typical Workflow:
    1. Import or reorganize notes.
    2. Run with --dry-run to review changes.
    3. Run without --dry-run to apply metadata.
    4. Commit changes to Git.

Use Case:
    Part of the Personal AI Librarian / Knowledge Management
    workflow for MkDocs, Obsidian, and AI-assisted note
    organization.
"""

import argparse
from pathlib import Path
from datetime import datetime

from lib.file_utils import * 
from lib.metadata_utils import *

# ---------------------------------------------------------
# Skip Rules
# ---------------------------------------------------------

DEFAULT_SKIP_FOLDERS = frozenset({
    "Reports",
    "Archive"
})

DEFAULT_SKIP_FILES = frozenset({
    "index.md",
    "README.md"
})

# ---------------------------------------------------------
# Metadata Builder
# ---------------------------------------------------------

def build_metadata(
    md_file: Path,
    docs_root: Path
) -> str:

    rel_path = md_file.relative_to(docs_root)

    folders = list(rel_path.parts[:-1])

    category = folders[0] if folders else "general"

    tags = folders

    title = title_from_filename(md_file.name)

    created_str, updated_str = (
        get_file_dates(md_file)
    )

    return create_front_matter(
        title=title,
        category=category,
        tags=folders,
        created=created_str,
        updated=updated_str
    )

# ---------------------------------------------------------
# File Processing
# ---------------------------------------------------------

def process_file(
    md_file: Path,
    docs_root: Path,
    dry_run: bool,
):

    if md_file.suffix.lower() != ".md":
        return

    if should_skip_file(  md_file, 
                          docs_root,
                          skip_files=DEFAULT_SKIP_FILES,
                          skip_folders=DEFAULT_SKIP_FOLDERS):
        return

    content = md_file.read_text(
        encoding="utf-8",
        errors="ignore"
    )

    if has_front_matter(content):
        print(f"SKIP (metadata exists): {md_file}")
        return

    metadata = build_metadata(
        md_file,
        docs_root
    )

    if dry_run:

        print("=" * 60)
        print(md_file)
        print(metadata)

        return

    md_file.write_text(
        metadata + content,
        encoding="utf-8"
    )

    print(f"UPDATED: {md_file}")


# ---------------------------------------------------------
# Main
# ---------------------------------------------------------

def main():

    parser = argparse.ArgumentParser(
        description="MkDocs Metadata Auto Classifier"
    )

    parser.add_argument(
        "--docs", "-s",
        default="docs",
        # required=True,
        help="Docs root directory"
    )

    parser.add_argument(
        "--dry-run", "-d",
        action="store_true",
        help="Preview changes only"
    )

    parser.add_argument(
        "--file",
        help="Process a single file"
    )

    args = parser.parse_args()

    docs_root = Path(args.docs).resolve()

    # Single file mode

    if args.file:

        process_file(
            Path(args.file).resolve(),
            docs_root,
            args.dry_run
        )

        return

    # Recursive mode

    # for md_file in docs_root.rglob("*.md"):
    for md_file in get_markdown_files(
        docs_root,
        DEFAULT_SKIP_FOLDERS,
        DEFAULT_SKIP_FILES
    ):

        new_name = normalize_filename(
            md_file.name
        )

        if new_name != md_file.name :
            # Generate unique filename WITH correct directory context
            base_name = new_name.split(".")[0]
            
            # new_path = md_file.parent / generate_unique_sequence_filename(
            #     base_name=base_name,
            #     max_attempts=5,
            #     extension=md_file.suffix
            # )

            new_path = generate_unique_sequence_filename(
                parent_dir=md_file.parent,
                base_name=base_name,
                max_attempts=5,
                extension=md_file.suffix
            )

            print(
                f"RENAME: "
                f"{md_file.name} -> {new_name}"
            )

            if not args.dry_run:
                try:
                    md_file.rename(new_path)
                    md_file = new_path
                except Exception as e:
                    print(f"ERROR: Failed to rename {md_file.name} to {new_path.name}: {e}")
                    continue  # Continue with next file

        process_file(
            md_file,
            docs_root,
            args.dry_run
        )


if __name__ == "__main__":
    main()
"""  lib/file_utils.py 
Common file helper functions used by AI Librarian tools.

Upstream:
    Metadata_Classifier.py
    AI_Tag_Generator.py
    Duplicate_Detector.py
    AI_Curator_Report.py
    Note_Health_Report.py
"""

import hashlib
import yaml      #print (yaml.__version__)
import re
import os
import sys
from pathlib import Path
from datetime import datetime

def normalize_filename(filename: str) -> str:
    """
    Normalize filenames.

    Examples:
        abc def.md
        abc-def.md

    become:

        abc_def.md
    """

    p = Path(filename)

    name = p.stem
    name = name.replace(" ", "_")
    name = name.replace("-", "_")

    while "__" in name:
        name = name.replace("__", "_")

    return name + p.suffix

def generate_unique_filename(
    parent_dir: Path,        
    base_name: str,
    max_attempts: int = 5,
    extension: str = ".md"
) -> str:
    """
    Generate a unique filename with sequence numbering
    
    Args:
        base_name: Original filename without extension
        max_attempts: Maximum attempts to generate unique name (default: 5)
        extension: File extension (default: ".md")
    
    Returns:
        Unique filename with sequence numbering (e.g., "abc(1).md")
    """
    candidate = f"{base_name}{extension}"

    if not (parent_dir / candidate).exists():
        return candidate

    counter = 1
    # while counter <= max_attempts:
    #     candidate = f"{base_name}({counter}){extension}"
    #     candidate_path = Path(candidate)
        
    #     if not candidate_path.exists():
    #         return candidate
        
    #     counter += 1

    while counter <= max_attempts:

        candidate = (
            f"{base_name}({counter})"
            f"{extension}"
        )

        if not (parent_dir / candidate).exists():
            return candidate

        counter += 1

    return (
        f"{base_name}({counter})"
        f"{extension}"
    )
    
    # Fallback for very rare cases
    if counter > max_attempts:
        return f"{base_name}({counter}){extension}"

def generate_unique_sequence_filename(
    base_name: str,
    max_attempts: int = 5,
    extension: str = ".md"
) -> Path:
    """Generate a unique filename with sequence numbering as Path object"""
    filename = generate_unique_filename(base_name, max_attempts, extension)
    return Path(filename)

def load_yaml_config(
    config_path: Path
) -> dict:
    """
    Load a YAML configuration file.

    Returns:
        dict
    """
    the_path = Path(config_path).resolve()
    if not config_path.exists():
        return {}

    with open(
        config_path,
        "r",
        encoding="utf-8"
    ) as f:

        return yaml.safe_load(f) or {}

def should_skip_file(
    md_file: Path,
    docs_root: Path,
    skip_folders: set[str],
    skip_files: set[str]
) -> bool:

    try:
        rel_path = md_file.relative_to(
            docs_root
        )
    except ValueError:
        return True

    if md_file.name.lower() in {
        x.lower()
        for x in skip_files
    }:
        return True

    for part in rel_path.parts[:-1]:

        if part.lower() in {
            x.lower()
            for x in skip_folders
        }:
            return True

    return False

def load_skip_config(
    config_file: Path
) -> tuple[set[str], set[str]]:
    """
    Load skip configuration.

    Returns:
        skip_folders
        skip_files
    """

    data = load_yaml_config(
        config_file
    )

    skip_folders = set(
        data.get(
            "skip_folders",
            []
        )
    )

    skip_files = set(
        data.get(
            "skip_files",
            []
        )
    )

    return (
        skip_folders,
        skip_files
    )

def get_markdown_files(
    docs_root: Path,
    skip_folders: set[str],
    skip_files: set[str]
) -> list[Path]:
    """
    Return all markdown files after
    applying skip rules.
    """

    files = []

    for md_file in docs_root.rglob("*.md"):

        if should_skip_file(
            md_file,
            docs_root,
            skip_folders,
            skip_files
        ):
            continue

        files.append(md_file)

    return sorted(files)

def get_file_dates(
    path: Path
) -> tuple[str, str]:
    """
    Return created and updated dates
    formatted as YYYY-MM-DD.

    Returns:
        (
            created_date,
            updated_date
        )
    """

    stat = path.stat()

    try:
        created = datetime.fromtimestamp(
            stat.st_ctime
        )
    except Exception:
        created = datetime.today()

    updated = datetime.fromtimestamp(
        stat.st_mtime
    )

    return (
        created.strftime("%Y-%m-%d"),
        updated.strftime("%Y-%m-%d")
    )

def md5_hash(text: str) -> str:
    """Generate MD5 hash of text"""
    # return hashlib.md5(text.encode("utf-8")).hexdigest()
    return hashlib.md5(text.encode()).hexdigest()

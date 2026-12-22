""" lib/markdown_utils.py  12/11/2026

Markdown helper utilities for reading, writing, and parsing markdown files.

These functions are utilized by:
    - AI_Tag_Generator.py
    - Duplicate_Detector.py
    - AI_Curator_Report.py
    - Note_Health_Report.py
    - Markdown_cleanup.py
"""

from __future__ import annotations

import logging
from pathlib import Path

from lib.file_utils import load_yaml_config
from lib.metadata_utils import extract_front_matter

_logger = logging.getLogger(__name__)

# --- File I/O Operations ---


def read_markdown(path: Path) -> str:
    """
    Read the content of a markdown file.

    Args:
        path (Path): The filesystem path to the markdown file.

    Returns:
        str: The full text content of the file, or an empty string if 
             an error occurs during reading.
    """
    try:
        # Ensure UTF-8 encoding; ignore errors to handle malformed files gracefully
        return path.read_text(encoding="utf-8", errors="ignore")
    except Exception as exc:
        _logger.warning(f"Failed to read markdown from {path}: {exc}")
        return ""


def write_markdown(path: Path, content: str) -> None:
    """
    Write text content to a markdown file.

    Args:
        path (Path): The filesystem path to the output file.
        content (str): The string content to be written.
    
    Note:
        Encoding is set to UTF-8 to ensure consistency across all systems.
    """
    try:
        # Write text directly; encoding defaults to UTF-8
        path.write_text(content, encoding="utf-8")
    except Exception as exc:
        _logger.error(f"Failed to write markdown to {path}: {exc}")
        raise


# --- Data Processing ---


def load_categories(yaml_file: Path) -> dict:
    """
    Load categories from a YAML configuration file.

    Args:
        yaml_file (Path): The filesystem path to the 'categories.yml' file.

    Returns:
        dict: A dictionary of category data, or an empty dictionary if 
              loading fails or no file exists.
    
    Raises:
        FileNotFoundError: If the specified YAML file does not exist 
                          and the default fallback is not triggered (based on load_yaml_config).
    """
    # Load configuration; returns {} on None/failure to maintain backward compatibility
    return load_yaml_config(yaml_file) or {}


def strip_front_matter(content: str) -> str:
    """
    Remove YAML front matter from markdown content.

    Args:
        content (str): The full text including potential front matter metadata.

    Returns:
        str: The body content without the front matter section.
    
    Example:
        Input:  "---\nmetadata...\n---\nHello World"
        Output: "Hello World"
    """
    try:
        _, body = extract_front_matter(content)
        return body
    except Exception as exc:
        _logger.warning(f"Failed to strip front matter from content: {exc}")
        # Return the original content if stripping fails, 
        # or empty string depending on how strict we want to be.
        # Original code implicitly returned body if extract succeeded. 
        # If it raises an error here, it crashes. We might catch here.
        # For now, assuming robust library:
        return content.split("---", 1)[-1] if "---" in content else content


def word_count(content: str) -> int:
    """
    Calculate the number of whitespace-separated words in a string.

    Args:
        content (str): The text to analyze.

    Returns:
        int: The total count of words found.
    
    Note:
        Punctuation is treated as part of the token by default 
        unless specific logic is implemented outside this helper.
        Empty strings or whitespace-only strings return 0.
    """
    if not content or not isinstance(content, str):
        return 0
    
    # split() handles whitespace (spaces, tabs, newlines) automatically
    tokens = content.split()
    return len(tokens)

"""Build the preamble string from patterns and error taxonomy."""

from __future__ import annotations

import re
from pathlib import Path

from scripts.models import Spec


def build_preamble(spec: Spec, references_dir: str | Path) -> str:
    """Load patterns + error taxonomy and compose preamble string."""
    references_dir = Path(references_dir)
    parts: list[str] = []

    parts.append("CRITICAL PRINCIPLES FOR CODE GENERATION:\n")

    # Load and filter patterns
    patterns_file = references_dir / "PATTERNS.md"
    if patterns_file.exists() and spec.patterns:
        all_patterns = _parse_pattern_sections(patterns_file.read_text(encoding="utf-8"))
        for pattern_name in spec.patterns:
            if pattern_name in all_patterns:
                parts.append(f"=== PATTERN: {pattern_name} ===")
                parts.append(all_patterns[pattern_name])
                parts.append("")

    # Load error taxonomy
    taxonomy_file = references_dir / "ERROR_TAXONOMY.md"
    if taxonomy_file.exists():
        parts.append("=== ERROR PREVENTION ===")
        parts.append(taxonomy_file.read_text(encoding="utf-8").strip())
        parts.append("")

    # Add any extra preamble from the spec
    if spec.preamble_extra:
        parts.append("=== PROJECT-SPECIFIC RULES ===")
        parts.append(spec.preamble_extra.strip())
        parts.append("")

    preamble = "\n".join(parts)
    # Sanitize: replace inner double quotes with single quotes
    preamble = _sanitize_for_dot(preamble)
    return preamble


def _parse_pattern_sections(text: str) -> dict[str, str]:
    """Split markdown by ## headers into {name: content} dict."""
    sections: dict[str, str] = {}
    current_name: str | None = None
    current_lines: list[str] = []

    for line in text.splitlines():
        m = re.match(r"^##\s+(.+)$", line)
        if m:
            if current_name is not None:
                sections[current_name] = "\n".join(current_lines).strip()
            current_name = m.group(1).strip()
            current_lines = []
        elif current_name is not None:
            current_lines.append(line)

    if current_name is not None:
        sections[current_name] = "\n".join(current_lines).strip()

    return sections


def _sanitize_for_dot(text: str) -> str:
    """Replace inner double quotes with single quotes to avoid DOT breakage."""
    return text.replace('"', "'")

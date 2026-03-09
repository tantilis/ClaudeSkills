"""Validate generated DOT files."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path


ATTRACTOR_CLI = "/home/leon/Projects/attractor/packages/attractor/dist/cli.js"


def validate_dot(dot_path: str | Path) -> tuple[bool, str]:
    """Validate a DOT file.

    Primary: attractor CLI validate command.
    Fallback: structural checks.

    Returns (is_valid, message).
    """
    dot_path = Path(dot_path)
    if not dot_path.exists():
        return False, f"File not found: {dot_path}"

    text = dot_path.read_text(encoding="utf-8")

    # Try attractor CLI first
    cli_result = _validate_with_cli(dot_path)
    if cli_result is not None:
        return cli_result

    # Fallback: structural checks
    return _structural_validate(text)


def _validate_with_cli(dot_path: Path) -> tuple[bool, str] | None:
    """Try validating with attractor CLI. Returns None if CLI unavailable."""
    cli = Path(ATTRACTOR_CLI)
    if not cli.exists():
        return None

    try:
        result = subprocess.run(
            ["node", str(cli), "validate", str(dot_path)],
            capture_output=True,
            text=True,
            timeout=30,
        )
        if result.returncode == 0:
            return True, f"CLI validation passed: {result.stdout.strip()}"
        else:
            return False, f"CLI validation failed: {result.stderr.strip() or result.stdout.strip()}"
    except (subprocess.TimeoutExpired, FileNotFoundError, OSError) as e:
        return None


def _structural_validate(text: str) -> tuple[bool, str]:
    """Fallback structural validation."""
    errors: list[str] = []

    # Must be digraph (not strict digraph)
    if "strict digraph" in text:
        errors.append("Must use 'digraph', not 'strict digraph'")
    if not re.search(r"^\s*digraph\s+\w+\s*\{", text, re.MULTILINE):
        errors.append("Missing 'digraph <id> {' declaration")

    # Exactly 1 start (Mdiamond)
    mdiamond_count = len(re.findall(r"shape\s*=\s*Mdiamond", text))
    if mdiamond_count != 1:
        errors.append(f"Expected exactly 1 Mdiamond (start), found {mdiamond_count}")

    # At least 1 exit (Msquare)
    msquare_count = len(re.findall(r"shape\s*=\s*Msquare", text))
    if msquare_count < 1:
        errors.append(f"Expected at least 1 Msquare (exit), found {msquare_count}")

    # Balanced brackets
    open_b = text.count("[")
    close_b = text.count("]")
    if open_b != close_b:
        errors.append(f"Unbalanced brackets: {open_b} open, {close_b} close")

    open_br = text.count("{")
    close_br = text.count("}")
    if open_br != close_br:
        errors.append(f"Unbalanced braces: {open_br} open, {close_br} close")

    # Check edge targets exist as nodes
    node_ids = set(re.findall(r"^\s*(\w+)\s*\[", text, re.MULTILINE))
    edge_targets = set()
    for m in re.finditer(r"(\w+)\s*->\s*(\w+)", text):
        edge_targets.add(m.group(1))
        edge_targets.add(m.group(2))

    missing = edge_targets - node_ids
    # Allow 'graph', 'node', 'edge' keywords
    missing -= {"graph", "node", "edge"}
    if missing:
        errors.append(f"Edge references undefined nodes: {', '.join(sorted(missing))}")

    if errors:
        return False, "Structural validation failed:\n" + "\n".join(f"  - {e}" for e in errors)
    return True, "Structural validation passed"

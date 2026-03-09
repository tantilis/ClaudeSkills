"""Hand-rolled Gherkin parser — no external dependencies needed."""

from __future__ import annotations

from pathlib import Path

from scripts.models import Feature, Scenario, Step


def parse_feature(file_path: str | Path) -> Feature:
    """Parse a single .feature file into a Feature object."""
    text = Path(file_path).read_text(encoding="utf-8")
    return _parse_text(text)


def parse_features(paths: list[str | Path]) -> list[Feature]:
    """Parse multiple .feature files."""
    return [parse_feature(p) for p in paths]


def _parse_text(text: str) -> Feature:
    lines = text.splitlines()
    feature_name = ""
    feature_desc_lines: list[str] = []
    feature_tags: list[str] = []
    scenarios: list[Scenario] = []

    current_scenario: Scenario | None = None
    current_step: Step | None = None
    pending_tags: list[str] = []
    in_feature_desc = False
    in_examples = False

    for raw_line in lines:
        line = raw_line.strip()

        # Skip empty lines and comments
        if not line or line.startswith("#"):
            continue

        # Tags
        if line.startswith("@"):
            tags = [t.strip() for t in line.split() if t.startswith("@")]
            pending_tags.extend(tags)
            continue

        # Feature line
        if line.startswith("Feature:"):
            feature_name = line[len("Feature:"):].strip()
            feature_tags = pending_tags[:]
            pending_tags.clear()
            in_feature_desc = True
            continue

        # Scenario / Scenario Outline
        if line.startswith("Scenario Outline:") or line.startswith("Scenario Template:"):
            if current_scenario:
                scenarios.append(current_scenario)
            name = line.split(":", 1)[1].strip()
            current_scenario = Scenario(
                name=name, tags=pending_tags[:], is_outline=True
            )
            pending_tags.clear()
            in_feature_desc = False
            in_examples = False
            current_step = None
            continue

        if line.startswith("Scenario:"):
            if current_scenario:
                scenarios.append(current_scenario)
            name = line[len("Scenario:"):].strip()
            current_scenario = Scenario(name=name, tags=pending_tags[:])
            pending_tags.clear()
            in_feature_desc = False
            in_examples = False
            current_step = None
            continue

        # Background
        if line.startswith("Background:"):
            if current_scenario:
                scenarios.append(current_scenario)
            current_scenario = Scenario(name="Background", tags=[])
            in_feature_desc = False
            in_examples = False
            current_step = None
            continue

        # Examples section (for Scenario Outline)
        if line.startswith("Examples:") or line.startswith("Scenarios:"):
            in_examples = True
            current_step = None
            continue

        # Table row
        if line.startswith("|"):
            row_cells = [c.strip() for c in line.strip("|").split("|")]
            if in_examples and current_scenario:
                if current_scenario.examples_table is None:
                    # First row is headers
                    current_scenario.examples_table = []
                    current_scenario._example_headers = row_cells
                else:
                    headers = current_scenario._example_headers
                    current_scenario.examples_table.append(
                        dict(zip(headers, row_cells))
                    )
            elif current_step:
                if current_step.table is None:
                    current_step.table = []
                    current_step._table_headers = row_cells
                else:
                    headers = current_step._table_headers
                    current_step.table.append(dict(zip(headers, row_cells)))
            continue

        # Step keywords
        step_match = _match_step_keyword(line)
        if step_match and current_scenario:
            keyword, text = step_match
            current_step = Step(keyword=keyword, text=text)
            current_scenario.steps.append(current_step)
            in_examples = False
            continue

        # Feature description (lines between Feature: and first Scenario)
        if in_feature_desc:
            feature_desc_lines.append(line)

    # Append last scenario
    if current_scenario:
        scenarios.append(current_scenario)

    return Feature(
        name=feature_name,
        description="\n".join(feature_desc_lines).strip(),
        scenarios=scenarios,
        tags=feature_tags,
    )


_STEP_KEYWORDS = ("Given ", "When ", "Then ", "And ", "But ", "* ")


def _match_step_keyword(line: str) -> tuple[str, str] | None:
    for kw in _STEP_KEYWORDS:
        if line.startswith(kw):
            return kw.strip(), line[len(kw):]
    return None

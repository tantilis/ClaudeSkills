"""Generate SpecFlow step definition structure proposal."""

from __future__ import annotations

import re
from collections import Counter

from scripts.models import (
    Entity,
    Feature,
    Proposal,
    StepDefinition,
    StepFile,
)


def generate_proposal(
    features: list[Feature], entities: list[Entity]
) -> Proposal:
    """Generate a Proposal with one step file per feature + shared steps."""
    all_step_texts: list[tuple[str, str]] = []  # (normalized_text, feature_name)
    step_files: list[StepFile] = []

    for feature in features:
        defs: list[StepDefinition] = []
        for scenario in feature.scenarios:
            for step in scenario.steps:
                normalized = _normalize_step(step.text)
                all_step_texts.append((normalized, feature.name))
                method_name = _step_to_method(step.keyword, step.text)
                defs.append(StepDefinition(
                    pattern=_step_to_pattern(step.text),
                    method_name=method_name,
                    feature_name=feature.name,
                ))
        # Deduplicate definitions within a feature
        seen: set[str] = set()
        unique_defs: list[StepDefinition] = []
        for d in defs:
            if d.pattern not in seen:
                seen.add(d.pattern)
                unique_defs.append(d)
        defs = unique_defs

        classname = _feature_to_classname(feature.name)
        filename = f"{classname}.cs"
        step_files.append(StepFile(
            filename=filename, classname=classname, definitions=defs
        ))

    # Find shared steps (appear in 2+ features)
    text_features: dict[str, set[str]] = {}
    for text, fname in all_step_texts:
        text_features.setdefault(text, set()).add(fname)

    shared_steps: list[StepDefinition] = []
    for text, fnames in text_features.items():
        if len(fnames) >= 2:
            shared_steps.append(StepDefinition(
                pattern=text,
                method_name=_step_to_method("Given", text),
                feature_name="Shared",
            ))

    # Find parameterization opportunities
    param_opportunities = _find_parameterization(all_step_texts)

    return Proposal(
        features=features,
        entities=entities,
        step_files=step_files,
        shared_steps=shared_steps,
        parameterization_opportunities=param_opportunities,
    )


def _normalize_step(text: str) -> str:
    """Normalize step text for comparison (strip quotes, lowercase)."""
    normalized = re.sub(r'"[^"]*"', '"{param}"', text)
    return normalized.lower().strip()


def _step_to_pattern(text: str) -> str:
    """Convert step text to a SpecFlow pattern with {param} placeholders."""
    return re.sub(r'"[^"]*"', '"{string}"', text)


def _step_to_method(keyword: str, text: str) -> str:
    """Convert step text to a C# method name."""
    # Remove quotes and special chars
    clean = re.sub(r'"[^"]*"', "", text)
    clean = re.sub(r"[^a-zA-Z0-9\s]", "", clean)
    words = clean.split()
    if not words:
        return "Step"
    return "".join(w.capitalize() for w in words[:6])


def _feature_to_classname(name: str) -> str:
    """Convert feature name to a C# class name."""
    clean = re.sub(r"[^a-zA-Z0-9\s]", "", name)
    words = clean.split()
    return "".join(w.capitalize() for w in words) + "Steps"


def _find_parameterization(
    step_texts: list[tuple[str, str]],
) -> list[str]:
    """Find steps that could be parameterized (similar patterns, different data)."""
    pattern_counts: Counter[str] = Counter()
    for text, _ in step_texts:
        pattern_counts[text] += 1

    opportunities = []
    for pattern, count in pattern_counts.most_common():
        if count >= 2 and '"{param}"' in pattern:
            opportunities.append(
                f"Step '{pattern}' appears {count} times — "
                f"candidate for Scenario Outline parameterization"
            )
    return opportunities

"""Embed BDD scenarios into stage prompts."""

from __future__ import annotations

from scripts.models import Entity, Feature, Node, Proposal


def inject_bdd_into_stages(
    nodes: list[Node],
    proposal: Proposal | None,
    features: list[Feature],
    entities: list[Entity] | None = None,
) -> list[Node]:
    """Enrich node prompts with BDD scenario data.

    - specflow_tests stage: gets all scenarios + step structure
    - integration_tests stage: gets scenario summaries
    - domain-related stages: get entity info
    """
    feature_text = _format_features_for_prompt(features)
    step_structure_text = _format_step_structure(proposal) if proposal else ""
    entity_text = _format_entities(entities or (proposal.entities if proposal else []))

    for node in nodes:
        nid = node.id.lower()

        if "specflow" in nid or "bdd" in nid:
            injection = _build_specflow_injection(feature_text, step_structure_text)
            node.attrs["prompt"] = _append_to_prompt(
                node.attrs.get("prompt", ""), injection
            )

        elif "integration" in nid and "test" in nid:
            injection = _build_integration_injection(features)
            node.attrs["prompt"] = _append_to_prompt(
                node.attrs.get("prompt", ""), injection
            )

        elif entity_text and _is_domain_stage(nid):
            node.attrs["prompt"] = _append_to_prompt(
                node.attrs.get("prompt", ""),
                f"\n\nDomain Entities (from BDD analysis):\n{entity_text}"
            )

    return nodes


def _format_features_for_prompt(features: list[Feature]) -> str:
    """Format all features/scenarios as prompt text."""
    lines: list[str] = []
    for feature in features:
        lines.append(f"Feature: {feature.name} ({len(feature.scenarios)} scenarios)")
        for scenario in feature.scenarios:
            lines.append(f"  Scenario: {scenario.name}")
            for step in scenario.steps:
                lines.append(f"    {step.keyword} {step.text}")
        lines.append("")
    return "\n".join(lines)


def _format_step_structure(proposal: Proposal) -> str:
    """Format approved step definition structure."""
    lines: list[str] = []
    lines.append("Step Definition Files (from approved structure):")
    for sf in proposal.step_files:
        lines.append(f"  {sf.filename} ({len(sf.definitions)} methods)")
        for d in sf.definitions:
            lines.append(f"    [{d.feature_name}] {d.pattern} -> {d.method_name}()")
    if proposal.shared_steps:
        lines.append(f"  SharedSteps.cs ({len(proposal.shared_steps)} shared methods)")
        for sd in proposal.shared_steps:
            lines.append(f"    {sd.pattern} -> {sd.method_name}()")
    return "\n".join(lines)


def _format_entities(entities: list[Entity]) -> str:
    """Format entities for injection."""
    if not entities:
        return ""
    lines: list[str] = []
    for e in entities:
        props = ", ".join(e.properties) if e.properties else "—"
        ops = ", ".join(e.operations) if e.operations else "—"
        lines.append(f"- {e.name}: Properties({props}), Operations({ops})")
    return "\n".join(lines)


def _build_specflow_injection(
    feature_text: str, step_structure: str
) -> str:
    """Build the full SpecFlow injection block."""
    parts = [
        "\n\nImplement these BDD scenarios as SpecFlow integration tests:",
        "",
        feature_text,
    ]
    if step_structure:
        parts.extend(["", step_structure])
    parts.extend([
        "",
        "Wire each step to actual API endpoints and Blazor UI interactions.",
        "Use parameterized steps where appropriate.",
    ])
    return "\n".join(parts)


def _build_integration_injection(features: list[Feature]) -> str:
    """Build a summary injection for integration tests."""
    lines = ["\n\nBDD scenarios to cover in integration tests:"]
    for feature in features:
        lines.append(f"- {feature.name}: {len(feature.scenarios)} scenarios")
        for scenario in feature.scenarios:
            lines.append(f"  - {scenario.name}")
    return "\n".join(lines)


def _is_domain_stage(node_id: str) -> bool:
    """Check if a node is domain/entity-related."""
    domain_keywords = [
        "entity", "entities", "domain", "enum", "model",
        "cqrs", "command", "query", "handler",
    ]
    return any(kw in node_id for kw in domain_keywords)


def _append_to_prompt(existing: str, injection: str) -> str:
    """Append injection to existing prompt."""
    if existing:
        return existing.rstrip() + "\n" + injection
    return injection.lstrip("\n")

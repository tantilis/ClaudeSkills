"""Heuristic entity extraction from BDD scenarios."""

from __future__ import annotations

import re
from collections import defaultdict

from scripts.models import Entity, Feature


def extract_entities(features: list[Feature]) -> list[Entity]:
    """Extract domain entities from step text using heuristics."""
    entity_props: dict[str, set[str]] = defaultdict(set)
    entity_ops: dict[str, set[str]] = defaultdict(set)

    for feature in features:
        for scenario in feature.scenarios:
            for step in scenario.steps:
                _extract_from_step(step.text, entity_props, entity_ops)

    entities = []
    for name in sorted(entity_props.keys() | entity_ops.keys()):
        entities.append(Entity(
            name=name,
            properties=sorted(entity_props.get(name, set())),
            operations=sorted(entity_ops.get(name, set())),
        ))
    return entities


# Verbs that indicate CRUD operations
_VERB_PATTERNS = [
    (r"\b(?:creates?|creating)\b", "Create"),
    (r"\b(?:updates?|updating|modif(?:y|ies)|editing|edits?)\b", "Update"),
    (r"\b(?:deletes?|deleting|removes?|removing)\b", "Delete"),
    (r"\b(?:completes?|completing|marks?\s+.*\bas\s+complete)\b", "Complete"),
    (r"\b(?:archives?|archiving)\b", "Archive"),
    (r"\b(?:views?|viewing|sees?|lists?|listing|shows?)\b", "View"),
    (r"\b(?:filters?|filtering|searches?|searching)\b", "Filter"),
    (r"\b(?:sends?|sending)\b", "Send"),
    (r"\b(?:assigns?|assigning)\b", "Assign"),
    (r"\b(?:saves?|saving)\b", "Save"),
]

# Nouns likely to be entities (after verb or "a/an/the")
_ENTITY_AFTER_VERB = re.compile(
    r"\b(?:creates?|updates?|deletes?|completes?|archives?|views?|"
    r"marks?|saves?|sends?|assigns?|has|have)\s+"
    r"(?:a|an|the|their|new|existing)?\s*"
    r"([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)",
    re.IGNORECASE,
)

# Quoted strings as property examples  — e.g., task "Complete report"
_QUOTED_VALUES = re.compile(r'"([^"]+)"')

# "with <property> <value>" patterns
_WITH_PROPERTY = re.compile(
    r"\bwith\s+(\w+(?:\s+\w+)?)\s+\"([^\"]+)\"",
    re.IGNORECASE,
)


def _extract_from_step(
    text: str,
    entity_props: dict[str, set[str]],
    entity_ops: dict[str, set[str]],
) -> None:
    # Find entity names after verbs
    for m in _ENTITY_AFTER_VERB.finditer(text):
        raw_name = m.group(1).strip()
        entity_name = _normalize_entity(raw_name)
        if entity_name and len(entity_name) > 1:
            # Find which operations apply
            for pattern, op in _VERB_PATTERNS:
                if re.search(pattern, text, re.IGNORECASE):
                    entity_ops[entity_name].add(op)

            # Extract "with <prop>" patterns
            for pm in _WITH_PROPERTY.finditer(text):
                prop = _to_pascal(pm.group(1))
                entity_props[entity_name].add(prop)

    # Also extract properties from "X is/are/appears/changes" patterns
    _extract_state_properties(text, entity_props)


def _extract_state_properties(
    text: str, entity_props: dict[str, set[str]]
) -> None:
    # "task status changes to completed" → Task.Status
    m = re.search(
        r"(\w+)\s+(\w+)\s+(?:changes?\s+to|is\s+set\s+to|becomes?)\s+(\w+)",
        text, re.IGNORECASE,
    )
    if m:
        entity = _normalize_entity(m.group(1))
        prop = _to_pascal(m.group(2))
        if entity and prop:
            entity_props[entity].add(prop)


def _normalize_entity(raw: str) -> str:
    """Normalize to PascalCase entity name."""
    # Strip articles and common non-entity words
    skip = {"a", "an", "the", "their", "new", "existing", "all", "some", "any"}
    words = [w for w in raw.split() if w.lower() not in skip]
    if not words:
        return ""
    return "".join(_to_pascal(w) for w in words)


def _to_pascal(word: str) -> str:
    """Convert a word to PascalCase."""
    parts = re.split(r"[\s_-]+", word)
    return "".join(p.capitalize() for p in parts if p)

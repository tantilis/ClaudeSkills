"""All dataclasses for the attractor-dot-generator."""

from __future__ import annotations

import re
from dataclasses import dataclass, field


# ─── BDD Models (Phase 1) ───────────────────────────────────────────────────

@dataclass
class Step:
    keyword: str  # Given, When, Then, And, But
    text: str
    table: list[dict[str, str]] | None = None


@dataclass
class Scenario:
    name: str
    steps: list[Step] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)
    is_outline: bool = False
    examples_table: list[dict[str, str]] | None = None


@dataclass
class Feature:
    name: str
    description: str = ""
    scenarios: list[Scenario] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)


@dataclass
class Entity:
    name: str
    properties: list[str] = field(default_factory=list)
    operations: list[str] = field(default_factory=list)


@dataclass
class StepDefinition:
    pattern: str
    method_name: str
    feature_name: str


@dataclass
class StepFile:
    filename: str
    classname: str
    definitions: list[StepDefinition] = field(default_factory=list)


@dataclass
class Proposal:
    features: list[Feature]
    entities: list[Entity]
    step_files: list[StepFile]
    shared_steps: list[StepDefinition] = field(default_factory=list)
    parameterization_opportunities: list[str] = field(default_factory=list)


# ─── Pipeline Models (Phase 2) ──────────────────────────────────────────────

ID_PATTERN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def sanitize_id(name: str) -> str:
    """Sanitize a name into a valid DOT node ID."""
    s = re.sub(r"[^A-Za-z0-9_]", "_", name.strip().lower())
    s = re.sub(r"_+", "_", s).strip("_")
    if not s or not s[0].isalpha() and s[0] != "_":
        s = "n_" + s
    return s


@dataclass
class Stage:
    id: str
    label: str
    prompt: str = ""
    timeout: str | None = None
    max_retries: int | None = None


@dataclass
class Phase:
    number: int
    name: str
    stages: list[Stage] = field(default_factory=list)
    gate_label: str | None = None


@dataclass
class BuildConfig:
    review_retry_target: str | None = None
    build_fix_max_visits: int = 3


@dataclass
class Node:
    id: str
    shape: str
    label: str
    attrs: dict[str, str] = field(default_factory=dict)


@dataclass
class Edge:
    from_id: str
    to_id: str
    attrs: dict[str, str] = field(default_factory=dict)


@dataclass
class Spec:
    name: str
    description: str
    model: str = "claude-opus-4"
    timeout: str = "2400000"
    phases: list[Phase] = field(default_factory=list)
    patterns: list[str] = field(default_factory=list)
    build_config: BuildConfig | None = None
    preamble_extra: str = ""

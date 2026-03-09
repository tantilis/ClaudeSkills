"""Build graph topology (nodes + edges) from a Spec."""

from __future__ import annotations

from scripts.models import BuildConfig, Edge, Node, Phase, Spec


def build_topology(spec: Spec) -> tuple[list[Node], list[Edge]]:
    """Convert a Spec into lists of Nodes and Edges matching v3.7 conventions."""
    nodes: list[Node] = []
    edges: list[Edge] = []
    gate_ids: list[str] = []

    # Start node
    nodes.append(Node(id="start", shape="Mdiamond", label="Start"))

    # Exit node
    nodes.append(Node(id="exit", shape="Msquare", label="Exit"))

    prev_id = "start"

    for phase in spec.phases:
        if not phase.stages:
            continue

        # Phase stages
        for i, stage in enumerate(phase.stages):
            attrs: dict[str, str] = {}
            if stage.prompt:
                attrs["prompt"] = stage.prompt
            if stage.timeout:
                attrs["timeout"] = stage.timeout
            if stage.max_retries:
                attrs["maxNodeVisits"] = str(stage.max_retries)

            nodes.append(Node(
                id=stage.id,
                shape="box",
                label=f"Phase {phase.number}:\n{stage.label}",
                attrs=attrs,
            ))

            # Edge from previous node/gate to first stage
            if i == 0:
                edges.append(Edge(from_id=prev_id, to_id=stage.id))
            else:
                edges.append(Edge(
                    from_id=phase.stages[i - 1].id, to_id=stage.id
                ))

        # Gate after phase
        gate_id = f"phase_{phase.number}_gate"
        gate_label = phase.gate_label or f"Phase {phase.number}:\nCheck OK?"
        gate_condition = _build_gate_condition(phase)

        nodes.append(Node(
            id=gate_id,
            shape="diamond",
            label=gate_label,
            attrs={"condition": gate_condition},
        ))
        gate_ids.append(gate_id)

        # Last stage → gate
        last_stage_id = phase.stages[-1].id
        edges.append(Edge(from_id=last_stage_id, to_id=gate_id))

        # Gate pass → next phase (set below)
        # Gate fail → first stage of this phase
        first_stage_id = phase.stages[0].id
        edges.append(Edge(
            from_id=gate_id, to_id=first_stage_id,
            attrs={"label": "fail"},
        ))

        prev_id = gate_id

    # Build section
    build_config = spec.build_config or BuildConfig()
    _add_build_section(nodes, edges, gate_ids, prev_id, build_config, spec)

    # Now wire gate pass edges: each gate → first stage of next phase
    for i, phase in enumerate(spec.phases):
        if not phase.stages:
            continue
        gate_id = f"phase_{phase.number}_gate"

        # Find next phase's first stage
        if i + 1 < len(spec.phases) and spec.phases[i + 1].stages:
            next_first = spec.phases[i + 1].stages[0].id
        else:
            # Last phase gate → build_verify
            next_first = "build_verify"

        edges.append(Edge(
            from_id=gate_id, to_id=next_first,
            attrs={"label": "pass", "weight": "1"},
        ))

    return nodes, edges


def _build_gate_condition(phase: Phase) -> str:
    """Build condition string checking all stage outcomes."""
    parts = [
        f"outcome.{stage.id}.status === 'success'"
        for stage in phase.stages
    ]
    return " AND ".join(parts)


def _add_build_section(
    nodes: list[Node],
    edges: list[Edge],
    gate_ids: list[str],
    last_gate_id: str,
    build_config: BuildConfig,
    spec: Spec,
) -> None:
    """Add build verify → gate → fix/review → performance → docs → exit."""
    # build_verify
    nodes.append(Node(
        id="build_verify",
        shape="box",
        label="Build\nVerification",
        attrs={"prompt": (
            "Run full build and all tests.\n"
            "1. Build solution\n"
            "2. Run all tests\n"
            "3. Verify application starts\n"
            "Output: BUILD_SUCCESSFUL"
        )},
    ))

    # build_gate
    nodes.append(Node(
        id="build_gate",
        shape="diamond",
        label="Build\nPass?",
        attrs={"condition": "outcome.build_verify.status === 'success'"},
    ))
    gate_ids.append("build_gate")

    # build_fix
    nodes.append(Node(
        id="build_fix",
        shape="box",
        label="Fix Build\nErrors",
        attrs={
            "maxNodeVisits": str(build_config.build_fix_max_visits),
            "prompt": "Fix any build, test, or compilation errors. Do NOT delete files, only EDIT.",
        },
    ))

    # code_review
    nodes.append(Node(
        id="code_review",
        shape="diamond",
        label="Code\nReview\nGate",
        attrs={
            "type": "approval",
            "prompt": (
                "HUMAN REVIEW REQUIRED - CODE QUALITY CHECKPOINT\n\n"
                "Review all generated code for correctness and quality.\n\n"
                "Respond with ONE of:\n"
                "  APPROVED        (all checks pass)\n"
                "  REQUEST_CHANGES (specify issues)"
            ),
        },
    ))

    # performance
    nodes.append(Node(
        id="performance",
        shape="box",
        label="Performance\nTesting",
        attrs={"prompt": "Verify performance baselines and optimize if needed.\nOutput: PERFORMANCE_ACCEPTABLE"},
    ))

    # deployment_docs
    nodes.append(Node(
        id="deployment_docs",
        shape="box",
        label="Deployment\nDocs",
        attrs={"prompt": "Create final deployment documentation.\nOutput: DOCS_COMPLETE"},
    ))

    # Edges: build section
    edges.append(Edge(from_id="build_verify", to_id="build_gate"))

    edges.append(Edge(
        from_id="build_gate", to_id="code_review",
        attrs={"label": "pass", "weight": "1"},
    ))
    edges.append(Edge(
        from_id="build_gate", to_id="build_fix",
        attrs={"label": "fail"},
    ))

    edges.append(Edge(
        from_id="build_fix", to_id="build_verify",
        attrs={"condition": "outcome.status === 'success'"},
    ))
    edges.append(Edge(
        from_id="build_fix", to_id="exit",
        attrs={"condition": "outcome.status === 'failure'"},
    ))

    # Determine review retry target
    retry_target = build_config.review_retry_target
    if not retry_target and spec.phases:
        # Default: first stage of first phase with CQRS/handlers, or just first phase
        retry_target = spec.phases[0].stages[0].id if spec.phases[0].stages else "start"

    edges.append(Edge(
        from_id="code_review", to_id="performance",
        attrs={"label": "APPROVED", "condition": "outcome.response === 'APPROVED'"},
    ))
    edges.append(Edge(
        from_id="code_review", to_id=retry_target,
        attrs={"label": "REQUEST_CHANGES", "condition": "outcome.response === 'REQUEST_CHANGES'"},
    ))

    edges.append(Edge(from_id="performance", to_id="deployment_docs"))
    edges.append(Edge(from_id="deployment_docs", to_id="exit"))

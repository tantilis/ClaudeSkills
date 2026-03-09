#!/usr/bin/env python3
"""CLI entry point for the attractor-dot-generator.

Usage:
  # Phase 1: Analyze and propose
  python scripts/generate.py --features *.feature --phase proposal --output proposal.md

  # Phase 2: Generate DOT
  python scripts/generate.py --features *.feature --spec spec.yaml --phase generate --output pipeline.dot [--validate]

  # Combined (skip proposal, go straight to DOT)
  python scripts/generate.py --features *.feature --spec spec.yaml --phase generate --output pipeline.dot
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Add parent dir to path so scripts.* imports work
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts.models import sanitize_id
from scripts.phase1_analyzer.gherkin_parser import parse_features
from scripts.phase1_analyzer.domain_extractor import extract_entities
from scripts.phase1_analyzer.proposal_generator import generate_proposal
from scripts.phase1_analyzer.proposal_formatter import format_proposal
from scripts.phase2_generator.yaml_parser import parse_spec
from scripts.phase2_generator.topology_builder import build_topology
from scripts.phase2_generator.preamble_builder import build_preamble
from scripts.phase2_generator.bdd_injector import inject_bdd_into_stages
from scripts.phase2_generator.dot_emitter import emit_dot
from scripts.phase2_generator.validator import validate_dot


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate Attractor DOT pipelines from BDD features and/or YAML specs"
    )
    parser.add_argument(
        "--features", nargs="*", default=[],
        help=".feature file paths"
    )
    parser.add_argument(
        "--spec",
        help="YAML specification file path"
    )
    parser.add_argument(
        "--phase", choices=["proposal", "generate"], required=True,
        help="Phase to run: proposal (analyze + propose) or generate (emit DOT)"
    )
    parser.add_argument(
        "--output", "-o", required=True,
        help="Output file path"
    )
    parser.add_argument(
        "--validate", action="store_true",
        help="Validate generated DOT with attractor CLI"
    )
    parser.add_argument(
        "--references-dir",
        default=str(Path(__file__).resolve().parent.parent / "references"),
        help="Path to references directory (PATTERNS.md, ERROR_TAXONOMY.md)"
    )

    args = parser.parse_args()

    # Parse features if provided
    features = []
    if args.features:
        features = parse_features(args.features)
        print(f"Parsed {len(features)} feature(s) with "
              f"{sum(len(f.scenarios) for f in features)} total scenarios")

    if args.phase == "proposal":
        _run_proposal(features, args.output)
    elif args.phase == "generate":
        _run_generate(features, args.spec, args.output, args.validate, args.references_dir)


def _run_proposal(features: list, output: str) -> None:
    """Phase 1: Analyze features and generate proposal."""
    if not features:
        print("Error: --features required for proposal phase", file=sys.stderr)
        sys.exit(1)

    entities = extract_entities(features)
    print(f"Extracted {len(entities)} entities: {', '.join(e.name for e in entities)}")

    proposal = generate_proposal(features, entities)
    markdown = format_proposal(proposal)

    Path(output).write_text(markdown, encoding="utf-8")
    print(f"Proposal written to {output}")


def _run_generate(
    features: list,
    spec_path: str | None,
    output: str,
    do_validate: bool,
    references_dir: str,
) -> None:
    """Phase 2: Generate DOT pipeline."""
    if not spec_path:
        print("Error: --spec required for generate phase", file=sys.stderr)
        sys.exit(1)

    spec = parse_spec(spec_path)
    print(f"Loaded spec: {spec.name} ({len(spec.phases)} phases)")

    # Build topology
    nodes, edges = build_topology(spec)
    print(f"Built topology: {len(nodes)} nodes, {len(edges)} edges")

    # Extract entities and generate proposal if features provided
    proposal = None
    entities = []
    if features:
        entities = extract_entities(features)
        proposal = generate_proposal(features, entities)
        nodes = inject_bdd_into_stages(nodes, proposal, features, entities)
        print(f"Injected BDD scenarios from {len(features)} feature(s)")

    # Build preamble
    preamble = build_preamble(spec, references_dir)

    # Collect goal gates
    goal_gates = [f"phase_{p.number}_gate" for p in spec.phases if p.stages]
    goal_gates.append("build_gate")

    # Emit DOT
    graph_id = sanitize_id(spec.name)
    dot_text = emit_dot(
        graph_id=graph_id,
        nodes=nodes,
        edges=edges,
        graph_attrs={"label": f"{spec.name} — {spec.description}"},
        preamble=preamble,
        default_timeout=spec.timeout,
        goal_gates=goal_gates,
    )

    Path(output).write_text(dot_text, encoding="utf-8")
    print(f"DOT written to {output}")

    # Validate
    if do_validate:
        is_valid, msg = validate_dot(output)
        print(f"Validation: {msg}")
        if not is_valid:
            sys.exit(1)


if __name__ == "__main__":
    main()

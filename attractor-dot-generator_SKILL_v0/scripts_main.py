#!/usr/bin/env python3
"""
Attractor DOT Generator Skill - Main Orchestrator

This is the entry point for the skill. It coordinates between:
- Phase 1: ANALYZE & PROPOSE (gherkin parsing, domain extraction, proposal generation)
- Phase 2: GENERATE DOT (topology building, scenario injection, DOT emission)

Usage:
  python scripts/main.py phase1 --features task-management.feature --output proposal.md
  python scripts/main.py phase2 --features task-management.feature --approved-structure proposal.json --output task-management.dot
"""

import argparse
import json
import sys
from pathlib import Path

# Phase 1 modules
from phase1_analyzer import GherkinParser, DomainExtractor, PatternAnalyzer, ProposalFormatter

# Phase 2 modules
from phase2_generator import (
    YamlParser,
    TopologyBuilder,
    PreambleBuilder,
    BddInjector,
    DotEmitter,
    DotValidator,
)


def phase1(args):
    """
    Phase 1: ANALYZE & PROPOSE
    
    1. Parse Gherkin features
    2. Extract domain entities and operations
    3. Analyze patterns (DRY opportunities, parameterization)
    4. Generate proposal.md with recommendations
    """
    print("[Phase 1] Analyzing features and generating proposal...")
    
    # Load feature files
    feature_files = [Path(f) for f in args.features.split(",")]
    features = {}
    
    for feature_file in feature_files:
        print(f"  Parsing {feature_file.name}...")
        parser = GherkinParser(feature_file)
        features[feature_file.name] = parser.parse()
    
    # Extract domain model from scenarios
    print("  Extracting domain entities and operations...")
    extractor = DomainExtractor(features)
    domain = extractor.extract()
    
    # Analyze patterns
    print("  Analyzing patterns (DRY, parameterization opportunities)...")
    analyzer = PatternAnalyzer(features, domain)
    patterns = analyzer.analyze()
    
    # Generate proposal
    print("  Generating proposal...")
    formatter = ProposalFormatter(features, domain, patterns)
    proposal = formatter.generate()
    
    # Write output
    output_path = Path(args.output)
    output_path.write_text(proposal)
    print(f"\n✅ Proposal generated: {output_path.absolute()}")
    print(f"\nReview the proposal and decide:")
    print("  1. Accept: 'Phase 1 proposal looks good, proceed to Phase 2'")
    print("  2. Modify: 'Adjust the proposal to do X instead of Y'")
    print("  3. Skip: 'Just generate the DOT with the default structure'")
    
    return 0


def phase2(args):
    """
    Phase 2: GENERATE DOT
    
    1. Load approved step structure (or use defaults)
    2. Parse features and YAML spec
    3. Build Attractor topology (phases → stages → edges)
    4. Inject BDD scenarios into pipeline prompts
    5. Encode v3.7 patterns and error prevention
    6. Emit validated DOT file
    """
    print("[Phase 2] Generating Attractor DOT file...")
    
    # Load features
    feature_files = [Path(f) for f in args.features.split(",")]
    features = {}
    
    for feature_file in feature_files:
        print(f"  Parsing {feature_file.name}...")
        parser = GherkinParser(feature_file)
        features[feature_file.name] = parser.parse()
    
    # Load YAML spec if provided
    yaml_spec = None
    if args.yaml:
        print(f"  Parsing {args.yaml}...")
        yaml_parser = YamlParser(Path(args.yaml))
        yaml_spec = yaml_parser.parse()
    
    # Load approved structure if provided
    approved_structure = None
    if args.approved_structure:
        print(f"  Loading approved structure from {args.approved_structure}...")
        with open(args.approved_structure) as f:
            approved_structure = json.load(f)
    
    # Build topology
    print("  Building pipeline topology (phases → stages → edges)...")
    topology_builder = TopologyBuilder()
    topology = topology_builder.build()
    
    # Build preamble with v3.7 patterns
    print("  Building preamble with v3.7 patterns and error prevention...")
    preamble_builder = PreambleBuilder()
    preamble = preamble_builder.build()
    
    # Inject BDD scenarios into prompts
    print("  Injecting BDD scenarios into pipeline prompts...")
    bdd_injector = BddInjector(features, approved_structure)
    topology = bdd_injector.inject(topology)
    
    # Emit DOT
    print("  Emitting DOT file...")
    emitter = DotEmitter(topology, preamble)
    dot_content = emitter.emit()
    
    # Validate
    print("  Validating DOT syntax...")
    validator = DotValidator()
    if not validator.validate(dot_content):
        print("❌ DOT validation failed")
        return 1
    
    # Write output
    output_path = Path(args.output)
    output_path.write_text(dot_content)
    print(f"\n✅ DOT file generated: {output_path.absolute()}")
    print(f"\nNext steps:")
    print(f"  1. Copy {output_path.name} to your Attractor pipeline directory")
    print(f"  2. Run: attractor run {output_path.name}")
    print(f"  3. Watch Attractor generate your code + SpecFlow tests")
    
    return 0


def main():
    parser = argparse.ArgumentParser(
        description="Attractor DOT Generator - Generate pipelines from BDD features"
    )
    
    subparsers = parser.add_subparsers(dest="phase", help="Pipeline generation phase")
    
    # Phase 1: Analyze & Propose
    phase1_parser = subparsers.add_parser("phase1", help="Analyze features and propose structure")
    phase1_parser.add_argument(
        "--features",
        required=True,
        help="Comma-separated list of .feature files to analyze"
    )
    phase1_parser.add_argument(
        "--output",
        default="proposal.md",
        help="Output file for proposal (default: proposal.md)"
    )
    phase1_parser.set_defaults(func=phase1)
    
    # Phase 2: Generate DOT
    phase2_parser = subparsers.add_parser("phase2", help="Generate Attractor DOT file")
    phase2_parser.add_argument(
        "--features",
        required=True,
        help="Comma-separated list of .feature files to implement"
    )
    phase2_parser.add_argument(
        "--yaml",
        help="Optional YAML system specification"
    )
    phase2_parser.add_argument(
        "--approved-structure",
        help="JSON file with approved SpecFlow structure from Phase 1"
    )
    phase2_parser.add_argument(
        "--output",
        default="pipeline.dot",
        help="Output DOT file (default: pipeline.dot)"
    )
    phase2_parser.set_defaults(func=phase2)
    
    args = parser.parse_args()
    
    if not args.phase:
        parser.print_help()
        return 1
    
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())

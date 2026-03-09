# Claude Code Skill: attractor-dot-generator

**Type**: Standalone Python Tool
**Language**: Python 3.13 (pyyaml, jinja2)
**Purpose**: Generate production-ready Attractor DOT pipelines from BDD features and/or YAML specs

---

## Overview

Converts **BDD feature files** (.feature / Gherkin) and/or **YAML system specifications** into **complete Attractor DOT pipelines**.

Two-phase workflow:
1. **Phase 1 (Proposal)**: Analyze Gherkin scenarios, extract domain entities, propose SpecFlow step structure
2. **Phase 2 (Generate)**: Build DOT pipeline with BDD scenarios injected into stage prompts

## When to Use

- "Generate an Attractor pipeline from my BDD features"
- "I have Gherkin scenarios that define system behavior"
- "Create a pipeline that implements these feature files"
- User provides `.feature` files with scenarios
- User wants code + tests generated from acceptance tests

## Usage

```bash
# Phase 1: Analyze and propose
python3 scripts/generate.py \
  --features path/to/*.feature \
  --phase proposal \
  --output proposal.md

# Phase 2: Generate DOT
python3 scripts/generate.py \
  --features path/to/*.feature \
  --spec spec.yaml \
  --phase generate \
  --output pipeline.dot \
  --validate

# Skip proposal, go straight to DOT
python3 scripts/generate.py \
  --features path/to/*.feature \
  --spec spec.yaml \
  --phase generate \
  --output pipeline.dot
```

## Input Formats

### Gherkin BDD Features (.feature)

Standard Gherkin format with Feature, Scenario, Scenario Outline, Given/When/Then steps, tables, tags.

### YAML Specification (.yaml)

```yaml
name: my-project
description: Project description
model: claude-opus-4
timeout: "2400000"

patterns:
  - blazor-visibility
  - api-contracts
  # ... (8 patterns from v3.7)

phases:
  - name: Phase Name
    stages:
      - id: stage_id
        label: Stage Label
        prompt: |
          Stage instructions...

build_config:
  review_retry_target: some_stage_id
  build_fix_max_visits: 3

preamble_extra: |
  Project-specific rules...
```

## Phase 1 Output: Proposal

Markdown document containing:
- Input summary (features, scenarios, entities)
- Proposed SpecFlow step structure (one file per feature)
- Rationale and DRY opportunities
- Shared steps and parameterization candidates
- Sizing estimates
- User options: Accept / Modify / Skip

## Phase 2 Output: DOT Pipeline

Complete Attractor DOT file with:
- Phases with stages and verification gates
- Build section (verify → gate → fix loop → code review → performance → docs → exit)
- v3.7 architectural patterns in preamble
- Error taxonomy prevention rules
- BDD scenarios injected into specflow_tests stage prompts
- All v3.7 DOT conventions (digraph, weight=1 on pass edges, gate conditions)

## Architecture

```
attractor-dot-generator/
├── SKILL.md
├── scripts/
│   ├── generate.py                    # CLI entry point
│   ├── models.py                      # All dataclasses
│   ├── phase1_analyzer/
│   │   ├── gherkin_parser.py          # Parse .feature files
│   │   ├── domain_extractor.py        # Extract entities from scenarios
│   │   ├── proposal_generator.py      # Propose step definition structure
│   │   └── proposal_formatter.py      # Format proposal as markdown
│   └── phase2_generator/
│       ├── yaml_parser.py             # Parse YAML spec
│       ├── topology_builder.py        # Spec → Nodes/Edges
│       ├── preamble_builder.py        # Load patterns → preamble
│       ├── bdd_injector.py            # Embed scenarios into prompts
│       ├── dot_emitter.py             # Nodes/Edges → DOT text
│       └── validator.py               # Validate via attractor CLI
├── references/
│   ├── PATTERNS.md                    # 8 architectural patterns (v3.7)
│   └── ERROR_TAXONOMY.md             # 14 error categories (v3.6)
└── tests/
    ├── test_gherkin_parser.py
    ├── test_domain_extractor.py
    ├── test_proposal_generator.py
    ├── test_topology_builder.py
    ├── test_dot_emitter.py
    └── fixtures/
        ├── example.feature
        └── example-spec.yaml
```

## DOT Parser Constraints

- `digraph` only (never `strict digraph`)
- Node IDs: `[A-Za-z_][A-Za-z0-9_]*`
- Multi-line strings: actual newlines in `"..."`, not `\n`
- Inner double quotes replaced with single quotes
- Pass edges need `weight = 1`
- Exactly 1 start (Mdiamond), ≥1 exit (Msquare)
- All nodes reachable, all edge targets exist

## Running Tests

```bash
uv run --with pytest --with pyyaml pytest tests/ -v
```

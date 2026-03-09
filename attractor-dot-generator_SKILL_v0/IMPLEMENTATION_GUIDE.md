# Attractor DOT Generator Skill - Implementation Guide

## Overview

You now have the complete skill design and initial code structure for building an automated pipeline generator that turns BDD features into production-ready Attractor pipelines.

---

## What You Have

### 1. SKILL.md (The Interface)
**File**: `attractor-dot-generator_SKILL.md`

This is the entry point. Claude Code will read this to understand:
- What the skill does
- When to use it
- How the two-phase process works
- Expected inputs/outputs

### 2. Main Orchestrator
**File**: `scripts_main.py`

Entry point that coordinates:
- **Phase 1**: `python scripts/main.py phase1 --features task-management.feature`
- **Phase 2**: `python scripts/main.py phase2 --features task-management.feature --approved-structure proposal.json`

### 3. Phase 1 Analyzer Modules
**File**: `scripts_phase1_analyzer.py`

Classes for Phase 1 (Analyze & Propose):
- `GherkinParser`: Parse `.feature` files into structured Scenario/Feature objects
- `DomainExtractor`: Extract entities and operations from scenarios
- `PatternAnalyzer`: Find DRY consolidations and parameterization opportunities
- `ProposalFormatter`: Generate human-readable proposal.md document

---

## Next Steps to Complete the Skill

### Phase 1: Complete Phase 1 Implementation (3-4 days)

**Already done**:
- ✅ GherkinParser (basic Gherkin syntax parsing)
- ✅ DomainExtractor (entity/operation extraction)
- ✅ PatternAnalyzer (finding DRY opportunities)
- ✅ ProposalFormatter (markdown generation)

**Still needed**:
1. Improve GherkinParser
   - Handle Background steps
   - Handle Scenario Outlines (parameterized templates)
   - Handle step tables and docstrings
   
2. Enhance DomainExtractor
   - Better entity recognition (proper NLP patterns)
   - Relationship inference
   - Property type detection from step data

3. Build ProposalFormatter enhancements
   - Example step definition code
   - DRY consolidation rationale
   - Decision tree for user options

4. Add input validation
   - Check feature file syntax
   - Warn on missing Given/When/Then steps
   - Validate scenario structure

### Phase 2: Implement Phase 2 (4-5 days)

**Still needed**:
1. YamlParser (parse system specs)
2. TopologyBuilder (phases → stages → edges)
   - Load v3.7 phase templates
   - Auto-generate 56 stages
   - Create gates with proper weights
   
3. PreambleBuilder (v3.7 patterns)
   - Load pattern files (V3_7_IMPLEMENTATION_PRINCIPLES.md)
   - Load error taxonomy (V3_7_COMPREHENSIVE_FIXES.md)
   - Build DOT-safe preamble string

4. BddInjector (embed scenarios in prompts)
   - Take approved structure from Phase 1
   - Inject scenario text into specflow_tests stage
   - Wire scenarios to stage prompts

5. DotEmitter (generate valid DOT)
   - Emit syntax-correct GraphViz DOT
   - Include all preamble, edges, gates
   
6. DotValidator (verify output)
   - Call Attractor's parser to validate
   - Catch syntax errors before returning to user

### Phase 3: Testing & Integration (2-3 days)

1. Write unit tests for each component
2. Create example features (in `references/EXAMPLES/`)
3. Test end-to-end: `.feature` → proposal → DOT → Attractor
4. Iterate on proposal quality

---

## File Structure to Create

```
attractor-dot-generator/
│
├── SKILL.md                          (done ✅)
│
├── scripts/
│   ├── __init__.py
│   ├── main.py                       (done ✅)
│   │
│   ├── phase1_analyzer.py            (done ✅)
│   │   - GherkinParser
│   │   - DomainExtractor
│   │   - PatternAnalyzer
│   │   - ProposalFormatter
│   │
│   ├── phase2_generator.py           (stub needed)
│   │   - YamlParser
│   │   - TopologyBuilder
│   │   - PreambleBuilder
│   │   - BddInjector
│   │   - DotEmitter
│   │   - DotValidator
│   │
│   └── models.py                     (stub needed)
│       - Scenario, Feature, Entity, DomainModel
│       - StepDefinition, SpecFlowStructure
│       - TopologyNode, TopologyEdge
│
├── references/
│   ├── V3_7_PATTERNS.md              (copy from outputs)
│   ├── V3_7_ERROR_TAXONOMY.md        (copy from outputs)
│   ├── GHERKIN_GUIDE.md              (create)
│   ├── SPECFLOW_BEST_PRACTICES.md    (create)
│   │
│   └── EXAMPLES/
│       ├── task-management.feature   (create example)
│       ├── task-management.yaml      (create example)
│       ├── proposal.md               (run Phase 1, capture output)
│       └── task-management.dot       (run Phase 2, capture output)
│
├── tests/
│   ├── __init__.py
│   ├── test_gherkin_parser.py
│   ├── test_domain_extractor.py
│   ├── test_pattern_analyzer.py
│   ├── test_topology_builder.py
│   │
│   └── fixtures/
│       ├── simple.feature
│       ├── complex.feature
│       └── sample.yaml
│
├── requirements.txt
│   pyyaml
│   pytest (for testing)
│
└── README.md                         (create)
    - Installation instructions
    - Usage examples
    - Contribution guidelines
```

---

## How to Install & Use

### Installation (One Time)

```bash
# 1. Create the skill directory
mkdir -p ~/claude-code-skills/attractor-dot-generator
cd ~/claude-code-skills/attractor-dot-generator

# 2. Copy files
cp -r scripts/ references/ tests/ ./
cp attractor-dot-generator_SKILL.md SKILL.md

# 3. Install dependencies
pip install -r requirements.txt

# 4. Verify installation
python scripts/main.py --help
```

### Usage (From Claude Code)

**Phase 1 Example**:
```
You: "Analyze my task-management.feature file and propose a SpecFlow structure.
      I have 40 scenarios and want to identify DRY opportunities."

Claude: [automatically reads SKILL.md, understands skill]
        [runs Phase 1 analysis]
        
        "Here's my proposal. I found:
         - 4 SpecFlow step files (task-management, calendar, notifications, shared)
         - 6 parameterization opportunities (consolidate variations)
         - 8 shared steps (authentication, database setup, etc.)
         
         Would you like to:
         1. Accept this structure?
         2. Modify something?
         3. Skip proposal and generate DOT?"
```

**Phase 2 Example**:
```
You: "Accept. Generate the DOT file with this structure."

Claude: [runs Phase 2 generation]
        
        "Generated task-management.dot with:
         - 56 pipeline stages
         - 4 SpecFlow step files (your structure)
         - All 40 scenarios embedded in pipeline prompts
         - v3.7 patterns (Blazor visibility, API contracts, etc.)
         
         Ready for Attractor:
           attractor run task-management.dot"
```

---

## Key Implementation Notes

### 1. Gherkin Parsing

The GherkinParser needs to handle:
- Feature declarations (`Feature: Task Management`)
- Scenarios (`Scenario: Create a task`)
- Steps (`Given`, `When`, `Then`, `And`)
- Step data (tables, docstrings)
- Scenario Outlines (parameterized scenarios)

**Reference**: Look at the simple implementation in `phase1_analyzer.py`. It's a good start but needs enhancement for production use.

### 2. Domain Extraction

Extract entities and operations from natural language:
```
"When user creates task 'Complete report' with due date '2025-03-15'"
  → Entity: Task
  → Operation: Create
  → Property: Title (string)
  → Property: DueDate (datetime)
```

The current implementation is basic. It could be improved with:
- Better NLP (noun/verb detection)
- Type inference from step data
- Relationship detection

### 3. Proposal Generation

The proposal should be:
- **Readable** (markdown formatted)
- **Actionable** (clear recommendations)
- **Explainable** (why this structure?)
- **Flexible** (offer alternatives)

Current implementation generates good structure, but could add:
- Code examples (sample step definitions)
- Comparison of approaches
- Sizing/complexity estimates

### 4. Topology Building

The hardest part of Phase 2. Must:
- Build 9 phases (Setup, Domain, Data, Cross-Cutting, CQRS, API, Blazor, Testing, Build)
- Generate 56+ stages
- Create gates with `weight=1` edges
- Proper pass/fail paths

**Resource**: Use v3.7.dot as a template. The structure is proven.

### 5. BDD Injection

Embed scenarios into pipeline prompts so generators know what to implement:

```dot
specflow_tests [
  prompt = "
  Create SpecFlow integration tests.
  
  Implement these scenarios:
  Feature: Task Management
  Scenario: Create a task with title and due date
    Given user is authenticated
    When user creates task 'Complete report' with due date '2025-03-15'
    Then task is saved
    ...
  
  Use this step file structure (from approved proposal):
  - TaskManagementSteps.cs (12 methods)
  - CalendarPlanningSteps.cs (18 methods)
  - CommonSteps.cs (shared)
  "
]
```

---

## Testing Strategy

### Unit Tests

Test each component independently:
- `test_gherkin_parser.py`: Feature parsing accuracy
- `test_domain_extractor.py`: Entity/operation extraction
- `test_pattern_analyzer.py`: DRY detection accuracy
- `test_topology_builder.py`: DOT structure generation

### Integration Tests

Test end-to-end:
- Parse `.feature` file → extract domain → propose structure → generate DOT
- Validate output DOT with Attractor parser
- Submit to Attractor, verify code generation

### Example Projects

Create test projects in `references/EXAMPLES/`:
1. Simple (5 scenarios, 1 feature) — fast test
2. Medium (20 scenarios, 3 features) — realistic
3. Complex (40+ scenarios, 5+ features) — sophisticated system

---

## Phase-by-Phase Implementation Plan

### Week 1: Phase 1 (Analyze & Propose)
- Day 1-2: Complete GherkinParser (handle all Gherkin constructs)
- Day 2-3: Enhance DomainExtractor (better entity/operation recognition)
- Day 3-4: Build ProposalFormatter (with examples and explanations)
- Day 4-5: Unit tests + debugging

**Deliverable**: Run Phase 1 on a 40-scenario feature file, get useful proposal

### Week 2: Phase 2 (Generate DOT)
- Day 1-2: YamlParser + TopologyBuilder (build graph structure)
- Day 2-3: PreambleBuilder + BddInjector (inject scenarios + patterns)
- Day 3-4: DotEmitter + DotValidator (generate and validate DOT)
- Day 4-5: Integration tests + debugging

**Deliverable**: Generate task-management.dot from .feature file, validate with Attractor

### Week 3: Polish
- Day 1-2: Complete examples (simple, medium, complex)
- Day 2-3: Documentation + README
- Day 3-4: End-to-end testing (feature → proposal → DOT → Attractor → code)
- Day 4-5: Bug fixes, refinement

**Deliverable**: Ready-to-use skill, fully documented, tested with real examples

---

## Success Criteria

✅ **Phase 1 Complete**
- Parse 40+ scenario feature file correctly
- Extract domain entities accurately
- Identify DRY consolidation opportunities
- Generate useful proposal.md

✅ **Phase 2 Complete**
- Build valid Attractor DOT syntax
- Inject all scenarios into pipeline prompts
- Encode v3.7 patterns and error prevention
- DotValidator confirms output is correct

✅ **End-to-End**
- User provides `.feature` files
- Phase 1 generates proposal (5 min)
- User approves structure
- Phase 2 generates DOT (2 min)
- User submits to Attractor
- Attractor generates code + SpecFlow tests (2h45m)
- All tests pass (0 build errors)

---

## Getting Started

1. **Review** the three main files created:
   - `attractor-dot-generator_SKILL.md` (interface)
   - `scripts_main.py` (orchestrator)
   - `scripts_phase1_analyzer.py` (analyzers)

2. **Create** the file structure above

3. **Start with Phase 1**:
   - Complete GherkinParser first (it's the foundation)
   - Test with simple example
   - Iterate on domain extraction

4. **Test continuously**:
   - Each module needs unit tests
   - Each phase needs integration test

5. **Document as you go**:
   - Add docstrings
   - Create examples
   - Build README

---

## Questions Before You Build?

Are you ready to start implementation, or do you want to clarify anything first?

Key decision points:
- Should Phase 2 use v3.7.dot as template directly, or re-implement topology from scratch?
- Any preferences on how to handle Scenario Outlines (parameterized templates)?
- Want to integrate with your local Attractor installation, or keep standalone?

Let me know! 🚀

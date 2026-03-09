---
name: attractor-dot-generator
description: |
  Generate production-ready Attractor pipelines from BDD features and/or YAML specifications.
  
  Takes as input: Gherkin .feature files and/or YAML system specs
  
  Outputs: Complete Attractor DOT file that generates full-stack code with SpecFlow integration tests
  
  Use this skill when:
  - "Generate an Attractor pipeline from my BDD features"
  - "Create a pipeline that implements these Gherkin scenarios"
  - "I want to drive code generation from acceptance tests"
  - User provides .feature files (Gherkin format)
  - User wants automated code + SpecFlow tests matching scenarios
  
  Two-phase process:
  1. ANALYZE & PROPOSE: Parse features, extract domain, propose SpecFlow step structure (5 min)
  2. GENERATE DOT: Create pipeline once user approves structure (2 min)
  
  Result: timetracking.dot ready for Attractor, which generates code + tests implementing all scenarios
---

# Attractor DOT Generator Skill

## Overview

This skill transforms **BDD feature files (Gherkin)** and/or **YAML system specifications** into **complete Attractor pipelines**.

The generated pipeline, when executed through Attractor, produces:
- ✅ Full-stack code (Domain → Application → Infrastructure → API → Blazor UI)
- ✅ SpecFlow integration tests implementing all BDD scenarios
- ✅ Zero build errors (v3.7 architectural patterns auto-encoded)

**Key insight**: This skill lets Claude *reason* about BDD structure before generating, providing a proposal for user approval rather than blindly generating code.

---

## How It Works

### Two-Phase Process

#### Phase 1: ANALYZE & PROPOSE (5 minutes)

1. **Parse** Gherkin feature files
2. **Extract** domain entities, operations, relationships from scenarios
3. **Analyze** scenario patterns (variations, consolidation opportunities)
4. **Propose** SpecFlow step definition structure
5. **Generate** proposal.md with:
   - Recommended file organization
   - DRY consolidation opportunities
   - Parameterization suggestions
   - Example step definitions
   - Rationale and sizing

6. **User Decides**: Accept, modify, or skip to Phase 2

#### Phase 2: GENERATE DOT (2 minutes, once approved)

1. **Load** approved step structure
2. **Parse** YAML spec (if provided)
3. **Build** Attractor topology (phases, stages, gates, edges)
4. **Inject** BDD requirements into pipeline prompts
5. **Encode** v3.7 architectural patterns + error prevention
6. **Emit** validated DOT file ready for Attractor

---

## Inputs

### Input 1: Gherkin BDD Features

Standard Gherkin/Cucumber format:

```gherkin
Feature: Task Management
  Scenario: Create a task with title and due date
    Given user is authenticated
    When user creates task "Complete report" with due date "2025-03-15"
    Then task is saved in database
    And task appears in user's task list
    And notification is sent
  
  Scenario: Complete a task
    Given user has tasks in their list
    When user marks task as complete
    Then task status changes to completed
    And task is moved to completed list
```

Multiple feature files supported (e.g., task-management.feature, calendar-planning.feature, notifications.feature)

### Input 2: YAML System Specification (Optional)

```yaml
name: task-management
description: Task management system

entities:
  - Task
    properties:
      - Title: string
      - DueDate: DateTime
      - Status: TaskStatus enum
    operations:
      - Create
      - Update
      - Complete

patterns:
  - blazor-visibility
  - api-contracts
  - razor-syntax
  - mudbla zor-bindings
  - entity-ownership
  - handler-dependencies
  - dto-properties
  - type-ambiguity
```

### Input 3: Both Combined

Provide both .feature files and .yaml spec; skill merges them and validates alignment.

---

## Usage

### Phase 1: Generate Proposal

**You provide**:
- One or more `.feature` files (Gherkin BDD scenarios)
- Optionally, `.yaml` spec file

**You ask Claude**:
```
"Analyze my task-management.feature file and propose a SpecFlow step structure.
I have 40 scenarios across 3 features. Help me understand how to organize 
the step definitions and identify DRY opportunities."
```

**Claude does**:
1. Reads your `.feature` file(s)
2. Parses Gherkin scenarios
3. Extracts domain entities (Task, TaskList, Calendar, etc.)
4. Identifies patterns (Create/Update variations, parameterization opportunities)
5. Proposes step structure with examples
6. Generates `proposal.md` with rationale

**You review**:
- Does the proposed structure make sense?
- Are the DRY consolidations appropriate?
- Should any modifications be made?

**Three options**:
- ✅ **Accept**: "This looks good, proceed to Phase 2"
- ✅ **Modify**: "Combine these files, add more parameterization"
- ✅ **Skip**: "Just generate the DOT with Option A"

---

### Phase 2: Generate DOT

**You provide**:
- Approved structure (or "just generate it")
- Original `.feature` file(s)
- Optional `.yaml` spec

**You ask Claude**:
```
"Phase 1 proposal looks good. Generate the Attractor DOT file 
with this step structure."
```

**Claude does**:
1. Takes approved SpecFlow structure
2. Parses features → extracts all scenarios
3. Builds Attractor topology (phases, stages, gates)
4. Injects scenarios into pipeline prompts (so generators know what to implement)
5. Encodes v3.7 patterns (Blazor visibility, API contracts, etc.)
6. Emits `task-management.dot` (validated, ready for Attractor)

**You get**:
- `task-management.dot` — complete pipeline
- Ready to submit to Attractor: `attractor run task-management.dot`

---

## What Happens When Attractor Runs The Generated DOT

The pipeline generates:

```
Phase 1 (Domain):
  → Task entity with Title, DueDate, Status properties
  → Enums, interfaces, value objects

Phase 2 (Application):
  → CreateTaskCommand, UpdateTaskCommand, CompleteTaskCommand handlers
  → Validators, AutoMapper profiles
  
Phase 3 (Infrastructure):
  → EF Core configs, DbContext setup
  → Database migrations
  
Phase 4 (API):
  → TasksController with POST, PUT, GET endpoints
  → Proper authorization, error handling

Phase 5 (Blazor UI):
  → Task creation form (bound to CreateTaskCommand)
  → Task list view
  → Calendar view
  
Phase 6 (Testing):
  → SpecFlow step definitions (from approved structure)
    [Given] user is authenticated
    [When] user creates task "..." with due date "..."
    [Then] task is saved
    [And] task appears in list
  
  → Integration tests implementing ALL scenarios from input .feature files
  → Tests run immediately, should all pass
```

**Build result**: 0 errors (v3.7 guardrails auto-encoded)  
**Test result**: All BDD scenarios implemented and passing

---

## Phase 1 Proposal Example Output

When you provide `task-management.feature` with 40 scenarios, Claude generates:

```markdown
# Task Management Pipeline - SpecFlow Structure Proposal

## Input Analysis
- task-management.feature: 12 scenarios
- calendar-planning.feature: 18 scenarios  
- notifications.feature: 8 scenarios
**Total: 38 scenarios**

## Proposed Step Definition Structure

### File Organization
```
features/
├── task-management.feature
│   └── TaskManagementSteps.cs
│       [Given] user is authenticated
│       [When] user creates task {title} with due date {date}
│       [Then] task is saved in database
│       ...
│
├── calendar-planning.feature
│   └── CalendarPlanningSteps.cs
│       [Given] user is viewing {month}
│       [When] user creates event on {date}
│       ...
│
└── notifications.feature
    └── NotificationSteps.cs
        [Given] notification service configured
        [When] notification triggered
        ...
```

### Consolidation Opportunities

#### DRY: Shared Authentication Step
```
CommonSteps.cs
  [Given("user is authenticated")]
  public void UserIsAuthenticated() { ... }
```
**Used in**: All 3 feature files
**Benefit**: Single implementation, reused everywhere

#### Parameterization: Task Creation
Scenarios with varying data inputs:
- Create with title only
- Create with title + date
- Create with title + date + priority
- Create with all fields

**Proposal**: Single parameterized step
```csharp
[When("user creates task with:")]
public async Task UserCreatesTaskWith(Table table) {
    // One implementation handles all variations
}
```
**Reduction**: 4 scenarios → 1 parameterized step

### Sizing
- **Step Definition Files**: 4 (TaskManagementSteps, CalendarPlanningSteps, NotificationSteps, SharedSteps)
- **Total Step Methods**: ~40
- **Parameterized Steps**: 6 (handles 18 scenario variations)
- **Lines of Code (generated)**: ~2,500

### Next Steps
1. **Accept this structure**: Proceed to Phase 2
2. **Modify**: Combine files, add/remove parameterization
3. **Skip proposal**: Generate DOT without further iteration

---
```

---

## Skill File Structure

```
attractor-dot-generator/
│
├── SKILL.md                          (you're reading it)
│
├── scripts/
│   ├── main.py                       (orchestrator - Phase 1 or Phase 2)
│   │
│   ├── phase1_analyzer.py            (ANALYZE & PROPOSE)
│   │   ├── gherkin_parser.py         (parse .feature → scenarios)
│   │   ├── domain_extractor.py       (extract entities/ops from scenarios)
│   │   ├── pattern_analyzer.py       (find DRY opportunities, parameterization)
│   │   └── proposal_formatter.py     (generate proposal.md)
│   │
│   └── phase2_generator.py           (GENERATE DOT)
│       ├── yaml_parser.py            (parse .yaml spec)
│       ├── topology_builder.py       (phases → stages → gates → edges)
│       ├── preamble_builder.py       (patterns + error prevention guardrails)
│       ├── bdd_injector.py           (embed scenarios in prompts)
│       ├── dot_emitter.py            (emit valid DOT)
│       └── validator.py              (validate with Attractor parser)
│
├── references/
│   ├── V3_7_PATTERNS.md              (8 patterns: visibility, contracts, etc.)
│   ├── V3_7_ERROR_TAXONOMY.md        (14 error categories)
│   ├── GHERKIN_GUIDE.md              (how Gherkin is analyzed)
│   ├── SPECFLOW_BEST_PRACTICES.md    (parameterization, DRY, etc.)
│   └── EXAMPLES/
│       ├── task-management.feature   (example input)
│       ├── task-management.yaml      (example spec)
│       ├── proposal.md               (example Phase 1 output)
│       └── task-management.dot       (example Phase 2 output)
│
└── tests/
    ├── test_gherkin_parser.py
    ├── test_domain_extractor.py
    ├── test_pattern_analyzer.py
    ├── test_topology_builder.py
    └── fixtures/
        ├── sample.feature
        └── sample.yaml
```

---

## When Claude Uses This Skill

Claude automatically invokes this skill when:

1. **User provides .feature files** and asks for pipeline generation
2. **User mentions "BDD" or "Gherkin"** in context of Attractor pipeline
3. **User provides scenarios** and wants code to implement them
4. **User says** "Generate a pipeline from my acceptance tests"
5. **User provides** `.feature` files without explicit request

**Trigger phrases** (Claude recognizes these):
- "Generate a pipeline from my features"
- "Create an Attractor pipeline that implements these scenarios"
- "I have BDD features, can you generate the code?"
- "Drive code generation from my acceptance tests"

---

## Key Design Principles

### 1. Two-Phase Approach
- **Fast feedback loop** (5 min proposal vs 3 hours code generation)
- **User control** (approve before expensive computation)
- **Transparency** (explain reasoning, show examples)

### 2. Don't Presume
- Claude analyzes and proposes, doesn't decide
- User can accept, modify, or skip proposal
- Iteration happens in conversation, not via files

### 3. Gherkin-First
- Scenarios drive code generation
- BDD is input, not output
- Tests are guaranteed to match scenarios (100% coverage by design)

### 4. Encode Lessons Learned
- v3.7 patterns auto-injected (Blazor visibility, API contracts, etc.)
- Error prevention guardrails included
- 0 build errors expected (guaranteed by pattern application)

### 5. SpecFlow as First-Class
- BDD scenarios → SpecFlow step definitions
- Not an afterthought (bolted on tests)
- Integrated into pipeline generation

---

## Success Criteria

✅ **Phase 1 (Proposal)**
- Parses Gherkin correctly
- Identifies domain entities accurately
- Proposes reasonable step structure
- User finds proposal useful for decision-making

✅ **Phase 2 (DOT Generation)**
- Generated DOT is valid Attractor syntax
- BDD scenarios properly embedded in pipeline prompts
- v3.7 patterns injected into preamble
- When Attractor runs, generates code + SpecFlow tests

✅ **End-to-End**
- User can go from .feature files → running integration tests in 3.5 hours
- Generated code has 0 build errors
- All BDD scenarios implemented as passing tests
- SpecFlow step structure matches proposal

---

## Architecture Philosophy

This skill exists because:

1. **Gherkin is a better spec than YAML** — scenarios are executable requirements
2. **BDD drives better code** — tests define behavior before implementation
3. **SpecFlow integration matters** — tests aren't bolted on, they're built in
4. **Users know their domain better than models** — Claude proposes, user decides
5. **Large scenario volumes need structure** — DRY, parameterization, organization matter

The skill is **Claude-driven** (reasoning, explaining, iterating) not **script-driven** (deterministic pattern matching).

---

## Next: Actual Implementation

See the `scripts/` directory for implementation details.

- Start with Phase 1: Gherkin parser + proposal generator
- Then Phase 2: Topology builder + DOT emitter
- Test with examples in `references/EXAMPLES/`

---

## Using This Skill

### Command Line (Direct Python)

```bash
# Phase 1: Analyze and propose
python scripts/main.py phase1 \
  --features task-management.feature \
  --output proposal.md

# Phase 2: Generate DOT
python scripts/main.py phase2 \
  --features task-management.feature \
  --approved-structure proposal_approved.json \
  --output task-management.dot
```

### In Claude Code (How You'll Use It)

```
You: "Analyze my task-management.feature file and propose 
      a SpecFlow step structure. I have 40 scenarios across 3 features."

Claude: [reads SKILL.md, understands context, runs Phase 1]
        "Here's my proposal: 4 step definition files with 
         these DRY consolidations. Accept, modify, or skip?"

You: "Looks good, proceed to Phase 2"

Claude: [runs Phase 2]
        "Here's your task-management.dot, ready for Attractor"
```

---

## Summary

This skill encodes:
- ✅ 5 versions of Attractor learnings (v3.3→v3.7)
- ✅ 8 architectural patterns + 14 error categories
- ✅ BDD-first thinking (scenarios as requirements)
- ✅ Claude's reasoning (proposes, explains, iterates)

**Result**: Convert BDD features → production code with integrated tests, 0 build errors, in 3.5 hours.


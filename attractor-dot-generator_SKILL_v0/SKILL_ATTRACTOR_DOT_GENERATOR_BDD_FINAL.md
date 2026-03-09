# Claude Code Skill: attractor-dot-generator

**Status**: Skill Design (Ready to Build)  
**Type**: Standalone Claude Code Skill  
**Language**: Python  
**Purpose**: Generate production-ready Attractor pipelines from BDD features and/or YAML specs

---

## Overview

This skill converts **BDD feature files** and/or **YAML system specifications** into **complete Attractor DOT pipelines**.

The pipeline, when run through Attractor, generates:
- ✅ Full-stack code (Domain → Application → Infrastructure → API → Blazor)
- ✅ SpecFlow integration tests implementing all BDD scenarios
- ✅ Production-ready, zero build errors (v3.7 pattern guardrails included)

---

## When to Use This Skill

Use when:
- "Generate an Attractor pipeline from my BDD features"
- "I have Gherkin scenarios that define system behavior"
- "Create a pipeline that implements these feature files"
- "I want to drive code generation from acceptance tests"
- User provides `.feature` files with scenarios
- User wants automated code + tests that satisfy the scenarios

---

## How It Works: Two-Phase Process

### Phase 1: Analyze & Propose (Fast Feedback)

**What the skill does**:
1. Parse input BDD features (Gherkin) and/or YAML specs
2. Analyze scenario patterns and structure
3. Extract domain entities, operations, relationships
4. Propose SpecFlow step definition structure
5. Generate **proposal document** for user review

**User sees**:
- How many SpecFlow step definition files to create
- Which scenarios/steps can be parameterized
- DRY consolidation opportunities
- Example step definitions (proposed)
- Rationale for the structure
- **Option to accept, modify, or reject**

**User decides**: "This looks good, proceed" OR "Let me tweak this" OR "Ignore proposal, just generate DOT"

### Phase 2: Generate DOT (Once Structure Approved)

**What the skill does**:
1. Take approved (or user-overridden) structure
2. Build Attractor DOT file
3. Inject BDD scenario requirements into pipeline stages
4. Encode v3.7 architectural patterns + error prevention
5. Emit validated DOT ready for Attractor

**User gets**:
- `timetracking.dot` ready to submit to Attractor
- When run, it will generate code + SpecFlow tests

---

## Input Formats

### Input 1: Gherkin BDD Features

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
    And completion notification is sent
  
  # ... more scenarios
```

### Input 2: YAML System Specification

```yaml
name: task-management
description: Task management system for planning

# Domain model (extracted from BDD scenarios)
entities:
  - Task
    properties:
      - Title: string
      - Description: string (optional)
      - DueDate: DateTime
      - Status: TaskStatus enum
      - CreatedBy: string (user)
    operations:
      - Create
      - Update
      - Complete
      - Archive
      - Delete
  
  - TaskList
    properties:
      - UserId: string
      - Tasks: Task[]
    operations:
      - ViewAll
      - FilterByDate
      - FilterByStatus

# Integration patterns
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

User provides BOTH `.feature` files and `.yaml` spec:
- Gherkin drives acceptance criteria (scenarios)
- YAML provides architectural structure (patterns, layers, config)
- Skill merges them (validates alignment, fills gaps)

---

## Phase 1 Output: Proposal Document

The skill generates a **proposal.md** document:

```markdown
# Task Management Pipeline - SpecFlow Structure Proposal

## Input Analysis

### BDD Features Provided
- task-management.feature (12 scenarios)
- calendar-planning.feature (18 scenarios)
- notifications.feature (8 scenarios)
**Total: 38 scenarios**

### Domain Model Extracted
**Entities**: Task, TaskList, Calendar, Notification
**Operations**: Create, Update, Complete, Archive (Task); ViewMonth, CreateDay (Calendar); Send (Notification)
**Relationships**: User → Tasks, Week → Days → Tasks

---

## Proposed SpecFlow Step Structure

### Option: One Step Definition File per Feature

```
features/
├── task-management.feature
│   └── TaskManagementSteps.cs
│       - [Given] user is authenticated
│       - [When] user creates task {title} with due date {date}
│       - [Then] task is saved in database
│       - [Then] task appears in user's task list
│       - [And] notification is sent
│
├── calendar-planning.feature
│   └── CalendarPlanningSteps.cs
│       - [Given] user is viewing {month}
│       - [When] user creates event on {date}
│       - [Then] event appears in calendar
│       - etc.
│
└── notifications.feature
    └── NotificationSteps.cs
        - [Given] notification service is configured
        - [When] event triggers notification
        - [Then] user receives notification
        - etc.
```

### Rationale
- **Clarity**: Each feature has one step file (easy to find/maintain)
- **Cohesion**: Steps are grouped by feature domain
- **DRY**: Shared steps (like [Given] user is authenticated) can be in CommonSteps.cs

### Shared Steps (DRY consolidation)

```csharp
// SharedSteps.cs
[Given("user is authenticated")]
public void UserIsAuthenticated() { ... }

[Given("user is authorized to {action}")]
public void UserIsAuthorized(string action) { ... }

[Then("operation completes successfully")]
public void OperationCompletesSuccessfully() { ... }
```

### Parameterization Opportunities

In task-management.feature, multiple scenarios create tasks with different data:
```gherkin
Scenario: Create task with title only
  When user creates task "Complete report"
  Then task is saved

Scenario: Create task with title and date
  When user creates task "Complete report" with due date "2025-03-15"
  Then task is saved

Scenario: Create task with all fields
  When user creates task "Complete report" with due date "2025-03-15" and priority "High"
  Then task is saved
```

**Proposal: Parameterized step**
```gherkin
# In feature file (proposed modification)
Scenario: Create task with minimal data
  When user creates task with:
    | Field    | Value            |
    | Title    | Complete report  |
  Then task is saved

Scenario: Create task with full data
  When user creates task with:
    | Field    | Value            |
    | Title    | Complete report  |
    | DueDate  | 2025-03-15      |
    | Priority | High            |
  Then task is saved

# In step file (one parameterized step)
[When("user creates task with:")]
public async Task UserCreatesTaskWith(Table table) {
    var taskData = table.Rows.ToDictionary(r => r["Field"], r => r["Value"]);
    // Single implementation handles all variations
}
```

### Estimated Output

**Step Definition Files**: 4
- TaskManagementSteps.cs (12 scenario methods + shared steps)
- CalendarPlanningSteps.cs (18 scenario methods)
- NotificationSteps.cs (8 scenario methods)
- SharedSteps.cs (common steps like authentication)

**Total Step Methods**: ~40
**Parameterized**: ~8 (reduce unique step implementations)
**Maintainability**: High (clear organization, DRY)

---

## Next Steps (You Decide)

### Option A: Accept This Structure
"Looks good, generate the DOT file with this step definition structure"

### Option B: Modify the Proposal
"I want to combine task-management + calendar-planning into one step file"
"Add support for [parametrized scenarios]"
"Use different naming convention"

### Option C: Ignore Proposal
"Skip the analysis, just generate the DOT with Option A"
"I'll review step structure after code is generated"

---

## What You'll Get in Phase 2

Once you approve (or override) this structure, the skill will:
1. Generate `task-management.dot` (complete pipeline)
2. Include SpecFlow stage prompts encoding the structure
3. When Attractor runs the pipeline, it generates:
   - Domain entities (Task, TaskList, Calendar, Notification)
   - Application CQRS (CreateTaskCommand, CompleteTaskCommand, etc.)
   - API controllers (TasksController, CalendarsController, etc.)
   - Blazor UI (task creation form, calendar view, etc.)
   - SpecFlow step definitions implementing all 38 scenarios
   - Integration tests that can run immediately

---

## Files & Sizing

**Input BDD Features**: 38 scenarios across 3 feature files
**Generated Step Definitions**: ~2,000 lines (with implementations)
**Generated Attractor DOT**: ~2,500 lines (56 stages)
**Expected Build Errors After Pipeline**: 0 (v3.7 guardrails applied)

**Timeline**: 
- Phase 1 (proposal): 5 minutes
- User review: 10-30 minutes
- Phase 2 (DOT generation): 2 minutes
- Attractor pipeline run: 2h45m
- **Total**: 3.5 hours (vs 3 weeks manual)
```

---

## Proposal Document Elements

The proposal always includes:

1. **Input Summary** (features count, scenarios, entities extracted)
2. **Proposed Structure** (how to organize step files)
3. **Rationale** (why this structure is good)
4. **DRY Opportunities** (shared steps, parameterization)
5. **Example Code** (sample step definitions)
6. **Sizing** (number of files, methods, lines of code expected)
7. **User Options** (accept, modify, or skip to Phase 2)

---

## Phase 2: DOT Generation

Once user approves structure (or chooses to proceed), skill:

1. **Parses** approved structure
2. **Builds** Attractor DOT with:
   - Standard phases (Domain, App, Infrastructure, API, Blazor)
   - SpecFlow testing phase with approved structure
   - All BDD scenarios embedded in stage prompts
   - v3.7 architectural patterns + error prevention guardrails
3. **Outputs** `timetracking.dot` (ready to submit to Attractor)

Example prompt injection into `specflow_tests` stage:

```dot
specflow_tests [
  prompt = "
  Create SpecFlow integration tests for Task Management.
  
  Implement these scenarios (from input BDD features):
  
  Feature: Task Management (12 scenarios)
  - Scenario: Create a task with title and due date
    Given user is authenticated
    When user creates task \"Complete report\" with due date \"2025-03-15\"
    Then task is saved in database
    And task appears in user's task list
    And notification is sent
  
  [... all 38 scenarios from input ...]
  
  Step Definition Files (from approved structure proposal):
  - TaskManagementSteps.cs (12 methods)
    [Given] user is authenticated → authenticate user
    [When] user creates task {title} with due date {date} → call POST /api/tasks
    [Then] task is saved in database → query database
    [And] task appears in user's task list → verify UI
    
  - CalendarPlanningSteps.cs (18 methods)
    [Given] user is viewing {month} → navigate to calendar view
    [When] user creates event on {date} → UI interaction
    [Then] event appears in calendar → verify rendering
    
  [... all step files ...]
  
  Wire each step to actual API endpoints and Blazor UI interactions.
  Use parameterized steps where appropriate.
  "
]
```

---

## Skill Implementation

```
attractor-dot-generator/
├── SKILL.md                        (this document)
├── scripts/
│   ├── generate.py                 (main orchestrator)
│   ├── phase1_analyzer.py          (analyze + propose)
│   │   ├── gherkin_parser.py       (parse .feature files)
│   │   ├── domain_extractor.py     (extract entities/ops from scenarios)
│   │   ├── proposal_generator.py   (structure proposal)
│   │   └── proposal_formatter.py   (markdown output)
│   └── phase2_generator.py         (generate DOT)
│       ├── yaml_parser.py          (parse spec)
│       ├── topology_builder.py     (phases → stages → edges)
│       ├── preamble_builder.py     (patterns + error prevention)
│       ├── bdd_injector.py         (embed scenarios in prompts)
│       ├── dot_emitter.py          (emit valid DOT)
│       └── validator.py            (validate with parser)
├── references/
│   ├── PATTERNS.md                 (8 patterns from v3.7)
│   ├── ERROR_TAXONOMY.md           (14 error categories)
│   └── GHERKIN_PARSING.md          (how Gherkin is analyzed)
└── tests/
    ├── test_gherkin_parser.py
    ├── test_proposal_generator.py
    └── test_dot_generation.py
```

---

## Usage Flow

### Step 1: User Provides Input
```
User: "I have a Gherkin feature file for Task Management"
Provides: task-management.feature (38 scenarios)
```

### Step 2: Skill Analyzes & Proposes
```bash
python scripts/generate.py \
  --features task-management.feature \
  --phase proposal \
  --output proposal.md
```

Returns: `proposal.md` with structure recommendations

### Step 3: User Reviews & Decides
User reads proposal, chooses:
- **Accept**: "Looks good"
- **Modify**: "Combine some files, add parameterization"
- **Skip**: "Just generate the DOT with Option A"

### Step 4: Skill Generates DOT
```bash
python scripts/generate.py \
  --features task-management.feature \
  --approved-structure proposal_approved.json \
  --phase generate \
  --output task-management.dot
```

Returns: `task-management.dot` (ready for Attractor)

### Step 5: User Submits to Attractor
```bash
attractor run task-management.dot
```

Attractor generates code + SpecFlow tests matching all 38 scenarios.

---

## Key Design Decisions

### Why Proposal First?
- **Fast feedback** (5 minutes, not 3 weeks)
- **User control** (approve structure before code generation)
- **Iteration happens early** (cheap to modify proposal than modify code)
- **Transparent** (user sees why we chose this structure)

### Why Each Scenario → One Step?
- **Direct**: No presumption about consolidation
- **Clear mapping**: Scenario → test method (obvious)
- **Iteratable**: User can refine in next run if needed

### Why Proposal Suggests DRY?
- **Analysis, not imposition**: We show consolidation opportunities
- **User decides**: They can accept or reject the suggestions
- **Optionality**: Proposal is recommendation, not requirement

### Why BDD Drives the Pipeline?
- **Acceptance-first**: Scenarios define what to build
- **Integration tests included**: Not bolted on later
- **Requirements as executable tests**: Always current, always passing

---

## Success Criteria

✅ **Phase 1 (Proposal)**
- Parses Gherkin correctly
- Extracts domain entities accurately
- Proposes reasonable step structure
- User finds proposal useful for decision-making

✅ **Phase 2 (DOT Generation)**
- Generated DOT is syntactically valid
- BDD scenarios properly injected into pipeline prompts
- v3.7 patterns and guardrails included
- When Attractor runs, generates SpecFlow tests matching scenarios

✅ **Overall**
- User can go from `.feature` files to running integration tests in 3.5 hours
- Generated code has 0 build errors (v3.7 quality)
- Tests implement all scenarios (100% scenario coverage)

---

## Next Steps

1. **User confirms** this approach ✓ (you're reviewing now)
2. **Build Phase 1** (Gherkin parser + proposal generator, 3-4 days)
3. **Build Phase 2** (DOT generator with BDD injection, 3-4 days)
4. **Test with real feature files** (validate proposal quality)
5. **Package as Claude Code skill**

Ready to build? 🚀


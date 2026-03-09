"""Tests for proposal_generator.py."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts.models import Entity, Feature, Scenario, Step
from scripts.phase1_analyzer.proposal_generator import generate_proposal
from scripts.phase1_analyzer.proposal_formatter import format_proposal


def _make_feature(name: str, scenario_steps: list[list[tuple[str, str]]]) -> Feature:
    scenarios = []
    for i, steps_data in enumerate(scenario_steps):
        steps = [Step(keyword=kw, text=txt) for kw, txt in steps_data]
        scenarios.append(Scenario(name=f"Scenario {i+1}", steps=steps))
    return Feature(name=name, scenarios=scenarios)


def test_one_step_file_per_feature():
    f1 = _make_feature("Task Management", [
        [("Given", "user is authenticated"), ("When", 'user creates task "X"')],
    ])
    f2 = _make_feature("Calendar", [
        [("Given", "user is authenticated"), ("When", "user views calendar")],
    ])
    entities = [Entity(name="Task", operations=["Create"])]
    proposal = generate_proposal([f1, f2], entities)
    assert len(proposal.step_files) == 2
    assert proposal.step_files[0].classname == "TaskManagementSteps"
    assert proposal.step_files[1].classname == "CalendarSteps"


def test_shared_steps_detected():
    f1 = _make_feature("Feature A", [
        [("Given", "user is authenticated"), ("When", "user does A")],
    ])
    f2 = _make_feature("Feature B", [
        [("Given", "user is authenticated"), ("When", "user does B")],
    ])
    proposal = generate_proposal([f1, f2], [])
    shared_patterns = [sd.pattern for sd in proposal.shared_steps]
    assert any("authenticated" in p for p in shared_patterns)


def test_deduplicate_within_feature():
    f = _make_feature("Tasks", [
        [("Given", "user is authenticated"), ("When", 'creates task "A"')],
        [("Given", "user is authenticated"), ("When", 'creates task "B"')],
    ])
    proposal = generate_proposal([f], [])
    sf = proposal.step_files[0]
    patterns = [d.pattern for d in sf.definitions]
    # "user is authenticated" should appear only once
    auth_count = sum(1 for p in patterns if "authenticated" in p)
    assert auth_count == 1


def test_parameterization_opportunities():
    f = _make_feature("Tasks", [
        [("When", 'user creates task "A" with due date "2025-01-01"')],
        [("When", 'user creates task "B" with due date "2025-02-01"')],
        [("When", 'user creates task "C" with due date "2025-03-01"')],
    ])
    proposal = generate_proposal([f], [])
    assert len(proposal.parameterization_opportunities) > 0


def test_format_proposal_produces_markdown():
    f = _make_feature("Task Management", [
        [("Given", "user is authenticated"), ("When", 'user creates task "X"')],
    ])
    entities = [Entity(name="Task", operations=["Create"], properties=["Title"])]
    proposal = generate_proposal([f], entities)
    markdown = format_proposal(proposal)
    assert "# Task Management" in markdown
    assert "## Input Analysis" in markdown
    assert "## Proposed SpecFlow Step Structure" in markdown
    assert "Task" in markdown
    assert "## Next Steps" in markdown


def test_empty_features():
    proposal = generate_proposal([], [])
    assert len(proposal.step_files) == 0
    markdown = format_proposal(proposal)
    assert "Proposal" in markdown

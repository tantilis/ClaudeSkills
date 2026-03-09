"""Tests for domain_extractor.py."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts.models import Feature, Scenario, Step
from scripts.phase1_analyzer.domain_extractor import extract_entities


def _make_feature(steps_text: list[tuple[str, str]]) -> Feature:
    """Helper to create a Feature from step keyword/text pairs."""
    steps = [Step(keyword=kw, text=txt) for kw, txt in steps_text]
    return Feature(
        name="Test",
        scenarios=[Scenario(name="Test Scenario", steps=steps)],
    )


def test_extract_create_entity():
    feature = _make_feature([
        ("When", 'user creates task "Complete report" with due date "2025-03-15"'),
    ])
    entities = extract_entities([feature])
    names = [e.name for e in entities]
    assert "Task" in names
    task = next(e for e in entities if e.name == "Task")
    assert "Create" in task.operations


def test_extract_multiple_operations():
    feature = _make_feature([
        ("When", 'user creates task "Test"'),
        ("When", 'user updates task "Test"'),
        ("When", 'user deletes task "Test"'),
    ])
    entities = extract_entities([feature])
    task = next(e for e in entities if e.name == "Task")
    assert "Create" in task.operations
    assert "Update" in task.operations
    assert "Delete" in task.operations


def test_extract_properties_from_with():
    feature = _make_feature([
        ("When", 'user creates task "Report" with due date "2025-03-15"'),
    ])
    entities = extract_entities([feature])
    task = next(e for e in entities if e.name == "Task")
    assert "DueDate" in task.properties


def test_extract_status_change():
    feature = _make_feature([
        ("Then", "task status changes to completed"),
    ])
    entities = extract_entities([feature])
    task = next(e for e in entities if e.name == "Task")
    assert "Status" in task.properties


def test_extract_from_multiple_features():
    f1 = _make_feature([("When", 'user creates task "A"')])
    f2 = _make_feature([("When", 'user views calendar')])
    f1.name = "Tasks"
    f2.name = "Calendar"
    entities = extract_entities([f1, f2])
    names = [e.name for e in entities]
    assert "Task" in names
    assert "Calendar" in names


def test_extract_empty_features():
    entities = extract_entities([])
    assert entities == []


def test_extract_view_operation():
    feature = _make_feature([
        ("When", "user views their task list"),
    ])
    entities = extract_entities([feature])
    # Should extract Task or TaskList with View operation
    ops = []
    for e in entities:
        ops.extend(e.operations)
    assert "View" in ops

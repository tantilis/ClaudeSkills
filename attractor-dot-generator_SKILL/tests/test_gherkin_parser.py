"""Tests for gherkin_parser.py."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts.phase1_analyzer.gherkin_parser import parse_feature, _parse_text


FIXTURES = Path(__file__).parent / "fixtures"


def test_parse_example_feature():
    feature = parse_feature(FIXTURES / "example.feature")
    assert feature.name == "Task Management"
    assert "@task-management" in feature.tags
    assert len(feature.scenarios) == 9  # 8 scenarios + 1 outline


def test_parse_scenario_names():
    feature = parse_feature(FIXTURES / "example.feature")
    names = [s.name for s in feature.scenarios]
    assert "Create a task with title and due date" in names
    assert "Complete a task" in names
    assert "Delete a task" in names


def test_parse_steps():
    feature = parse_feature(FIXTURES / "example.feature")
    # First scenario: Create a task with title and due date
    create_scenario = feature.scenarios[0]
    assert len(create_scenario.steps) == 4
    assert create_scenario.steps[0].keyword == "Given"
    assert create_scenario.steps[0].text == "user is authenticated"
    assert create_scenario.steps[1].keyword == "When"
    assert '"Complete report"' in create_scenario.steps[1].text


def test_parse_tags():
    feature = parse_feature(FIXTURES / "example.feature")
    create_scenario = feature.scenarios[0]
    assert "@smoke" in create_scenario.tags


def test_parse_scenario_outline():
    feature = parse_feature(FIXTURES / "example.feature")
    outlines = [s for s in feature.scenarios if s.is_outline]
    assert len(outlines) == 1
    outline = outlines[0]
    assert outline.name == "Create task with different priorities"
    assert outline.examples_table is not None
    assert len(outline.examples_table) == 3
    assert outline.examples_table[0]["title"] == "High priority"


def test_parse_feature_description():
    feature = parse_feature(FIXTURES / "example.feature")
    assert "manage their daily planning" in feature.description


def test_parse_simple_feature():
    text = """Feature: Login
  Scenario: Successful login
    Given user is on login page
    When user enters valid credentials
    Then user is redirected to dashboard
"""
    feature = _parse_text(text)
    assert feature.name == "Login"
    assert len(feature.scenarios) == 1
    assert len(feature.scenarios[0].steps) == 3


def test_parse_table_data():
    text = """Feature: Table test
  Scenario: Step with table
    Given the following users:
      | name  | role  |
      | Alice | admin |
      | Bob   | user  |
"""
    feature = _parse_text(text)
    step = feature.scenarios[0].steps[0]
    assert step.table is not None
    assert len(step.table) == 2
    assert step.table[0]["name"] == "Alice"
    assert step.table[1]["role"] == "user"


def test_parse_empty_feature():
    text = "Feature: Empty\n"
    feature = _parse_text(text)
    assert feature.name == "Empty"
    assert len(feature.scenarios) == 0


def test_parse_comments_ignored():
    text = """Feature: Comments
  # This is a comment
  Scenario: Test
    Given something
    # Another comment
    Then result
"""
    feature = _parse_text(text)
    assert len(feature.scenarios) == 1
    assert len(feature.scenarios[0].steps) == 2

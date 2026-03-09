"""Tests for dot_emitter.py."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts.models import Edge, Node
from scripts.phase2_generator.dot_emitter import emit_dot


def test_basic_structure():
    nodes = [
        Node(id="start", shape="Mdiamond", label="Start"),
        Node(id="exit", shape="Msquare", label="Exit"),
        Node(id="step_a", shape="box", label="Step A", attrs={"prompt": "Do step A"}),
    ]
    edges = [
        Edge(from_id="start", to_id="step_a"),
        Edge(from_id="step_a", to_id="exit"),
    ]
    dot = emit_dot("test_graph", nodes, edges)

    assert "digraph test_graph {" in dot
    assert "strict digraph" not in dot


def test_no_strict_digraph():
    dot = emit_dot("g", [], [])
    assert "strict" not in dot
    assert "digraph g {" in dot


def test_start_exit_shapes():
    nodes = [
        Node(id="start", shape="Mdiamond", label="Start"),
        Node(id="exit", shape="Msquare", label="Exit"),
    ]
    dot = emit_dot("g", nodes, [])
    assert "shape = Mdiamond" in dot
    assert "shape = Msquare" in dot


def test_goal_gates():
    dot = emit_dot(
        "g", [], [],
        goal_gates=["phase_0_gate", "build_gate"],
    )
    assert 'goal_gates = "phase_0_gate,build_gate"' in dot


def test_preamble_included():
    dot = emit_dot("g", [], [], preamble="CRITICAL: Do not break things")
    assert "CRITICAL: Do not break things" in dot
    assert 'preamble = "' in dot


def test_default_timeout():
    dot = emit_dot("g", [], [], default_timeout="3000000")
    assert 'timeout = "3000000"' in dot


def test_edge_default_weight():
    dot = emit_dot("g", [], [])
    assert "edge [weight = 0]" in dot


def test_edge_with_weight():
    edges = [
        Edge(from_id="a", to_id="b", attrs={"label": "pass", "weight": "1"}),
    ]
    nodes = [
        Node(id="a", shape="diamond", label="Gate"),
        Node(id="b", shape="box", label="Next"),
    ]
    dot = emit_dot("g", nodes, edges)
    assert 'label = "pass"' in dot
    assert "weight = 1" in dot


def test_edge_with_condition():
    edges = [
        Edge(from_id="fix", to_id="verify", attrs={"condition": "outcome.status === 'success'"}),
    ]
    nodes = [
        Node(id="fix", shape="box", label="Fix"),
        Node(id="verify", shape="box", label="Verify"),
    ]
    dot = emit_dot("g", nodes, edges)
    assert "outcome.status === 'success'" in dot


def test_multiline_prompt():
    nodes = [
        Node(id="step", shape="box", label="Step", attrs={
            "prompt": "Line 1\nLine 2\nLine 3"
        }),
    ]
    dot = emit_dot("g", nodes, [])
    # Should contain actual newlines, not \n
    assert "Line 1\nLine 2\nLine 3" in dot


def test_inner_quotes_sanitized():
    nodes = [
        Node(id="step", shape="box", label='Say "hello"', attrs={
            "prompt": 'Use "quotes" carefully'
        }),
    ]
    dot = emit_dot("g", nodes, [])
    # Inner quotes should be replaced with single quotes
    assert "Say 'hello'" in dot
    assert "Use 'quotes' carefully" in dot
    # Should not have unescaped inner double quotes
    # (except the wrapping ones)


def test_node_attributes():
    nodes = [
        Node(id="review", shape="diamond", label="Review", attrs={
            "type": "approval",
            "condition": "outcome.x.status === 'success'",
            "maxNodeVisits": "3",
        }),
    ]
    dot = emit_dot("g", nodes, [])
    assert 'type = "approval"' in dot
    assert "outcome.x.status" in dot
    assert 'maxNodeVisits = "3"' in dot


def test_full_pipeline_output():
    """Integration test: generate a small but complete pipeline."""
    nodes = [
        Node(id="start", shape="Mdiamond", label="Start"),
        Node(id="exit", shape="Msquare", label="Exit"),
        Node(id="step_a", shape="box", label="Phase 0:\nStep A", attrs={
            "prompt": "Do step A\nOutput: DONE"
        }),
        Node(id="phase_0_gate", shape="diamond", label="Phase 0:\nCheck OK?", attrs={
            "condition": "outcome.step_a.status === 'success'"
        }),
    ]
    edges = [
        Edge(from_id="start", to_id="step_a"),
        Edge(from_id="step_a", to_id="phase_0_gate"),
        Edge(from_id="phase_0_gate", to_id="exit", attrs={"label": "pass", "weight": "1"}),
        Edge(from_id="phase_0_gate", to_id="step_a", attrs={"label": "fail"}),
    ]
    dot = emit_dot(
        "test_pipeline",
        nodes,
        edges,
        graph_attrs={"label": "Test Pipeline"},
        preamble="Test preamble",
        goal_gates=["phase_0_gate"],
    )

    assert "digraph test_pipeline {" in dot
    assert "strict" not in dot
    assert 'goal_gates = "phase_0_gate"' in dot
    assert "shape = Mdiamond" in dot
    assert "shape = Msquare" in dot
    assert "Phase 0:" in dot
    assert 'label = "pass"' in dot
    assert "weight = 1" in dot
    assert 'label = "fail"' in dot
    assert dot.strip().endswith("}")

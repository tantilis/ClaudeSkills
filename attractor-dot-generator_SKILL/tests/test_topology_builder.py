"""Tests for topology_builder.py."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts.models import BuildConfig, Phase, Spec, Stage
from scripts.phase2_generator.topology_builder import build_topology


def _make_spec(phases: list[Phase], build_config: BuildConfig | None = None) -> Spec:
    return Spec(
        name="test",
        description="Test spec",
        phases=phases,
        build_config=build_config,
    )


def test_start_and_exit_nodes():
    spec = _make_spec([])
    nodes, edges = build_topology(spec)
    ids = [n.id for n in nodes]
    assert "start" in ids
    assert "exit" in ids
    shapes = {n.id: n.shape for n in nodes}
    assert shapes["start"] == "Mdiamond"
    assert shapes["exit"] == "Msquare"


def test_single_phase_topology():
    spec = _make_spec([
        Phase(number=0, name="Setup", stages=[
            Stage(id="step_a", label="Step A"),
            Stage(id="step_b", label="Step B"),
        ]),
    ])
    nodes, edges = build_topology(spec)

    node_ids = {n.id for n in nodes}
    assert "step_a" in node_ids
    assert "step_b" in node_ids
    assert "phase_0_gate" in node_ids

    # Verify edge: start -> step_a
    edge_pairs = [(e.from_id, e.to_id) for e in edges]
    assert ("start", "step_a") in edge_pairs

    # step_a -> step_b
    assert ("step_a", "step_b") in edge_pairs

    # step_b -> phase_0_gate
    assert ("step_b", "phase_0_gate") in edge_pairs

    # Gate pass -> build_verify (since only one phase)
    pass_edges = [(e.from_id, e.to_id) for e in edges if e.attrs.get("label") == "pass"]
    assert ("phase_0_gate", "build_verify") in pass_edges

    # Gate fail -> step_a
    fail_edges = [(e.from_id, e.to_id) for e in edges if e.attrs.get("label") == "fail"]
    assert ("phase_0_gate", "step_a") in fail_edges


def test_multi_phase_topology():
    spec = _make_spec([
        Phase(number=0, name="Phase 0", stages=[
            Stage(id="a", label="A"),
        ]),
        Phase(number=1, name="Phase 1", stages=[
            Stage(id="b", label="B"),
        ]),
    ])
    nodes, edges = build_topology(spec)

    # Phase 0 gate pass → first stage of phase 1
    pass_edges = {(e.from_id, e.to_id): e for e in edges if e.attrs.get("label") == "pass"}
    assert ("phase_0_gate", "b") in pass_edges

    # Phase 1 gate pass → build_verify
    assert ("phase_1_gate", "build_verify") in pass_edges


def test_gate_condition_format():
    spec = _make_spec([
        Phase(number=0, name="P0", stages=[
            Stage(id="x", label="X"),
            Stage(id="y", label="Y"),
        ]),
    ])
    nodes, _ = build_topology(spec)
    gate = next(n for n in nodes if n.id == "phase_0_gate")
    assert gate.attrs["condition"] == (
        "outcome.x.status === 'success' AND outcome.y.status === 'success'"
    )


def test_build_section_present():
    spec = _make_spec([
        Phase(number=0, name="P0", stages=[Stage(id="s", label="S")]),
    ])
    nodes, edges = build_topology(spec)
    node_ids = {n.id for n in nodes}
    assert "build_verify" in node_ids
    assert "build_gate" in node_ids
    assert "build_fix" in node_ids
    assert "code_review" in node_ids
    assert "performance" in node_ids
    assert "deployment_docs" in node_ids

    edge_pairs = [(e.from_id, e.to_id) for e in edges]
    assert ("build_verify", "build_gate") in edge_pairs
    assert ("performance", "deployment_docs") in edge_pairs
    assert ("deployment_docs", "exit") in edge_pairs


def test_build_fix_edges():
    spec = _make_spec([
        Phase(number=0, name="P0", stages=[Stage(id="s", label="S")]),
    ])
    _, edges = build_topology(spec)

    # build_fix -> build_verify (on success)
    fix_to_verify = [e for e in edges if e.from_id == "build_fix" and e.to_id == "build_verify"]
    assert len(fix_to_verify) == 1
    assert fix_to_verify[0].attrs.get("condition") == "outcome.status === 'success'"

    # build_fix -> exit (on failure)
    fix_to_exit = [e for e in edges if e.from_id == "build_fix" and e.to_id == "exit"]
    assert len(fix_to_exit) == 1
    assert fix_to_exit[0].attrs.get("condition") == "outcome.status === 'failure'"


def test_pass_edges_have_weight_1():
    spec = _make_spec([
        Phase(number=0, name="P0", stages=[Stage(id="s", label="S")]),
    ])
    _, edges = build_topology(spec)
    pass_edges = [e for e in edges if e.attrs.get("label") == "pass"]
    for e in pass_edges:
        assert e.attrs.get("weight") == "1", f"Pass edge {e.from_id}->{e.to_id} missing weight=1"


def test_code_review_edges():
    spec = _make_spec([
        Phase(number=0, name="P0", stages=[Stage(id="s", label="S")]),
    ])
    _, edges = build_topology(spec)

    approved = [e for e in edges if e.from_id == "code_review" and e.attrs.get("label") == "APPROVED"]
    assert len(approved) == 1
    assert approved[0].to_id == "performance"

    changes = [e for e in edges if e.from_id == "code_review" and e.attrs.get("label") == "REQUEST_CHANGES"]
    assert len(changes) == 1


def test_custom_review_retry_target():
    spec = _make_spec(
        phases=[
            Phase(number=0, name="P0", stages=[Stage(id="alpha", label="Alpha")]),
            Phase(number=1, name="P1", stages=[Stage(id="beta", label="Beta")]),
        ],
        build_config=BuildConfig(review_retry_target="beta"),
    )
    _, edges = build_topology(spec)

    changes = [e for e in edges if e.from_id == "code_review" and e.attrs.get("label") == "REQUEST_CHANGES"]
    assert changes[0].to_id == "beta"


def test_build_fix_max_visits():
    spec = _make_spec(
        phases=[Phase(number=0, name="P0", stages=[Stage(id="s", label="S")])],
        build_config=BuildConfig(build_fix_max_visits=5),
    )
    nodes, _ = build_topology(spec)
    fix = next(n for n in nodes if n.id == "build_fix")
    assert fix.attrs["maxNodeVisits"] == "5"

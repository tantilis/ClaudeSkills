"""Emit valid DOT text from nodes and edges."""

from __future__ import annotations

from scripts.models import Edge, Node


def emit_dot(
    graph_id: str,
    nodes: list[Node],
    edges: list[Edge],
    graph_attrs: dict[str, str] | None = None,
    preamble: str = "",
    default_timeout: str = "2400000",
    goal_gates: list[str] | None = None,
) -> str:
    """Emit a complete DOT digraph string.

    Output matches v3.7 conventions:
    - digraph only (never strict digraph)
    - Actual newlines in strings (not \\n)
    - Inner double quotes replaced with single quotes
    - Pass edges have weight = 1
    """
    lines: list[str] = []
    _w = lines.append

    _w(f"digraph {graph_id} {{")
    _w("")

    # Graph attributes
    ga = graph_attrs or {}
    label = ga.get("label", graph_id)
    gates = ",".join(goal_gates) if goal_gates else ""

    _w("    graph [")
    _w(f'        label = "{_sanitize(label)}",')
    if gates:
        _w(f'        goal_gates = "{gates}",')
    if preamble:
        _w(f'        preamble = "')
        # Write preamble with actual newlines (already sanitized)
        for pline in preamble.splitlines():
            _w(f"{pline}")
        _w('"')
    _w("    ]")
    _w(f'    node [timeout = "{default_timeout}"]')
    _w("    edge [weight = 0]")
    _w("")

    # Separate nodes by type for ordering
    start_nodes = [n for n in nodes if n.shape == "Mdiamond"]
    exit_nodes = [n for n in nodes if n.shape == "Msquare"]
    stage_nodes = [n for n in nodes if n.shape not in ("Mdiamond", "Msquare")]

    # Start/exit
    for n in start_nodes:
        _w(f'    {n.id} [shape = {n.shape}, label = "{_sanitize(n.label)}"]')
    for n in exit_nodes:
        _w(f'    {n.id}  [shape = {n.shape},  label = "{_sanitize(n.label)}"]')
    _w("")

    # Stage nodes (box and diamond)
    _w("    // ═══════════════════════════════════════════════════")
    _w("    // NODES")
    _w("    // ═══════════════════════════════════════════════════")
    _w("")

    for n in stage_nodes:
        _emit_node(lines, n)

    # Edges
    _w("")
    _w("    // ═══════════════════════════════════════════════════")
    _w("    // EDGES (Workflow Routing)")
    _w("    // ═══════════════════════════════════════════════════")
    _w("")

    for e in edges:
        _emit_edge(lines, e)

    _w("}")
    return "\n".join(lines) + "\n"


def _emit_node(lines: list[str], node: Node) -> None:
    """Emit a single node definition."""
    attrs = [f"shape = {node.shape}"]
    attrs.append(f'label = "{_sanitize(node.label)}"')

    for key in ("type", "condition", "maxNodeVisits", "timeout"):
        if key in node.attrs:
            attrs.append(f'{key} = "{_sanitize(node.attrs[key])}"')

    if "prompt" in node.attrs:
        prompt = node.attrs["prompt"]
        # Multi-line prompt with actual newlines
        attrs.append(f'prompt = "{_sanitize(prompt)}"')

    lines.append(f"    {node.id} [")
    for i, attr in enumerate(attrs):
        comma = "," if i < len(attrs) - 1 else ""
        lines.append(f"        {attr}{comma}")
    lines.append("    ]")
    lines.append("")


def _emit_edge(lines: list[str], edge: Edge) -> None:
    """Emit a single edge."""
    parts = [f"    {edge.from_id} -> {edge.to_id}"]
    if edge.attrs:
        attr_strs = []
        for k, v in edge.attrs.items():
            attr_strs.append(f'{k} = "{v}"' if k != "weight" else f"{k} = {v}")
        parts[0] += "     [" + ", ".join(attr_strs) + "]"
    lines.append(parts[0])


def _sanitize(text: str) -> str:
    """Sanitize text for DOT strings — replace inner quotes with single quotes."""
    return text.replace('"', "'")

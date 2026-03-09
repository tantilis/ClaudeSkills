"""Format a Proposal as markdown."""

from __future__ import annotations

from scripts.models import Proposal


def format_proposal(proposal: Proposal) -> str:
    """Generate a markdown proposal document."""
    lines: list[str] = []
    _w = lines.append

    # Title
    feature_names = [f.name for f in proposal.features]
    title = " + ".join(feature_names) if feature_names else "Pipeline"
    _w(f"# {title} — SpecFlow Structure Proposal\n")

    # Input Analysis
    _w("## Input Analysis\n")
    _w("### BDD Features Provided\n")
    total_scenarios = 0
    for feature in proposal.features:
        count = len(feature.scenarios)
        total_scenarios += count
        _w(f"- **{feature.name}** ({count} scenarios)")
    _w(f"\n**Total: {total_scenarios} scenarios**\n")

    # Entities
    if proposal.entities:
        _w("### Domain Model Extracted\n")
        entity_names = ", ".join(e.name for e in proposal.entities)
        _w(f"**Entities**: {entity_names}\n")
        for entity in proposal.entities:
            ops = ", ".join(entity.operations) if entity.operations else "—"
            props = ", ".join(entity.properties) if entity.properties else "—"
            _w(f"- **{entity.name}**: Operations: {ops} | Properties: {props}")
        _w("")

    # Proposed Structure
    _w("---\n")
    _w("## Proposed SpecFlow Step Structure\n")
    _w("### One Step Definition File per Feature\n")
    _w("```")
    for sf in proposal.step_files:
        _w(f"{sf.filename} ({sf.classname})")
        for d in sf.definitions:
            _w(f"  - [{d.feature_name}] {d.pattern}")
    _w("```\n")

    # Rationale
    _w("### Rationale\n")
    _w("- **Clarity**: Each feature has one step file (easy to find/maintain)")
    _w("- **Cohesion**: Steps are grouped by feature domain")
    _w("- **DRY**: Shared steps can be extracted to SharedSteps.cs\n")

    # Shared Steps
    if proposal.shared_steps:
        _w("### Shared Steps (DRY Consolidation)\n")
        _w("These steps appear across multiple features and should be in `SharedSteps.cs`:\n")
        _w("```csharp")
        _w("// SharedSteps.cs")
        for sd in proposal.shared_steps:
            _w(f'[Given("{sd.pattern}")]')
            _w(f"public void {sd.method_name}() {{ /* shared */ }}")
            _w("")
        _w("```\n")

    # Parameterization
    if proposal.parameterization_opportunities:
        _w("### Parameterization Opportunities\n")
        for opp in proposal.parameterization_opportunities:
            _w(f"- {opp}")
        _w("")

    # Sizing
    _w("---\n")
    _w("## Estimated Output\n")
    total_methods = sum(len(sf.definitions) for sf in proposal.step_files)
    _w(f"**Step Definition Files**: {len(proposal.step_files)}")
    if proposal.shared_steps:
        _w(f"  + SharedSteps.cs ({len(proposal.shared_steps)} shared methods)")
    _w(f"**Total Step Methods**: ~{total_methods}")
    if proposal.parameterization_opportunities:
        _w(f"**Parameterizable**: ~{len(proposal.parameterization_opportunities)}")
    _w("")

    # Next Steps
    _w("---\n")
    _w("## Next Steps (You Decide)\n")
    _w("### Option A: Accept This Structure")
    _w('"Looks good, generate the DOT file with this step definition structure"\n')
    _w("### Option B: Modify the Proposal")
    _w('"I want to combine some step files" / "Use different naming" / etc.\n')
    _w("### Option C: Skip Proposal")
    _w('"Just generate the DOT with the default structure"\n')

    return "\n".join(lines)

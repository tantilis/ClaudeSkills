"""Parse YAML spec into Spec dataclass."""

from __future__ import annotations

from pathlib import Path

import yaml

from scripts.models import BuildConfig, Phase, Spec, Stage, sanitize_id


def parse_spec(yaml_path: str | Path) -> Spec:
    """Parse a YAML specification file into a Spec object."""
    data = yaml.safe_load(Path(yaml_path).read_text(encoding="utf-8"))

    name = data["name"]
    description = data.get("description", "")
    model = data.get("model", "claude-opus-4")
    timeout = str(data.get("timeout", "2400000"))
    patterns = data.get("patterns", [])
    preamble_extra = data.get("preamble_extra", "")

    phases = []
    for i, phase_data in enumerate(data.get("phases", [])):
        stages = []
        for stage_data in phase_data.get("stages", []):
            sid = stage_data.get("id") or sanitize_id(stage_data["label"])
            stages.append(Stage(
                id=sid,
                label=stage_data["label"],
                prompt=stage_data.get("prompt", ""),
                timeout=stage_data.get("timeout"),
                max_retries=stage_data.get("max_retries"),
            ))
        phases.append(Phase(
            number=i,
            name=phase_data["name"],
            stages=stages,
            gate_label=phase_data.get("gate_label"),
        ))

    build_config = None
    if "build_config" in data:
        bc = data["build_config"]
        build_config = BuildConfig(
            review_retry_target=bc.get("review_retry_target"),
            build_fix_max_visits=bc.get("build_fix_max_visits", 3),
        )

    return Spec(
        name=name,
        description=description,
        model=model,
        timeout=timeout,
        phases=phases,
        patterns=patterns,
        build_config=build_config,
        preamble_extra=preamble_extra,
    )

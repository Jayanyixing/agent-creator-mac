#!/usr/bin/env python3
"""Check signed world-axis distances between measured faces of scene-probe bounds."""
import argparse
import json
import math
from pathlib import Path
import sys


def number(value, label):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError(f"{label} must be a finite number")
    return value


def evaluate(report, spec):
    if report.get("schema") != "blender-workbench.scene-probe.v1" or report.get("status") != "complete":
        raise ValueError("Expected a complete Workbench scene-probe.v1 report")
    if set(spec) - {"checks", "mm_per_unit"}:
        raise ValueError("Unknown top-level keys in specification")
    units = report["units"]
    if units["system"] not in ("METRIC", "IMPERIAL", "NONE"):
        raise ValueError("Unsupported scene unit system")
    scene_mm = None if units["system"] == "NONE" else number(units["scale_length"], "scale_length") * 1000
    factor = number(spec.get("mm_per_unit", scene_mm), "mm_per_unit")
    if factor <= 0 or (scene_mm is not None and not math.isclose(factor, scene_mm, rel_tol=1e-6)):
        raise ValueError("Missing or conflicting scene scale. Confirm units before comparing dimensions.")
    objects = {obj["name"]: obj for obj in report["objects"]}
    if len(objects) != len(report["objects"]):
        raise ValueError("Ambiguous object names")
    warnings = set()
    if report["instances"]["count"]:
        warnings.add("Instances are outside the per-object audit")

    def position(endpoint, axis):
        if not isinstance(endpoint, list) or len(endpoint) != 2 or endpoint[1] not in ("min", "max"):
            raise ValueError("Each endpoint requires [object, min|max]")
        name, side = endpoint
        if name not in objects:
            raise ValueError(f"Missing object {name}")
        obj = objects[name]
        geo = obj["geometry"]
        if geo["status"] != "audited" or geo["space"] != "world" or not geo["vertices"]:
            raise ValueError(f"No measured world bounds for {name}")
        if obj.get("render_geometry_may_differ"):
            warnings.add(f"{name} has different render/viewport settings")
        return number(geo["bounds_" + side][axis], name)

    if not isinstance(spec["checks"], list) or not spec["checks"]:
        raise ValueError("No checks supplied")
    rows, gates, names = [], [], set()
    for item in spec["checks"]:
        keys = {"name", "from", "to", "axis", "source", "basis", "target_mm", "tolerance_mm"}
        if set(item) - keys:
            raise ValueError("Unknown measurement field")
        name, basis, source = item["name"], item["basis"], item["source"]
        if not name.strip() or name in names or not source.strip():
            raise ValueError("Use unique names and a source for each measurement")
        names.add(name)
        if item["axis"] not in ("X", "Y", "Z") or basis not in ("known", "inferred"):
            raise ValueError(f"Invalid axis or basis for {name}")
        index = "XYZ".index(item["axis"])
        measured = (position(item["to"], index) - position(item["from"], index)) * factor
        target = number(item["target_mm"], name)
        delta = measured - target
        passed = None
        if basis == "known":
            tolerance = number(item["tolerance_mm"], name)
            if tolerance < 0:
                raise ValueError("Negative tolerance")
            passed = abs(delta) <= tolerance
            gates.append(passed)
        elif "tolerance_mm" in item:
            raise ValueError("Inferred dimensions are observations, omit tolerance_mm")
        rows.append({**item, "measured_mm": measured, "delta_mm": delta, "pass": passed})
    return {"ok": True, "pass": all(gates) if gates else None, "checked": len(gates),
            "run_id": report["run_id"], "source_blend": report["source_blend"],
            "mm_per_unit": factor, "warnings": sorted(warnings), "measurements": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("spec", type=Path)
    args = parser.parse_args()
    try:
        result = evaluate(json.loads(args.report.read_text()), json.loads(args.spec.read_text()))
        print(json.dumps(result, ensure_ascii=False, allow_nan=False, indent=2))
    except (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError, OverflowError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}), file=sys.stderr)
        return 2
    return 0 if result["pass"] is True else 3


if __name__ == "__main__":
    raise SystemExit(main())

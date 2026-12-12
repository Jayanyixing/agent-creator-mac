#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["mcp-for-blender==2.5.2"]
# ///
"""Check or explicitly install the matching macOS live bridge, preserving port 9877."""
import argparse
from importlib import metadata
import json
import os
from pathlib import Path
import re
import shutil
import tempfile

PORT = 9877


def version(source, name="ADDON_PROTOCOL_VERSION"):
    match = re.search(rf"^{name}\s*=\s*(\d+)\s*$", source, re.MULTILINE)
    if not match:
        raise ValueError(f"Missing {name}. Refusing to modify an unknown add-on.")
    return int(match[1])


def bundle():
    dist = metadata.distribution("mcp-for-blender")
    root = Path(dist.locate_file("blender_mcp"))
    expected = version((root / "addon_manager.py").read_text(), "EXPECTED_ADDON_PROTOCOL_VERSION")
    source = (root / "bundled/addon.py").read_text()
    if version(source) != expected:
        raise ValueError("Mismatched server and add-on in Python package")
    for pattern in ("port=9876", "default=9876"):
        if source.count(pattern) != 1:
            raise ValueError("Unexpected port defaults. Inspect the package before upgrading.")
        source = source.replace(pattern, pattern.replace("9876", str(PORT)))
    compile(source, "blender_mcp.py", "exec")
    return dist.version, source


def sync(path, source, apply, backups):
    if path.is_symlink():
        raise ValueError("Refusing to replace a symlink")
    old = path.read_text() if path.exists() else None
    before = None if old is None else version(old)
    target = version(source)
    result = {"file": str(path), "installed_protocol": before, "target_protocol": target,
              "target_default_port": PORT, "changed": False, "matches": old == source}
    if not apply or result["matches"]:
        return result
    if before is not None:
        if before > target:
            raise ValueError("Refusing to downgrade a newer add-on")
        if "blendermcp_port" not in old or "bl_info" not in old:
            raise ValueError("Unexpected add-on. Check the installation manually.")
        backups.mkdir(parents=True, exist_ok=True)
        backup = Path(tempfile.mkdtemp(dir=backups, prefix="blender-")) / path.name
        shutil.copy2(path, backup)
        result["backup"] = str(backup)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as folder:
        tmp = Path(folder) / path.name
        tmp.write_text(source)
        if (path.read_text() if path.exists() else None) != old or path.is_symlink():
            raise RuntimeError("The target changed during installation")
        os.replace(tmp, path)
    result.update(installed_protocol=version(path.read_text()), matches=path.read_text() == source, changed=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", required=True, help="Blender profile, e.g. 5.3")
    parser.add_argument("--apply", action="store_true", help="Back up and replace this profile's add-on")
    args = parser.parse_args()
    if not re.fullmatch(r"\d+\.\d+", args.version):
        parser.error("expected major.minor Blender version")
    base = Path.home() / "Library/Application Support/Blender" / args.version
    if not base.is_dir():
        parser.error("Blender profile not found")
    package, source = bundle()
    state = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state")
    report = sync(base / "scripts/addons/blender_mcp.py", source, args.apply,
                  state / "agent-creator-mac/backups")
    print(json.dumps({"server": package, **report}))
    return 0 if report["matches"] else 3


if __name__ == "__main__":
    raise SystemExit(main())

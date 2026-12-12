"""Start a foreground, loopback-only Blender Lab session inside background Blender."""
import argparse
from pathlib import Path
import signal
import sys


def main():
    import bpy
    if not bpy.app.background:
        raise RuntimeError("Use --background in a separate Blender process")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lab-root", required=True, type=Path, help="Trusted Blender Lab source checkout")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    addon = args.lab_root.resolve() / "addon"
    if not (addon / "blender_mcp_addon/cli.py").is_file():
        parser.error("Blender Lab add-on not found")
    sys.path.insert(0, str(addon))
    from blender_mcp_addon.cli import cli_execute
    signal.signal(signal.SIGINT, signal.default_int_handler)
    return cli_execute(["--host", "127.0.0.1", "--port", "9878"])


if __name__ == "__main__":
    raise SystemExit(main())

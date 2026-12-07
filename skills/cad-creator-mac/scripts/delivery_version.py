#!/usr/bin/env python3
"""Bind review scopes to file versions and verify the bytes before delivery."""
import argparse
import hashlib
import json
import os
import re
import stat
import sys
import tempfile
from pathlib import Path


def file_version(path):
    if not stat.S_ISREG(path.stat().st_mode):
        raise ValueError(f"Expected a regular file: {path}")
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        start = os.fstat(stream.fileno())
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
        end = path.stat()
        if (not os.path.samestat(start, end) or start.st_size != end.st_size
                or start.st_mtime_ns != end.st_mtime_ns or start.st_ctime_ns != end.st_ctime_ns):
            raise ValueError(f"File changed while hashing: {path}")
    return digest.hexdigest()


def record(receipt, reviews):
    files = {}
    for filename, scope in reviews:
        path = Path(filename).absolute()
        name = os.path.relpath(path, receipt.parent)
        if not scope.strip() or name in files or path.resolve() == receipt.resolve():
            raise ValueError(f"Each distinct artifact needs a review scope: {filename}")
        files[name] = {"scope": scope, "sha256": file_version(path)}
    document = {"schema_version": 1, "files": files}
    text = json.dumps(document, ensure_ascii=False, indent=2) + "\n"
    # Publish a complete receipt without replacing a previous review, even on concurrent runs.
    with tempfile.NamedTemporaryFile(dir=receipt.parent, mode="w", encoding="utf-8") as temp:
        temp.write(text)
        temp.flush()
        try:
            os.link(temp.name, receipt)
        except FileExistsError:
            raise
        except OSError:
            # exFAT drives and many NAS shares have no hard links. Exclusive creation still never
            # replaces an existing record; an interrupted write leaves invalid JSON that verify rejects.
            with receipt.open("x", encoding="utf-8") as stream:
                stream.write(text)
    return {"status": "recorded", "receipt": str(receipt), "files": files}, 0


def verify(receipt):
    document = json.loads(receipt.read_text(encoding="utf-8"))
    if (not isinstance(document, dict) or type(document.get("schema_version")) is not int
            or document["schema_version"] != 1 or not isinstance(document.get("files"), dict)
            or not document["files"]):
        raise ValueError("Invalid or empty version record")
    results = []
    for name, entry in document["files"].items():
        if (not name or Path(name).is_absolute() or not isinstance(entry, dict)
                or not isinstance(entry.get("scope"), str) or not entry["scope"].strip()
                or not isinstance(entry.get("sha256"), str) or not re.fullmatch("[0-9a-f]{64}", entry["sha256"])):
            raise ValueError(f"Invalid version entry: {name}")
        item = {"file": name, "scope": entry["scope"], "expected_sha256": entry["sha256"]}
        try:
            actual = file_version(receipt.parent / name)
            item.update(actual_sha256=actual, status="matched" if actual == entry["sha256"] else "changed")
        except FileNotFoundError:
            item["status"] = "missing"
        except (OSError, ValueError) as exc:
            item.update(status="unverified", reason=str(exc))
        results.append(item)
    states = {item["status"] for item in results}
    if "unverified" in states:
        return {"status": "pending", "files": results}, 2
    matched = states == {"matched"}
    return {"status": "matched" if matched else "mismatch", "files": results}, 0 if matched else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    create = commands.add_parser("record", help="Record the exact files and scopes being reviewed")
    create.add_argument("receipt", type=Path, help="New JSON record")
    create.add_argument("--review", nargs=2, metavar=("FILE", "SCOPE"), action="append", required=True)
    check = commands.add_parser("verify", help="Compare current files with an existing record")
    check.add_argument("receipt", type=Path)
    args = parser.parse_args()
    try:
        if args.action == "record":
            result, code = record(args.receipt, args.review)
        else:
            result, code = verify(args.receipt)
    except (OSError, ValueError) as exc:
        result, code = {"status": "pending", "reason": str(exc)}, 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return code


if __name__ == "__main__":
    sys.exit(main())

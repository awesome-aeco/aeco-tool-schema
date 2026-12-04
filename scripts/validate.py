#!/usr/bin/env python3
"""Validate SoftwareToolProfile JSON files against tool.v0.1.schema.json and vocabularies/v0.1.json.

Uses `jsonschema` when installed; falls back to a built-in zero-dependency structural
and vocabulary validator so it works out of the box in any Python 3.9+ environment.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SCHEMA = ROOT / "schemas" / "tool.v0.1.schema.json"
DEFAULT_VOCAB = ROOT / "vocabularies" / "v0.1.json"

ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _try_jsonschema_validate(instance: dict[str, Any], schema: dict[str, Any]) -> list[str] | None:
    try:
        import jsonschema  # type: ignore[import-not-found]
    except ImportError:
        return None
    validator = jsonschema.Draft202012Validator(schema)
    errors: list[str] = []
    for err in sorted(validator.iter_errors(instance), key=lambda e: list(e.path)):
        loc = ".".join(str(p) for p in err.path) or "<root>"
        errors.append(f"{loc}: {err.message}")
    return errors


def _fallback_validate(instance: Any, schema: dict[str, Any]) -> list[str]:
    """Minimal recursive Draft 2020-12 subset validator (types, required, enum, additionalProperties, pattern, uniqueItems)."""
    errors: list[str] = []

    def check(val: Any, sub: dict[str, Any], path: str) -> None:
        expected_type = sub.get("type")
        if expected_type is not None:
            types = expected_type if isinstance(expected_type, list) else [expected_type]
            if not any(_matches_type(val, t) for t in types):
                errors.append(f"{path}: expected {types}, got {type(val).__name__}")
                return

        if "const" in sub and val != sub["const"]:
            errors.append(f"{path}: expected constant {sub['const']!r}, got {val!r}")

        if "enum" in sub and val not in sub["enum"]:
            errors.append(f"{path}: value {val!r} not in allowed enum {sub['enum']}")

        if isinstance(val, str):
            if "minLength" in sub and len(val) < sub["minLength"]:
                errors.append(f"{path}: string shorter than minLength {sub['minLength']}")
            if "maxLength" in sub and len(val) > sub["maxLength"]:
                errors.append(f"{path}: string longer than maxLength {sub['maxLength']}")
            if "pattern" in sub and not re.search(sub["pattern"], val):
                errors.append(f"{path}: {val!r} does not match pattern {sub['pattern']!r}")
            if sub.get("format") == "date" and not DATE_RE.match(val):
                errors.append(f"{path}: {val!r} is not a YYYY-MM-DD date")

        if isinstance(val, (int, float)) and not isinstance(val, bool):
            if "minimum" in sub and val < sub["minimum"]:
                errors.append(f"{path}: {val} < minimum {sub['minimum']}")

        if isinstance(val, dict):
            for req in sub.get("required", []):
                if req not in val:
                    errors.append(f"{path}: missing required field {req!r}")
            props = sub.get("properties", {})
            if sub.get("additionalProperties") is False:
                for key in val:
                    if key not in props:
                        errors.append(f"{path}: unexpected property {key!r}")
            for key, child_schema in props.items():
                if key in val:
                    check(val[key], child_schema, f"{path}.{key}" if path != "<root>" else key)

        if isinstance(val, list):
            if sub.get("uniqueItems"):
                seen: list[Any] = []
                for item in val:
                    if item in seen:
                        errors.append(f"{path}: duplicate item {item!r}")
                    else:
                        seen.append(item)
            item_schema = sub.get("items")
            if isinstance(item_schema, dict):
                for idx, item in enumerate(val):
                    check(item, item_schema, f"{path}[{idx}]")

    check(instance, schema, "<root>")
    return errors


def _matches_type(val: Any, t: str) -> bool:
    if t == "null":
        return val is None
    if t == "boolean":
        return isinstance(val, bool)
    if t == "integer":
        return isinstance(val, int) and not isinstance(val, bool)
    if t == "number":
        return isinstance(val, (int, float)) and not isinstance(val, bool)
    if t == "string":
        return isinstance(val, str)
    if t == "array":
        return isinstance(val, list)
    if t == "object":
        return isinstance(val, dict)
    return True


def check_vocabularies(instance: dict[str, Any], vocab: dict[str, Any], strict_vocab: bool) -> list[str]:
    warnings: list[str] = []
    allowed_caps = set(vocab.get("capabilities", []))
    allowed_formats = set(vocab.get("formats", []))

    caps = (instance.get("features") or {}).get("capabilities") or []
    for cap in caps:
        if cap not in allowed_caps:
            warnings.append(f"features.capabilities: unknown capability {cap!r}")

    io = instance.get("io") or {}
    for direction in ("reads", "writes", "validates"):
        for fmt in io.get(direction) or []:
            if fmt not in allowed_formats:
                warnings.append(f"io.{direction}: non-canonical format {fmt!r}")

    return warnings if strict_vocab else [f"warning: {w}" for w in warnings]


def validate_file(path: Path, schema: dict[str, Any], vocab: dict[str, Any], strict_vocab: bool) -> tuple[list[str], list[str]]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        return ([f"invalid JSON: {exc}"], [])

    errors = _try_jsonschema_validate(data, schema)
    if errors is None:
        errors = _fallback_validate(data, schema)

    if isinstance(data, dict) and data.get("id") and not ID_RE.match(str(data["id"])):
        errors.append(f"id: {data['id']!r} must be a lowercase URL-safe slug")

    vocab_msgs = check_vocabularies(data, vocab, strict_vocab) if isinstance(data, dict) else []
    if strict_vocab:
        errors.extend(vocab_msgs)
        return (errors, [])
    return (errors, vocab_msgs)


def collect_files(targets: list[Path]) -> list[Path]:
    files: list[Path] = []
    for target in targets:
        if target.is_dir():
            files.extend(sorted(target.glob("*.json")))
        elif target.is_file():
            files.append(target)
    return files


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate AECO Tool Schema profiles.")
    parser.add_argument("targets", nargs="+", type=Path, help="JSON files or directories to validate.")
    parser.add_argument("--schema", type=Path, default=DEFAULT_SCHEMA)
    parser.add_argument("--vocab", type=Path, default=DEFAULT_VOCAB)
    parser.add_argument("--strict-vocab", action="store_true", help="Treat unknown capabilities/formats as errors.")
    args = parser.parse_args()

    schema = json.loads(args.schema.read_text(encoding="utf-8"))
    vocab = json.loads(args.vocab.read_text(encoding="utf-8"))
    files = collect_files(args.targets)

    if not files:
        print("No JSON files found to validate.", file=sys.stderr)
        return 1

    failed = 0
    for file_path in files:
        errors, warnings = validate_file(file_path, schema, vocab, args.strict_vocab)
        for w in warnings:
            print(f"{file_path}: {w}", file=sys.stderr)
        if errors:
            failed += 1
            print(f"FAIL {file_path}", file=sys.stderr)
            for err in errors:
                print(f"  - {err}", file=sys.stderr)
        else:
            print(f"OK   {file_path}")

    print(f"\nValidated {len(files)} file(s): {len(files) - failed} passed, {failed} failed.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())

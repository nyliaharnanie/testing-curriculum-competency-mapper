#!/usr/bin/env python3
"""
Validate primary English competency YAML files against the canonical schema
and export a flat CSV summary report for EdOps and LMS ingestion.
"""

import argparse
import csv
import sys
from pathlib import Path
from typing import Any

import yaml
from jsonschema import Draft202012Validator


EXPECTED_RUBRIC_MAP = {
    "Emerging": 1,
    "Developing": 2,
    "Proficient": 3,
    "Exemplary": 4,
}


def load_yaml(file_path: Path) -> Any:
    with file_path.open("r", encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def validate_units(
    schema_path: Path, data_dir: Path
) -> tuple[list[tuple[Path, dict[str, Any]]], list[str]]:
    schema = load_yaml(schema_path)
    validator = Draft202012Validator(schema)

    yaml_files = sorted(
        list(data_dir.glob("*.yaml")) + list(data_dir.glob("*.yml"))
    )
    if not yaml_files:
        return [], [f"No YAML files found in {data_dir}"]

    valid_records: list[tuple[Path, dict[str, Any]]] = []
    errors: list[str] = []
    seen_unit_ids: dict[str, Path] = {}

    for file_path in yaml_files:
        try:
            record = load_yaml(file_path)
        except yaml.YAMLError as exc:
            errors.append(f"[{file_path.name}] YAML parse error: {exc}")
            continue

        file_errors = sorted(
            validator.iter_errors(record), key=lambda e: list(e.path)
        )
        if file_errors:
            for err in file_errors:
                field_path = ".".join(str(p) for p in err.path) or "<root>"
                errors.append(
                    f"[{file_path.name}] Schema violation at '{field_path}': {err.message}"
                )
            continue

        # Cross-record check: unique unit_id
        unit_id = record["unit_id"]
        if unit_id in seen_unit_ids:
            errors.append(
                f"[{file_path.name}] Duplicate unit_id '{unit_id}' "
                f"(already defined in {seen_unit_ids[unit_id].name})"
            )
            continue
        seen_unit_ids[unit_id] = file_path

        # Domain integrity check: exact 1-to-1 level/score mapping
        observed_map = {
            item["level"]: item["score"]
            for item in record["assessment_criteria"]
        }
        if observed_map != EXPECTED_RUBRIC_MAP:
            errors.append(
                f"[{file_path.name}] assessment_criteria must map strictly to "
                f"{EXPECTED_RUBRIC_MAP}; got {observed_map}"
            )
            continue

        valid_records.append((file_path, record))

    return valid_records, errors


def export_csv(
    records: list[tuple[Path, dict[str, Any]]], output_csv: Path
) -> None:
    output_csv.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "unit_id",
        "grade_level",
        "standard_code",
        "bloom_level",
        "learning_objective",
        "mastery_tags",
        "proficient_descriptor",
        "source_file",
    ]

    with output_csv.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()

        for file_path, rec in records:
            proficient_desc = next(
                c["descriptor"]
                for c in rec["assessment_criteria"]
                if c["level"] == "Proficient"
            )
            writer.writerow(
                {
                    "unit_id": rec["unit_id"],
                    "grade_level": rec["grade_level"],
                    "standard_code": rec["standard_code"],
                    "bloom_level": rec["bloom_level"],
                    "learning_objective": rec["learning_objective"],
                    "mastery_tags": "|".join(rec["mastery_tags"]),
                    "proficient_descriptor": proficient_desc,
                    "source_file": file_path.name,
                }
            )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate competency YAML files and export a flat CSV summary."
    )
    parser.add_argument(
        "--schema",
        type=Path,
        default=Path("schemas/competency_unit.schema.yaml"),
        help="Path to the YAML JSON Schema file.",
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path("data/competencies"),
        help="Directory containing competency YAML files.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("exports/competency_summary.csv"),
        help="Destination path for the flat CSV report.",
    )
    args = parser.parse_args()

    valid_records, errors = validate_units(args.schema, args.data_dir)

    if errors:
        print(f"VALIDATION FAILED ({len(errors)} issue(s) found):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    export_csv(valid_records, args.output)
    print(
        f"VALIDATION PASSED: {len(valid_records)} competency unit(s) verified.\n"
        f"CSV report exported to: {args.output}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())

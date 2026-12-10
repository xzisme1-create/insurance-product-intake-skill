"""Run the five structural cases against the public validation CLI."""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def mutate(case_id, records):
    if case_id == "P02":
        records["plan_rates"][1]["plan_component_id"] = "standard-main"
    elif case_id == "P03":
        records["rate_rows"][2]["amount_cny"] = "0"
    elif case_id == "P04":
        records["evidence"][0]["source_document_ids"] = ["missing-source"]
    elif case_id == "P05":
        records["contracts"].append(records["contracts"][0].copy())
    elif case_id != "P01":
        raise ValueError(f"unknown structural case {case_id}")


def main():
    assets = ROOT / "assets"
    cases = json.loads((assets / "regression-cases-sanitized.json").read_text(encoding="utf-8"))["cases"]
    source = (assets / "sample-product-sanitized.json").read_text(encoding="utf-8")
    failed = 0
    with tempfile.TemporaryDirectory() as temp:
        case_path = Path(temp) / "package.json"
        for case in cases:
            if case["layer"] != "structure":
                continue
            package = json.loads(source)
            mutate(case["id"], package["records"])
            case_path.write_text(json.dumps(package, ensure_ascii=False), encoding="utf-8")
            process = subprocess.run(
                [sys.executable, "-X", "utf8", str(ROOT / "scripts/intake_package.py"),
                 "validate", "--package", str(case_path)],
                capture_output=True, encoding="utf-8", check=False,
            )
            if case["id"] == "P01":
                passed = process.returncode == 0 and json.loads(process.stdout).get("status") == "valid"
            else:
                passed = process.returncode == 1 and case["expected"] in process.stderr
            failed += not passed
            details = process.stderr.strip() or "valid"
            print(f"{case['id']} {'PASS' if passed else 'FAIL'} — {details}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

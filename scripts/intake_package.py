"""Validate insurance product packages using only the Python standard library."""
import argparse
import json
import sys
from pathlib import Path

SCHEMA_VERSION = "0.1"
ENTITIES = {
    "products": {},
    "versions": {"product_id": "products"},
    "sources": {"version_id": "versions"},
    "contracts": {"version_id": "versions"},
    "plans": {"version_id": "versions"},
    "plan_components": {"plan_id": "plans", "contract_id": "contracts"},
    "benefits": {"plan_component_id": "plan_components"},
    "facts": {"version_id": "versions"},
    "evidence": {},
    "rate_tables": {"contract_id": "contracts", "document_id": "sources"},
    "rate_rows": {"table_id": "rate_tables"},
    "plan_rates": {"plan_component_id": "plan_components", "table_id": "rate_tables"},
}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))



def validate(package):
    if not isinstance(package, dict):
        raise ValueError("package must be a JSON object")
    for field in ("package_id", "product_id", "version_id", "change_kind", "scope"):
        if not isinstance(package.get(field), str) or not package[field].strip():
            raise ValueError(f"missing nonempty {field}")
    if "supersedes_package_id" not in package:
        raise ValueError("missing supersedes_package_id")
    records = package.get("records")
    if package.get("schema_version") != SCHEMA_VERSION or not isinstance(records, dict) or set(records) != set(ENTITIES):
        raise ValueError("unsupported schema or missing entity collection")
    indexes = {}
    for entity, rows in records.items():
        if not isinstance(rows, list):
            raise ValueError(f"{entity} must be a list")
        index = {}
        for row in rows:
            if not isinstance(row, dict):
                raise ValueError(f"{entity} record must be an object")
            row_id = row.get("id")
            if not isinstance(row_id, str) or not row_id.strip():
                raise ValueError(f"missing nonempty ID in {entity}")
            if row_id in index:
                raise ValueError(f"duplicate ID in {entity}")
            index[row_id] = row
        indexes[entity] = index
    for entity, rows in records.items():
        for row in rows:
            for field, target in ENTITIES[entity].items():
                if row.get(field) not in indexes[target]:
                    raise ValueError(f"dangling {entity}.{field}: {row['id']}")
            for doc_id in row.get("source_document_ids", []):
                if doc_id not in indexes["sources"]:
                    raise ValueError(f"dangling source reference: {doc_id}")
    if set(indexes["versions"]) != {package["version_id"]} or set(indexes["products"]) != {package["product_id"]}:
        raise ValueError("packages must contain one declared product/version")
    for evidence in records["evidence"]:
        if evidence["subject_entity"] not in {"facts", "benefits"} or evidence["subject_id"] not in indexes[evidence["subject_entity"]]:
            raise ValueError("dangling evidence subject")
        if not evidence["source_document_ids"] or not evidence["locator"]:
            raise ValueError("evidence requires sources and a recorded locator")
    for benefit in records["benefits"]:
        if any(fid not in indexes["facts"] for fid in benefit.get("related_fact_ids", [])):
            raise ValueError("dangling related fact")
    for binding in records["plan_rates"]:
        component = indexes["plan_components"][binding["plan_component_id"]]
        if component["contract_id"] != indexes["rate_tables"][binding["table_id"]]["contract_id"]:
            raise ValueError("rate binding belongs to another contract")
    for plan in records["plans"]:
        actual = {r["table_id"] for r in records["plan_rates"] if indexes["plan_components"][r["plan_component_id"]]["plan_id"] == plan["id"]}
        if actual != set(plan["binding_summary"]["bound_rate_table_ids"]):
            raise ValueError("binding detail differs from reviewed plan table list")
    for row in records["rate_rows"]:
        if row["cell_status"] in {"blank", "dash"} and row["amount_cny"] is not None:
            raise ValueError("blank/dash rate must not be converted into a price")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("validate",))
    parser.add_argument("--package", type=Path, required=True)
    args = parser.parse_args()
    try:
        package = read_json(args.package)
        validate(package)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"invalid package: {exc}", file=sys.stderr)
        return 1
    counts = {name: len(rows) for name, rows in package["records"].items()}
    print(json.dumps({"status": "valid", "package_id": package["package_id"], "counts": counts}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())

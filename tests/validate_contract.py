"""Static accepted-design checks. These never assert a running application."""
import json
import re
import unittest
from pathlib import Path

import yaml
from openapi_spec_validator import validate_spec

ROOT = Path(__file__).resolve().parents[1]
SPEC = yaml.safe_load((ROOT / "docs/openapi.yaml").read_text(encoding="utf-8"))
TRACE = json.loads((ROOT / "docs/requirements-traceability.json").read_text(encoding="utf-8"))
SCHEMA = (ROOT / "docs/design/schema.sql").read_text(encoding="utf-8")
TESTS = (ROOT / "docs/lld/11-testing-strategy.md").read_text(encoding="utf-8")
ROADMAP = (ROOT / "docs/implementation-roadmap.md").read_text(encoding="utf-8")
SRS = (ROOT / "docs/product-requirements.md").read_text(encoding="utf-8")


class AcceptedDesignChecks(unittest.TestCase):
    def test_openapi_spec_is_valid(self):
        validate_spec(SPEC)

    def test_operation_registry_and_contract_notes(self):
        operations = {
            op["operationId"]: op
            for path, item in SPEC["paths"].items()
            for method, op in item.items()
            if method.lower() in {"get", "post", "put", "patch", "delete"}
        }
        self.assertEqual(len(operations), 17)
        self.assertTrue(all(path.startswith("/api/v1/") for path in SPEC["paths"]))
        self.assertTrue(all("x-policy" in op for op in operations.values()))
        self.assertEqual(SPEC["info"]["version"], "1.0.0")
        self.assertEqual(SPEC["x-design-status"], "Accepted")
        self.assertTrue((ROOT / "docs/history/openapi-v1.yaml").is_file())

    def test_source_separation(self):
        schemas = SPEC["components"]["schemas"]
        request = schemas["SearchRequest"]
        self.assertEqual(len(request["oneOf"]), 2)
        self.assertEqual(set(request["discriminator"]["mapping"]),
                         {"GOOGLE_DISCOVERY", "OWNED_DATA", "SYNTHETIC"})
        google = schemas["GoogleSearchRequest"]
        owned = schemas["OwnedSearchRequest"]
        self.assertFalse(google["additionalProperties"])
        self.assertFalse(owned["additionalProperties"])
        self.assertNotIn("datasetId", google["properties"])
        self.assertIn("datasetId", owned["required"])
        self.assertNotIn("foodRadarScore", schemas["GooglePlaceResult"]["properties"])
        self.assertNotIn("distanceMeters", schemas["GooglePlaceResult"]["properties"])

    def test_traceability_refs_and_catalogue(self):
        operations = {op["operationId"] for item in SPEC["paths"].values()
                      for method, op in item.items()
                      if method.lower() in {"get", "post", "put", "patch", "delete"}}
        tables = set(re.findall(r"CREATE TABLE\s+(\w+)", SCHEMA))
        requirements = [row["requirement"] for row in TRACE]
        self.assertEqual(len(requirements), len(set(requirements)))
        self.assertEqual(len(requirements), 24)
        for row in TRACE:
            with self.subTest(requirement=row["requirement"]):
                self.assertIn(row["requirement"], SRS)
                for field in ("adr", "hld", "lld", "evidenceDocument"):
                    self.assertTrue((ROOT / row[field]).is_file(), (field, row[field]))
                self.assertTrue(set(row["operations"]) <= (operations | {"all"}))
                self.assertTrue(set(row["tables"]) <= (tables | {"all"}))
                self.assertIn(row["task"], ROADMAP)
                self.assertIn(row["test"], TESTS)
                self.assertEqual(row["evidence"], "NOT_RUN")

    def test_decision_status_and_schema_invariants(self):
        for number in range(10, 16):
            path = next((ROOT / "docs/adr").glob(f"{number:04d}-*.md"))
            self.assertIn("Trạng thái: **Accepted**", path.read_text(encoding="utf-8"))
        for table in ("deletion_receipts", "provider_budgets", "import_jobs",
                      "dataset_versions", "owned_places"):
            self.assertIn(f"CREATE TABLE {table}", SCHEMA)
        self.assertIn("SKIP LOCKED", (ROOT / "docs/lld/14-ingestion-jobs.md").read_text(encoding="utf-8"))

    def test_local_links_and_roadmap_counts(self):
        broken = []
        for source in [ROOT / "README.md", *(ROOT / "docs").rglob("*.md")]:
            body = source.read_text(encoding="utf-8")
            for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", body):
                if target.startswith(("https://", "http://", "mailto:", "#")):
                    continue
                path = target.split("#", 1)[0]
                if not (source.parent / path).exists():
                    broken.append((source.relative_to(ROOT).as_posix(), target))
        self.assertEqual(broken, [])
        tasks = re.findall(r"^\| P\d+\.\d+ \|", ROADMAP, flags=re.M)
        self.assertEqual(len(tasks), 90)


if __name__ == "__main__":
    unittest.main(verbosity=2)

"""Static accepted-design checks. These never assert a running application."""
import json
import re
import unittest
from datetime import date, timedelta
from pathlib import Path
import hashlib

import yaml
from openapi_spec_validator import validate_spec

ROOT = Path(__file__).resolve().parents[1]
SPEC = yaml.safe_load((ROOT / "docs/openapi.yaml").read_text(encoding="utf-8"))
TRACE = json.loads((ROOT / "docs/requirements/requirements-traceability.json").read_text(encoding="utf-8"))
SCHEMA = (ROOT / "docs/architecture/design/schema.sql").read_text(encoding="utf-8")
TESTS = (ROOT / "docs/architecture/lld/11-testing-strategy.md").read_text(encoding="utf-8")
ROADMAP = (ROOT / "docs/planning/implementation-roadmap.md").read_text(encoding="utf-8")
SRS = (ROOT / "docs/requirements/product-requirements.md").read_text(encoding="utf-8")


class AcceptedDesignChecks(unittest.TestCase):
    def test_openapi_spec_is_valid(self):
        validate_spec(SPEC)

    def test_operation_registry_and_contract_notes(self):
        entries = [
            (path, method, op)
            for path, item in SPEC["paths"].items()
            for method, op in item.items()
            if method.lower() in {"get", "post", "put", "patch", "delete"}
        ]
        ids = [op.get("operationId") for _, _, op in entries]
        self.assertEqual(len(entries), 17)
        self.assertTrue(all(ids))
        self.assertEqual(len(ids), len(set(ids)), "operationId trùng")
        self.assertTrue(all(path.startswith("/api/v1/") for path in SPEC["paths"]))
        self.assertTrue(all("x-policy" in op for _, _, op in entries))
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
        srs_requirements = re.findall(r"^\| ((?:FR|NFR)-[A-Z]+-\d+) \|", SRS, flags=re.M)
        self.assertEqual(len(srs_requirements), len(set(srs_requirements)))
        self.assertEqual(set(requirements), set(srs_requirements))
        tasks = set(re.findall(r"^\| (P\d+\.\d+) \|", ROADMAP, flags=re.M))
        tests = set(re.findall(r"^\| (T-[A-Z]+-\d+) \|", TESTS, flags=re.M))
        self.assertEqual(len(requirements), len(set(requirements)))
        self.assertEqual(len(requirements), 24)
        for row in TRACE:
            with self.subTest(requirement=row["requirement"]):
                for field in ("adr", "hld", "lld", "evidenceDocument"):
                    self.assertTrue((ROOT / row[field]).is_file(), (field, row[field]))
                self.assertTrue(set(row["operations"]) <= (operations | {"all"}))
                self.assertTrue(set(row["tables"]) <= (tables | {"all"}))
                self.assertIn(row["task"], tasks)
                self.assertIn(row["test"], tests)
                self.assertEqual(row["evidence"], "NOT_RUN")

    def test_roadmap_arithmetic_and_dependencies(self):
        phase_blocks = re.findall(r"^## Giai đoạn (\d+) —[^\n]*\n([\s\S]*?)(?=^## |\Z)", ROADMAP, flags=re.M)
        self.assertEqual([int(n) for n, _ in phase_blocks], list(range(13)))
        hours = {}
        edges = {}
        phase_hours = {}
        for n, block in phase_blocks:
            phase = int(n)
            declared = int(re.search(r"Ước lượng: \*\*(\d+)h\*\*", block).group(1))
            rows = []
            for line in block.splitlines():
                if re.match(r"^\| P\d+\.\d+ \|", line):
                    cells = [cell.strip() for cell in line.strip("|").split("|")]
                    self.assertEqual(len(cells), 6)
                    rows.append((cells[0], cells[3], cells[5]))
            if phase == 0:
                # P0.01 phụ thuộc review của chủ dự án, không phải task.
                self.assertIn("| P0.01 |", block)
            phase_hours[phase] = 0
            for task, dep, hour in rows:
                self.assertNotIn(task, hours)
                self.assertEqual(int(task.split(".")[0][1:]), phase)
                hours[task] = int(hour)
                self.assertTrue(2 <= hours[task] <= 16)
                phase_hours[phase] += hours[task]
                edges[task] = [] if task == "P0.01" else dep.strip().split(",")
            self.assertEqual(phase_hours[phase], declared, f"P{phase} tổng giờ")
        self.assertEqual(len(hours), 90)
        for task, deps in edges.items():
            for dep in deps:
                self.assertNotEqual(task, dep)
                if "." in dep:
                    self.assertIn(dep, hours)
                else:
                    self.assertIn(int(dep[1:]), phase_hours)
                    self.assertLess(int(dep[1:]), int(task.split(".")[0][1:]))
        visiting, done = set(), set()
        def visit(task):
            if task in done:
                return
            self.assertNotIn(task, visiting, f"dependency cycle at {task}")
            visiting.add(task)
            for dep in edges[task]:
                if "." in dep:
                    visit(dep)
            visiting.remove(task)
            done.add(task)
        for task in hours:
            visit(task)
        baseline = sum(phase_hours.values())
        self.assertEqual(baseline, 892)
        self.assertIn(f"{baseline} giờ baseline + 148 giờ dự phòng = 1040", ROADMAP)
        for cap in (15, 25, 40):
            row = next(line for line in ROADMAP.splitlines() if line.startswith(f"| {cap}h/week |"))
            for scenario in (790, 1040, 1350):
                weeks = (scenario + cap - 1) // cap
                end = (date(2026, 12, 7) + timedelta(weeks=weeks)).isoformat()
                self.assertIn(f"{scenario}h / {weeks}wk / {end}", row)

    def test_openapi_examples_and_internal_refs(self):
        schemas = SPEC["components"]["schemas"]
        def fits(schema, value):
            if "$ref" in schema:
                schema = schemas[schema["$ref"].split("/")[-1]]
            branches = [schemas[b["$ref"].split("/")[-1]] for b in schema.get("oneOf", [])] or [schema]
            return any(isinstance(value, dict) and set(b.get("required", [])) <= set(value) and
                       (b.get("additionalProperties", True) or set(value) <= set(b.get("properties", {})))
                       for b in branches)
        for path, item in SPEC["paths"].items():
            for method, op in item.items():
                if method.lower() not in {"get", "post", "put", "patch", "delete"}:
                    continue
                body = op.get("requestBody", {})
                if "$ref" in body:
                    body = SPEC["components"]["requestBodies"][body["$ref"].split("/")[-1]]
                for media in body.get("content", {}).values():
                    for example in media.get("examples", {}).values():
                        self.assertTrue(fits(media["schema"], example["value"]), (path, method, example))
                for response in op.get("responses", {}).values():
                    if "$ref" in response:
                        self.assertIn(response["$ref"].split("/")[-1], SPEC["components"]["responses"])
                        continue
                    for media in response.get("content", {}).values():
                        schema = media.get("schema", {})
                        if "$ref" not in schema:
                            continue
                        for example in media.get("examples", {}).values():
                            value = example["value"]
                            self.assertTrue(fits(schema, value), (path, method, value))
        error = SPEC["components"]["responses"]["BadRequest"]["content"]["application/json"]
        self.assertTrue(fits(error["schema"], error["example"]))

    def test_decision_status_and_schema_invariants(self):
        adr_files = sorted((ROOT / "docs/architecture/adr").glob("[0-9][0-9][0-9][0-9]-*.md"))
        adr_numbers = [int(p.name[:4]) for p in adr_files]
        self.assertEqual(adr_numbers, list(range(1, 16)))
        for number in range(10, 16):
            path = next((ROOT / "docs/architecture/adr").glob(f"{number:04d}-*.md"))
            self.assertIn("Trạng thái: **Accepted**", path.read_text(encoding="utf-8"))
        for table in ("deletion_receipts", "provider_budgets", "import_jobs",
                      "dataset_versions", "owned_places"):
            self.assertIn(f"CREATE TABLE {table}", SCHEMA)
        self.assertIn("SKIP LOCKED", (ROOT / "docs/architecture/lld/14-ingestion-jobs.md").read_text(encoding="utf-8"))
        self.assertIn("taxonomy_version varchar(40) NOT NULL", SCHEMA)
        self.assertIn("retired_at timestamptz", SCHEMA)
        self.assertIn("file_deleted_at timestamptz", SCHEMA)

    def test_review_trace_and_manifest(self):
        review = (ROOT / "docs/architecture/final-design-review.md").read_text(encoding="utf-8")
        issue_ids = {f"P0-{n:02d}" for n in range(1, 6)} | {f"P1-{n:02d}" for n in range(1, 10)}
        self.assertEqual(set(re.findall(r"^\| (P[01]-\d\d) \|", review, re.M)), issue_ids)
        for row in TRACE:
            self.assertTrue(set(row.get("designReviewIssues", [])) <= issue_ids)
        manifest = json.loads((ROOT / "MANIFEST.json").read_text(encoding="utf-8"))
        listed = {entry["path"] for entry in manifest["files"]}
        expected = {".gitignore", "README.md", "requirements-docs.txt"}
        for folder in ("docs", "scripts", "tests"):
            expected |= {p.relative_to(ROOT).as_posix() for p in (ROOT / folder).rglob("*")
                         if p.is_file() and p.suffix.lower() in {".md", ".yaml", ".json", ".sql", ".py", ".ps1"}}
        self.assertEqual(listed, expected)
        for entry in manifest["files"]:
            path = ROOT / entry["path"]
            data = path.read_bytes()
            self.assertEqual(entry["size_bytes"], len(data))
            self.assertEqual(entry["sha256"], hashlib.sha256(data).hexdigest())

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

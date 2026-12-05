"""Write/check hashes of the authored design package (not a runtime release)."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "MANIFEST.json"
PRESERVED = set()


def inventory():
    paths = [ROOT / ".gitignore", ROOT / "README.md", ROOT / "requirements-docs.txt"]
    for folder in ("docs", "scripts", "tests"):
        paths.extend(p for p in (ROOT / folder).rglob("*") if p.is_file()
                     and p.suffix.lower() in {".md", ".yaml", ".json", ".sql", ".py", ".ps1"})
    result = []
    for path in sorted(set(paths), key=lambda p: p.relative_to(ROOT).as_posix()):
        name = path.relative_to(ROOT).as_posix()
        if name in PRESERVED:
            continue
        data = path.read_bytes()
        result.append({"path": name, "size_bytes": len(data),
                       "sha256": hashlib.sha256(data).hexdigest()})
    return result


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--write", action="store_true")
    group.add_argument("--check", action="store_true")
    args = parser.parse_args()
    expected = {
        "package": "FoodRadar v1 design: accepted 2026-12-04 baseline; 2026-12-06 amendments pending; no runtime claim",
        "revision": "2026-12-06",
        "adr_status": {"0001-0009": "Accepted historical baseline", "0010-0015": "Accepted 2026-12-04"},
        "preserved_untracked_excluded": sorted(PRESERVED),
        "files": inventory(),
    }
    if args.write:
        MANIFEST.write_text(json.dumps(expected, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote {len(expected['files'])} file hashes")
    else:
        actual = json.loads(MANIFEST.read_text(encoding="utf-8"))
        if actual != expected:
            raise SystemExit("Manifest mismatch: run --write after review")
        print(f"Verified {len(expected['files'])} file hashes")


if __name__ == "__main__":
    main()

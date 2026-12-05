"""Check a reviewed PDF candidate against the current source before publication.

This command never publishes or modifies a file. Use the SHA of the exact PDF
that was visually reviewed, not a SHA obtained from a later rebuild.
"""
import argparse
import hashlib
import json
from pathlib import Path
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SOURCES = (
    "docs/RESEARCH_PLAYBOOK.md", "docs/FUNDING_PLAYBOOK.md",
    "docs/APPLICATION.md", "docs/PROMPTS.md", "examples/README.md",
    "docs/OPPORTUNITIES.md", "data/opportunities.json",
    "tools/build_pdf.py", "tools/pdf.css",
)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify(candidate, reviewed_sha, root=ROOT):
    manifest = json.loads((candidate / "manifest.json").read_text(encoding="utf-8"))
    pdf = candidate / "FreeAcademia.pdf"
    actual = digest(pdf)
    if actual != reviewed_sha or actual != manifest.get("pdf_sha256"):
        raise ValueError("PDF differs from reviewed bytes or QA manifest")
    with pdf.open("rb") as stream:
        if stream.read(5) != b"%PDF-":
            raise ValueError("Not a PDF")
    sources = manifest.get("sources")
    if not isinstance(sources, dict) or set(sources) != set(SOURCES):
        raise ValueError("Missing or unexpected source manifest entries")
    for name in SOURCES:
        if digest(root / name) != sources[name]:
            raise ValueError(f"Stale or altered source: {name}")
    data = json.loads((root / "data/opportunities.json").read_text(encoding="utf-8"))
    latest = max(row[key] for row in data for key in ("checked", "cn_checked"))
    if manifest.get("records") != len(data) or manifest.get("latest_record_date") != latest:
        raise ValueError("Manifest record count or date differs from current dataset")
    pages = manifest.get("pages")
    if type(pages) is not int or pages < 6:
        raise ValueError("Invalid page count")
    print(f"PASS: reviewed PDF bytes and all {len(SOURCES)} source hashes match; {len(data)} records")
    print(f"SHA-256 {actual}; {pages} pages; most recent record date {latest}")
    print("Publication and public HTTP verification are separate steps.")


def self_test():
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        candidate = root / "candidate"
        candidate.mkdir()
        for name in SOURCES:
            target = root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(name, encoding="utf-8")
        (root / "data/opportunities.json").write_text(
            json.dumps([{"checked": "2026-12-03", "cn_checked": "2026-12-02"}]),
            encoding="utf-8",
        )
        pdf = candidate / "FreeAcademia.pdf"
        pdf.write_bytes(b"%PDF-fixture")
        approved = digest(pdf)
        manifest = {"pdf_sha256": approved, "pages": 6, "records": 1,
                    "latest_record_date": "2026-12-03",
                    "sources": {name: digest(root / name) for name in SOURCES}}
        path = candidate / "manifest.json"

        def write_manifest():
            path.write_text(json.dumps(manifest), encoding="utf-8")

        def reject(sha=approved):
            try:
                verify(candidate, sha, root)
            except ValueError:
                return
            raise AssertionError("Invalid candidate accepted")

        write_manifest()
        verify(candidate, approved, root)
        reject("0" * 64)
        pdf.write_bytes(b"%PDF-changed")
        reject()
        pdf.write_bytes(b"%PDF-fixture")
        source = root / SOURCES[0]
        source.write_text("changed", encoding="utf-8")
        reject()
        source.write_text(SOURCES[0], encoding="utf-8")
        manifest["records"] = 2
        write_manifest()
        reject()
        manifest["records"] = 1
        manifest["sources"].pop(SOURCES[0])
        write_manifest()
        reject()
    print("PASS: fixture accepted; wrong review SHA, modified PDF, stale source, count mismatch, incomplete manifest rejected")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", type=Path)
    parser.add_argument("--reviewed-sha")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    if not args.candidate or not args.reviewed_sha:
        parser.error("--candidate and --reviewed-sha are required")
    verify(args.candidate, args.reviewed_sha)


if __name__ == "__main__":
    main()

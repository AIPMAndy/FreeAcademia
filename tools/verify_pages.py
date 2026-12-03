"""Verify the actual GitHub Pages artifact against public HTTP bytes."""
import argparse
import hashlib
import http.server
import io
import pathlib
import tarfile
import tempfile
import threading
import time
import urllib.request
from functools import partial

BASE = "https://aipmandy.github.io/FreeAcademia/"
STATIC = ("index.html", "robots.txt", "sitemap.xml", "data/opportunities.json",
          "data/opportunities.csv")
PATHS = STATIC + ("docs/OPPORTUNITIES.md", "docs/OPPORTUNITIES.html")
ROOT = pathlib.Path(__file__).resolve().parents[1]


def expected(archive):
    # Read only the explicitly allowed regular members; never extract the archive.
    with tarfile.open(archive, "r:*") as tf:
        result = {}
        for member in tf:
            name = member.name.removeprefix("./")
            if name in PATHS:
                if name in result or not member.isfile() or member.size > 10_000_000:
                    raise ValueError(f"Invalid artifact member: {name}")
                with tf.extractfile(member) as f:
                    result[name] = f.read()
        if set(result) != set(PATHS):
            raise ValueError(f"Missing artifact members: {set(PATHS) - set(result)}")
    return result


def check_source(files):
    for name in STATIC:
        if files[name] != (ROOT / name).read_bytes():
            raise ValueError(f"Artifact differs from exact checked-out source: {name}")


def compare(files, base):
    for name, content in files.items():
        url = base + ("" if name == "index.html" else name)
        request = urllib.request.Request(
            url, headers={"Accept-Encoding": "identity", "Cache-Control": "no-cache",
                          "User-Agent": "FreeAcademia-Pages-QA/1.0"})
        with urllib.request.urlopen(request, timeout=15) as response:
            if response.status != 200 or response.geturl() != url:
                raise ValueError(f"Unexpected response for {url}: {response.status} {response.geturl()}")
            actual = response.read(len(content) + 1)
        a, b = hashlib.sha256(content).hexdigest(), hashlib.sha256(actual).hexdigest()
        if a != b:
            raise ValueError(f"{url}: expected {a}, received {b}")
        print(f"HTTP 200 SHA-256 {a} {url}", flush=True)


def self_test():
    with tempfile.TemporaryDirectory() as tmp:
        root = pathlib.Path(tmp)
        archive = root / "artifact.tar"
        with tarfile.open(archive, "w") as tf:
            for name in PATHS:
                content = name.encode()
                target = root / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(content)
                member = tarfile.TarInfo("./" + name)
                member.size = len(content)
                tf.addfile(member, io.BytesIO(content))
        files = expected(archive)
        handler = partial(http.server.SimpleHTTPRequestHandler, directory=tmp)
        with http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                base = f"http://127.0.0.1:{server.server_port}/"
                compare(files, base)
                (root / "index.html").write_bytes(b"wrong")
                try:
                    compare(files, base)
                except ValueError as exc:
                    assert "expected" in str(exc)
                else:
                    raise AssertionError("Wrong hash was accepted")
                (root / "index.html").write_bytes(files["index.html"])
                (root / "sitemap.xml").unlink()
                try:
                    compare(files, base)
                except urllib.error.HTTPError as exc:
                    assert exc.code == 404
                else:
                    raise AssertionError("Missing file was accepted")
            finally:
                server.shutdown()
                thread.join()
    print("PASS: fixture 7/7, wrong hash and missing URL rejected")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--artifact", type=pathlib.Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    if not args.artifact:
        parser.error("--artifact is required")
    files = expected(args.artifact)
    check_source(files)
    for attempt in range(1, 9):
        try:
            compare(files, BASE)
            print(f"PASS: {len(files)}/{len(files)} public files match the deployed artifact")
            return
        except (OSError, ValueError) as exc:
            print(f"Attempt {attempt}/8: {exc}", flush=True)
            if attempt == 8:
                raise
            time.sleep(15)


if __name__ == "__main__":
    main()

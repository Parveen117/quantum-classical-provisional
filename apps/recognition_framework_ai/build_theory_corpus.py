"""Build an offline, commit-pinned reading index from selected public repository files."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
MANIFEST = HERE / "theory_sources.json"
OUTPUT = HERE / "theory_corpus.json"


def passages(text):
    heading = "Introduction"
    block = []
    start = 1

    def flush():
        content = "\n".join(block).strip()
        if len(content) >= 35:
            # Keep mathematical lines together, but bound each search/display item.
            lines = content.splitlines()
            part = []
            size = 0
            for offset, line in enumerate(lines):
                if size + len(line) > 1500 and part:
                    yield heading, start, "\n".join(part)
                    part = []
                    size = 0
                part.append(line)
                size += len(line) + 1
            if part:
                yield heading, start, "\n".join(part)

    for line_number, line in enumerate(text.splitlines(), 1):
        match = re.match(r"^#{1,4}\s+(.+?)\s*#*\s*$", line)
        if match:
            yield from flush()
            block = []
            heading = match.group(1)
            start = line_number + 1
        elif not line.strip():
            yield from flush()
            block = []
            start = line_number + 1
        else:
            if not block:
                start = line_number
            block.append(line)
    yield from flush()


def build(checkouts):
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    output = []
    for repo, path, title in manifest["files"]:
        root = checkouts[repo]
        expected = manifest["repositories"][repo]
        actual = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
        if expected != actual:
            raise ValueError(f"{repo} is at {actual}; expected {expected}")
        full = (root / path).resolve()
        if not full.is_relative_to(root.resolve()) or not full.is_file():
            raise ValueError(f"Missing source: {repo}/{path}")
        raw = full.read_bytes()
        if len(raw) > 300_000:
            raise ValueError(f"Source too large: {repo}/{path}")
        text = raw.decode("utf-8")
        digest = hashlib.sha256(raw).hexdigest()
        for heading, line, body in passages(text):
            output.append({"title": title, "heading": heading, "text": body,
                           "url": f"https://github.com/{repo}/blob/{expected}/{path}#L{line}",
                           "repo": repo, "path": path, "sha256": digest})
    return {"schema": "recognition-theory-corpus-v1", "sources": len(manifest["files"]),
            "passages": output}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkout", action="append", required=True, metavar="OWNER/REPO=DIR")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    checkouts = dict(entry.split("=", 1) for entry in args.checkout)
    checkouts = {name: Path(path) for name, path in checkouts.items()}
    data = build(checkouts)
    serialized = json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n"
    if args.check:
        if OUTPUT.read_text(encoding="utf-8") != serialized:
            parser.exit(1, "Theory corpus differs from pinned sources\n")
    else:
        OUTPUT.write_text(serialized, encoding="utf-8")
    print(f"{data['sources']} files; {len(data['passages'])} passages; {len(serialized)} bytes")

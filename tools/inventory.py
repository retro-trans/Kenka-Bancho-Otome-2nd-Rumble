"""Read-only PCSG01241 asset inventory and exact glossary search. No inferred dialogue."""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import re

from title import ROOT, WORK, SFO_HASH, check

SIGNATURES = {
    b"\0PSF": "SFO", b"\x7fELF": "ELF", b"SCE\0": "SELF",
    b"CPK ": "CPK", b"CRID": "USM", b"@UTF": "CRI table",
    b"\x89PNG\r\n\x1a\n": "PNG", b"GXT\0": "GXT", b"DDS ": "DDS",
    b"OTTO": "OpenType", b"ttcf": "Font collection", b"PK\x03\x04": "ZIP",
    b"AFS2": "AWB", b"OggS": "Ogg", b"RIFF": "RIFF",
}
ENCODINGS = ("utf-8", "cp932", "utf-16-le", "utf-16-be")
CHUNK = 4 << 20


def glossary():
    book = json.loads((WORK / "glossary/kenka.json").read_text(encoding="utf-8"))
    check(book["game"] == "PCSG01241", "Wrong glossary")
    terms = {}
    for item in book["characters"] + book["terms"]:
        check(item["jp"] not in terms, "Duplicate glossary entry")
        check(all(ref in book["references"] for ref in item["refs"]), "Missing reference")
        terms[item["jp"]] = item["en"]
    return terms


def needles(terms):
    labels = {}
    for word, english in terms.items():
        for codec in ENCODINGS:
            try:
                raw = word.encode(codec)
            except UnicodeEncodeError:
                continue
            labels.setdefault(raw, (english, []))[1].append(codec)
    check(bool(labels) and b"" not in labels, "Empty search")
    return labels


def scan(path, base, labels):
    # Include a full preceding search window, counting only hits ending in fresh bytes.
    # Group by lead byte so large files need only a single regex search per chunk.
    lookup = collections.defaultdict(list)
    for raw in labels:
        lookup[raw[0]].append(raw)
    leads = re.compile(b"[" + re.escape(bytes(lookup)) + b"]")
    width = max(map(len, labels)) - 1
    hits = collections.defaultdict(list)
    counts = collections.Counter()
    digest, size, tail = hashlib.sha256(), 0, b""
    with path.open("rb") as f:
        head = f.read(16)
        f.seek(0)
        while chunk := f.read(CHUNK):
            digest.update(chunk)
            block = tail + chunk
            for match in leads.finditer(block):
                i = match.start()
                for raw in lookup[block[i]]:
                    if i+len(raw) > len(tail) and block.startswith(raw, i):
                        counts[raw] += 1
                        if len(hits[raw]) < 5:
                            hits[raw].append(size-len(tail)+i)
            size += len(chunk)
            tail = block[-width:] if width else b""
    kind = next((k for sig,k in SIGNATURES.items() if head.startswith(sig)), "unknown")
    return dict(path=path.relative_to(base).as_posix(), size=size, sha256=digest.hexdigest(),
                signature=kind, suffix=path.suffix.lower(),
                matches=[dict(term=labels[r][0], possible_encodings=labels[r][1],
                              count=counts[r], first_offsets=offsets) for r,offsets in hits.items()])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory", type=Path, nargs="?", default=ROOT / "incoming/PCSG01241")
    p.add_argument("--term", help="Find a single exact term instead of the glossary")
    p.add_argument("--write", action="store_true", help="Save a local manifest under work/source")
    args = p.parse_args()
    base = args.directory.resolve()
    if not base.is_dir():
        p.error(f"Readable game directory missing: {base}")
    files = sorted(path for path in base.rglob("*") if path.is_file() and not path.is_symlink())
    if not files:
        p.error("No readable inputs found")
    if any(f.suffix.lower() == ".pkg" for f in files):
        p.error("Select a readable asset folder, not a package folder")
    meta = base / "sce_sys/param.sfo"
    revision = "unverified"
    if meta.is_file():
        check(hashlib.sha256(meta.read_bytes()).hexdigest() == SFO_HASH,
              "Different param.sfo. Check source ID and revision before using this profile.")
        revision = "matched base SFO"
    labels = needles(glossary() if args.term is None else {args.term: "query"})
    records = [scan(f, base, labels) for f in files]
    print(revision, len(records), "files", dict(collections.Counter(r["signature"] for r in records)))
    print("Exact matches are leads only. Files without hits still require review.")
    for row in [r for r in records if r["matches"]][:8] or records[:3]:
        print(json.dumps(row, ensure_ascii=True))
    if args.write:
        dest = WORK / "source" / ("inventory.json" if args.term is None else "search.json")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps(dict(revision=revision, files=records), indent=2)+"\n",
                        encoding="utf-8")
        print("Saved", dest)


if __name__ == "__main__":
    main()

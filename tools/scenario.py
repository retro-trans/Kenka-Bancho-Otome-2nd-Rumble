"""Inventory and rebuild the PCSG01241 scenario01 UnityFS bundle."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys

from title import WORK, check, sha

sys.path.insert(0, str(WORK / "qa/python"))
import UnityPy

ASSET = Path("Media/StreamingAssets/scenario/scenario01")
APP = WORK / "emulator/vita3k-headless/portable/fs/ux0/app/PCSG01241"
SOURCE_SHA = "acb3fbfbbea6ab6763327555acf81c00477ea5157e0977b67baf032d1296432d"
CHOICE = re.compile(r'^\[seladd\s+text="([^"]*)"')
RUBY = re.compile(r"\[[^][]+'[^][]+\]")
TOKEN = re.compile(r"\[[^][]+\]")
SKIP = {"chara_info", "face_info", "口データについて"}
TRANSLATIONS = WORK / "translation/en/scenario.en.json"
BUILD = "0.1.48"


def records(scene, script):
    speaker = voice = label = ""
    for number, line in enumerate(script.splitlines(keepends=True), 1):
        text = line.rstrip("\r\n")
        stripped = text.strip()
        if not stripped or stripped.startswith(";"):
            continue
        if stripped.startswith("*"):
            label = stripped
        if stripped.startswith("【"):
            speaker = stripped.partition("】")[0][1:]
            continue
        if stripped.startswith(("@", "*", "#")):
            continue
        choice = CHOICE.match(stripped)
        if choice:
            value = choice.group(1)
            kind = "choice"
        elif stripped.startswith("[") and not RUBY.match(stripped) and not stripped.startswith("[主人公]"):
            match = re.search(r'voice="([^"]+)"', stripped)
            if match:
                voice = match.group(1)
            continue
        else:
            value = text
            kind = "text"
        yield dict(id=f"{scene}:{number}", scene=scene, line=number, kind=kind, jp=value,
                   source_sha256=sha(value.encode()), speaker=speaker, voice=voice,
                   branch=label, tokens=TOKEN.findall(RUBY.sub("",value)), en="", stage="draft")
        if kind == "text" and (value.endswith(("」","）")) or not value.startswith(("「","（","　"))):
            if not value.startswith(("「","（")) or value.endswith(("」","）")):
                speaker = voice = ""


def inventory(env):
    rows = {}
    files = []
    for path, obj in sorted(env.container.items()):
        scene = Path(path).stem
        script = obj.read().m_Script
        category = "table" if scene in SKIP or scene.startswith("sinario_return") else "scenario"
        entries = [] if category == "table" else list(records(scene, script))
        for row in entries:
            check(row["id"] not in rows, "Duplicate "+row["id"])
            rows[row["id"]] = row
        files.append(dict(path=path, path_id=obj.path_id, category=category,
                          sha256=sha(obj.deref().get_raw_data()), rows=len(entries)))
    check(len(files) == 853, "Unexpected asset count")
    return rows, files


def apply(env, rows, translations, labels=None):
    changed = {}
    for entry in translations:
        key = entry["id"]
        row = rows[key]
        check(row["source_sha256"] == entry["source_sha256"], "Source changed "+key)
        value = entry["en"]
        check(value.strip() and not re.search(r'[\r\n\x00]',value), "Invalid line "+key)
        check(TOKEN.findall(value) == row["tokens"], "Token mismatch "+key)
        check(row["kind"] != "choice" or '"' not in value, "Choice quote "+key)
        changes = changed.setdefault(row["scene"], {})
        check(row["line"] not in changes, "Duplicate "+key)
        changes[row["line"]] = value
    expected = {}
    for path, obj in env.container.items():
        scene = Path(path).stem
        if scene not in changed and labels is None:
            continue
        asset = obj.read()
        original = asset.m_Script
        if labels is not None and scene not in SKIP and not scene.startswith("sinario_return"):
            from speakers import change
            asset.m_Script = change(scene,original,labels)
        lines = asset.m_Script.splitlines(keepends=True)
        for number, value in changed.get(scene,{}).items():
            old = rows[f"{scene}:{number}"]["jp"]
            line = lines[number-1]
            check(line.count(old) == 1, "Ambiguous replacement "+scene)
            lines[number-1] = line.replace(old,value,1)
        asset.m_Script = "".join(lines)
        if asset.m_Script == original:
            continue
        expected[obj.path_id] = asset.m_Script
        asset.save()
    return expected


def verify(env, blob, expected):
    restored = UnityPy.load(blob)
    original = {o.path_id:o for o in env.objects}
    rebuilt = {o.path_id:o for o in restored.objects}
    check(original.keys() == rebuilt.keys(), "Object IDs changed")
    check({k:v.path_id for k,v in env.container.items()} ==
          {k:v.path_id for k,v in restored.container.items()}, "Container changed")
    for key, obj in rebuilt.items():
        if key in expected:
            check(obj.read().m_Script == expected[key], "Text mismatch")
        else:
            check(obj.get_raw_data() == original[key].get_raw_data(), "Unrelated object changed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["extract","baseline","build"])
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    blob = (APP / ASSET).read_bytes()
    check(sha(blob) == SOURCE_SHA, "Wrong scenario bundle")
    env = UnityPy.load(blob)
    rows, files = inventory(env)
    print(len(files), "assets", Counter(r["kind"] for r in rows.values()))
    print("Groups", ascii(Counter(Path(f["path"]).stem.split("_")[0] for f in files)))
    if args.action == "extract":
        print(ascii([(r["id"],r["jp"]) for r in list(rows.values())[:4]]))
        if args.write:
            dst = WORK / "source/scenario.json"
            dst.write_text(json.dumps(dict(files=files, rows=list(rows.values())),ensure_ascii=False,indent=2),encoding="utf-8")
        return
    entries = json.loads(TRANSLATIONS.read_text(encoding="utf-8")) if args.action == "build" else []
    labels = [] if args.action == "build" else None
    expected = apply(env,rows,entries,labels)
    if labels:
        print(len(labels),"speaker labels",len(set(r["en"] for r in labels)),"distinct displays")
        if args.write:
            (WORK/"translation/en/speakers.json").write_text(json.dumps(labels,ensure_ascii=False,indent=2),encoding="utf8")
    rebuilt = env.file.save(packer="original")
    verify(env,rebuilt,expected)
    print("Verified",len(env.objects),"objects",len(entries),"English rows",len(rebuilt),"bytes",sha(rebuilt))
    if args.write:
        dest = WORK / "qa" / ("baseline" if not entries else BUILD) / ASSET
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(rebuilt)
        check(dest.read_bytes() == rebuilt, "Write failed")
        print(dest)


if __name__ == "__main__":
    main()

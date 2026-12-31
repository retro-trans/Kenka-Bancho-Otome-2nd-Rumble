"""Merge a reviewed, consecutive slice into the local bilingual working file."""
import argparse
import json
import re
from pathlib import Path
from scenario import WORK, check, TOKEN
from strip_jp import export


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("scene")
    parser.add_argument("first", type=int)
    parser.add_argument("file", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    path = WORK/"translation/en/scenario.json"
    merged = {r["id"]:r for r in json.loads(path.read_text(encoding="utf8"))}
    source = json.loads((WORK/"source/scenario.json").read_text(encoding="utf8"))
    content = args.file.read_text(encoding="utf8")
    if args.scene=="all":
        parts = re.split(r"(?m)^\[([a-zA-Z0-9_]+)\]$",content)
        check(not parts[0].strip() and len(parts)>1,"Missing scene headers")
        slices = zip(parts[1::2],parts[2::2],strict=True)
    else:
        slices = [(args.scene,content)]
    for scene,body in slices:
        rows = [r for r in source["rows"] if r["scene"]==scene and r["line"]>=args.first and r["kind"]=="text"]
        lines = body.strip().splitlines()
        check(0<len(lines)<=80 and len(rows)>=len(lines),"Slice boundaries "+scene)
        if args.scene=="all":
            check(len(rows)==len(lines),"Incomplete scene "+scene)
        else:
            check(rows[0]["line"]==args.first,"First line "+scene)
        merge(rows,lines,merged)
        if scene.startswith("kai0_") and "_si" not in scene:
            variants = {scene, scene+"_02"}
            if scene=="kai0_06_ten":
                variants = {scene, scene+"_01"}
            twins = {r["scene"] for r in source["rows"] if r["scene"].replace("_si","") in variants}
            for twin in sorted(twins-{scene}):
                other = [r for r in source["rows"] if r["scene"]==twin and r["kind"]=="text"]
                fields = ("speaker","jp","tokens")
                check(len(lines)==len(rows)==len(other), "Incomplete alternate "+twin)
                check(all(a[key]==b[key] for a,b in zip(rows,other) for key in fields), "Different alternate "+twin)
                merge(other,lines,merged)
    export(list(merged.values()))
    if args.write:
        path.write_text(json.dumps(list(merged.values()),ensure_ascii=False,indent=2),encoding="utf8")


def merge(rows,lines,merged):
    for r,en in zip(rows,lines):
        check(r["kind"]=="text",r["id"])
        check(TOKEN.findall(en)==r["tokens"],"Token mismatch "+r["id"])
        for jp,eng in [("「",'"'),("（","(")]:
            check(r["jp"].startswith(jp)==en.startswith(eng),r["id"])
        for jp,eng in [("」",'"'),("）",")")]:
            check(r["jp"].rstrip().endswith(jp)==en.endswith(eng),r["id"])
        new = dict(r,en=en,stage="proofread")
        check(r["id"] not in merged or merged[r["id"]]==new,"Edited row "+r["id"])
        merged[r["id"]] = new
    print(len(lines),rows[0]["id"],rows[len(lines)-1]["id"],len(merged))


if __name__=="__main__":
    main()

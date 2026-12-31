"""Measure a batch using the game's embedded dynamic fonts, at a reference size."""
import argparse
from io import BytesIO
import json
from PIL import ImageFont

from unity_assets import archive, APP, WORK, UnityPy


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--size",type=int,default=24)
    args = parser.parse_args()
    data = next(v for k,v in archive(APP/"archive.psarc") if k=="Media/resources.assets")
    env = UnityPy.load(data)
    rows = json.loads((WORK/"translation/en/scenario.en.json").read_text(encoding="utf-8"))
    for obj in env.objects:
        if obj.type.name != "Font":
            continue
        blob = bytes(obj.read().m_FontData)
        if not blob:
            continue
        font = ImageFont.truetype(BytesIO(blob),args.size)
        widths = [(font.getlength(r["en"].replace("[主人公]","Hinako")),r["id"]) for r in rows]
        print(obj.peek_name(),args.size,"px",[(c,font.getlength(c)) for c in "iW"])
        print("Longest rows",sorted(widths,reverse=True)[:5])
        print("Choice widths",[(w,i) for w,i in widths if i.startswith("00_04_mob1:")])


if __name__ == "__main__":
    main()

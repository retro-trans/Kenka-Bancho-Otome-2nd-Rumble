"""End of the school gate sequence."""
import argparse
import json
from scenario import WORK, check
from strip_jp import export

END = '''"..."
"..."
"Well, um...
I don't dislike Hebio-kun."
"Yeah, I don't hate him either, but..."
"All I feel is dread."
"W-Well, let's have fun our second year at Shishiku!
Can't wait to see what happens!"
"Yeah!"
"Hey! Morning, Hikaru-kun!"
"Morning to you too, Totomaru and Konparu!"
"Morning! So we're all in the same class."
"Who'd have thought I'd end up in class
with the Oni-Toto-Kon trio?"
"What's that? You mean us...?"
"Hebio, don't stir up trouble this year, okay?"
"Hey, could you quit making it sound like
I stirred up trouble last year?"
"That's all I remember you doing."
"Oh, come on.
I helped you guys out plenty."
"He's just excited he made it to second year.
Ignore him."
"Anyway, let's go watch the entrance ceremony!
I hear the new first-years
can really fight."
"Sure, we can go watch, but...
what about our opening ceremony?"
"Huh? We don't have one now."
"Wait, really?"
"Just the entrance ceremony turns into a brawl.
Do both at once and it'd be hell on earth.
Ours is this afternoon."
"O-Oh, right..."
"Hikaru, you really are a straight arrow."
"Well, it might be worth seeing
who comes out on top among the new kids."
"Right? There could be another kid like you
last year, ready to take down the boss!"
"All right! We'll beat them up
before they can pick a fight with Hikaru-kun!"
"Yeah! Now it's getting fun!!"
"Haha... More fighting, huh...?"'''.splitlines()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    path = WORK/"translation/en/scenario.json"
    old = json.loads(path.read_text(encoding="utf8"))
    source = json.loads((WORK/"source/scenario.json").read_text(encoding="utf8"))
    rows = [r for r in source["rows"] if r["scene"]=="00_04_03_02" and r["line"]>351]
    check(len(rows)==len(END),"Gate end count")
    merged = {r["id"]:r for r in old}
    for r,en in zip(rows,END):
        check(r["jp"].startswith("「")==en.startswith('"') and r["jp"].endswith("」")==en.endswith('"'),r["id"])
        new = dict(r,en=en,stage="proofread")
        check(r["id"] not in merged or new==merged[r["id"]],"Existing translation")
        merged[r["id"]]=new
    export(list(merged.values()))
    print(len(rows),len(merged),[(r["id"],merged[r["id"]]["en"]) for r in rows[-4:]])
    if args.write:
        path.write_text(json.dumps(list(merged.values()),ensure_ascii=False,indent=2),encoding="utf8")


if __name__=="__main__":
    main()

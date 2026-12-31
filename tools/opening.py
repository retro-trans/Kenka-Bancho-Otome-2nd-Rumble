"""Prepare the first reviewed scenario batch from the local extraction."""
import argparse
import json
from scenario import WORK, check

OPENING = '''Spring had come again.
A year ago, I'd watched the cherry blossoms,
my heart racing at the thought of a new life.
I was right to be excited.
After all,
my whole life was about to change.
"M-Me?!"
"Me...?!"
On my way to Kotobuki Girls' High School,
where I was due to start classes, I met a boy
with my exact face. His name was Hikaru Onigashima.
"You can see what shape I'm in...
I have to go to the entrance ceremony,
but I can't make it."
"Sorry to ask, but could you
go to the ceremony in my place?"
"Listen, I'm doing you a favor here.
I think you'd better go to
the ceremony for him."
"Suppose he misses the ceremony
and gets expelled as a result..."
"There's the fee he paid to enroll,
plus damages for the emotional distress
of being expelled."
"In other words, you'll have to pay him
compensation for his suffering!"
He said we'd collided on the street,
and he was too badly hurt to move.
So I ended up taking his place.
So there I was, dressed as a boy and headed
to the entrance ceremony at Shishiku Academy,
the prefecture's toughest school for delinquents.
But it turned out the whole thing
was a setup by Hikaru and his aide, Mr. Sakaguchi...
There was a good reason
Hikaru and I looked so much alike, too.
I'd grown up at the Suzukaze orphanage
with no family, so it came as a shock.
Hikaru was my long-lost older twin brother.
In the Onigashima Family, Hikaru's own clan,
tradition demanded he take the top spot at Shishiku.
To get out of it, Hikaru had a plan.
He'd send me, his spitting image, to Shishiku
in his place. That's how it all started.
What a crazy idea,
I'd thought at the time.
(But thanks to him, I...)
My year at Shishiku was one wild ride.
Surrounded by delinquents,
I got into plenty of fights,
and all sorts of things caught me off guard.
But soon I was always surrounded
by the lively voices of my friends.
I had no time left to feel lonely.
That made me truly happy.
I kept everyone from finding out I was a girl,
beat the top fighters in both years and moved up.
I'd kept my promise to Hikaru
to take over Shishiku and come out on top.
At last, I was ready
to start a new year.
Or so I thought.
"You're so slow! How long are you gonna sleep?!
Oh, wait. You're already up."
"Hey, Hikaru!
How many times do I have to tell you?
At least knock first!"
"What's the big deal?
Looks like you're already dressed."
"That uniform still looks great on you!
So tacky, so black, so depressing!"
"Pick one. Are you praising me or insulting me?
...I was all set to make a fresh start
as a second-year, too."
"Mm-hmm. How very admirable of you."
"You made it through a year at Shishiku,
and that guy they called the legendary
boss or whatever has graduated..."
"Everyone agrees you're on top now,
but what matters is what you do next."'''.splitlines()
EXAMPLES = {
    "00_04_mob1:12": "Talk",
    "00_04_mob1:13": "Stare Down",
    "00_05_03_02:380": '"...My sister\'s name is... [主人公]."',
    "00_05_03_02:390": '"...Hinako, huh?"',
    "00_05_03_02:402": '"...[主人公], huh?"',
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    source = json.loads((WORK/"source/scenario.json").read_text(encoding="utf-8"))
    rows = {r["id"]:r for r in source["rows"]}
    opening = [r for r in rows.values() if r["scene"] == "00_04_03_01" and r["line"] <= 277]
    check(len(opening) == len(OPENING) == 80, "Opening length changed")
    batch = [dict(r,en=en,stage="proofread") for r,en in zip(opening,OPENING)]
    batch.extend(dict(rows[key],en=en,stage="proofread") for key,en in EXAMPLES.items())
    for row in batch:
        print(ascii((row["id"],row["en"])))
    if args.write:
        dst = WORK/"translation/en/scenario.json"
        with dst.open("x",encoding="utf-8") as output:
            json.dump(batch,output,ensure_ascii=False,indent=2)


if __name__ == "__main__":
    main()

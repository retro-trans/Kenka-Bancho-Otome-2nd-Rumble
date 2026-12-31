"""Opening of the entrance ceremony, including the principal's interrupted speech."""
import argparse
import json
from scenario import WORK, check
from strip_jp import export

CEREMONY = '''"Oh, they're at it already!"
"Take that!
Don't get cocky, asshole!!"
"Are you kidding me?!
I'm gonna be the top first-year!"
"Wow, it's just as wild as ever...
You'd never guess this was an entrance ceremony."
"They're fighting for the top spot in their year."
"Tell them whoever's left standing
after the ceremony gets a shot at the top spot,
and of course they'll take it seriously."
"What a ridiculous tradition."
"Ah, congratulations on your admission, everyone.
Normally, at this entrance ceremony,
we on the faculty would..."
"A-Anyway...
I'll skip the formalities, but today
there's something I have to tell you..."
"Well, uh...
I'm sorry to have to tell you this
when you've only just enrolled, but this year..."
"Eat this!!"
"Don't fuck with me!!"
"Eek!!
P-Please! Listen to me!!"
"Some of those guys have pretty good moves.
This year's first-years look promising, huh?"
"Yeah.
A few of them clearly know martial arts."
"Yeah, I think so too.
That tall guy, for one..."
"I wondered who the hell was so strong.
It's Tenma Sagara from Kone Middle School!"
"What?! Seriously?
Damn, so he did come to Shishiku!"
(Huh? Is he famous or something...?)
"Oh, Tenma Sagara from Kone Middle School."
"You know him, Totomaru?"
"Well, I wouldn't say I know him.
I just heard there's a big, tough kid a year below us."
"Really? But if people are talking about him,
then he must be..."
"Raaagh!!"
"...!"
(He was surrounded by guys a second ago,
and he's already taken them all down...)
(His size probably helps, but...
he's strong.)
"Whew... What about the rest of you?
Aren't you coming?"
"Damn it, we don't stand a chance...!"
"..."
"Huh? You over there..."
"You're Nozomi Kira, right?"
"...What if I am?"
"You're not gonna fight?
I hear you're pretty good."
"So what?
It's none of your business."
"Scared?
If you're not going for the top spot,
get out of the way!"
"...Shut the hell up!!"
"Yeah! That's more like it!!"
"...There aren't many left now."
"Yeah. Five left... Four...
Should be over soon."
"Pant, pant..."
"You're out of breath.
Maybe you oughta work on your stamina.
Your moves aren't bad, though."
"Ugh... Shut... up!!"
"Urgh?!"
"Ha! Got you now!!"
"Hey, you... Get the hell out of my way!!"
(...I wonder who's going to win.
I can't take my eyes off those two.)
"Whoa, things are heating up!"
"Oh, Mirako-senpai. It's been a while."
"Hey, Mirako! Long time no see!"'''.splitlines()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    path = WORK/"translation/en/scenario.json"
    old = json.loads(path.read_text(encoding="utf8"))
    source = json.loads((WORK/"source/scenario.json").read_text(encoding="utf8"))
    rows = [r for r in source["rows"] if r["scene"]=="00_04_03_03" and r["line"]<=483]
    check(len(rows)==len(CEREMONY)==80,"Ceremony count")
    merged = {r["id"]:r for r in old}
    for r,en in zip(rows,CEREMONY):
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

"""Reviewed school gate dialogue, 00_04_03_02 lines 50–349."""
import argparse
import json
from scenario import WORK, check
from strip_jp import export

GATE = '''"T-Totomaru... Morning."
"Heh, it's only been a few days,
but it feels like ages, doesn't it?!"
"Yeah, I was thinking the same thing."
"Right?! That's my best buddy!
Our friendship's gonna last forever!!"
"What's with all the mushy stuff
this early in the morning, you two...?"
"Hey, Konparu! Morning!!"
"Morning, Konparu-kun."
"Morning. A whole year with this crowd...
I can already tell it's gonna be noisy."
"Huh? This crowd?"
"Didn't Hebio get in touch with you?
We're all in Cherry Blossom Class."
"Wait, really?!"
Totomaru and Konparu-kun
were the very first friends I'd ever made.
Before them, I'd never had any.
"Shut up already!
Let's settle who's fit to be
number one at Shishiku!"
I was stunned when Totomaru said that
and came at me swinging.
But after I won that fight,
Totomaru became my friend.
"Whew. What I'm saying is,
I couldn't beat you. That's a fact."
"So I'm giving you your due.
I lost to you,
and I've decided to own up to it."
"Giving me my due?"
"At yesterday's entrance ceremony,
I was the first-years' acting boss.
As of today, that's you."
"I'm number two now.
Where you go, I go."
True to his word,
Totomaru was always there for me.
We faced all kinds of trouble together.
Even when
Konparu-kun thought I was a kidnapper.
"Konparu!
I got your challenge!
Time to settle this once and for all!"
"What do you mean, you got my challenge?
You're the one who sent it!"
"Huh? What the hell are you talking about?"
"Don't play dumb.
I never thought you two would stoop so low,
Minowa, Onigashima..."
Hebio-kun had tricked Konparu-kun
into believing I was the one
who'd kidnapped his little brother Minoru.
I faced Konparu-kun in a fight
and won.
"You're more than just strong. You helped
my little brother. You've got the heart
to look out for people weaker than you."
"That's why I think you're the one
who can lead the first-years."
"Huh...? You mean..."
"You're saying you accept Hikaru
as the top first-year at Shishiku?!"
"...Yeah. That's right."
We cleared things up, and Konparu-kun...
No, all of Shishiku accepted me as their top first-year.
We'd been inseparable ever since.
I was happy we'd all be in the same class.
"Hell yeah!!
With Hikaru and Konparu in my class,
this year's gonna be a blast!"
"Haha, you bet."
"Don't get so worked up over sharing a class.
What are you, a grade-schooler?"
"Oh, come on.
You're happy too, Konparu. Quit pretending!"
"Get your arm off my shoulder!
...And just so you know,
it won't all be fun and games."
"Huh? What's that supposed to mean?"
"Hebio's in our class, too."'''.splitlines()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    path = WORK/"translation/en/scenario.json"
    old = json.loads(path.read_text(encoding="utf8"))
    source = json.loads((WORK/"source/scenario.json").read_text(encoding="utf8"))
    rows = [r for r in source["rows"] if r["scene"]=="00_04_03_02" and 50<=r["line"]<=351]
    check(len(rows)==len(GATE)==82,"Gate count")
    merged = {r["id"]:r for r in old}
    for r,en in zip(rows,GATE):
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

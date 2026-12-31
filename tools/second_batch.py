"""Extend the reviewed script through the start of the school gate scene."""
import argparse
import json
from scenario import WORK, check
from strip_jp import export

LINES = '''"About that...
Now that I'm on top at Shishiku,
can't we stop switching places?"
"What are you talking about?
A whole new class of first-years
starts at Shishiku today!"
"Some of them are bound to want
to make a name by taking down the top dog.
That's where you come in!"
"Knock down every punk who comes at you!
Show them how you left the school piled with bodies!
Be the strongest boss Shishiku's ever seen!"
"D-Don't put it like that!
I never did anything like that!"
"Anyway, keep Shishiku in line this year
and don't ruin my reputation, okay?
I'm counting on you!"
"Come on... You said once I took over Shishiku,
I could go back to the girls' school.
That was the deal."
"But you still haven't beaten the whole school.
You never took him on face-to-face.
You just waited for him to graduate."
"You mean... Houoh?"
"Yep. Since you never beat him,
you'd better keep the new kids in line
and show the whole school what you can do!"
"Maybe you've got a point, but...
Look at you in that Kotobuki uniform."
"Still looks good on me, right?
I'll play the adorable schoolgirl
all year long, so don't you worry!"
"That's the least of my worries...
I'm the one who has it rough.
Staying on top isn't easy."
"Heh. You can say what you like,
but I can tell.
You're getting attached to Shishiku."
"Well..."
"Would you really be okay with cutting ties
with everyone at Shishiku and never
seeing them as friends again?"
"Even if you ran into them in town,
you couldn't just go up and say hi.
Is that really what you want...?"
"Uh..."
"Let's each do our part instead
and make it work again starting today!
Sounds better, right?"
(I get the feeling he's talking me
into it all over again...)
"Young master! Miss!!"
"?!"
"What?! Sakaguchi, it's too early for this racket!"
"Forgive me! But I, Sakaguchi, a man of 23,
simply couldn't keep quiet...!"
"Look at this heart-shaped fried egg!
The shape, the color, the sheen! Isn't it perfect?!
I want you both to eat it right now!"
"...Okay, I get it.
Now shut up. You're too loud."
"Thank you so much!
To have the young master taste my masterpiece
first thing in the morning is truly..."
"I told you to shut up!
New school year, same loud, creepy pain in the ass!"
"Thank you for those magnificent insults
to kick off the new school year...!"
"Yeah, yeah, you freak.
I'm gonna eat and head to school."
"Oh, wait, young master!
I'll put the dressing on your salad!"
(Mr. Sakaguchi was so excited last night,
ironing both our uniforms.)
(I was a little surprised to find the boys' uniform
hanging in my room like it belonged there...)
"...Attached to Shishiku, huh?"
(It's only been a short spring break,
but I already miss this place.)
(I know what I told Hikaru, but...
Maybe I really do belong at Shishiku.)
(Yeah. Until we switch back,
I'll give it my all here again!)
"Okay, time to find my new class..."
"Morning!!"
"Cough, cough, cough!"
"Sorry, sorry! Did I hit you in a bad spot?
Thinking about us starting second year today,
I guess I got a little carried away!"'''.splitlines()


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--write",action="store_true")
    args = cli.parse_args()
    base = WORK/"translation/en/scenario.json"
    old = json.loads(base.read_text(encoding="utf8"))
    rows = json.loads((WORK/"source/scenario.json").read_text(encoding="utf8"))["rows"]
    selected = [r for r in rows if (r["scene"]=="00_04_03_01" and r["line"]>=281)
                or (r["scene"]=="00_04_03_02" and r["line"]<=46)]
    check(len(selected)==len(LINES),"Opening batch changed")
    new = [dict(r,en=s,stage="proofread") for r,s in zip(selected,LINES)]
    for r in new:
        check(r["jp"].startswith("「")==r["en"].startswith('"') and
              r["jp"].endswith("」")==r["en"].endswith('"'),r["id"])
    merged = {r["id"]:r for r in old}
    for r in new:
        check(r["id"] not in merged or merged[r["id"]]==r,"Existing edit "+r["id"])
        merged[r["id"]]=r
    export(list(merged.values()))
    print(len(new),len(merged),[(r["id"],r["en"]) for r in new[-5:]])
    if args.write:
        base.write_text(json.dumps(list(merged.values()),ensure_ascii=False,indent=2),encoding="utf8")


if __name__=="__main__":
    main()

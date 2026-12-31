"""Finish the April 3 entrance ceremony and verify the existing batch before merging."""
import argparse
import json
from scenario import WORK, check
from strip_jp import export

LINES = '''"Hey, long time no see.
Still that casual with me, huh?
You know I'm a third-year now, right?"
"Mirako-senpai, you made it to third year?"
"You said you were so busy being an idol
you'd missed too much school.
I figured you'd be in our year now!"
"Come on, it wasn't that bad."
"Mirako's a third-year too, unfortunately."
"Kira-senpai!"
"It really is a shame.
I thought I'd finally be in Rintaro's class,
but we got split up again."
"That's not what I meant."
"So Kira and Mirako are in different classes.
And you still came to watch the ceremony together?
You guys are tight!"
"We're not that close."
"Yeah. We're not."
(They're close, all right.)
Kira-senpai and Mirako-senpai
were known as the two strongest
second-years last year.
To take over their year,
I had to beat both of them, of course.
I challenged Kira-senpai first.
But Kira-senpai...
"You're... not Hikaru Onigashima."
At Suzukaze, the orphanage where I grew up,
Kira-senpai was the boy who took care of me.
He was my big brother.
Back then, he called me his little sister
and always looked out for me.
Of course, I loved him too.
He was my big brother,
and I still treasure those memories.
But if I admitted it,
he'd find out I wasn't
Hikaru Onigashima.
So I lied
to my "big brother"...
and gave it my all against Kira-senpai.
"Y-You..."
"Pant, pant, pant..."
"You didn't hesitate...
Not a trace of doubt in your fists."
"You really are... Hikaru Onigashima."
It hurt to lie to him,
but in the end Kira-senpai
started helping us out.
Besides being one of the top second-years,
Mirako-senpai was in Hikaru's favorite
idol group, From blue To green.
"Aaaaaah! Yuta!"
"Yuta!"
"Everybody! Thanks for coming
to my solo show!"
"I'm gonna get this place rocking,
so keep up with me!"
And where did they put on
his first solo show? Shishiku's athletic field!
They even aired it live on TV.
But a gang of punks showed up
and tried to wreck the show.
Of course, we weren't about to
stand by and let that happen.
Totomaru, Konparu-kun, Kira-senpai and I
drove them off, and the show was a success.
After that, From blue To green went on hiatus.
Rumors of a reunion come and go,
but for now Mirako-senpai
is still performing solo.
And Mirako-senpai...
"I used to think I didn't need ties to anyone.
What's the point of trusting people
when you know they'll betray you?"
"I figured I just had to be strong enough
to get by on my own. I didn't need friends.
And look where that got me."
"I thought my own strength was all that mattered.
I was wrong. Watching you just now
made that painfully clear."
"Mirako-senpai..."
"You helped me out, even after all that.
Maybe you're just too nice for your own good,
but maybe that's what draws people to you."
"You know, you might really have
what it takes to be the boss."
He accepted me as the boss,
and with the second-years under my belt,
I'd met Hikaru's condition.
(Ever since then, Kira-senpai and Mirako-senpai
have treated us like one of their own.)
(It's reassuring. They're seniors I can count on...)
"So who's looking good for
the top first-year spot this time?"
"We've narrowed it down quite a bit.
Let's see... There are two left..."
"?! Nozomi...!!"
"Huh?"
"!!"
"...Tch."
"Kira-senpai? What's wrong?"
"Nothing... Just now, I..."
"Huh? There's only one guy left now.
So that means..."
"Is that it?
Anyone else wanna take me on?"
"...Too easy."
"Looks like we have our winner."
"Unless somebody gets in the way, it's him.
Man, for a first-year, he's got a big build
and an even bigger attitude."
"You're one to talk."
"Seriously."
(So for now, the first-years' acting boss
is... that guy after all.)
"I'm the top first-year at Shishiku!
Anyone got a problem with that? Come at me.
I'll take you on anytime!"'''.splitlines()


def main():
    cli=argparse.ArgumentParser()
    cli.add_argument("--write",action="store_true")
    args=cli.parse_args()
    path=WORK/"translation/en/scenario.json"
    merged={r["id"]:r for r in json.loads(path.read_text(encoding="utf8"))}
    source=json.loads((WORK/"source/scenario.json").read_text(encoding="utf8"))
    rows=[r for r in source["rows"] if r["scene"]=="00_04_03_03" and r["line"]>483]
    check(len(rows)==len(LINES)==120,"Ceremony count")
    for r,en in zip(rows,LINES):
        check(r["jp"].startswith("「")==en.startswith('"') and r["jp"].endswith("」")==en.endswith('"'),r["id"])
        new=dict(r,en=en,stage="proofread")
        check(r["id"] not in merged or merged[r["id"]]==new,"Edited row "+r["id"])
        merged[r["id"]]=new
    export(list(merged.values()))
    print(len(rows),len(merged),[(r["id"],merged[r["id"]]["en"]) for r in rows[-4:]])
    if args.write:
        path.write_text(json.dumps(list(merged.values()),ensure_ascii=False,indent=2),encoding="utf8")


if __name__=="__main__":
    main()

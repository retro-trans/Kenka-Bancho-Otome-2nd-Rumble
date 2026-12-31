"""Choice labels in frequency order for the pinned source. Preserve each occurrence."""
import argparse
from collections import Counter
import json
from scenario import WORK, check, sha
from strip_jp import export

LABELS = """Talk
Stare Down
About Me
Recent Interests
Studying
The New Students
The New School Year
The School Closure
Shishiku Academy
Goals for This Year
Summer Break
Fighting
Being the Boss
Work
The Onigashima Family
Idol Work
Nozomi
What You're Into
Bring in customers
Help with the cooking
Serve the food
Get the barbecue ready
Let's pitch the tent
Check what we're missing
Let's gather firewood
Let's prep the ingredients
Let's go fishing
That's just what I wanted
Fists alone don't make a boss
Beat Totomaru first
I'm looking forward to it
Can I help with anything?
Let's go with Tenma-kun
I want to see how he's grown
I can't lose. They need me.
You're on
Rock
Paper
Scissors
Look at gifts for Tenma-kun
Look at gifts for Houoh
Look at gifts for the family
Contact Tenma-kun
Ask about Houoh's plans
Get Mirako-senpai to come
I'll back up your story
I'm embarrassed
Good luck!
I'll help too
I'll do my best as boss
I'll do it for you, Big Brother
Like me?
What do you mean?
That's a relief
I hope you guys get closer
That's not true
Thank you
Why do you want to be boss?
Why Shishiku in particular?
Did you train on your own?
Did you study martial arts?
Don't judge by appearances
Would you fight a girly guy?
Of course I remember
It's a little hazy
Studying
Fighting
Maybe a new hairstyle?
Maybe the way you talk?
Like cooking meals?
You sound busy
I want to try!
I don't know the rules
Won't you get in trouble?
I'd like to go too
That would suit you
That's some intense practice
You can't answer?
Tell me how serious you are
I see
Sounds fun
It's your old school, after all
Why?
All of it
Um...
Won't you miss it?
I don't want to leave my friends
Teach me!
I'll pass
Sure, leave it to me
I'm not a great student either
I'd like to try it
Looks delicious
I want more time with everyone
I'm worried about transferring
Study in my sleep
Glare at my notes
You'll get there, Tenma
You'll have to beat me first
Don't get hurt
You had me worried too
Was it that intense?
I gave it everything I had
I'd like to go for a drive
I can't take up your time
If it's nothing too wild
I'm looking forward to it
Isn't that dangerous?
Any plans for a road trip?
Let's go to the beach
Let's go to the mountains
Are you worried?
You should tell him off
I hope he makes friends
I'll keep an eye on him
Should I train harder?
I do eat well, though
Your gym sounds intense
I'm interested in the gym
You can do it, Konparu
Keep at it and you'll get there
It's thanks to you, Konparu
Maybe it's all my training
They're totally messing with you
I'd like to come over too
I'll miss you after graduation
I'll miss the school
Honestly, pretty badly
I'll figure something out
I'll be your customer
You won't kick them out?
Maybe try studying?
Don't you play games?
Isn't he in grade school?
Classes are more advanced now
You never get a break
No plans to have fun?
I wonder what's buried there
Is there really treasure?
Maybe a time capsule?
It's starting to feel real
This is exciting
We can't say that yet
The third-years look fired up too
You look tired. Are you okay?
You're taking this seriously
Go see Mirako-senpai
Go to Kira-senpai's cafe
I should look around as boss
Those shades look cool
Goggles might be safer
I'll buy both
Read Kira-senpai's message
Read Mr. Sakaguchi's message
Read Mirako-senpai's message
I don't have much time
I'd like to see Dad
Took over the other classes?
Why do you go it alone?
How about a bandana?
How about a study guide?
Wait until his shift ends
Better to talk at school
Red is fine
I like pink
I'll try
I'm not sure I can do it
That move looked odd, right?
Take the next round
I was surprised
I was happy
I had my hands full
I thought it would be fine
Practice is the only way
Hope you fight him someday
Ask Nozomi-kun for help
Act like at the sports festival
It's fun
It's tough
That's not true
Girls are scared of him
You'll be graduating, right?
If you're free next year
Such a strong sense of justice
You should protect them
You said something
You didn't say anything
Don't you want a girlfriend?
Against going coed?
Prefer an all-boys school?
I'll be more careful next time
My stomach hurts a little
I'm fine, don't worry
Heavy lifting on the field
Detailed work in the classroom
Shopping for supplies
I can handle this
Then I'll take you up on that
Let's all go later
Hot spring ping-pong?
I'm going to take a bath
Let's relax in our room
Follow everyone else's lead
Ask someone who's done it
Go with my instincts""".splitlines()


def main():
    cli=argparse.ArgumentParser()
    cli.add_argument("--write",action="store_true")
    args=cli.parse_args()
    path=WORK/"translation/en/scenario.json"
    merged={r["id"]:r for r in json.loads(path.read_text(encoding="utf8"))}
    source=json.loads((WORK/"source/scenario.json").read_text(encoding="utf8"))
    rows=[r for r in source["rows"] if r["kind"]=="choice"]
    counts=Counter(r["jp"] for r in rows).most_common()
    check(sha(json.dumps(counts,ensure_ascii=False).encode())=="250b15a9643c3b16a97726b8b81d97c1620a4fad5966e15e9c88b2655d21d98d","Choice set changed")
    check(len(counts)==len(LABELS)==205,"Choice count")
    table={jp:en for (jp,_),en in zip(counts,LABELS)}
    for r in rows:
        new=dict(r,en=table[r["jp"]],stage="proofread")
        if r["id"] in merged:
            check(merged[r["id"]]["en"]==new["en"],"Choice conflict "+r["id"])
        else:
            merged[r["id"]]=new
    export(list(merged.values()))
    print(len(rows),len(merged),[(r["id"],merged[r["id"]]["en"]) for r in rows[-4:]])
    if args.write:
        path.write_text(json.dumps(list(merged.values()),ensure_ascii=False,indent=2),encoding="utf8")


if __name__=="__main__":
    main()

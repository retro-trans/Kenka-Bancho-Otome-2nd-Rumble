"""BattleTalk and BattleLoseTalk. Preserve the game's LF/CR pairs and empty slots."""
import json
import re
from scenario import check, sha

TALK = [
    None,
    "Perfect warm-up.\n\rLet's go, Hikaru!",
    "You're up against us,\n\rnot Sagara!",
    "We won't lose to guys who\n\rneed numbers to win.",
    "First things first.\n\rWe'll talk after we beat them.",
    "No clue what's going on, but let's do this!",
    "I'll take you down\n\rand rule Shishiku!!",
    "We'd better hurry and help!",
    "They're adults. Stay sharp.",
    None,
    "We won't let them shut down Shishiku!",
    "Yeah. We'll pay them back\n\rdouble for earlier.",
    "Those bastards trashed our school...\n\rThey'll pay!",
    "Agreed. Let's finish them all right now.",
    "This settles it...\n\rGive me everything you've got!",
    "...You can explain later.",
    None,None,
    "Don't push yourself.\n\rLet's go!",
    "Once we've made you hurt,\n\ryou can tell us everything.",
    "Yeah. You must know something.",
    "Hikaru came too.\n\rStill good to go, Mirako?",
    "Of course. I'm barely getting started!",
    "Watch me, big bro.\n\rI'll show you I don't need you\n\rto protect me forever!",
    "You've got my back.",
    "They ruined the festival for everyone...\n\rHikaru-san, leave this to me!",
    "Don't hold back, Hikaru-san.\n\rI'm going all out to beat you!",
    None,
    "You want a fight? No mercy!",
    "Damn, they just came out swinging...\n\rHikaru-san, let's go!",
    "This should be fun. Show me what you've got, Hikaru!",
    "I'll get back what matters to you.\n\rI owe you that much!",
    "I can't protect you unless I'm stronger...\n\rI'll win and prove I'm the man\n\rwho can keep you safe!",
    "I'm winning this time.\n\rSo give me everything you've got!",
    "Guess we have to...\n\rTenma, let's go!",
    "Yes, sir! Leave it to me!",
    "I'll go in first\n\rand thin them out!",
    "...Stay sharp, Tenma.\n\rThese guys are yakuza.",
]
TALK += TALK[1:9] + TALK[10:16] + TALK[18:27] + TALK[28:38]
TALK[63] = "This should be fun.\n\rShow me what you've got, Hikaru!"
NAMES = dict(zip("ひなこ 斗々丸 金春 天馬 未良子 吉良 希 鳳凰".split(),
                 "Hinako Totomaru Konparu Tenma Mirako Kira Nozomi Houoh".split()))
LOSE = [
    [], ["Heh! Easy, easy!", "I'll fight you again anytime."], ["...", "..."],
    ["I lost...", "No hard feelings."], ["Piece of cake.", "You'll have to make this more fun."],
    ["Claw your way back up.", "Get stronger, okay?"],
    ["Hah! That all you've got?", "Hikaru-san, you don't have to go easy on me."], [],
    ["Seriously?! I won!"], ["Whoa! Talk about an upset!"],
    ["Heh! Second-years aren't so tough!"], ["Hahaha! Too naive!"],
    ["Be a good little errand boy!"], ["Be a good little errand boy!"],
    ["I'm taking the top spot!"], ["Rank means squat in a fight!"],
    ["Serves you right!!"], ["I'm winning this tournament!"],
    ["See that?! That's what I can do!"], ["I can't lose to a junior!"],
    ["Maybe I'm the strongest after all!"], ["Of course I won!"],
    ["Don't ever pick a fight with me again!"], ["Hah! Over already?"],
    ["Get lost and stay gone!"], ["Hyahahaha!!"], ["Dropped you in a second!"],
    ["Heh, did I go too far?"], ["That's what you get for defying an adult."],
    ["You actually thought you could win?"], ["Only death cures stupid!"],
    ["Ha! Pathetic!"], ["Hah! I'll give you points for guts."],
    ["Hahaha! So weak!"], ["That barely warmed me up!"],
    ["I don't waste time on trash like you!"], ["You're no match for me."],
    ["Hahaha! You were wide open!"], ["Get the hell outta here!"],
    ["That was easy!"], ["What a waste of a trip."],
    ["I can almost hear the loser howling!"], ["Stay down!"], ["Hah... Weak, weak!"],
]


def translate(name, raw):
    table = json.loads(raw)
    records = []
    if name == "BattleTalk":
        items = [t for group in table["battleTalkClassAll"] for t in group["TalkData"]]
        check(len(items)==len(TALK), "Unexpected battle count")
        for i,(row,en) in enumerate(zip(items,TALK)):
            if row["Name"]:
                records.append((i,"Name",row["Name"],NAMES[row["Name"]]))
            if en:
                records.append((i,"Mess",row["Mess"],en))
            else:
                check(i==0 or not row["Mess"],"Untranslated battle line")
    else:
        items = table["TalkData"]
        for i,row in enumerate(items):
            keys = [k for k,v in row.items() if k.startswith("Mess") and v]
            values = LOSE[i] if i<len(LOSE) else []
            check(len(keys)==len(values),f"Unexpected defeat message {i}")
            records.extend((i,k,row[k],v) for k,v in zip(keys,values))
    replacements = {}
    entries = []
    for i,key,jp,en in records:
        check(jp.count("\n\r")==en.count("\n\r"),f"Line break changed {name}:{i}")
        check(replacements.setdefault((key,jp),en)==en,"Conflicting repeat")
        entries.append(dict(id=f"{name}:{i}:{key}",jp=jp,en=en,source_sha256=sha(jp.encode()),stage="proofread"))
        items[i][key]=en
    def replace(match):
        key, value = match.group(1),json.loads(match.group(2))
        if (key,value) not in replacements:
            return match.group()
        return match.group()[:match.start(2)-match.start()] + json.dumps(replacements[key,value])
    result = re.sub(r'"(Name|Mess[12]?)"\s*:\s*("(?:[^"\\]|\\.)*")',replace,raw)
    check(json.loads(result)==table,"Battle table mismatch")
    return result,entries

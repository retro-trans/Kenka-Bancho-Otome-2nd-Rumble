"""Translate display captions only. Keep scene names, flags and replay targets intact."""
import calendar
import re
import unicodedata
from scenario import check, sha

STAGES = """Park|Shrine|School Route|Classroom|Gym|Athletic Field|Hallway|Riverbank|Warehouse
Building Exterior|Rooftop|Shopping St.|Main Gate|School Entrance|Infirmary|Station|Living Room|Hinako's Room|Store
Warehouse Interior|Studio|Pool|Konparu Home|Arcade|Office Building|Downtown|Onigashima Room|Kira's Room|Hospital Room
Amusement Park|Stage|Dressing Room|Building Interior|Kira Home|Family Restaurant|Minowa Home|Residential Area|Shop
Recording Studio|Back Alley|Hospital Lobby|Tatami Room|Hotel Lobby|Summer Retreat|Kyoto|Near the Stage|Ring|Stairs
Uramishima Family|Sky|Onigashima Hall|Onigashima Home|Girls' Classroom|Camp Dining Hall|Camp Tatami Room|Onigashima Dining Room
Hinako's Room 2|Hikaru's Room|Villa|Beach|Back Passage|Houoh's Home|Campsite|Gym|Masakari Family|Ski Resort
School Trip Hotel|Karaoke|Library|Beach Hut|River|Forest|Hill|Banquet Hall|Festival|Mirako's Room|School Side
Building Entrance|Masakari Warehouse|Store Rooftop|Inside the Warehouse|Gate Construction|School Library|Overcast Riverbank""".replace("\n","|").split("|")
NAMES = {"斗々丸":"Totomaru","金春":"Konparu","吉良":"Kira","未良子":"Mirako",
         "鳳凰":"Houoh","天馬":"Tenma","ひかる":"Hikaru","坂口":"Sakaguchi"}
TIMES = {"朝":"AM","昼":"Day","夕":"Eve","夜":"Night"}
PAIR = {"斗々丸・金春":"Toto & Kon","吉良・未良子":"Kira & Mira","鳳凰・天馬":"Hou & Ten",
        "鳳凰・坂口":"Hou & Saka","ひかる・坂口":"Hikaru & Saka"}


def replay_title(source):
    text = unicodedata.normalize("NFKC",source).replace(" ","")
    if text.startswith("クリア特典"):
        return "Bonus: "+PAIR[text[5:]]
    if "個別イベント" in text:
        who, number = text.split("個別イベント")
        return (NAMES[who]+" Event "+number).strip()
    if "会話イベント" in text:
        who, month = text.split("会話イベント")
        month, number = month.split("月")
        return ((NAMES[who]+" " if who else "")+"Talk "+calendar.month_abbr[int(month)]+" "+number).strip()
    if text.endswith("BADEND"):
        return calendar.month_abbr[int(text.split("月")[0])]+" Bad End"
    match = re.fullmatch(r"(.*?)(\d+)月(\d+)日(.*)",text)
    check(match is not None,source)
    who,month,day,suffix = match.groups()
    date = f"{int(month)}/{int(day)}"
    prefix = PAIR.get(who,NAMES.get(who,who))
    tail = PAIR.get(suffix,suffix)
    if suffix[:1] in TIMES:
        tail = (TIMES[suffix[0]]+" "+suffix[1:]).strip()
    check(prefix.isascii() and tail.isascii(), source)
    return " ".join(v for v in (prefix,date,tail) if v)


def translate(name, raw):
    if name=="stage":
        pattern = r'("stageName"\s*:\s*")([^"]+)(")'
    elif name=="replaylist":
        pattern = r'("title"\s*:\s*")([^"]+)(")'
    else:
        pattern = r"(?m)^(kboTEXT[^,\r\n]*,)([^,\r\n]+)(,)"
    rows = []
    def replace(match):
        jp = match[2]
        index = len(rows)
        en = STAGES[index] if name=="stage" else replay_title(jp)
        rows.append(dict(id=f"menu:{name}:{index}",jp=jp,en=en,stage="proofread",
                         source_sha256=sha(jp.encode())))
        return match[1]+en+match[3]
    output = re.sub(pattern,replace,raw)
    check(len(rows)==(len(STAGES) if name=="stage" else 323 if name=="replaylist" else raw.count("kboTEXT")), name)
    check(re.sub(pattern,r"\1\3",raw)==re.sub(pattern,r"\1\3",output),name)
    return output,rows

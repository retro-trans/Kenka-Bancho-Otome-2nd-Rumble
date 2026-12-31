"""Keep the speaker key and use the script's slash syntax for the visible name."""
import json
import re
import unicodedata
from scenario import WORK, check, sha

LABELS = """真逆利組幹部|Gang Executive
全員|Everyone
蛇川宗男|Muneo Hebikawa
1年ヤンキー|First-Year Punk
2年ヤンキー|Second-Year Punk
3年ヤンキー|Third-Year Punk
コトコ|Kotoko
園長|Director
男の子|Boy
女の子|Girl
子供たち|Children
2年ヤンキー達|Second-Years
1年ヤンキー達|First-Years
金春由加|Yuka Konparu
鬼ヶ島組組員達|Onigashima Men
鬼ヶ島組組員|Onigashima Man
主婦|Housewife
女子高生|Schoolgirl
男子高校生|Schoolboy
若い女|Young Woman
若い男|Young Man
ひかるのファン|Hikaru Fan
モモ|Momo
アンズ|Anzu
サラリーマン|Office Worker
???|???
真逆利組組員達|Gang Members
葦加羅の用心棒|Bodyguard
葦加羅社員|Employee
屋台のオヤジ|Vendor
チンピラ|Thug
琴吹女子生徒|Kotobuki Girl
斗々丸・金春|Totomaru & Konparu
男性客|Male Customer
虎太郎|Kotaro
対戦相手|Opponent
観戦の男子高生|Spectator
ゲーセンの店長|Arcade Manager
金春実|Minoru Konparu
金春友子|Tomoko Konparu
金春正|Tadashi Konparu
金春弟妹たち|Konparu Kids
真逆利組組員|Gang Member
スタッフ|Staff
監督|Director
番組P|Producer
星乃阿久斗|Akuto Hoshino
下っ端役|Henchman
琴吹理事長|Kotobuki Chair
波須高ヤンキー|Hasu High Punk
通行人男|Passerby
琴吹女子|Kotobuki Girl
篠原綾芽|Ayame Shinohara
観客|Spectators
女性客|Female Customer
男子学生|Male Student
通行人|Passerby
天馬の祖父|Tenma's Grandpa
モモ・アンズ|Momo & Anzu
鬼ヶ島勇|Isamu Onigashima
郷都の高校生|Kyoto Student
烏丸高男子|Karasuma Student
一同|Everyone
校長|Principal
作業員|Worker
山本龍夫|Tatsuo Yamamoto
エキストラ|Extra
波須高トップ|Hasu High Boss
前川剛|Tsuyoshi Maekawa
菊川智也|Tomoya Kikukawa
工藤尚宏|Naohiro Kudo
水着女子|Girl in Swimsuit
おじいさん|Old Man
放送作家|TV Writer
花屋の店員|Florist
アクション講師|Stunt Coach
ブティック店員|Boutique Clerk
担任|Homeroom Teacher
本屋の店主|Bookseller
花屋の女店主|Flower Shop Owner
八百屋の店主|Greengrocer
魚屋の店員|Fishmonger
他校の男子|Other Schoolboy
ゲーセン店員|Arcade Clerk
ゾンビ|Zombie
ソンビ?|Zombie?
立里恭弥|Kyoya Tatsusato
2年生達|Second-Years
喫茶店の店長|Cafe Manager
獅子吼生?|Shishiku Student?
お化け|Ghost
二人|Both
子供|Child
子犬|Puppy
天馬の祖母|Tenma's Grandma
鳳凰・天馬|Houoh & Tenma
葦加羅幹部|Executive
横柄な客|Rude Customer
真逆利組組長|Gang Boss
箕輪憲明|Noriaki Minowa
若い警官|Young Officer
年配の警官|Older Officer
ヤンキー達|Punks
番組スタッフ|TV Staff
教頭|Vice Principal
葦加羅幹部社員|Senior Executive
不審な男|Suspicious Man
おばあさん|Old Woman
書店の店主|Bookseller
飲食店の店員|Server
ゲーセンの店員|Arcade Clerk
服屋の店員|Clothing Clerk
男性リポーター|Reporter
祭りの客|Festival Guest
射的屋のアニキ|Shooting Booth Guy
女性タレント|TV Star
男性プロデューサー|Producer
担当|Manager
1年梅組トップ|Plum Class Boss
梅組ヤンキー|Plum Class Punk
教師|Teacher
ショップ店員|Shop Clerk
店員|Clerk
ファン|Fan
商店街の人|Shopkeeper
3年担任|Third-Year Teacher
男子高生|Schoolboy
轟|Todoroki
おじさん|Middle-Aged Man
牧田順一|Junichi Makita
女子高校生|Schoolgirl
ヤクザ|Yakuza
ヤンキー|Punk
商店街の住人|Local
スーツの男|Man in a Suit
カメラマン|Cameraman
店長|Manager
未良子ファン|Mirako Fan
未良子ファン達|Mirako Fans
チケット販売員|Ticket Seller
医者|Doctor
取材クルー|News Crew"""
MAPPING = dict(s.split("|") for s in LABELS.splitlines())
for person in json.loads((WORK/"glossary/kenka.json").read_text(encoding="utf8"))["characters"]:
    MAPPING[person["jp"]]=person["en"]


def visible(key):
    name = unicodedata.normalize("NFKC", key.split("/")[-1])
    stem = re.sub(r"\s*\d+$","",name)
    suffix = name[len(stem):].strip()
    return MAPPING[stem]+(" "+suffix if suffix else "")


def change(scene, script, export):
    lines = script.splitlines(keepends=True)
    for i,line in enumerate(lines):
        if not line.startswith("【"):
            continue
        key, sep, tail = line[1:].partition("】")
        check(sep and key,"Invalid speaker "+scene)
        if key=="player":
            continue
        name = visible(key)
        export.append(dict(id=f"{scene}:{i+1}:speaker",jp=key,en=name,
                           stage="draft",source_sha256=sha(key.encode())))
        lines[i] = "【"+key.split("/")[0]+"/"+name+"】"+tail
    return "".join(lines)

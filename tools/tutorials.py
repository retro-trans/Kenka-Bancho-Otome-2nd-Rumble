"""Translate the illustrated help screens and mission cards in the CG bundle."""
from io import BytesIO
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from scenario import APP, BUILD, WORK, UnityPy, check, sha
from strip_jp import export
from unity_assets import archive

ASSET = Path("Media/StreamingAssets/cg/cg01")
SOURCE = "ea422b0288a0a76a68e88b1e74878b237d4e77a017a71a7e495a6169e18f6e00"
PAGES = {
    "a-1": ("Map Selection", """
Choose between the School and Town maps.
After school, press L or R to switch maps
when both are available.
Some days and times have no free activities.""", """
Each icon marks a different kind of event.
Select a place and press Circle or tap it to go there.
A character icon tells you who you'll meet
at that location."""),
    "b-1": ("1   Choose an Expression", """
Staring someone down is how you challenge them to a fight.

Three of nine expressions appear at random.
Your choice determines which taunt you'll get in the next round.
Choose Hit to skip the taunt round and go straight to the fight.
You'll start at a disadvantage if you do."""),
    "b-2-1": ("2-1   Memorize the Taunt", """
Intimidate your opponent with a fierce taunt.
This is the phrase you'll need to repeat in the taunt round.
You'll only see it once, so remember it!"""),
    "b-2-2": ("2-2   Taunt Round", """
Choose the words that match the taunt you just saw.
Use Circle, Cross, Triangle and Square to pick your answers.
Watch the timer! There are also hidden taunts
that differ from the one you were shown."""),
    "b-2-3": ("2-3   Taunt Results", """
You'll see the taunt you put together.
Get it right to start the fight with an advantage.
Choose the wrong words or run out of time
and you'll start at a disadvantage.""", """
Your opponent reacts to your taunt.
Their response depends on whether you got it
right and on the words you chose."""),
    "b-3-1": ("3-1   One-on-One", """
Fight one opponent at a time.

Move with the D-pad or left stick.
You'll land a hit when your opponent is inside the red area in front of you.
Press Circle to attack. Press it three times in a row for a combo.
The skill gauge fills over time and when you land or take hits.
When the skill icon lights up, press Triangle to unleash a special move."""),
    "b-3-2": ("3-2   Group Fight", """
Fight alongside your allies against a group of enemies.

Your allies join the fight, but you only control your own character.
More enemies may join after the fight starts.

The fight continues if an ally falls, but you lose if you're knocked out.
Defeat every opponent before time runs out to win."""),
    "b-3-3": ("3-3   Fight Results", """
Win a fight to raise your Guts. If you lose, choose Get Up to try again.

Fights you start by choosing Stare Down are optional encounters.
You can fight people who normally avoid battles, or even beat
the legendary Houoh Onigashima. These wins don't change the story.
To make a win count in the story, beat them in a main story fight.
Main story battles don't raise Guts."""),
    "c-1": ("Events", """
Choose Talk or Stare Down.

Talk to spend time with the character.
Stare Down to challenge them to a fight.""", """
To enter a character's route, choose their
individual event on the map.
Raise their affection to unlock these events.
Choose Talk when you meet them to grow closer.
The effect shown above appears
when their affection is high."""),
    "c-2": ("Missions", """
The story will give you missions to complete.
Meet each mission's requirements by the deadline.

Look for the red exclamation mark on the map.
Miss the deadline and it's game over."""),
    "d-1": ("Guts and Grace", """
Your Guts and Grace reflect your masculine and feminine sides.
Your choices in the story, encounters and individual events
can raise either stat.
Winning fights in encounters also raises Guts.

Your ending depends on your Guts and Grace levels."""),
}

MISSIONS = {
    "4": "Fight off the first-years who mistook you for their target.",
    "5": "Settle the dispute between the first-years and rival students!",
    "6": "Before the June 8 sports festival, help the second-years\nfend off attacks from the first-years.",
    "7": "Win the fight for the somen noodles and claim your prize!",
}


def mission(image, number, font):
    heading = (345,171,597,217)
    objective = (114,231,846,310)
    instruction = (49,321,910,358)
    erase(image,heading)
    erase(image,objective)
    erase(image,instruction,"ink")
    write(image,font,heading,"New Mission",32)
    write(image,font,objective,MISSIONS[number],27)
    write(image,font,instruction,"Select the red exclamation mark on the map, then win the fight.",20)


def write(image, font_data, box, text, size, color="black", align="center", angle=0):
    x, y, right, bottom = box
    width, height = right-x, bottom-y
    label = Image.new("RGBA", (width,height))
    draw = ImageDraw.Draw(label)
    while size >= 7:
        font = ImageFont.truetype(BytesIO(font_data), size)
        a,b,c,d = draw.multiline_textbbox((0,0), text, font=font, spacing=3, align=align)
        if c-a <= width-2 and d-b <= height-2:
            break
        size -= 1
    check(size >= 7, text)
    left = 1 if align == "left" else (width-c+a)//2
    draw.multiline_text((left-a,(height-d+b)//2-b),text,font=font,fill=color,spacing=3,align=align)
    if angle:
        label = label.rotate(angle,Image.Resampling.BICUBIC,expand=True)
    image.paste(label,((x+right-label.width)//2,(y+bottom-label.height)//2),label)


def erase(image, box, mode="dark"):
    pixels = np.array(image.crop(box))
    if mode == "ink":
        mask = pixels[:,:,:3].min(axis=2) < 165
    elif mode == "dark":
        mask = pixels[:,:,:3].max(axis=2) < 175
    elif mode == "white":
        mask = pixels[:,:,:3].min(axis=2) > 140
    else:
        mask = pixels[:,:,0] > 140 if mode == "red" else pixels[:,:,2] > 135
        mask &= pixels[:,:,1] < 140
    mask = cv2.dilate(mask.astype("uint8"),np.ones((5,5),dtype="uint8"))
    pixels[:,:,:3] = cv2.inpaint(pixels[:,:,:3].copy(),mask,4,cv2.INPAINT_TELEA)
    image.paste(Image.fromarray(pixels),box)


def render(image, page, font):
    title, *body = PAGES[page]
    if page == "a-1":
        for area, label in [((145,226,240,247),"Shishiku Academy"),((532,255,645,280),"Shishiku Academy"),
                            ((86,365,180,388),"City Map")]:
            erase(image,area,"ink")
            write(image,font,area,label,10,"#886238")
        for area,label in [((240,155,273,168),"Gate"),((329,133,361,146),"Gym"),
                           ((547,168,583,183),"Hallway"),((648,172,685,186),"Gate"),
                           ((761,144,799,159),"Gym"),((772,106,809,119),"Field"),
                           ((289,290,320,304),"Station"),((197,320,234,334),"Shops")]:
            erase(image,area,"white")
            write(image,font,area,label,8,"white")
        for area in [(149,92,180,114),(535,94,573,119),(84,234,115,256)]:
            erase(image,area,"ink")
            write(image,font,area,"4",16,"#96703a")
        for area, label in [((415,157,431,177),"Town"),((82,299,97,321),"School")]:
            ImageDraw.Draw(image).rectangle(area,fill="#111")
            x,y,right,bottom = area
            write(image,font,(x-9,y+5,right+9,bottom-5),label,8,"white",angle=90)
        for area in [(382,237,431,247),(818,270,876,281),(318,378,366,388)]:
            ImageDraw.Draw(image).rectangle(area,fill="#a52716")
            write(image,font,area,"Select   OK",7,"white")
        for box, caption in [((108,23,403,68),"Map Selection"),((556,23,852,68),"Map Icons")]:
            erase(image,box)
            write(image,font,box,caption,29)
        for box, caption in [((60,404,462,497),body[0]),((492,288,908,391),body[1])]:
            erase(image,box)
            write(image,font,box,caption.strip(),16)
        for i,caption in enumerate(("Individual character event","Main character   •   Talk or fight",
                                    "Other character   •   Talk or fight","Mission")):
            box = (540,402+27*i,896,425+27*i)
            erase(image,box)
            write(image,font,box,caption,15,align="left")
        for box, caption in [((73,93,128,124),"School"),((384,316,430,344),"Town")]:
            erase(image,box)
            write(image,font,box,caption,16)
        return
    header = (306,15,654,65) if page == "c-1" else (265,14,695,66)
    erase(image,header)
    write(image,font,header,title,34)
    if len(body)==2:
        top = 349 if page=="c-1" else 329
        for box,caption in zip([(52,top,474,476),(486,top,920,476)],body):
            erase(image,box)
            write(image,font,box,caption.strip(),16)
    else:
        top = 366 if page.startswith("b-2") or page=="b-1" else 343
        box = (52,top,908,521)
        erase(image,box,"ink" if page in ("b-2-2","c-2") else "dark")
        write(image,font,box,body[0].strip(),18)
    if page == "b-2-3":
        erase(image,(600,489,898,519))
        write(image,font,(566,488,898,520),"Only this group fight includes a taunt round.",13)
    if page == "c-1":
        for box,caption in [((86,79,253,109),"Encounters"),((540,79,729,109),"Individual Events")]:
            erase(image,box)
            write(image,font,box,caption,22,align="left")
    if page in ("b-3-1","b-3-2"):
        boxes = [(102,50,219,99),(726,72,854,119)] if page=="b-3-1" else [(82,198,251,233),(706,221,871,257)]
        captions = ("You","Opponent") if page=="b-3-1" else ("Your ally","Enemy ally")
        for box,caption,mode,color in zip(boxes,captions,("red","blue"),("#cb342f","#20479d")):
            erase(image,box,mode)
            write(image,font,box,caption,33,color)
    examples = {
        "b-2-1": [((300,199,491,241),"I'll win!",28,"white",12),
                  ((471,203,670,245),"On my honor!",24,"white",12)],
        "b-2-2": [((316,127,374,156),"I'll win!",12),((559,211,613,240),"Victory!",11),
                  ((305,269,373,299),"First prize!",11),((539,292,606,318),"Gold medal!",10)],
        "b-2-3": [((222,164,422,226),"I'll win! On my honor!",15,"black",11),
                  ((547,148,648,198),"That's a fair\nhandicap!",12)],
        "c-1": [((222,190,298,204),"Talk",10,"white"),((222,255,303,270),"Stare Down",10,"white")],
        "c-2": [((171,266,245,283),"Totomaru",10,"white"),
                ((165,289,414,333),"Let's take on everyone who\ncomes after us! Sounds fun!",12),
                ((628,184,743,208),"New Mission",13),((575,213,810,241),"Beat the first-year challengers",12),
                ((511,245,867,261),"Select the red icon on the map and win the fight.",10)],
        "d-1": [((363,259,442,276),"Totomaru",10,"white"),
                ((354,285,626,328),"Who do you think you're talking to?\nI'm not gonna crack before you!",12)],
    }
    if page == "b-2-1":
        erase(image,(298,174,682,261),"white")
    if page == "c-2":
        erase(image,(511,244,867,262),"ink")
    if page == "b-2-2":
        erase(image,(642,108,680,129),"dark")
        write(image,font,(642,108,680,129),"Left",9,"#77542b",angle=-12)
        erase(image,(670,147,692,166),"dark")
        write(image,font,(670,147,692,166),"s",13,"#77542b")
    if page == "b-1":
        sample = WORK/"ui/help-sample.png"
        with Image.open(sample) as frame:
            image.paste(frame.resize((452,256),Image.Resampling.LANCZOS),(254,98))
    if page == "d-1":
        for x,y,r in [(682,107,19),(800,228,45)]:
            draw = ImageDraw.Draw(image)
            box = (x-r,y-r,x+r,y+r)
            draw.pieslice(box,90,270,fill="#166db4")
            draw.pieslice(box,270,90,fill="#c33a76")
            if r < 20:
                continue
            for area,word in [((x-r+2,y-r//2,x,y+r//2),"Guts"),((x,y-r//2,x+r-2,y+r//2),"Grace")]:
                write(image,font,area,word,r//3,"white")
    for box,caption,size,*settings in examples.get(page,[]):
        color = settings[0] if settings else "black"
        angle = settings[1] if len(settings)>1 else 0
        if page != "b-2-1":
            erase(image,box,"white" if color=="white" else "dark")
        write(image,font,box,caption,size,color,angle=angle)


def main():
    source=(APP/ASSET).read_bytes()
    check(sha(source)==SOURCE,"Wrong CG bundle")
    env=UnityPy.load(source)
    data=next(v for k,v in archive(APP/"archive.psarc") if k=="Media/resources.assets")
    font=next(bytes(o.read().m_FontData) for o in UnityPy.load(data).objects
              if o.type.name=="Font" and o.peek_name()=="FOT-RodinPro-DB_dyn")
    stream=next(v for k,v in env.file.files.items() if k.endswith(".resS"))
    raw=stream.bytes
    edited=bytearray(raw)
    records=[]
    for obj in env.objects:
        if obj.type.name!="Texture2D" or not obj.peek_name().startswith(("ev_kbo_","ev_mission_")):
            continue
        tex=obj.read()
        page=tex.m_Name.removeprefix("ev_kbo_")
        info=tex.m_StreamData
        start=info.offset
        end=start+info.size
        mode={3:"RGB",4:"RGBA"}[tex.m_TextureFormat]
        check((tex.m_Width,tex.m_Height,tex.m_MipCount)==(960,544,1),page)
        image=Image.frombytes(mode,(960,544),raw[start:end]).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        if page.startswith("ev_mission_"):
            number=page.split("_")[-1]
            mission(image,number,font)
            description="New Mission\n"+MISSIONS[number]+"\nSelect the red exclamation mark on the map, then win the fight."
        else:
            render(image,page,font)
            description="\n".join(PAGES[page])
        image.save(WORK/"qa"/(tex.m_Name+"-en.png"))
        encoded=image.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes()
        check(len(encoded)==info.size,page)
        edited[start:end]=encoded
        records.append(dict(id="tutorial:"+page,source_sha256=sha(raw[start:end]),
                            en=description,stage="proofread"))
    check(len(records)==len(PAGES)+len(MISSIONS),"Tutorial inventory")
    export(records)
    print(len(records),"tutorials")
    if "--write" not in sys.argv:
        return
    from UnityPy.streams import EndianBinaryReader
    replacement=EndianBinaryReader(bytes(edited))
    replacement.flags=stream.flags
    env.file.files[next(k for k in env.file.files if k.endswith(".resS"))]=replacement
    bundle=env.file.save(packer="original")
    check_env=UnityPy.load(bundle)
    check_stream=next(v for k,v in check_env.file.files.items() if k.endswith(".resS"))
    check(check_stream.bytes==edited,"CG stream mismatch")
    check({o.path_id:sha(o.get_raw_data()) for o in env.objects}==
          {o.path_id:sha(o.get_raw_data()) for o in check_env.objects},"CG metadata changed")
    dest=WORK/"qa"/BUILD/ASSET
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_bytes(bundle)
    (WORK/"translation/en/tutorials.json").write_text(json.dumps(records,indent=2),encoding="utf8")
    print(dest,sha(bundle))


if __name__=="__main__":
    main()

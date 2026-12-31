"""Localize the name card, replay list and gallery without moving sprites."""
from io import BytesIO
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from scenario import APP, BUILD, WORK, UnityPy, check, sha
import cv2
import etcpak
import numpy as np
from strip_jp import export
from unity_assets import archive

FILES = {
    Path("Media/sharedassets12.assets.resS"): "3f9da63ef3a19768076394517a5bbada4fd28bd9f142c0cd6a679020d8abafa6",
    Path("Media/sharedassets14.assets.resS"): "fc85acca0f162c605d0864494af75ad02794d8b96d5e343fb338667b39182073",
    Path("Media/sharedassets4.assets.resS"): "740ea1588db645c9c76bb39cc3481f4303cc66e6ee3c87ef845b5419c81a07c7",
}
NAMES = {"toto":"Totomaru","kon":"Konparu","kira":"Kira","mira":"Mirako",
         "hou":"Houoh","ten":"Tenma","hoka":"Other"}
GOLD = "#896333"
GUIDE = "✚  Select       ○  Confirm       ×  Back"


def caption(image, box, text, fontdata, size, color, background=False, edge=False):
    x,y,r,b = box
    tile = image.crop(box)
    if background:
        pixels = np.array(tile)
        rgb = pixels[:,:,:3].copy()
        if color == "white":
            mask = rgb[:,:,0] > 90
        elif edge:
            mask = np.minimum(rgb[:,:,0],rgb[:,:,1]) < 100
        elif color == "#342722":
            mask = rgb[:,:,0].astype("int16")+rgb[:,:,1]<285
            mask |= (rgb[:,:,2] < 145) & (rgb[:,:,0] < 125)
        elif color == GOLD:
            mask = rgb[:,:,2] < 175
        else:
            mask = rgb[:,:,0] < 136
        mask = cv2.dilate(mask.astype("uint8"),np.ones((5,5),dtype="uint8"))
        pixels[:,:,:3] = cv2.inpaint(rgb,mask,4,cv2.INPAINT_TELEA)
        tile = Image.fromarray(pixels)
    else:
        tile.paste((0,0,0,0),(0,0,r-x,b-y))
    draw = ImageDraw.Draw(tile)
    stroke = 2 if edge else 0
    while size>=10:
        font = ImageFont.truetype(BytesIO(fontdata),size)
        a,t,c,d = draw.textbbox((0,0),text,font=font,stroke_width=stroke)
        if c-a<=r-x-2 and d-t<=b-y-2:
            break
        size-=1
    check(size>=10,text)
    draw.text(((r-x-c-a)//2,(b-y-d-t)//2),text,font=font,fill=color,
              stroke_width=stroke,stroke_fill="#fff2c5")
    image.paste(tile,box)


def changes(name,w,h):
    if name=="kbo2_name_bg":
        return [
            ((3,28,128,72),"Name",33,"#24201c",True,True),
            ((250,46,550,86),"Student ID",25,GOLD,True),
            ((144,138,208,164),"Name",15,GOLD,True),
            ((410,471,758,496),"This certifies that the bearer is a student.",15,GOLD,True),
            ((164,499,804,530),"✚  Select     ○  Enter     △  Reset     ×  Back     START  Confirm name",17,GOLD,True),
        ]
    if name=="kbo2_scenesaisei_wakusetsumei":
        return [((226,387,622,442),GUIDE,19,GOLD)]
    if name=="kbo2_ongakukansyou_wakusetumei":
        return [((105,213,748,270),"✚  Select     ○  Play / Pause     □  Playback mode     ×  Stop / Back",17,GOLD)]
    if name=="still_ui":
        return [((60,43,771,84),"L / R  Image    ○  Variant    △  Replay    □  Hide controls    ×  Back",19,"white")]
    if name=="kbo2_gazousyu_specsousa":
        return [((100,0,w,h),GUIDE,17,GOLD)]
    if name=="kbo2_gazousyu_sousa_stiru":
        return [((0,0,w,h),"○  Variant    ×  Back    □  Hide controls    L / R  Image",17,GOLD)]
    if "_gazousyu_tab_" in name:
        return [((3,h-35,w-4,h-7),NAMES[name.split("_")[-2]],17,"#342722",True)]
    labels = {"kbo2_scenesaisei_icon":"Replay","kbo2_ongakukansyou_icon":"Music",
              "kbo2_dougakansyo_icon":"Movies","kbo2_gazousyu_icon":"Gallery"}
    if name in labels:
        return [((4,12,128,87),labels[name],28,"#211916",True,True)]
    return []


def name_form(image,x,y,font):
    """Join the two halves of the key grid and draw the school seal in English. Returns the changed boxes."""
    image.paste(image.crop((x+366,y+203,x+376,y+468)),(x+387,y+203))
    seal = x+790,y+235,x+886,y+329
    draw = ImageDraw.Draw(image)
    draw.rectangle((seal[0],seal[1],seal[2]-1,seal[3]-1),fill="#c8141e")
    face = ImageFont.truetype(BytesIO(font),15)
    for i,line in enumerate(("KOTOBUKI","GIRLS'","HIGH")):
        draw.text((x+838,y+253+29*i),line,font=face,fill="white",anchor="mm")
    return (x+387,y+203,x+397,y+468),seal


def main():
    assets = {str(p).replace("\\","/")[:-5]:p for p in FILES}
    data = {k:v for k,v in archive(APP/"archive.psarc") if k in assets or k=="Media/resources.assets"}
    font = next(bytes(o.read().m_FontData) for o in UnityPy.load(data["Media/resources.assets"]).objects
                if o.type.name=="Font" and o.peek_name()=="FOT-RodinPro-EB_dyn")
    entries = []
    for asset,path in assets.items():
        env = UnityPy.load(data[asset])
        atlas = dict(next(o.read().m_RenderDataMap for o in env.objects if o.type.name=="SpriteAtlas"))
        tex = next(o.read() for o in env.objects if o.type.name=="Texture2D")
        w,h = tex.m_Width,tex.m_Height
        raw = (APP/path).read_bytes()
        check(sha(raw)==FILES[path] and len(raw)==w*h,"Unexpected atlas "+asset)
        image = Image.frombytes("RGBA",(w,h),raw,"bcn",3).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        output = bytearray(raw)
        edited = set()
        for obj in env.objects:
            if obj.type.name!="Sprite":
                continue
            name = obj.peek_name()
            item = atlas[obj.read().m_RenderDataKey]
            r = item.textureRect
            x,y,width,height = map(round,(r.x,h-r.y-r.height,r.width,r.height))
            if name=="kbo2_name_bg":
                for box in name_form(image,x,y,font):
                    entries.append(dict(id=f"{name}:form{box[0]-x}",en="KOTOBUKI GIRLS' HIGH" if box[0]-x==790 else "Joined key grid",
                                        source_sha256=sha(raw),stage="draft",rect=box))
                    edited.update((u,v) for u in range(box[0]//4,(box[2]+3)//4) for v in range(box[1]//4,(box[3]+3)//4))
            for index,(bounds,label,size,color,*style) in enumerate(changes(name,width,height)):
                left,top,right,bottom = bounds
                check(0<=left<right<=width and 0<=top<bottom<=height,name)
                box = x+left,y+top,x+right,y+bottom
                entries.append(dict(id=f"{name}:{index}",en=label,source_sha256=sha(image.crop(box).tobytes()),
                                    stage="draft",rect=box))
                if name == "kbo2_gazousyu_tab_kira_on":
                    # The original glyphs fill the whole strip and leave no clean
                    # pixels for inpainting. Copy the blue texture above them.
                    image.paste(image.crop((box[0],y+2,box[2],y+30)),(box[0],box[1]))
                caption(image,box,label,font,size,color,*style)
                edited.update((u,v) for u in range(box[0]//4,(box[2]+3)//4) for v in range(box[1]//4,(box[3]+3)//4))
        for u,v in edited:
            block = image.crop((4*u,4*v,4*u+4,4*v+4)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
            offset = ((h//4-1-v)*w//4+u)*16
            output[offset:offset+16] = etcpak.compress_bc3(block.tobytes(),4,4)
        preview = Image.frombytes("RGBA",(w,h),output,"bcn",3).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        preview.save(WORK/"qa"/(path.name.split(".")[0]+"-en.png"))
        dest = WORK/"qa"/BUILD/path
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(output)
        print(path, len(edited), sha(output))
    export(entries)
    (WORK/"translation/en/extras.json").write_text(json.dumps(entries,ensure_ascii=False,indent=2),encoding="utf8")
    print(len(entries),"captions")


if __name__=="__main__":
    main()

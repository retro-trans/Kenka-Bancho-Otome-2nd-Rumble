"""Localize the map bubbles, story menu, skip indicators and backlog controls."""
from io import BytesIO
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
from config_menu import get_atlas, etcpak
from scenario import UnityPy, WORK, APP, check, sha
from unity_assets import archive

PLACES = {
    "shishiku":"Shishiku", "oodori":"Main Street", "jinja":"Shrine",
    "kouen":"Park", "eki":"Station", "shotengai":"Shopping St.",
    "conbini":"Store", "kasenjiki":"Riverbank", "iriguti":"Entrance",
    "okujo":"Rooftop", "kyoushitsu":"Classroom", "ground":"Athletic Field",
    "roka":"Hallway", "komon":"Main Gate", "taiikukan":"Gym",
}
MENU = {
    "save":"Save","load":"Load","title":"Title","settei":"Options",
    "sinario":"Replay","playexit":"End Replay",
}


def label(name):
    if name.startswith("kbo2_map_month_"):
        return name.split("_")[-1][1:].title()
    if "_fukidashi_" in name:
        return PLACES[name.split("_")[-2]]
    if name.startswith(("kbo2_option_","kbo2_optinon_")) and name.endswith(("_on","_off")):
        return MENU[name.split("_")[-2]]
    return {
        "kbo2_BG_kihonsousa":"Controls",
        "kbo2_map_school_bg":"Shishiku Academy",
        "kbo2_map_town_bg":"City Map",
        "kbo2_UI_map_yazirushi_l":"School",
        "kbo2_UI_map_yazirushi_r":"Town",
        "skip&auto_kyouseiskip":"» SKIP ALL",
        "skip&auto_kidokuskip":"» SKIP READ",
        "kbo2_backlog_setsumei":"✚  Select       ○  Play Voice       ×  Back       △  Rewind",
    }.get(name)


def background(tile, name, title, fontdata):
    if name=="kbo2_BG_kihonsousa":
        regions=[
            (25,10,225,64,36,"Controls","white"),
            (573,64,770,87,17,"Quick Save","black"),
            (573,88,770,111,17,"Quick Load","black"),
            (573,152,820,176,17,"Move cursor","black"),
            (573,177,820,201,17,"Open backlog","black"),
            (573,240,820,264,17,"Open menu","black"),
            (573,264,820,288,17,"Show controls","black"),
            (573,288,820,312,17,"Advance dialogue","black"),
            (573,312,820,337,17,"Hide text box","black"),
            (573,382,820,406,17,"Toggle Auto","black"),
            (573,406,820,430,17,"Toggle Skip","black"),
            (573,457,820,482,17,"Skip to next choice","black"),
            (885,518,931,542,16,"Back","white"),
        ]
        for y,caption in [(38,"L / R"),(125,"D-pad"),(213,"Face Buttons"),(355,"Start / Select"),(429,"Left Stick Up")]:
            regions.append((782,y+1,915,y+16,12,caption,"white"))
    else:
        regions=[
            (102,480,338,538,29,title,"#ab854e"),
            (823,521,869,544,14,"Select","white"),
            (910,521,961,544,14,"Confirm","white"),
        ]
    for left,top,right,bottom,size,text,color in regions:
        box=left,top,right,bottom
        rgb=np.array(tile.crop(box))
        if color=="white":
            mask=rgb[:,:,1]>145
        elif color=="black":
            mask=rgb[:,:,0]<140
        else:
            mask=rgb[:,:,2]<135
        mask=cv2.dilate(mask.astype("uint8"),np.ones((3,3),dtype="uint8"))
        rgb[:,:,:3]=cv2.inpaint(rgb[:,:,:3].copy(),mask,3,cv2.INPAINT_TELEA)
        tile.paste(Image.fromarray(rgb),box)
        draw=ImageDraw.Draw(tile)
        while size>9:
            font=ImageFont.truetype(BytesIO(fontdata),size)
            a,b,c,d=draw.textbbox((0,0),text,font=font)
            if c-a<=right-left-2 and d-b<=bottom-top-2:
                break
            size-=1
        x=left+1 if color=="black" else (left+right-c-a)//2
        draw.text((x,(top+bottom-d-b)//2),text,font=font,fill=color)


def render(tile,name,text,fontdata):
    w,h=tile.size
    if name.startswith("kbo2_map_month_"):
        # Keep the existing English month banner and center its numeral.
        numeral=tile.crop((0,34,51,h))
        tile.paste((0,0,0,0),(0,34,96,h))
        tile.paste(numeral,(24,34))
        return
    if name.endswith("_bg") or name=="kbo2_BG_kihonsousa":
        background(tile,name,text,fontdata)
        return
    if "_yazirushi_" in name:
        y=82 if text=="School" else 86
        tile.paste((0,0,0,255),(12,77,48,185))
        font=ImageFont.truetype(BytesIO(fontdata),17)
        draw=ImageDraw.Draw(tile)
        for i,char in enumerate(text.upper()):
            draw.text((30,y+9+i*15),char,font=font,fill="#f4483a",anchor="mm")
        return
    params=dict(fill="black",stroke_width=0)
    if "_fukidashi_" in name:
        active=name.endswith("_on")
        rgb=np.array(tile)
        x,y,r,b=(23,16,138,43) if active else (20,13,131,37)
        pixels=rgb[y:b,x:r]
        mask=pixels[:,:,0]<175 if active else pixels[:,:,1]>40
        mask &= pixels[:,:,3]>224
        pixels[mask]=[236,66,54,255] if active else [0,0,0,255]
        tile.paste(Image.fromarray(rgb))
        params["fill"]="black" if active else "white"
        box=(26,16,134,43) if active else (25,14,122,36)
    elif name.startswith("skip&auto"):
        box=(31,8,153,31)
        pixels=np.array(tile)
        pixels[pixels[:,:,0]>65]=[42,31,28,255]
        tile.paste(Image.fromarray(pixels))
        params["fill"]=(240,86,69,255)
    elif name=="kbo2_backlog_setsumei":
        box=(0,0,w,h)
        tile.paste((0,0,0,0),box)
        params["fill"]="white"
    elif name.endswith("_off"):
        box=(0,0,w,h-6)
        tile.paste((0,0,0,0),box)
        params["fill"]=(137,74,0,255)
    else:
        box=(27,5,222,45)
        pixels=np.array(tile)
        rgb=pixels[:,:,:3].copy()
        mask=np.zeros((h,w),dtype="uint8")
        mask[9:42,70:180]=1
        pixels[:,:,:3]=cv2.inpaint(rgb,mask,4,cv2.INPAINT_TELEA)
        tile.paste(Image.fromarray(pixels))
        params.update(stroke_width=2,stroke_fill="#ffe8ad",fill="#241405")
    left,top,right,bottom=box
    draw=ImageDraw.Draw(tile)
    for size in range(26,10,-1):
        font=ImageFont.truetype(BytesIO(fontdata),size)
        a,b,c,d=draw.textbbox((0,0),text,font=font,stroke_width=params["stroke_width"])
        if c-a<=right-left and d-b<=bottom-top:
            break
    check(c-a<=right-left and d-b<=bottom-top,name)
    draw.text(((left+right-c-a)//2,(top+bottom-d-b)//2),text,font=font,**params)


def calendar_sprites(blob,data):
    """Change date separators and times without moving the game's numeric sprites."""
    env=UnityPy.load(data)
    info=next(o.read().m_StreamData for o in env.objects if o.path_id==179)
    raw=get_atlas(blob,info.offset,info.size)
    image=Image.frombytes("RGBA",(256,512),raw,"bcn",3).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    fontdata=next(bytes(o.read().m_FontData) for o in env.objects
                  if o.type.name=="Font" and o.peek_name()=="FOT-RodinPro-EB_dyn")
    labels={"text_month":"/","text_day":"","text_asa":"AM","text_hiru":"Day",
            "text_yuu":"Eve","text_yoru":"Night",
            "ge-zi_otoko_zidai":"Guts","ge-zi_otome_zidai":"Grace",
            "ge-zi_otoko_zisyou":"Guts","ge-zi_otome_zisyou":"Grace"}
    atlas=dict(next(o.read().m_RenderDataMap for o in env.objects if o.path_id==38031))
    result=bytearray(raw)
    records=[]
    for obj in env.objects:
        if obj.type.name!="Sprite" or obj.peek_name() not in labels:
            continue
        name=obj.peek_name()
        item=atlas[obj.read().m_RenderDataKey]
        check(item.texture.path_id==179 and item.settingsRaw==67,name)
        r=item.textureRect
        x,y,w,h=map(round,(r.x,512-r.y-r.height,r.width,r.height))
        bounds=(x,y,x+w,y+h)
        fingerprint=sha(image.crop(bounds).tobytes())
        image.paste((0,0,0,0),(x//4*4,y//4*4,(x+w+3)//4*4,(y+h+3)//4*4))
        text=labels[name]
        if text:
            draw=ImageDraw.Draw(image)
            size=40 if text=="/" else 23
            if name.startswith("ge-zi"):
                size=15 if name.endswith("dai") else 8
            font=ImageFont.truetype(BytesIO(fontdata),size)
            while draw.textlength(text,font=font)>w-2:
                size-=1
                font=ImageFont.truetype(BytesIO(fontdata),size)
            if name.startswith("ge-zi"):
                center=x+int(w*(.42 if text=="Guts" else .58))
                draw.text((center,y+h//2),text,font=font,anchor="mm",fill="white",
                          stroke_width=1,stroke_fill="#153757" if text=="Guts" else "#8c2448")
            else:
                draw.text((x+w//2,y+h//2),text,font=font,anchor="mm",fill="white")
        records.append(dict(id="calendar:"+name,en=text or "Day suffix hidden",
                            source_sha256=fingerprint,stage="proofread",rect=[x,y,w,h]))
        for u in range(x//4,(x+w+3)//4):
            for v in range(y//4,(y+h+3)//4):
                tile=image.crop((u*4,v*4,u*4+4,v*4+4)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
                p=((127-v)*64+u)*16
                result[p:p+16]=etcpak.compress_bc3(tile.tobytes(),4,4)
    check(len(records)==len(labels),"Missing calendar label")
    preview=Image.frombytes("RGBA",(256,512),result,"bcn",3).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    background=Image.new("RGB",preview.size,"#333")
    background.paste(preview,mask=preview.getchannel("A"))
    background.save(WORK/"qa/calendar-en.png")
    return (info.offset,bytes(result)),records


def localize(blob,data):
    env=UnityPy.load(data)
    info=next(o.read().m_StreamData for o in env.objects if o.path_id==177)
    original=get_atlas(blob,info.offset,info.size)
    font=next(bytes(o.read().m_FontData) for o in env.objects if o.type.name=="Font" and o.peek_name()=="FOT-RodinPro-DB_dyn")
    atlas=dict(next(o.read().m_RenderDataMap for o in env.objects if o.path_id==38031))
    image=Image.frombytes("RGBA",(2048,2048),original,"bcn",3).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    result=bytearray(original)
    entries=[]
    used=set()
    for obj in env.objects:
        if obj.type.name!="Sprite":
            continue
        name=obj.peek_name()
        text=label(name)
        if not text:
            continue
        item=atlas[obj.read().m_RenderDataKey]
        check(item.texture.path_id==177 and item.settingsRaw==67,name)
        r=item.textureRect
        x,y,w,h=map(round,[r.x,2048-r.y-r.height,r.width,r.height])
        bounds=x,y,x+w,y+h
        tile=image.crop(bounds)
        fingerprint=sha(tile.tobytes())
        render(tile,name,text,font)
        image.paste(tile,bounds)
        left,top=x//4*4,y//4*4
        right,bottom=(x+w+3)//4*4,(y+h+3)//4*4
        piece=image.crop((left,top,right,bottom)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        packed=etcpak.compress_bc3(piece.tobytes(),piece.width,piece.height)
        for i in range(piece.height//4):
            p=((2048-bottom)//4+i)*8192+left*4
            n=piece.width*4
            check(not used.intersection(range(p,p+n,16)),name)
            used.update(range(p,p+n,16))
            result[p:p+n]=packed[i*n:(i+1)*n]
        entries.append(dict(id="adv:"+name.replace("&","_"),en=text,source_sha256=fingerprint,stage="draft",rect=[x,y,w,h]))
    check(len(entries)==54,"Unexpected ADV sprites")
    preview=Image.frombytes("RGBA",(2048,2048),result,"bcn",3).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    sheet=Image.new("RGB",(1000,1400),"#91816d")
    for i,entry in enumerate(entries):
        x,y,w,h=entry["rect"]
        tile=preview.crop((x,y,x+w,y+h))
        if w>900:
            tile.save(WORK/"qa"/(entry["id"].split(":")[1]+".png"))
            continue
        if h>100:
            continue
        pos=(0,1310) if w>320 else ((i%3)*320,(i//3)*86)
        sheet.paste(tile,pos,tile)
    sheet.save(WORK/"qa/adv-preview.png")
    return info.offset,bytes(result),entries


if __name__=="__main__":
    source=APP/"archive.psarc"
    localize(source.read_bytes(),next(d for k,d in archive(source) if k=="Media/resources.assets"))

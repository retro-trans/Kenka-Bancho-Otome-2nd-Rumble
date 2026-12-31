"""Read and localize the options atlas using only the affected PSARC blocks."""
import struct
import zlib
from io import BytesIO
from PIL import Image, ImageFont, ImageDraw
from scenario import WORK, APP, UnityPy, check, sha
from unity_assets import archive
import etcpak
import cv2
import numpy as np

VALUES = {
    "system_kidoku_on":"Read","system_kidoku_off":"Read",
    "system_kyousei_on":"All","system_kyousei_off":"All",
    "voice_systemvoice_randam":"Random","icon":"Options",
    "voice_systemvoice_toto":"Totomaru","voice_systemvoice_kon":"Konparu",
    "voice_systemvoice_ten":"Tenma","voice_systemvoice_mira":"Mirako",
    "voice_systemvoice_kira":"Kira","voice_systemvoice_hou":"Houoh",
    "voice_systemvoice_hika":"Hikaru","voice_systemvoice_saka":"Sakaguchi",
    "dialog_yes_on":"Yes","dialog_no_on":"No",
    "dialog_yes_off":"Yes","dialog_no_off":"No",
}

STREAM = "Media/resources.assets.resS"
LABELS = {
    "sound_voice":"Voice Volume","sound_bgm":"Music Volume","sound_se":"Sound Effects",
    "system_haikei":"Text Box Opacity","system_kaowin":"Player Portrait",
    "system_messagespeed":"Text Speed","system_batolu":"Battle Difficulty",
    "system_skipspeed":"Skip Speed","system_skip":"Skip Mode","system_auto":"Auto Speed",
    "voice_systemvoice":"System Voice","voice_hoka":"Other Characters",
    "voice_toto":"Totomaru Minowa","voice_kon":"Takayuki Konparu","voice_ten":"Tenma Sagara",
    "voice_mira":"Yuta Mirako","voice_kira":"Rintaro Kira","voice_hou":"Houoh Onigashima",
    "voice_hika":"Hikaru Onigashima","voice_saka":"Haruo Sakaguchi",
}


def read_blocks(blob, entry):
    toc, stride, count, size = struct.unpack_from(">4I",blob,12)
    table = blob[32+count*stride:toc]
    first = int.from_bytes(entry[16:20],"big")
    offset = int.from_bytes(entry[25:30],"big")
    length = int.from_bytes(entry[20:25],"big")
    for i in range((length+size-1)//size):
        n = struct.unpack_from(">H",table,(first+i)*2)[0] or size
        yield i,offset,n,min(size,length-i*size)
        offset+=n


def stream_entry(blob):
    toc, stride, count, size = struct.unpack_from(">4I",blob,12)
    entries=[blob[32+i*stride:32+(i+1)*stride] for i in range(count)]
    _,p,n,_=next(read_blocks(blob,entries[0]))
    names=zlib.decompress(blob[p:p+n]).decode().splitlines()
    return entries[1+names.index(STREAM)]


def get_atlas(blob, offset, size):
    check(offset%65536==size%65536==0,"Unexpected atlas alignment")
    result=bytearray()
    for i,p,n,limit in read_blocks(blob,stream_entry(blob)):
        if i*65536>=offset+size:
            break
        if i*65536<offset:
            continue
        part=blob[p:p+n]
        result.extend(part if n==limit else zlib.decompress(part))
    check(len(result)==size,"Incomplete atlas")
    return bytes(result)


def setup(blob, data):
    env=UnityPy.load(data)
    texture=next(o.read() for o in env.objects if o.path_id==178)
    stream=texture.m_StreamData
    check((texture.m_Width,texture.m_Height,stream.path)==(2048,2048,"resources.assets.resS"),"Unexpected texture")
    image=get_atlas(blob,stream.offset,stream.size)
    font=next(bytes(o.read().m_FontData) for o in env.objects if o.type.name=="Font" and o.peek_name()=="FOT-RodinPro-DB_dyn")
    atlas=dict(next(o.read().m_RenderDataMap for o in env.objects if o.path_id==38035))
    rects={}
    for obj in env.objects:
        if obj.type.name!="Sprite" or not obj.peek_name().startswith(("kbo2_config_","kbo2_confiug_","kbo2_dialog_")):
            continue
        key=obj.peek_name().removeprefix("kbo2_config_").removeprefix("kbo2_confiug_").removeprefix("kbo2_")
        if key not in VALUES and not key.startswith("wakusen_") and (not obj.peek_name().startswith("kbo2_config_") or not (key.startswith("text_") or (key.startswith(("sound_","system_","voice_")) and key.endswith(("_on","_off"))))):
            continue
        item=atlas[obj.read().m_RenderDataKey]
        check(item.texture.path_id==178 and item.settingsRaw==67,key)
        r=item.textureRect
        rects[key]=tuple(map(round,[r.x,r.y,r.width,r.height]))
    check(len(rects)==62+len(VALUES),"Unexpected labels")
    return stream.offset,image,rects,font


HELP = {
    "sound_voice":"Adjust voice volume.",
    "sound_bgm":"Adjust music volume.",
    "sound_se":"Adjust SFX volume.",
    "system_haikei":"Set the opacity of the\ntext box background.",
    "system_kaowin":"Show or hide the player's\nportrait in dialogue.",
    "system_messagespeed":"Set how fast dialogue\nappears on screen.",
    "system_batolu":"EASY: You can skip battles.\nNORMAL: Battles play as usual.",
    "system_skipspeed":"Set how fast dialogue\nadvances in Skip mode.",
    "system_skip":"Choose which text to skip.",
    "system_auto":"Set how fast dialogue\nadvances in Auto mode.",
    "voice_systemvoice":"Choose a character for\nthe system voice.",
    "voice_hoka":"Enable or disable voices\nfor other characters.",
}


def caption(key):
    if key.startswith("wakusen_"):
        return "✚ Select   ○ Confirm   △ Reset   × Back"
    if key in VALUES:
        return VALUES[key]
    if key.startswith("text_"):
        name=key[5:]
        return HELP.get(name,"Enable or disable voice for\n"+LABELS[name]+".")
    name=key.rsplit("_",1)[0].replace("messagehaikei","haikei").replace("autospeed","auto")
    return LABELS[name]


def localize(blob,data):
    offset,original,rects,fontdata=setup(blob,data)
    result=bytearray(original)
    boxes=[]
    records=[]
    for key,(x,y,w,h) in rects.items():
        x0,y0=x//4*4,y//4*4
        pw,ph=(x+w+3)//4*4-x0,(y+h+3)//4*4-y0
        positions=[(i*512+x0//4)*16 for i in range(y0//4,(y0+ph)//4)]
        for p in positions:
            check(all(p+pw*4<=a or p>=b for a,b in boxes),"Overlapping blocks "+key)
            boxes.append((p,p+pw*4))
        block=b"".join(original[p:p+pw*4] for p in positions)
        tile=Image.frombytes("RGBA",(pw,ph),block,"bcn",3).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        left,top=x-x0,y0+ph-y-h
        bounds=left,top,left+w,top+h
        if key.startswith("wakusen_"):
            label=caption(key)
            area=(left+452,top+382,left+820,top+419)
            tile.paste((0,0,0,0),area)
            draw=ImageDraw.Draw(tile)
            font=ImageFont.truetype(BytesIO(fontdata),16)
            check(draw.textlength(label,font=font)<area[2]-area[0],"Controller labels too wide")
            draw.text((left+636,top+400),label,font=font,anchor="mm",fill=(195,159,104,255))
            encoded=etcpak.compress_bc3(tile.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes(),pw,ph)
            for i,p in enumerate(positions):
                if y0+4*i<y+h-382 and y0+4*i+4>y+h-419:
                    start=i*pw*4+448*4
                    result[p+448*4:p+820*4]=encoded[start:start+(820-448)*4]
            records.append(dict(id="options:"+key,en=label,source_sha256=sha(block),stage="proofread",rect=[x,y,w,h]))
            continue
        painted=key=="icon" or (key in VALUES and key.endswith("_on"))
        if painted:
            pixels=np.array(tile.crop(bounds))
            rgb=pixels[:,:,:3].copy()
            if key=="icon":
                mask=np.zeros((h,w),dtype="uint8")
                mask[22:68,12:104]=1
            elif key.startswith("dialog_"):
                mask=np.zeros((h,w),dtype="uint8")
                mask[10:40,27:117]=1
            else:
                mask=np.zeros((h,w),dtype="uint8")
                mask[10:31,29:77]=1
            mask=cv2.dilate(mask.astype("uint8"),np.ones((5,5),dtype="uint8"))
            if key=="icon":
                pixels[:,:,:3]=cv2.inpaint(rgb,mask,4,cv2.INPAINT_TELEA)
            else:
                fill=np.median(pixels[12:26,18:27],axis=(0,1))
                pixels[mask!=0]=fill
                if key.startswith("dialog_"):
                    pixels[13:41,30:116]=[229,82,61,255] if key=="dialog_yes_on" else [75,96,221,255]
            tile.paste(Image.fromarray(pixels),bounds)
        elif key.startswith("dialog_"):
            tile.paste((0,0,0,0),(left,top,left+w,top+h-6))
        else:
            tile.paste((0,0,0,0),bounds)
        label=caption(key)
        records.append(dict(id="options:"+key,en=label,source_sha256=sha(block),stage="proofread",rect=[x,y,w,h]))
        align="left" if key.startswith("text_") else "center"
        color=(197,160,96,255) if key.endswith("_off") else (0,0,0,255)
        if key.startswith("dialog_") and painted:
            color=(255,255,255,255)
        if key=="icon":
            width,height=118,46
        else:
            width,height=w,h
        draw=ImageDraw.Draw(tile)
        for size in range(32 if key=="icon" else 26 if key.startswith("dialog_") else 21,9,-1):
            font=ImageFont.truetype(BytesIO(fontdata),size)
            a,b,c,d=draw.multiline_textbbox((0,0),label,font=font,spacing=1,align=align)
            if c-a<=width-2 and d-b<=height-2:
                break
        check(c-a<=width-2 and d-b<=height-2,"Too large "+key)
        px=left+1 if align=="left" else left+(width-c+a)//2
        if key=="icon":
            px+=5
        py=top+(h-d+b)//2-(9 if key=="icon" else 4 if key.startswith("dialog_") else 0)
        draw.multiline_text((px-a,py-b),label,font=font,fill=color,spacing=1,align=align,
                            stroke_width=2 if key=="icon" else 0,stroke_fill="white")
        encoded=etcpak.compress_bc3(tile.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes(),pw,ph)
        for i,p in enumerate(positions):
            result[p:p+pw*4]=encoded[i*pw*4:(i+1)*pw*4]
    check(len(result)==len(original),"Atlas size changed")
    sheet(result,rects,WORK/"qa/options-preview.png")
    return offset,bytes(result),records


def sheet(image,rects,path):
    atlas=Image.frombytes("RGBA",(2048,2048),image,"bcn",3)
    out=Image.new("RGB",(1050,1750),"#eee8db")
    heights=[0,0,0]
    for i,(key,(x,y,w,h)) in enumerate(rects.items()):
        region=atlas.crop((x,y,x+w,y+h)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        if key.startswith("wakusen_"):
            region.crop((426,350,w,h)).save(WORK/("qa/"+key+"-en.png"))
            continue
        col=i//30
        out.paste(region,(col*350,heights[col]),region)
        heights[col]+=max(h+4,50)
    out.save(path)


if __name__=="__main__":
    source=APP/"archive.psarc"
    offset,atlas,rects,font=setup(source.read_bytes(),next(d for k,d in archive(source) if k=="Media/resources.assets"))
    print(offset,len(atlas),sha(atlas))
    sheet(atlas,rects,WORK/"qa/options-original.png")
    localize(source.read_bytes(),next(d for k,d in archive(source) if k=="Media/resources.assets"))

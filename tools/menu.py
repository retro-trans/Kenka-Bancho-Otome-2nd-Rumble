"""Localize the title menu's eight BC3 sprite regions in their original atlas."""
import argparse
from io import BytesIO
import json
from PIL import Image, ImageDraw, ImageFont
from unity_assets import archive, APP, WORK, UnityPy, check, sha
import etcpak
import cv2
import numpy as np
from scenario import BUILD

ATLAS = "Media/sharedassets18.assets.resS"
SOURCE = "6d09963eaea30631adac56110c451d87c50238261a74d9ee0d0b9d327198e612"
CAPTIONS = {
    "hajimekara": ("はじめから","New Game"),
    "tsudukikara": ("つづきから","Continue"),
    "extra": ("エクストラ","Extras"),
    "option": ("オプション","Options"),
}
EXTRAS = {
    "kbo2_dougakansyou": ("Movies", (32,149,178,199), -3),
    "kbo2_gazousyu": ("Gallery", (35,141,163,194), 3),
    "kbo2_ongakukannsyou": ("Music", (30,149,166,196), 2),
    "kbo2_scenesaisei": ("Replay", (32,124,157,201), -3),
}


def draw_extra(patch, box, name, fontdata):
    label, bounds, tilt = EXTRAS[name]
    x,y,_,_ = box
    dx,dy = (9,9) if box[2]-x>200 else (0,0)
    left,top,right,bottom = bounds
    area = (x+left+dx,y+top+dy,x+right+dx,y+bottom+dy)
    tile = patch.crop(area)
    pixels = np.array(tile)
    mask = (pixels[:,:,:3].max(axis=2)<130).astype("uint8")
    mask = cv2.dilate(mask,np.ones((5,5),dtype="uint8"))
    pixels[:,:,:3] = cv2.inpaint(pixels[:,:,:3],mask,4,cv2.INPAINT_TELEA)
    tile = Image.fromarray(pixels)
    font = ImageFont.truetype(BytesIO(fontdata),30)
    text = Image.new("RGBA",tile.size)
    ImageDraw.Draw(text).text((tile.width//2,tile.height//2),label,anchor="mm",
                              fill="black",font=font,stroke_width=2,stroke_fill="white")
    tile.alpha_composite(text.rotate(tilt,Image.Resampling.BICUBIC))
    patch.paste(tile,area)


def draw_caption(patch, box, label, active, fontdata):
    left,top,right,bottom = box
    width,height = right-left,bottom-top
    font = ImageFont.truetype(BytesIO(fontdata),36 if active else 32)
    bounds = font.getbbox(label)
    size = (bounds[2]-bounds[0],bounds[3]-bounds[1])
    mask = Image.new("L",size)
    ImageDraw.Draw(mask).text((-bounds[0],-bounds[1]),label,font=font,fill=255)
    if active:
        pixels = patch.load()
        for y in range(top,bottom):
            for x in range(left,right):
                r,g,b,a = pixels[x,y]
                if r>208 and g>110 and b>90 and a>0:
                    pixels[x,y]=(201,76,45,255)
        color = (255,255,255,255)
        maxwidth,maxheight = min(160,width-30),32
    else:
        patch.paste((0,0,0,0),box)
        color = (169,142,80,255)
        maxwidth,maxheight = width-4,height-3
    scale = min(maxwidth/size[0],maxheight/size[1])
    mask = mask.resize(tuple(round(n*scale) for n in size),Image.Resampling.LANCZOS)
    x = left+(width-mask.width)//2
    y = top+(height-mask.height)//2
    patch.paste(color,(x,y,x+mask.width,y+mask.height),mask)


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--write",action="store_true")
    args = cli.parse_args()
    original = (APP/ATLAS).read_bytes()
    check(sha(original)==SOURCE,"Wrong title atlas")
    data = dict((k,v) for k,v in archive(APP/"archive.psarc") if k in ("Media/resources.assets","Media/sharedassets18.assets"))
    env = UnityPy.load(data["Media/resources.assets"])
    font = next(bytes(o.read().m_FontData) for o in env.objects if o.type.name=="Font" and o.peek_name()=="FOT-RodinPro-EB_dyn")
    env = UnityPy.load(data["Media/sharedassets18.assets"])
    atlas = dict(next(o.read() for o in env.objects if o.type.name=="SpriteAtlas").m_RenderDataMap)
    output = bytearray(original)
    changed = set()
    rows = []
    preview = Image.new("RGB",(350,560),"#d8d3c0")
    for obj in env.objects:
        if obj.type.name!="Sprite":
            continue
        name = obj.peek_name()
        item,state = name.rsplit("_",1)
        if item in EXTRAS:
            jp,label = "",EXTRAS[item][0]
        elif item.startswith("kbo2_title_menu_"):
            jp,label = CAPTIONS[item.removeprefix("kbo2_title_menu_")]
        else:
            continue
        rect = atlas[obj.read().m_RenderDataKey].textureRect
        x,y,w,h = map(round,[rect.x,rect.y,rect.width,rect.height])
        x0,y0 = x//4*4,y//4*4
        pw,ph = (x+w+3)//4*4-x0,(y+h+3)//4*4-y0
        offsets = [(by*512+x0//4)*16 for by in range(y0//4,(y0+ph)//4)]
        block = b"".join(original[p:p+pw*4] for p in offsets)
        patch = Image.frombytes("RGBA",(pw,ph),block,"bcn",3).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        left,top = x-x0,y0+ph-y-h
        box = (left,top,left+w,top+h)
        if item in EXTRAS:
            draw_extra(patch,box,item,font)
        else:
            draw_caption(patch,box,label,state=="on",font)
        packed = etcpak.compress_bc3(patch.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes(),pw,ph)
        check(len(packed)==len(block),"BC3 size")
        for i,p in enumerate(offsets):
            check(p not in changed,"Overlapping rows")
            changed.add(p)
            output[p:p+pw*4]=packed[i*pw*4:(i+1)*pw*4]
        readback = Image.frombytes("RGBA",(pw,ph),packed,"bcn",3).transpose(Image.Transpose.FLIP_TOP_BOTTOM).crop(box)
        if item in EXTRAS:
            readback.save(WORK/"qa"/(name+"-en.png"))
        else:
            preview.paste(readback,(0,sum(r["id"].startswith("kbo2_title_menu_") for r in rows)*70),readback)
        rows.append(dict(id=name,jp=jp,en=label,source_sha256=sha(block),stage="proofread",rect=[x,y,w,h]))
    check(len(rows)==16 and len(output)==len(original),"Invalid title atlas")
    print([(r["id"],r["en"]) for r in rows],sha(output))
    preview.save(WORK/"qa/menu-preview.png")
    if args.write:
        dest = WORK/"qa"/BUILD/ATLAS
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(output)
        (WORK/"translation/en/menu.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf8")


if __name__=="__main__":
    main()

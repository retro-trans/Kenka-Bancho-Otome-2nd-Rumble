"""Battle captions and effects in the streamed Unity sprite atlases."""
from io import BytesIO
import re
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import cv2
import numpy as np
from config_menu import etcpak, get_atlas
from scenario import check, sha, UnityPy, WORK

CHIP = {
    "kbo2_UI_mission_teki": "Beat them all!!",
    "kbo2_UI_mission_boss": "Beat the boss!!",
    "kbo2_UI_soundeffect_doka": "WHAM",
    "kbo2_UI_soundeffect_dogo": "THUD",
    "kbo2_UI_soundeffect_baki": "CRACK",
}
CATEGORIES = {
    "漢":"Guts", "気":"Spirit", "技":"Skill", "冷":"Cold", "怒":"Rage",
    "笑":"Smile", "嘲":"Mock", "恋":"Love", "覚":"Awaken", "殴":"Hit",
}

SAMPLES = {
    "01": ("NO MERCY", 172, 97, 6, 199, 40),
    "02": ("BRING IT ON!", 202, 88, 0, 258, 44),
    "03": ("TAKE THIS!", 209, 96, 12, 217, 37),
}


def sample_bubbles(blob, data):
    """Edit the tutorial speech bubbles inside their original RGBA stream spans."""
    env = UnityPy.load(data)
    fontdata = next(bytes(o.read().m_FontData) for o in env.objects
                    if o.type.name == "Font" and o.peek_name() == "FOT-RodinPro-EB_dyn")
    assets = {o.peek_name(): o for o in env.objects if o.type.name == "Texture2D"}
    blocks, records = [], []
    for suffix, (text, cx, cy, angle, width, size) in SAMPLES.items():
        name = "kbo2_UI_sample_serihu_" + suffix
        tex = assets[name].read()
        stream = tex.m_StreamData
        start = stream.offset // 65536 * 65536
        end = (stream.offset + stream.size + 65535) // 65536 * 65536
        original = get_atlas(blob, start, end-start)
        pos = stream.offset - start
        raw = original[pos:pos+stream.size]
        dims = (tex.m_Width, tex.m_Height)
        check(tex.m_TextureFormat == 4 and len(raw) == 4*dims[0]*dims[1], name)
        img = Image.frombytes("RGBA", dims, raw).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        pixels = np.array(img)
        dark = ((pixels[:,:,0] < 195) & (pixels[:,:,3] > 180)).astype("uint8")
        _, labels, stats, _ = cv2.connectedComponentsWithStats(dark)
        remove = np.zeros_like(dark)
        for i,(x,y,w,h,_) in enumerate(stats[1:],1):
            if x > 45 and y > 42 and x+w < dims[0]-28 and y+h < 143:
                remove[labels == i] = 1
        remove = cv2.dilate(remove,np.ones((5,5),dtype="uint8"))
        pixels[remove != 0] = [255,255,255,255]
        img = Image.fromarray(pixels)
        label = Image.new("RGBA",(width+8, size+18))
        draw = ImageDraw.Draw(label)
        font = ImageFont.truetype(BytesIO(fontdata),size)
        while draw.textlength(text,font=font) > width:
            size -= 1
            font = ImageFont.truetype(BytesIO(fontdata),size)
        draw.text((label.width//2,label.height//2),text,fill="black",anchor="mm",font=font,
                  stroke_width=1,stroke_fill="black")
        label = label.rotate(angle,Image.Resampling.BICUBIC,expand=True)
        img.alpha_composite(label,(cx-label.width//2,cy-label.height//2))
        img.save(WORK/"qa"/(name+"-en.png"))
        result = img.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes()
        check(len(result) == len(raw), name)
        blocks.append((start,original[:pos]+result+original[pos+len(raw):]))
        records.append(dict(id="tutorial:"+name,en=text,stage="proofread",source_sha256=sha(raw)))
    return blocks, records


def sprites(env, atlas_id, texture_id):
    atlas = dict(next(o.read().m_RenderDataMap for o in env.objects if o.path_id == atlas_id))
    texture = next(o.read() for o in env.objects if o.path_id == texture_id)
    w, h = texture.m_Width, texture.m_Height
    for obj in env.objects:
        if obj.type.name != "Sprite":
            continue
        name = obj.peek_name()
        if texture_id == 176 and name not in CHIP and not re.fullmatch(r"kbo2_UI_(player|enemy)_hi_max_(on|off)",name):
            continue
        if texture_id == 174 and not re.fullmatch(r"time_memo|文字_.+|キー案内|[漢気技冷怒笑嘲恋覚殴](?:り|2|3|_\d_2|_\d)?", name):
            continue
        item = atlas.get(obj.read().m_RenderDataKey)
        if item is None:
            continue
        check(item.texture.path_id == texture_id and item.settingsRaw == 67, name)
        r = item.textureRect
        x, y, width, height = map(round, (r.x, h-r.y-r.height, r.width, r.height))
        yield name, (x, y, x+width, y+height)


def inspect(env, texture_id, atlas_id, image, prefix):
    tiles = sorted(sprites(env, atlas_id, texture_id))
    sheet = Image.new("RGB", (1000, 130*((len(tiles)+6)//7)), "#555")
    for i, (name, box) in enumerate(tiles):
        tile = image.crop(box)
        tile.thumbnail((140, 100))
        x, y = i%7*142, i//7*130
        sheet.paste(tile, (x, y), tile)
        ImageDraw.Draw(sheet).text((x, y+105), str(i), fill="white")
    sheet.save(WORK/f"qa/{prefix}-{texture_id}.png")


def word(fontdata, text, width, height, color, edge=None, angle=0):
    font = ImageFont.truetype(BytesIO(fontdata), 180)
    stroke = 7 if edge else 0
    box = font.getbbox(text, stroke_width=stroke)
    im = Image.new("RGBA", (box[2]-box[0],box[3]-box[1]))
    ImageDraw.Draw(im).text((-box[0],-box[1]), text, font=font, fill=color,
                            stroke_width=stroke, stroke_fill=edge)
    im = im.crop(im.getbbox())
    if angle:
        im = im.rotate(angle, expand=True, resample=Image.Resampling.BICUBIC)
    return im.resize((width,height), Image.Resampling.LANCZOS)


def paint(tile, name, font):
    w,h = tile.size
    if name == "time_memo" or "_hi_max_" in name:
        pixels = np.array(tile)
        if name == "time_memo":
            labels = [("LEFT",44,24,45,25,11), ("s",101,101,33,33,11)]
            color = "#805727"
        else:
            labels = [("SKILL",13,15,26,19,0)]
            color = "#452605" if name.endswith("_on") else "black"
        mask = np.zeros((h,w),dtype="uint8")
        for text,x,y,width,height,angle in labels:
            mask[y:y+height,x:x+width] = 255
        if name == "time_memo":
            mask[18:57,38:95] = 255
            mask[96:141,96:140] = 255
        pixels[:,:,:3] = cv2.inpaint(pixels[:,:,:3],mask,4,cv2.INPAINT_TELEA)
        tile.paste(Image.fromarray(pixels))
        for text,x,y,width,height,angle in labels:
            label = word(font,text,width,height,color,angle=angle)
            tile.alpha_composite(label,(x,y))
        return "Time left (seconds)" if name == "time_memo" else "Skill"
    if name == "キー案内":
        for x,caption in [(54,"Select"),(151,"OK")]:
            tile.paste((32,32,32,255),(x,28,x+48,49))
            label = word(font, caption, 42 if x==54 else 25, 14, "#ffe3a6")
            tile.alpha_composite(label,(x+2,31))
        return "Select / OK"
    if name in CHIP:
        caption = CHIP[name]
        if "mission" in name:
            tile.paste((0,0,0,0),(0,0,w,h))
            draw = ImageDraw.Draw(tile)
            draw.polygon([(0,44),(55,29),(4,20),(w-2,20),(w-67,33),(w-15,36),
                          (w-135,54),(w-94,66),(56,74),(93,63),(4,62)], fill="#101010")
            words = ("BEAT", "THEM ALL!!" if name.endswith("teki") else "THE BOSS!!")
            for x,part,width,color in [(55,words[0],103,"#fff"),(170,words[1],231,"#ffc329")]:
                tile.alpha_composite(word(font,part,width,42,color,"black"),(x,23))
        else:
            tile.paste((0,0,0,0),(0,0,w,h))
            label = word(font,caption,w-4,h//3,"black","white")
            label = label.rotate(-65, expand=True, resample=Image.Resampling.BICUBIC)
            label = label.resize((w-4,h-4), Image.Resampling.LANCZOS)
            tile.alpha_composite(label,(2,2))
        return caption
    key = name.removeprefix("文字_")
    glow = {
        "冷2":("#ffffff","#ffffff"),"冷_1_2":("#ffffff","#ffffff"),
        "嘲_1":("#ff50ed","#ff34cb"),"嘲_1_2":("#ff50ed","#ff34cb"),
        "怒_1":("#fff01e","#ff3900"),"怒_1_2":("#fff01e","#ff3900"),
        "恋2":(None,"white"),"恋_1":("white","#f59ce5"),"恋_1_2":("white","#f59ce5"),
        "技2":(None,"#ffeb08"),"技_2":("#ffcc00","#ff7c00"),"技_2_2":("#ffcc00","#ff7c00"),
        "殴_1":("#fff9c1","#ff3333"),"殴_1_2":("#fff9c1","#ff3333"),"殴_2_2":("#ff1515","#9c0500"),
        "気2":("black","#045aff"),"気_1":("#6084e7","#1636ff"),"気_1_2":("#6084e7","#1636ff"),
        "気_2_2":("white","white"),"漢_5":("#48ffff","#0090f0"),"漢_5_2":("#48ffff","#0090f0"),
        "笑2":(None,"#fff7ae"),"笑_1":("#ffc2c2","#ff4242"),"笑_1_2":("#ffc2c2","#ff4242"),
        "覚2":(None,"white"),"覚_1":("#ff3bde","#fb36d9"),"覚_1_2":("#ff3bde","#fb36d9"),
    }
    if name in ("殴_1","殴_1_2"):
        tile.paste((0,0,0,0),(0,0,w,h))
        return "Hit highlight hidden"
    if name in glow:
        caption = CATEGORIES[key[0]].upper()
        fill,halo = glow[name]
        tile.paste((0,0,0,0),(0,0,w,h))
        if w >= 180:
            # The game magnifies this effect behind the separate center word.
            mask = Image.new("L",tile.size)
            ImageDraw.Draw(mask).ellipse((w//3,h//3,2*w//3,2*h//3),fill=175)
            light = Image.new("RGBA",tile.size,halo)
            light.putalpha(mask.filter(ImageFilter.GaussianBlur(w/12)))
            tile.paste(light)
            return caption + " highlight"
        scale = .8
        label = word(font,caption,int(w*scale),int(h*scale*.7),fill or "white")
        xy = ((w-label.width)//2,(h-label.height)//2)
        tile.alpha_composite(label,xy)
        mask = tile.getchannel("A")
        rim = mask.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(w/40))
        layer = Image.new("RGBA", tile.size,halo)
        layer.putalpha(rim)
        if fill:
            layer.alpha_composite(tile)
        else:
            layer.paste((0,0,0,0),mask=mask)
        tile.paste(layer)
        return caption
    if key in ("か1","か2","り","る"):
        tile.paste((0,0,0,0),(0,0,w,h))
        return "Hit label suffix hidden"
    elif name.startswith("文字_") or key in CATEGORIES or key == "怒り":
        caption = CATEGORIES[key[0]].upper()
    else:
        return None
    outline = None
    fill = "black"
    if name.startswith("文字_") and key[0] in CATEGORIES and key[0]!="殴":
        fill = "black" if key.endswith("2") else "white"
        hues = {"漢":"#007cff","気":"#067aff","覚":"#6e36eb","冷":"#0066ef",
                "技":"#db6a16","怒":"#f05018","恋":"#ed4380","嘲":"#a520aa","笑":"#ff765e"}
        outline = hues[key[0]]
    tile.paste((0,0,0,0),(0,0,w,h))
    angle = 10 if key[0] in "技怒冷" else -10
    width = int(w*.56) if name.startswith("文字_") else w-6
    if key[0] == "殴":
        width = int(w*.88)
    label = word(font, caption, width, int(h*.53), fill, outline, angle)
    shift = -int(w*.11) if key[0]=="覚" and name.startswith("文字_") else 0
    tile.alpha_composite(label, ((w-width)//2+shift,(h-label.height)//2))
    return caption


def localize(blob,data):
    env = UnityPy.load(data)
    font = next(bytes(o.read().m_FontData) for o in env.objects
                if o.type.name=="Font" and o.peek_name()=="FOT-RodinPro-EB_dyn")
    entries, atlases = [], []
    for texture_id,atlas_id in [(174,38032),(176,38029)]:
        texture = next(o.read() for o in env.objects if o.path_id==texture_id)
        info = texture.m_StreamData
        width = texture.m_Width
        original = get_atlas(blob,info.offset,info.size)
        image = Image.frombytes("RGBA",(width,width),original,"bcn",3).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        result = bytearray(original)
        edited = set()
        for index, (name,box) in enumerate(sorted(sprites(env,atlas_id,texture_id))):
            tile = image.crop(box)
            fingerprint = sha(tile.tobytes())
            caption = paint(tile,name,font)
            if not caption:
                continue
            image.paste(tile,box)
            x,y,right,bottom = box
            edited.update((u,v) for u in range(x//4,(right+3)//4) for v in range(y//4,(bottom+3)//4))
            entries.append(dict(id=f"battleui:{texture_id}:{index}",source_sha256=fingerprint,
                                en=caption,stage="draft",rect=[x,y,right-x,bottom-y]))
        for u,v in sorted(edited):
            block = image.crop((u*4,v*4,u*4+4,v*4+4)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
            start = ((width//4-1-v)*width//4+u)*16
            result[start:start+16] = etcpak.compress_bc3(block.tobytes(),4,4)
        preview = Image.frombytes("RGBA",(width,width),result,"bcn",3).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        inspect(env,texture_id,atlas_id,preview,"battle-en")
        atlases.append((info.offset,bytes(result)))
    return atlases,entries


if __name__ == "__main__":
    from scenario import APP
    from unity_assets import archive
    env = UnityPy.load(next(d for k,d in archive(APP/"archive.psarc") if k=="Media/resources.assets"))
    source = APP/"archive.psarc"
    data = next(d for k,d in archive(source) if k=="Media/resources.assets")
    _,entries = localize(source.read_bytes(),data)
    print(len(entries),"battle captions")

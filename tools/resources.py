"""Build and recheck the battle tables inside archive.psarc."""
import argparse
import json
import re
import struct
import zlib
from battle import translate
import reactions
import taunts
import config_menu
import adv_menu
import battle_ui
import replay_menu
import name_scene
from scenario import BUILD, APP, WORK, check, sha, UnityPy
from unity_assets import archive
from strip_jp import export

ORIGINAL = "9990c6026360edb908e033f1462762d3373eb7f2ee63102a53326c383979c60d"
RESOURCES = "Media/resources.assets"


def retry_choices(script):
    """Keep the original retry, defeat and assisted-win targets and conditions."""
    labels = {"立ち上がる":"Get Up", "諦める":"Give Up", "勝ったことにする":"Count as a Win"}
    rows = []
    def replace(match):
        choice = match.group(1)
        text = labels[choice]
        rows.append(dict(id=f"retry:{len(rows)}", jp=choice, en=text,
                         source_sha256=sha(match.group(0).encode()),stage="proofread"))
        return '@seladd text="' + text + '"'
    result = re.sub(r'@seladd text=(立ち上がる|諦める|勝ったことにする)(?=\s+target=\*battle_)',replace,script)
    check(len(rows)==15,"Unexpected retry menu")
    check(re.findall(r'target=\*battle_.*',script)==re.findall(r'target=\*battle_.*',result),"Changed battle branch")
    return result,rows


def retry_scene(data):
    """Replace the three serialized Unity text fields in the battle scene."""
    check(sha(data)=="cc1589951a2b456d7d377ea659867feadd6c45f5cecf8549b1c4367fa113eacf","Wrong battle scene")
    labels = {462:("立ち上がる","Get Up"),522:("諦める","Give Up"),547:("勝ったことにする","Count as a Win")}
    result = bytearray(data)
    records = []
    for obj in UnityPy.load(data).objects:
        if obj.path_id not in labels:
            continue
        jp,en = labels[obj.path_id]
        raw = obj.get_raw_data()
        payload = jp.encode()
        check(obj.type.name=="MonoBehaviour" and raw[252:256]==struct.pack("<I",len(payload))
              and raw[256:]==payload.ljust(len(raw)-256,b"\0"),"Unexpected retry label")
        start = obj.byte_start+256
        check(data[start:start+len(payload)]==payload,"Wrong retry offset")
        result[start:start+len(payload)] = en.encode().ljust(len(payload))
        records.append(dict(id=f"retry_scene:{obj.path_id}",jp=jp,en=en,source_sha256=sha(payload),stage="proofread"))
    check(len(records)==3,"Incomplete retry screen")
    for obj in UnityPy.load(bytes(result)).objects:
        if obj.path_id in labels:
            check(obj.get_raw_data()[256:].rstrip(b"\0 ")==labels[obj.path_id][1].encode(),"Retry label mismatch")
    return bytes(result),records


def repack(blob, assets, atlases):
    """Copy untouched PSARC blocks verbatim, changing only resource blocks and offsets."""
    toc, stride, count, blocksize = struct.unpack_from(">4I",blob,12)
    entries = [bytearray(blob[32+i*stride:32+(i+1)*stride]) for i in range(count)]
    sizes = blob[32+count*stride:toc]
    first = entries[0]
    start = int.from_bytes(first[25:30],"big")
    names = zlib.decompress(blob[start:start+int.from_bytes(sizes[:2],"big")]).decode().splitlines()
    check(len(names)==count-1,"Unexpected directory")
    blocks = bytearray()
    payload = bytearray()
    stream_entry = config_menu.stream_entry(blob)
    check(blocksize==65536,"Unexpected PSARC block size")
    replacements={}
    for start,texture in atlases:
        check(start%blocksize==len(texture)%blocksize==0,"Unaligned atlas")
        for pos in range(0,len(texture),blocksize):
            index=(start+pos)//blocksize
            check(index not in replacements,"Overlapping atlas blocks")
            replacements[index]=texture[pos:pos+blocksize]
    for name,entry in zip([""]+names,entries):
        index = int.from_bytes(entry[16:20],"big")
        length = int.from_bytes(entry[20:25],"big")
        offset = int.from_bytes(entry[25:30],"big")
        end = index+(length+blocksize-1)//blocksize
        entry[16:20]=(len(blocks)//2).to_bytes(4,"big")
        entry[25:30]=len(payload).to_bytes(5,"big")
        if name == config_menu.STREAM:
            for i,p,n,limit in config_menu.read_blocks(blob,stream_entry):
                part = blob[p:p+n]
                if i in replacements:
                    raw = replacements[i]
                    check(len(raw)==limit,"Wrong atlas block length")
                    part = zlib.compress(raw,9)
                    if len(part)>=len(raw):
                        part = raw
                blocks.extend(struct.pack(">H",len(part)%blocksize))
                payload.extend(part)
            continue
        if name not in assets:
            packed = sizes[index*2:end*2]
            total = sum(n or blocksize for n, in struct.iter_unpack(">H",packed))
            blocks.extend(packed)
            payload.extend(blob[offset:offset+total])
            continue
        new = assets[name]
        entry[20:25]=len(new).to_bytes(5,"big")
        for i in range(0,len(new),blocksize):
            part = new[i:i+blocksize]
            packed = zlib.compress(part,9)
            if len(packed)>=len(part):
                packed = part
            blocks.extend(struct.pack(">H",len(packed)%blocksize))
            payload.extend(packed)
    header = bytearray(blob[:32])
    size = 32+count*stride+len(blocks)
    struct.pack_into(">I",header,12,size)
    for entry in entries:
        entry[25:30]=(size+int.from_bytes(entry[25:30],"big")).to_bytes(5,"big")
    return bytes(header+b"".join(entries)+blocks+payload)


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--write",action="store_true")
    args = cli.parse_args()
    path = APP/"archive.psarc"
    blob = path.read_bytes()
    check(sha(blob)==ORIGINAL,"Wrong archive")
    source = {k:v for k,v in archive(path) if k in (RESOURCES,"Media/level3",name_scene.SCENE)}
    data = source[RESOURCES]
    env = UnityPy.load(data)
    expected = {}
    scene,entries = retry_scene(source["Media/level3"])
    form,form_rows = name_scene.localize(source[name_scene.SCENE])
    menus = []
    for obj in env.objects:
        if obj.type.name!="TextAsset":
            continue
        name = obj.peek_name()
        if name=="stage":
            # Scene commands address backgrounds by stageName, including [空 昼].
            # Keep these lookup keys in the game. Export their English glosses separately.
            _,records = replay_menu.translate(name,obj.read().m_Script)
            menus.extend(records)
            continue
        if name.endswith("replaylist"):
            asset = obj.read()
            asset.m_Script,records = replay_menu.translate(name,asset.m_Script)
            menus.extend(records)
            expected[obj.path_id]=asset.m_Script
            asset.save()
            continue
        if name not in ("BattleTalk","BattleLoseTalk","tankareaction","tanka","macro"):
            continue
        asset = obj.read()
        if name=="macro":
            asset.m_Script,records = retry_choices(asset.m_Script)
        elif name=="tankareaction":
            asset.m_Script,records = reactions.translate(asset.m_Script)
        elif name=="tanka":
            asset.m_Script,records = taunts.translate(asset.m_Script)
        else:
            asset.m_Script,records = translate(name,asset.m_Script)
        entries.extend(records)
        expected[obj.path_id]=asset.m_Script
        asset.save()
    print(len(entries),"battle fields",ascii([(r["id"],r["en"]) for r in entries[:5]]))
    export(entries)
    rebuilt = env.file.save()
    new = UnityPy.load(rebuilt)
    before = {o.path_id:o for o in UnityPy.load(data).objects}
    check(before.keys()=={o.path_id for o in new.objects},"Changed object IDs")
    for obj in new.objects:
        if obj.path_id in expected:
            check(obj.read().m_Script==expected[obj.path_id],"Text mismatch")
        else:
            check(obj.get_raw_data()==before[obj.path_id].get_raw_data(),"Changed object "+str(obj.path_id))
    offset,texture,options = config_menu.localize(blob,data)
    adv_offset,adv_texture,adv_entries=adv_menu.localize(blob,data)
    options.extend(adv_entries)
    battle_atlases,battle_labels = battle_ui.localize(blob,data)
    options.extend(battle_labels)
    samples, sample_labels = battle_ui.sample_bubbles(blob,data)
    options.extend(sample_labels)
    calendar, calendar_labels = adv_menu.calendar_sprites(blob,data)
    options.extend(calendar_labels)
    options.extend(menus)
    options.extend(form_rows)
    check(len(menus)==547 and len(battle_labels)==71,"Menu and battle caption inventory")
    export(options)
    atlases=[(offset,texture),(adv_offset,adv_texture),calendar,*battle_atlases,*samples]
    output = repack(blob,{RESOURCES:rebuilt,"Media/level3":scene,name_scene.SCENE:form},atlases)
    for start,atlas in atlases:
        check(config_menu.get_atlas(output,start,len(atlas))==atlas,"Atlas mismatch")
    old_blocks = config_menu.read_blocks(blob,config_menu.stream_entry(blob))
    new_blocks = config_menu.read_blocks(output,config_menu.stream_entry(output))
    for (i,p,n,limit),(j,q,m,size) in zip(old_blocks,new_blocks,strict=True):
        check(i==j and limit==size,"Stream layout changed")
        if not any(start<=i*65536<start+len(atlas) for start,atlas in atlases):
            check(blob[p:p+n]==output[q:q+m],"Unexpected stream change")
    print("Verified",len(before),"objects",len(output),"bytes",sha(output))
    if args.write:
        dest = WORK/"qa"/BUILD/"archive.psarc"
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(output)
        decoded = {k:v for k,v in archive(dest) if k in source}
        check(decoded=={RESOURCES:rebuilt,"Media/level3":scene,name_scene.SCENE:form},"PSARC readback failed")
        (WORK/"translation/en/battle.json").write_text(json.dumps(entries,ensure_ascii=False,indent=2),encoding="utf8")
        (WORK/"translation/en/options.json").write_text(json.dumps(options,ensure_ascii=False,indent=2),encoding="utf8")


if __name__=="__main__":
    main()

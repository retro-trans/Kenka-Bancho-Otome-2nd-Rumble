"""Replace visible Unity dialog strings in the pinned managed assembly's #US heap.

Only in-place text edits work. The game runs native code from Media/Modules/MonoAssembliesPSP2.suprx,
so changed IL instructions in this assembly never execute and string positions cannot move.
"""
import json
import struct
from pathlib import Path
from scenario import APP, BUILD, WORK, check, sha
from strip_jp import export

ASSEMBLY = Path("Media/Managed/Assembly-CSharp.dll")
SOURCE = "9aa5b8211bac9baea0a6c1bc3159ca13359f760e9a17a7643bf506735dd10b4b"


def strings(blob):
    root = blob.index(b"BSJB")
    header = blob.index(b"#US\0",root)
    offset,size = struct.unpack_from("<II",blob,header-8)
    pos = root+offset+1
    end = root+offset+size
    while pos<end:
        first=blob[pos]
        pos+=1
        if first==0:
            continue
        if first<128:
            count=first
        elif first<192:
            count=(first&63)*256+blob[pos]
            pos+=1
        else:
            count=(first&31)*16777216+int.from_bytes(blob[pos:pos+3],"big")
            pos+=3
        check(pos+count<=end and count%2==1,"Invalid user string")
        raw=blob[pos:pos+count-1]
        yield pos,raw.decode("utf-16le")
        pos+=count


# New strings for the name form, laid over an unused debug line. The plugin in name_native.py points the
# game at them. Without the plugin the shorter prompts below still apply.
SPARE = 0x4C7
ADDED = " Nakayama",'Use "','" as your name?'
STRINGS = []
_at = SPARE
for _text in ADDED:
    STRINGS.append(_at)
    _at += 2*len(_text)+2


PROMPTS = {
    1351941:"Hinako", # default given name
    1360211:"Rewind to this scene?",
    1360375:"Quick save?",
    1360459:"Quick load?\nUnsaved data lost.",
    1360673:"Skip to choice?",
    1363101:"Skip battle?",
    1365557:"Return to title?\nSave first to continue from here.",
    1365663:"Return to title?",
    1365721:"Back to gallery?",
    1365759:"Return to replay?",
    1369467:"Replay this scene?",
    1369933:"Reset all?",
    1369957:"Apply changes?",
    1369995:"Unsaved changes.\nDiscard them?",
    1386399:"Check trophies",
    1386451:"Loading files",
    1387833:"Use ",
    1387843:" as name?",
    1388223:"Use 2-5 characters",
    1389249:"Start this scene?",
    1389997:"Gallery art unlocked!",
    1393456:"Kenka Bancho Otome 2", # save title
    1393860:"Saving data...",
    1393894:"Save failed.",
    1393932:"Loading data...",
    1393968:"Load failed.",
    1394668:"/", # save subtitle, month mark
    1394672:",", # save subtitle, day mark
}


def fit(en,size):
    """Pad to the original length. Dialog questions are centered, so split the spaces around the last line."""
    if en in ("Use "," as name?") or not en.endswith("?"):
        return en.ljust(size)
    last = en.rpartition("\n")[2]
    width = size-len(en)+len(last)
    left = (width-len(last))//2
    return en[:len(en)-len(last)]+(" "*left+last).ljust(width)


def build():
    data=(APP/ASSEMBLY).read_bytes()
    check(sha(data)==SOURCE,"Unexpected assembly")
    original=dict(strings(data))
    result=bytearray(data)
    rows=[]
    for pos,en in PROMPTS.items():
        jp=original[pos]
        check(len(en)<=len(jp) and en.isascii() and en.count("\n")<=jp.count("\n") and len(fit(en,len(jp)))==len(jp),str(pos))
        raw=jp.encode("utf-16le")
        check(len(raw)==len(jp)*2 and data[pos:pos+len(raw)]==raw,str(pos))
        result[pos:pos+len(raw)]=fit(en,len(jp)).encode("utf-16le")
        rows.append(dict(id="prompt:"+str(pos),jp=jp,en=en,stage="proofread",source_sha256=sha(raw)))
    expected={pos:fit(PROMPTS[pos],len(text)) if pos in PROMPTS else text for pos,text in original.items()}
    header=data.index(b"#US\0",data.index(b"BSJB"))
    heap=data.index(b"BSJB")+struct.unpack_from("<I",data,header-8)[0]
    start=heap+SPARE
    room=2*len(original[start+1])+2
    filler=(room-sum(2*len(x)+2 for x in ADDED)-2)//2
    check(original[start+1].startswith("  Interface type ...") and 0<=filler and room<129,"Unexpected spare string")
    del expected[start+1]
    pos=start
    for text in (*ADDED," "*filler):
        entry=bytes([2*len(text)+1])+text.encode("utf-16le")+b"\0"
        result[pos:pos+len(entry)]=entry
        expected[pos+1]=text
        pos+=len(entry)
    check(pos==start+room,"Spare string size")
    check(dict(strings(result))==expected and len(data)==len(result),"User string round trip")
    export(rows)
    dest=WORK/"qa"/BUILD/ASSEMBLY
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_bytes(result)
    (WORK/"translation/en/prompts.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf8")
    print(len(rows),"prompts",sha(result))


if __name__=="__main__":
    build()

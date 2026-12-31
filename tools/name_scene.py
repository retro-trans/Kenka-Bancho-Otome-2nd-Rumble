"""Turn the kana keyboard in the name entry scene into one Latin keyboard.

Fourteen columns by five rows. The last column is the narrow side box beside the lower three rows, which
the game's own cursor code already keeps out of reach from the upper two. Needs the name_native.py plugin.
"""
import struct
from scenario import UnityPy, check, sha

SCENE = "Media/level12"
SOURCE_SHA = "094381325ac4257126a73f2ccff9f7ba2b301243f57587c0abafcc1b5a95239f"
ROWS = ["ABCDEFGHIJKLM ","NOPQRSTUVWXYZ ","abcdefghijklm-","nopqrstuvwxyz'","1234567890.!? "]
CARET = "_"
XS = [-355+44*i for i in range(13)]+[227]
YS = [45,-8,-62,-115,-169]
COLUMNS = [202,263,198,214,205,244,216,237,230,212,194,242,219,191] # Text components, left to right
SPACE,KEY,FAMILY,GIVEN,KEYS = 238,234,239,217,207 # space label, black key, name texts, hidden key list
HIDDEN = [210,235] # unused given-name slots
MIDDLE,TOP,LEFT = 4,1,3
PITCH,SIZE = 53.5,30


def words(values):
    return b"".join(struct.pack("<i",x) for x in values)


def text(raw, value, size, align, box=None, spacing=1.0):
    """Rewrite a UI Text from its font data on. The font reports a line height of twice its size."""
    check(struct.unpack_from("<q",raw,20)[0]==458,"Not a Text")
    data = value.encode("ascii")
    fit = box is not None
    body = struct.pack("<iiiiiiiiii",size,0,int(fit),14 if fit else 0,size if fit else 48,align,0,1,0 if fit else 1,0 if fit else 1)
    return raw[:208]+body+struct.pack("<fi",spacing,len(data))+data.ljust(-(-len(data)//4)*4,b"\0")


def localize(data):
    check(sha(data)==SOURCE_SHA,"Wrong name scene "+sha(data))
    env = UnityPy.load(data)
    objects = {o.path_id:o for o in env.objects}
    raws = {i:o.get_raw_data() for i,o in objects.items()}
    changed = {}
    owner = lambda i: struct.unpack_from("<q",raws[i],4)[0]
    trees = {o.path_id:o.read_typetree() for o in env.objects if o.type.name=="RectTransform"}
    place = {t["m_GameObject"]["m_PathID"]:i for i,t in trees.items()}
    moved = set()

    def rect(i, x, y, w, h):
        tree = trees[i]
        tree["m_AnchoredPosition"].update(x=float(x),y=float(y))
        tree["m_SizeDelta"].update(x=float(w),y=float(h))
        moved.add(i)

    def reparent(i, parent):
        old = trees[i]["m_Father"]["m_PathID"]
        link = next(x for x in trees[old]["m_Children"] if x["m_PathID"]==i)
        trees[old]["m_Children"].remove(link)
        trees[parent]["m_Children"].append(link)
        trees[i]["m_Father"]["m_PathID"] = parent
        moved.update((i,old,parent))

    keys = place[5]
    # Columns of keys. Each label's parent sits at the kana position, so put the parent at the column.
    middle = YS[2]
    for column,component in enumerate(COLUMNS):
        node = place[owner(component)]
        parent = trees[node]["m_Father"]["m_PathID"]
        label = "\n".join(row[column] for row in ROWS)
        if column==13:
            label = "\n\n-\n'\nSP"
        changed[component] = text(raws[component],label,SIZE,MIDDLE,spacing=PITCH/(2*SIZE))
        # Use the gold of the first key everywhere.
        changed[component] = changed[component][:44]+raws[202][44:60]+changed[component][60:]
        if trees[parent]["m_Father"]["m_PathID"]==keys:
            rect(parent,XS[column],middle,100,100)
            rect(node,0,0,60,280)
        else:
            reparent(node,keys)
            rect(node,XS[column],middle,60,280)
    # Letter spacing components on the key texts would shift single letters sideways.
    for i,raw in raws.items():
        if objects[i].type.name=="MonoBehaviour" and struct.unpack_from("<q",raw,20)[0]==151:
            changed[i] = raw[:12]+words([0])+raw[16:]
    # The selected key, drawn in black over the cursor. Draw the cursor after the keys.
    cursor = place[31]
    node = place[owner(KEY)]
    reparent(node,cursor)
    rect(node,0,0,60,60)
    changed[KEY] = text(raws[KEY],"",SIZE,MIDDLE)
    changed[KEY] = changed[KEY][:44]+struct.pack("<4f",0,0,0,1)+changed[KEY][60:]
    layers = trees[138]["m_Children"]
    link = next(x for x in layers if x["m_PathID"]==cursor)
    layers.remove(link)
    layers.insert(next(n for n,x in enumerate(layers) if x["m_PathID"]==keys)+1,link)
    moved.add(138)
    # Names. The given name shrinks to fit when twelve letters are wide.
    changed[FAMILY] = text(raws[FAMILY],"Nakayama",32,LEFT)
    rect(place[owner(FAMILY)],46,0,160,60)
    changed[GIVEN] = text(raws[GIVEN],"",36,LEFT,box=True)
    rect(place[owner(GIVEN)],38,0,236,56)
    changed[KEYS] = text(raws[KEYS],"".join(ROWS)+CARET,39,0)
    changed[SPACE] = text(raws[SPACE],"SP",SIZE,MIDDLE)
    for i in HIDDEN:
        changed[i] = text(raws[i],"",SIZE,0)
    off = [owner(SPACE),34,*(owner(i) for i in HIDDEN)] # 34 holds the four underlines

    # The form: key texts, default name, name texts, no underlines.
    raw = raws[203]
    pointer = lambda i: struct.pack("<iq",0,i)
    kana = b"".join(pointer(i) for i in (202,263,198,214,205,244,216,237,230,212))
    at = raw.index(kana)-4
    count = struct.unpack_from("<i",raw,at)[0]
    check(count==15,"Unexpected key list")
    tail = at+4+12*count
    scene = words([4])+b"Main"
    check(raw[tail:tail+8]==scene,"Unexpected next scene")
    default = tail+8
    check(raw[default:default+16]==words([9])+raw[default+4:default+13]+bytes(3),"Unexpected default name")
    names = default+16
    check(raw[names:names+4]==words([4]) and raw[names+4:names+16]==pointer(217),"Unexpected name list")
    lines = names+4+48
    check(raw[lines:lines+4]==words([4]) and raw[lines+4:lines+16]==pointer(67),"Unexpected underlines")
    changed[203] = (raw[:at]+words([2])+pointer(KEY)+pointer(SPACE)+scene+words([6])+b"Hinako\0\0"
                    +words([1])+pointer(GIVEN)+words([0])+raw[lines+4+48:])
    raw = raws[221]
    old = words([11,-338,-286,-234,-182,-130,-52,0,52,104,156,228,5,*YS])
    check(raw.count(old)==1,"Unexpected cursor stops")
    changed[221] = raw.replace(old,words([len(XS),*XS,len(YS),*YS]))
    rect(cursor,XS[0],YS[0],66,54)

    for i,new in changed.items():
        objects[i].set_raw_data(new)
    for i in moved:
        objects[i].save_typetree(trees[i])
    for i in off:
        tree = objects[i].read_typetree()
        tree["m_IsActive"] = False
        objects[i].save_typetree(tree)
    result = env.file.save()
    after = {o.path_id:o for o in UnityPy.load(result).objects}
    check(after.keys()==objects.keys(),"Changed scene objects")
    for i,o in after.items():
        if i in changed:
            check(o.get_raw_data()==changed[i],"Scene text mismatch")
        elif i in moved:
            check(o.read_typetree()==trees[i],"Scene position mismatch")
        elif i not in off:
            check(o.get_raw_data()==raws[i],"Changed object "+str(i))
    rows = [dict(id="name_scene:keys",en="\n".join(ROWS),source_sha256=sha(raws[203]),stage="proofread"),
            dict(id="name_scene:default",en="Hinako Nakayama",source_sha256=sha(raws[203]),stage="proofread")]
    return result,rows

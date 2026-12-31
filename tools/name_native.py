"""Build the taiHEN plugin that gives the name form a Latin keyboard and 12-letter names.

The game's C# code runs as native ARM code inside Media/Modules/MonoAssembliesPSP2.suprx. That file is
encrypted, so it is never modified or shipped. The plugin waits for the game to load it, checks its module
ID, then writes a few instructions and four small routines over the unused kana popup code. Those routines
sit inside the module because Mono resolves calls by decoding the BL instruction at the call site.

Offsets are relative to each module segment. They were read from the running game with the emulator's
memory viewer. rustc serves only as the assembler, and rust-lld as the linker.
"""
import hashlib
import struct
import subprocess
import tempfile
from pathlib import Path
from scenario import BUILD, WORK, check, sha
from prompts import STRINGS

NAME = "kbo2_name"
PLUGIN = Path("tai/kbo2_name.suprx")
MODULE_NID = 0x5D425D55
PLT = 0x3BE490
DEAD = 0x106E38, 0x107E50 # kana popup code in NameInput.Main, unreachable after the edits below

MACROS = r"""
.syntax unified
.arm
.text
"""

ROUTINES = MACROS+r"""
.globl show_key, press_key, show_name, start_form, plate_name, load_name
@ r7 is the NameInput object. +0x10 key texts, +0x1c default name, +0x20 name texts, +0x28 cursor,
@ +0x34 the hidden text with every key in reading order, then the caret.
get_text:
    ldr r1, [r0]
    ldr pc, [r1, #0x170]
set_text:
    ldr r2, [r0]
    ldr pc, [r2, #0x16c]
key_index:
    ldr r0, [r7, #0x28]
    ldr r1, [r0, #0x20]
    ldr r2, [r0, #0x24]
    lsl r3, r2, #4
    sub r3, r3, r2, lsl #1
    add r4, r3, r1
    bx lr
key_at_r4:
    push {r4, lr}
    ldr r0, [r7, #0x34]
    bl get_text
    mov r1, r4
    mov r2, #1
    bl string_substring
    pop {r4, pc}

@ Every frame: draw the selected key in black on the cursor. The space key shows its label.
show_key:
    bl key_index
    ldr r5, [r7, #0x10]
    ldr r6, [r5, #0x10]
    cmp r4, #69
    bne 1f
    ldr r0, [r5, #0x14]
    bl get_text
    b 2f
1:  bl key_at_r4
2:  mov r1, r0
    mov r0, r6
    bl set_text
    b main_input

@ Circle: add the key, unless it is a space at the start.
press_key:
    bl key_index
    ldr r5, name_slot
    ldr r5, [r5]
    cmp r4, #69
    bne 1f
    ldr r0, [r5]
    ldr r0, [r0, #8]
    cmp r0, #0
    beq main_error
1:  ldr r0, [r7, #0xc]
    ldr r1, sound_slot
    ldr r1, [r1]
    bl play_sound
    bl key_at_r4
    mov r1, r0
    ldr r0, [r5]
    bl string_concat
    str r0, [r5]
    mov r0, r7
    bl name_update
    b main_end

@ NameUpDate: put the whole name and a caret in the first text.
show_name:
    ldr r5, name_slot
    ldr r5, [r5]
    ldr r5, [r5]
    ldr r0, [r5, #8]
    str r0, [r7, #0x6c]
    cmp r0, #12
    bge 1f
    push {r4, lr}
    mov r4, #70
    bl key_at_r4
    pop {r4, lr}
    mov r1, r0
    mov r0, r5
    bl string_concat
    mov r5, r0
1:  ldr r0, [r7, #0x20]
    ldr r0, [r0, #0x10]
    mov r1, r5
    bl set_text
    b update_end

@ Start: a blank or Japanese name from an older save becomes the default.
start_form:
    ldr r5, name_slot
    ldr r5, [r5]
    ldr r0, [r5]
    cmp r0, #0
    beq 1f
    ldr r1, [r0, #8]
    cmp r1, #0
    beq 1f
    ldrh r1, [r0, #12]
    cmp r1, #0x3000
    blo 2f
1:  ldr r0, [r7, #0x1c]
    str r0, [r5]
2:  mov r0, r7
    bl name_update
    b start_end

@ Speaker plate: "Hinako" + " Nakayama" for up to six letters, otherwise the given name alone.
plate_name:
    ldr r2, [r1, #8]
    cmp r2, #6
    movgt r0, r1
    bxgt lr
    push {r4, lr}
    mov r2, r0
    mov r0, r1
    mov r1, r2
    bl string_concat
    pop {r4, pc}

@ Loading a save: r1 is the saved name, r0 where it goes. The original default (three kana) becomes Hinako.
@ The game's own check runs when the story scene starts, which is too early for a load from the story menu.
load_name:
    cmp r1, #0
    beq 1f
    ldr r2, [r1, #8]
    cmp r2, #3
    bne 1f
    ldr r2, [r1, #12]
    movw r3, #0x3072
    movt r3, #0x306A
    cmp r2, r3
    bne 1f
    ldrh r2, [r1, #16]
    movw r3, #0x3053
    cmp r2, r3
    bne 1f
    ldr r2, 3f
2:  add r2, pc, r2
    ldr r2, [r2]
    ldr r2, [r2]
    cmp r2, #0
    movne r1, r2
1:  str r1, [r0]
    b load_end
3:  .word hinako_slot - 2b - 8
"""

SYMBOLS = dict(main_input=0x106D74, main_error=0x106DC8, main_end=0x108470, update_end=0x1088A0,
               start_end=0x1061E0, name_slot=0x106DA8, sound_slot=0x106E20, hinako_slot=0x05B574, load_end=0x2ECFE0, play_sound=0x929D8,
               string_concat=PLT+14*16, string_substring=PLT+468*16, name_update=PLT+1046*16)

HOOK = MACROS+r"""
.globl module_start, module_stop, stub_hook, stub_info, stub_inject, info_name
.equ TARGET, {nid}
module_start:
    push {{r4, lr}}
    sub sp, sp, #24
    mov r0, #20
    str r0, [sp]
    ldr r0, =main_name
    str r0, [sp, #4]
    ldr r0, =0xCAE9ACE6
    str r0, [sp, #8]
    ldr r0, =0x2DCC4AFA
    str r0, [sp, #12]
    ldr r0, =load_hook
    str r0, [sp, #16]
    ldr r0, =hook_ref
    mov r1, sp
    bl stub_hook
    add sp, sp, #24
module_stop_value:
    mov r0, #0
    pop {{r4, pc}}
module_stop:
    mov r0, #0
    bx lr

@ sceKernelLoadStartModule(path, args, argp, flags, option, status)
load_hook:
    push {{r4, r5, r6, r7, r8, lr}}
    sub sp, sp, #8
    ldr r4, [sp, #32]
    ldr r5, [sp, #36]
    str r4, [sp]
    str r5, [sp, #4]
    ldr r6, =hook_ref
    ldr r6, [r6]
    ldr r7, [r6]
    cmp r7, #0
    ldrne ip, [r7, #4]
    ldreq ip, [r6, #8]
    blx ip
    mov r8, r0
    cmp r0, #0
    blge apply
    mov r0, r8
    add sp, sp, #8
    pop {{r4, r5, r6, r7, r8, pc}}

apply:
    push {{r4, r5, r6, lr}}
    sub sp, sp, #80
    ldr r4, =done
    ldr r0, [r4]
    cmp r0, #0
    bne 3f
    add r1, sp, #24
    mov r0, #0x34
    str r0, [r1]
    mov r0, #0
    str r0, [r1, #8]
    ldr r0, =target_name
    bl stub_info
    cmp r0, #0
    blt 3f
    ldr r0, [sp, #32]
    ldr r1, =TARGET
    cmp r0, r1
    bne 3f
    mov r0, #1
    str r0, [r4]
    ldr r5, =patches
    ldr r6, =patches_end
1:  cmp r5, r6
    bhs 3f
    mov r0, #28
    str r0, [sp, #-32]!
    ldr r0, [sp, #60]
    str r0, [sp, #4]
    ldm r5!, {{r0, r1, r2, r3}}
    str r0, [sp, #8]
    str r1, [sp, #12]
    mov r0, #0
    str r0, [sp, #16]
    str r2, [sp, #20]
    str r3, [sp, #24]
    mov r0, sp
    bl stub_inject
    add sp, sp, #32
    b 1b
3:  add sp, sp, #80
    pop {{r4, r5, r6, pc}}
.ltorg

.balign 16
stub_hook:
    mvn r0, #0
    bx lr
    mov r0, r0
    .word 0
stub_info:
    mvn r0, #0
    bx lr
    mov r0, r0
    .word 0
stub_inject:
    mvn r0, #0
    bx lr
    mov r0, r0
    .word 0

.balign 4
.globl module_info, nids_out, entries_out, exports, imports, tail
module_info:
    .hword 0, 0x0101
info_name:
    .ascii "{name}"
    .zero {pad}
    .byte 6
    .word 0, EXPORTS_OFF, IMPORTS_OFF, IMPORTS_OFF, TAIL_OFF, 0, 0, 0, 0, START_OFF, STOP_OFF, 0, 0, 0, 0
exports:
    .hword 0x20, 0, 0x8000, 2
    .word 1, 0, 0, 0, nids_out, entries_out
imports:
    .hword 0x34, 1, 0, 3
    .hword 0, 0
    .word 0, 0x203D1A28, lib_name, 0, nids_in, entries_in, 0, 0, 0, 0
tail:
nids_out: .word 0x935CD196, 0x79F8E492, 0x6C2224BA
entries_out: .word module_start, module_stop, module_info
nids_in: .word 0x53636E5D, 0xA5899384, 0xCE25B9BC
entries_in: .word stub_hook, stub_info, stub_inject
patches:
{table}
patches_end:
lib_name: .asciz "taihen"
main_name: .asciz "UnityPlayer_2017417_M"
target_name: .asciz "MonoAssembliesPSP2"
.balign 4
{payload}
.balign 4

.data
hook_ref: .word 0
done: .word 0
"""


def assemble(folder, name, source, bases, symbols=()):
    """Assemble with rustc, link at each pair of (text, data) addresses and return the images."""
    root = Path(subprocess.run(["rustc","--print","sysroot"],check=True,capture_output=True,text=True).stdout.strip())
    lld = root/"lib/rustlib/x86_64-pc-windows-msvc/bin/rust-lld.exe"
    (folder/(name+".s")).write_text(source,encoding="utf8")
    (folder/(name+".rs")).write_text('#![feature(no_core,lang_items,rustc_attrs)]\n#![no_core]\n#![crate_type="lib"]\n'
        '#[lang="pointee_sized"] pub trait P{}\n#[lang="meta_sized"] pub trait M:P{}\n#[lang="sized"] trait Sized:M{}\n'
        '#[rustc_builtin_macro] macro_rules! global_asm{()=>{}}\n#[rustc_builtin_macro] macro_rules! include_str{()=>{}}\n'
        f'global_asm!(include_str!("{name}.s"),options(raw));\n',encoding="utf8")
    import os
    env = dict(os.environ,RUSTC_BOOTSTRAP="1")
    subprocess.run(["rustc","-Awarnings","--target","armv7a-none-eabihf","--emit","obj","-o",name+".o",name+".rs"],check=True,cwd=folder,env=env)
    images = []
    for text,data in bases:
        (folder/"link.ld").write_text(f"SECTIONS {{ . = {text:#x}; .text : {{ *(.text*) }} . = {data:#x}; .data : {{ *(.data*) }} "
                                      "/DISCARD/ : { *(.ARM*) *(.comment) *(.note*) } }",encoding="utf8")
        subprocess.run([lld,"-flavor","gnu","-T","link.ld","-e","0","--no-gc-sections","-o",name+".elf",name+".o",
                        *[f"--defsym={k}={v:#x}" for k,v in symbols]],check=True,cwd=folder)
        images.append(read_elf((folder/(name+".elf")).read_bytes()))
    return images


def read_elf(blob):
    offset = struct.unpack_from("<I",blob,32)[0]
    count,names = struct.unpack_from("<HH",blob,48)
    heads = [struct.unpack_from("<10I",blob,offset+40*i) for i in range(count)]
    def text(section,at):
        start = section[4]+at
        return blob[start:blob.index(b"\0",start)].decode()
    sections,symbols = {},{}
    for head in heads:
        sections[text(heads[names],head[0])] = head[3],blob[head[4]:head[4]+head[5]]
        if head[1] == 2:
            for at in range(head[4],head[4]+head[5],16):
                name,value = struct.unpack_from("<II",blob,at)
                symbols[text(heads[head[6]],name)] = value
    return sections,symbols


def branch(at, to, link=False):
    return struct.pack("<I",(0xEB000000 if link else 0xEA000000)|((to-at-8)>>2&0xFFFFFF))


def patches(folder):
    """Every write to the game's module as (segment, offset, original first word, new bytes, note)."""
    (sections,symbols), = assemble(folder,"routines",ROUTINES,[(DEAD[0],0x200000)],SYMBOLS.items())
    start,code = sections[".text"]
    check(start==DEAD[0] and start+len(code)<=DEAD[1],"Routines do not fit")
    word = lambda value: struct.pack("<I",value)
    token = lambda value: struct.pack(">I",0xC0000000|value)
    family,opening,closing = STRINGS
    return [
        (0,DEAD[0],None,code,"routines"),
        (0,0x106474,0x1A000184,word(0xE1A00000),"always use the main keyboard"),
        (0,0x106478,0xE3570000,branch(0x106478,symbols["show_key"]),"draw the selected key"),
        (0,0x106DC0,0xE3500004,word(0xE350000C),"12-letter limit"),
        (0,0x106E0C,0xE3570000,branch(0x106E0C,symbols["press_key"]),"type the selected key"),
        (0,0x1084A4,0x0A000001,word(0xEA000001),"skip the popup text"),
        (0,0x1085A4,0xE3500004,word(0xE350000C),"12-letter limit"),
        (0,0x1085C8,0xE3A02004,word(0xE3A0200C),"12-letter limit"),
        (0,0x1085F0,0xE3A06000,branch(0x1085F0,symbols["show_name"]),"show the name as one text"),
        (0,0x105F80,0xE59F0000,branch(0x105F80,symbols["start_form"]),"replace an old Japanese name"),
        (0,0x05B4A8,0xE59F0000,branch(0x05B4A8,0x05B53C),"turn the old default into Hinako after a load"),
        (0,0x2ECFDC,0xE5801000,branch(0x2ECFDC,symbols["load_name"]),"turn the old default into Hinako in a loaded save"),
        (0,0x07B734,0xEB0D0B8D,branch(0x07B734,symbols["plate_name"],True),"speaker plate order"),
        (0,0x2EA59C,0xE5922000,word(0xE3A02000),"given name only in the save list"),
        (0,0x2EA7CC,0xE5922000,word(0xE3A02000),"given name only in the save list"),
        (1,None,b"\x11\0\x9e\x46",b"\x11\0"+struct.pack(">H",0x8000|family),"family name"),
        (1,None,b"\x11\0\xc0\0\xaa\x80",b"\x11\0"+token(opening),"prompt opening"),
        (1,None,b"\x11\0\xc0\0\xaa\x8a",b"\x11\0"+token(closing),"prompt ending"),
    ]


# Mono's encoded string references, as offsets in the module's data segment.
REFERENCES = {b"\x11\0\x9e\x46":0x2B08B, b"\x11\0\xc0\0\xaa\x80":0x3198B, b"\x11\0\xc0\0\xaa\x8a":0x31991}


def plugin(folder):
    table,payload = [],[]
    for i,(segment,offset,old,new,note) in enumerate(patches(folder)):
        offset = REFERENCES[old] if segment else offset
        table.append(f"    .word {segment}, {offset:#x}, patch{i}, {len(new)}")
        payload.append(f"patch{i}: .byte "+",".join(map(str,new))+"\n.balign 4")
    source = HOOK.format(nid=hex(MODULE_NID),name=NAME,pad=27-len(NAME),table="\n".join(table),payload="\n".join(payload))
    for label,expression in dict(EXPORTS_OFF="exports",IMPORTS_OFF="imports",TAIL_OFF="tail",START_OFF="module_start",
                                 STOP_OFF="module_stop").items():
        source = source.replace(label,f"{expression} - text_base")
    source = source.replace(".text\n",".text\ntext_base:\n",1)
    a,b,c = assemble(folder,"plugin",source,[(0x81000000,0x81100000),(0x82000000,0x81100000),(0x81000000,0x82100000)])
    text,data = a[0][".text"][1],a[0][".data"][1]
    text += bytes(-len(text)%4)
    relocs = bytearray()
    for at in range(0,len(text),4):
        value = int.from_bytes(text[at:at+4],"little")
        moved = [int.from_bytes(x[0][".text"][1][at:at+4].ljust(4,b"\0"),"little")-value for x in (b,c)]
        if moved == [0,0]:
            continue
        check(moved in ([0x1000000,0],[0,0x1000000]),"Unexpected relocation at "+hex(at))
        target = moved.index(0x1000000)
        relocs += struct.pack("<III",target<<4|2<<8,value-[0x81000000,0x81100000][target],at)
    check(b[0][".data"][1]==data==c[0][".data"][1],"Relocation in data")
    entry = a[1]["module_info"]-0x81000000
    # Program headers: code, data and Sony relocations.
    parts = [(1,text,0x81000000,5,16),(1,data,0x81100000,6,16),(0x60000000,bytes(relocs),0,0,16)]
    body = bytearray(0x34+32*3)
    heads = []
    for kind,blob,address,flags,align in parts:
        body += bytes(-len(body)%16)
        heads.append(struct.pack("<8I",kind,len(body),address,0,len(blob),len(blob) if address else 0,flags,align))
        body += blob
    body[0x34:0x34+96] = b"".join(heads)
    ident = b"\x7fELF\1\1\1".ljust(16,b"\0")
    head = lambda: ident+struct.pack("<HHIIIIIHHHHHH",0xFE04,40,1,entry,0x34,0,0x05000000,0x34,0x20,3,0,0,0)
    body[:0x34] = head()
    nid_at = struct.unpack_from("<I",heads[0],4)[0]+entry+52
    body[nid_at:nid_at+4] = hashlib.sha256(body).digest()[:4]
    return fake_self(bytes(body),heads,head())


def fake_self(elf, heads, ehdr):
    """Wrap the ELF as vita-make-fself does for homebrew plugins."""
    elf_at = 0x80+0x20
    phdr_at = (elf_at+0x34+15)&~15
    info_at = phdr_at+32*len(heads)
    version_at = info_at+32*len(heads)
    control_at = version_at+16
    constant = bytes.fromhex("627CB1808AB938E32C8C09170872 6A579E2586E4".replace(" ",""))
    control = b"".join([
        struct.pack("<4I",4,0x50,1,0)+constant+hashlib.sha256(elf).digest()+bytes(4)+bytes(8),
        struct.pack("<4I",5,0x110,1,0)+bytes(0x100),
        struct.pack("<4I",6,0x110,1,0)+struct.pack("<I",1)+bytes(0xFC),
        struct.pack("<4I",7,0x50,0,0)+bytes(0x40)])
    check(len(control)==0x50+0x110+0x110+0x50,"Control info size")
    result = bytearray(0x1000)
    result[:0x80] = struct.pack("<IIHHI",0x454353,3,0xC0,1,0x600)+struct.pack("<14Q",0x1000,len(elf),0x1000+len(elf),0,4,0x80,
        elf_at,phdr_at,0,info_at,version_at,control_at,len(control),0)
    result[0x80:0xA0] = struct.pack("<QIIQQ",0x2F00000000000001,0,8,0x1000000000000,0)
    result[elf_at:elf_at+0x34] = ehdr
    result[phdr_at:info_at] = b"".join(heads)
    for i,head in enumerate(heads):
        offset,size = struct.unpack_from("<I",head,4)[0],struct.unpack_from("<I",head,16)[0]
        result[info_at+32*i:info_at+32*i+32] = struct.pack("<4Q",0x1000+offset,size,1,2)
    result[version_at:version_at+16] = struct.pack("<4I",1,0,16,0)
    result[control_at:control_at+len(control)] = control
    return bytes(result)+elf


def build():
    with tempfile.TemporaryDirectory() as folder:
        blob = plugin(Path(folder))
    dest = WORK/"qa"/BUILD/PLUGIN
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_bytes(blob)
    (dest.parent/"config.txt").write_text("*PCSG01241\nux0:tai/kbo2_name.suprx\n",encoding="ascii",newline="\n")
    print("Plugin",len(blob),"bytes",sha(blob))


if __name__ == "__main__":
    build()

#!/usr/bin/env python3
"""Дизассемблер .so с разрешением вызовов в имена символов.

Использование:
  disasm.py <elf> <regex-символа> [глубина=0]
Глубина >0 — рекурсивно печатать вызываемые функции (BL/BLX).
"""
import re, sys, bisect
from elftools.elf.elffile import ELFFile
from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM, CS_MODE_THUMB, CS_MODE_LITTLE_ENDIAN
from capstone.arm import ARM_OP_IMM, ARM_INS_BL, ARM_INS_BLX, ARM_INS_B

path, pat = sys.argv[1], sys.argv[2]
depth = int(sys.argv[3]) if len(sys.argv) > 3 else 0

f = open(path, "rb")
elf = ELFFile(f)
symtab = elf.get_section_by_name(".symtab") or elf.get_section_by_name(".dynsym")

syms = []          # (addr, size, name, thumb)
for s in symtab.iter_symbols():
    if s["st_value"] and s.name:
        syms.append((s["st_value"] & ~1, s["st_size"], s.name, bool(s["st_value"] & 1)))
syms.sort()
addrs = [s[0] for s in syms]


def name_of(addr):
    i = bisect.bisect_right(addrs, addr) - 1
    if i >= 0:
        a, size, n, _ = syms[i]
        if size == 0 or addr < a + size:
            return n
    return None


def get_bytes(addr, size):
    for seg in elf.iter_segments():
        if seg["p_type"] == "PT_LOAD":
            start = seg["p_vaddr"]
            end = start + seg["p_filesz"]
            if start <= addr < end:
                f.seek(seg["p_offset"] + (addr - start))
                return f.read(min(size, end - addr))
    return b""


seen = set()


def disasm(addr, thumb, label, level=0):
    key = (addr, thumb)
    if key in seen or level > depth:
        return
    seen.add(key)
    code = get_bytes(addr, 4096)
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB if thumb else CS_MODE_ARM)
    md.detail = True
    print(f"\n# {'  ' * level}{label} @ 0x{addr:x} ({'thumb' if thumb else 'arm'})")
    n = 0
    for ins in md.disasm(code, addr):
        note = ""
        for op in ins.operands:
            if op.type == ARM_OP_IMM:
                tgt = op.imm
                nm = name_of(tgt & ~1)
                if nm and (ins.id in (ARM_INS_BL, ARM_INS_BLX, ARM_INS_B)):
                    note = f"   ; -> {nm}"
                    if ins.id in (ARM_INS_BL, ARM_INS_BLX):
                        pending.append((tgt & ~1, bool(tgt & 1), nm, level + 1))
                    break
        print(f"  {ins.address:08x}: {ins.mnemonic:<8} {ins.op_str}{note}")
        n += 1
        if n > 400 or ins.mnemonic in ("bx", "pop") and "pc" in ins.op_str:
            print("  ...")
            break


pending = []
for a, size, n, thumb in syms:
    if re.search(pat, n):
        print(f"=== {n} (size={size}) ===")
        disasm(a, thumb, n)
        while pending:
            a2, t2, n2, lvl = pending.pop(0)
            disasm(a2, t2, n2, lvl)

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
patch_module_for_k11.py — 把 Reno7 (5.4.254-qgki-gaa96eae94d32) 的 kernelsu.ko
适配到 OPPO K11 5G (PJC110 / 5.4.254-qgki-g0be4cd886d85)。

做两件事（只改元数据，不改模块代码）：
  1) .modinfo 里的 vermagic 字符串：gaa96eae94d32 -> g0be4cd886d85
  2) __versions 段中每个导入符号的 CRC：替换为 K11 内核 __kcrctab 里的值
     （K11 Image 中的 ksymtab/kcrctab 槽位在文件里是 0，真实值在启动重定位表
       .rela 的 addend 里，本脚本按重定位表还原 ksymtab 名字 -> CRC 映射）

用法：
  python3 patch_module_for_k11.py \
      --image  boot_extract/kernel.bin \
      --in     kernelsu-reno7.ko \
      --out    kernelsu-k11.ko

依赖：仅 Python3 标准库。image 必须是 PJC110_15.0.0.2001(CN01) 的
      49,517,056 字节 raw ARM64 Image（boot.img 偏移 4096 处切出）。
"""
import argparse
import struct
import sys

# ---- 该内核镜像的固定参数（vmlinux-to-elf / nm 反推，见 README-K11.md）----
TEXT_BASE         = 0xffffffc010080000
IMAGE_FILE_SIZE   = 0x2f39200            # boot header kernel_size
RELA_FILE_OFF     = 0x2886518            # Image 内重定位表(.rela dyn)文件偏移
RELA_COUNT        = 135551
KSYMTAB_ADDR      = 0xffffffc01267f800   # __start___ksymtab
KSYMTAB_COUNT     = 7707
KCRCTAB_ADDR      = 0xffffffc0126d0cc8   # __start___kcrctab
KSYMTAB_GPL_ADDR  = 0xffffffc0126aca88   # __start___ksymtab_gpl
KSYMTAB_GPL_COUNT = 6168
KCRCTAB_GPL_ADDR  = 0xffffffc0126d8534   # __start___kcrctab_gpl

OLD_VERMAGIC = (b"vermagic=5.4.254-qgki-gaa96eae94d32"
                b" SMP preempt mod_unload modversions aarch64")
NEW_VERMAGIC = (b"vermagic=5.4.254-qgki-g0be4cd886d85"
                b" SMP preempt mod_unload modversions aarch64")


def build_exports(image: bytes) -> dict:
    """解析启动重定位表还原 __ksymtab -> 符号名，再与 __kcrctab 配对。"""
    reloc = {}
    for i in range(RELA_COUNT):
        off = RELA_FILE_OFF + 24 * i
        r_off, _r_info, r_add = struct.unpack_from("<QQq", image, off)
        reloc[r_off] = r_add & 0xFFFFFFFFFFFFFFFF

    def v2o(v):
        if TEXT_BASE <= v < TEXT_BASE + len(image):
            return v - TEXT_BASE
        return None

    def cstr(v):
        o = v2o(v)
        if o is None:
            return None
        e = image.find(b"\0", o)
        if e < 0:
            return None
        return image[o:e].decode("utf-8", "replace")

    exports = {}
    for ks_start, count, crc_start in (
        (KSYMTAB_ADDR, KSYMTAB_COUNT, KCRCTAB_ADDR),
        (KSYMTAB_GPL_ADDR, KSYMTAB_GPL_COUNT, KCRCTAB_GPL_ADDR),
    ):
        for i in range(count):
            entry = ks_start + 24 * i
            name_ptr = reloc.get(entry + 8)
            name = cstr(name_ptr) if name_ptr else None
            crc_off = v2o(crc_start + 4 * i)
            if not name or crc_off is None:
                continue
            crc = struct.unpack_from("<I", image, crc_off)[0]
            exports[name] = crc
    return exports


def patch_module(mod: bytes, exports: dict) -> bytes:
    e_shoff = struct.unpack_from("<Q", mod, 0x28)[0]
    e_shentsize = struct.unpack_from("<H", mod, 0x3A)[0]
    e_shnum = struct.unpack_from("<H", mod, 0x3C)[0]
    e_shstrndx = struct.unpack_from("<H", mod, 0x3E)[0]

    def sh(i):
        o = e_shoff + i * e_shentsize
        f = struct.unpack_from("<IIQQQQIIQQ", mod, o)
        return dict(name=f[0], off=f[4], size=f[5])

    shstr = sh(e_shstrndx)

    def sname(x):
        o = shstr["off"] + x
        return mod[o:mod.index(b"\0", o)].decode("utf-8", "replace")

    secs = []
    for i in range(e_shnum):
        s = sh(i)
        s["sname"] = sname(s["name"])
        secs.append(s)
    ver = next(s for s in secs if s["sname"] == "__versions")

    buf = bytearray(mod)
    n = ver["size"] // 64
    matched = changed = 0
    missing = []
    for i in range(n):
        o = ver["off"] + i * 64
        old_crc = struct.unpack_from("<Q", buf, o)[0]
        name = bytes(buf[o + 8:o + 8 + 56]).split(b"\0")[0].decode("utf-8", "replace")
        if name in exports:
            matched += 1
            if exports[name] != old_crc:
                struct.pack_into("<Q", buf, o, exports[name])
                changed += 1
        else:
            missing.append(name)
    print(f"__versions: entries={n} matched={matched} changed={changed} missing={len(missing)}")
    if missing:
        print("missing symbols (K11 未导出，加载会失败):", missing[:40])

    idx = buf.find(OLD_VERMAGIC)
    if idx < 0:
        raise SystemExit("vermagic not found in module")
    buf[idx:idx + len(NEW_VERMAGIC)] = NEW_VERMAGIC
    print(f"vermagic: {OLD_VERMAGIC.decode()}")
    print(f"       -> {NEW_VERMAGIC.decode()}")
    return bytes(buf)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True)
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    image = open(a.image, "rb").read()
    if len(image) != IMAGE_FILE_SIZE:
        print(f"[!] image size {len(image)} != expected {IMAGE_FILE_SIZE}", file=sys.stderr)
    exports = build_exports(image)
    print("K11 exported symbols:", len(exports))
    with open(a.inp, "rb") as f:
        mod = f.read()
    out = patch_module(mod, exports)
    with open(a.out, "wb") as f:
        f.write(out)
    print("wrote", a.out, len(out), "bytes")


if __name__ == "__main__":
    main()

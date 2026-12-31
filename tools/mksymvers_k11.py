import struct
k=open('/mnt/c/rootwork/k11/kernel.bin','rb').read()
REL=0x2886518; NREL=135551
reloc={}
for i in range(NREL):
    o=REL+24*i
    r_off,r_info,r_add=struct.unpack_from("<QQq",k,o)
    reloc[r_off]=r_add & 0xffffffffffffffff
TEXT=0xffffffc010080000
def v2o(v):
    if TEXT <= v < TEXT+len(k): return v-TEXT
    return None
def cstr(v):
    o=v2o(v)
    if o is None: return ""
    e=k.index(b"\0",o)
    return k[o:e].decode(errors="replace")
out=[]
groups=[(0xffffffc01267f800,7707,0xffffffc0126d0cc8,"EXPORT_SYMBOL"),
        (0xffffffc0126aca88,6168,0xffffffc0126d8534,"EXPORT_SYMBOL_GPL")]
for ks,cnt,crcs,etype in groups:
    for i in range(cnt):
        e=ks+24*i
        name=reloc.get(e+8)
        nm=cstr(name) if name else ""
        if not nm: continue
        ns=reloc.get(e+16)
        nsname=cstr(ns) if ns else ""
        co=v2o(crcs+4*i)
        crc=struct.unpack_from("<I",k,co)[0]
        out.append("0x%08x\t%s\tvmlinux\t%s\t%s" % (crc, nm, etype, nsname))
open('/root/ws/a/kernel/Module.symvers','w').write("\n".join(out)+"\n")
print("wrote",len(out),"symbols; with namespace:",sum(1 for l in out if l.split("\t")[4]))
print("\n".join(out[:3]))
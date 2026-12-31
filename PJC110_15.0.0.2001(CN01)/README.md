# PJC110_15.0.0.2001(CN01) 鈥?GhostLock54

| 椤?| 鍊?|
|---|---|
| 鏈哄瀷 | OPPO K11 5G锛圥JC110 / sm7325锛?|
| 鐗堟湰 | PJC110_15.0.0.2001(CN01)锛圕olorOS 15 / Android 15锛?|
| 鍐呮牳 | `5.4.254-qgki-g0be4cd886d85` |
| 鐘舵€?| 鐪熸満瀹炴祴閫氳繃锛堜复鏃?root 鎴愬姛锛孠ernelSU 妯″潡 `finit_module` 鍔犺浇鎴愬姛锛?|

## 鏂囦欢

| 鏂囦欢 | 璇存槑 |
|---|---|
| `boot.img` | 鍘熷巶 boot锛?01,326,592 B锛寁3 header锛?|
| `ghostlock54-k11` | exploit锛宎arch64 闈欐€?ELF锛?,216,792 B锛夛紝宸插唴宓屾湰鐗堟湰 `kernelsu.ko` |
| `kernelsu-k11.ko` | K11 婧愮爜锛坄oppo/sm7325_v_15.0.0_k11`锛? 璁惧 config 閲嶇紪鐨?KernelSU 妯″潡锛?20,088 B锛宻trip debug锛夛紝vermagic 涓烘湰鐗堟湰鍐呮牳 |
| `src/` | 閫傞厤鍚庣殑 exploit 婧愮爜锛坄kernel_offsets.h` / `futex.c`锛?|
| `Makefile` | `make` 鈫?鐢ㄥ悓鐩綍 `kernelsu-k11.ko` 鍐呭祵閲嶇紪 `ghostlock54-k11` |
| `boot_extract/` | `kernel.bin`锛坮aw ARM64 Image锛夈€乣vmlinux.elf`锛坘allsyms 杩樺師锛夈€乣config.txt`锛圛KCONFIG锛?|

SHA-256锛?
- `kernelsu-k11.ko`锛歚1477E48A988B3D148D17408742F92D50DE22DFEE6C62540047ACE08FBD4CDFC4`
- `ghostlock54-k11`锛歚14413AB3C17D34760A3EDCD9F0BD3A6527DDBD0363849CCFC9C8E520865EA1C1`

## 涓婃満

```bat
adb push "PJC110_15.0.0.2001(CN01)\ghostlock54-k11" /data/local/tmp/ghostlock54
adb push "PJC110_15.0.0.2001(CN01)\kernelsu-k11.ko" /data/local/tmp/kernelsu.ko
adb shell chmod 755 /data/local/tmp/ghostlock54
adb shell -t /data/local/tmp/ghostlock54 -f
```

- 浠呬复鏃?root锛堜笉鍔犺浇妯″潡锛夛細`adb shell -t /data/local/tmp/ghostlock54 -s`
- 鍙楠岃瘉锛歚adb shell -t /data/local/tmp/ghostlock54 --leak-only`
- 鎴愬姛鍚庤 KernelSU Manager v3.3.2锛屾巿鏉冨悗 `su` 涓?`u:r:ksu:s0`
- 鍦?exploit 鐨?`u:r:kernel:s0` shell 閲?`pm/cmd/am` 涓嶅彲鐢紱绂佺敤鍖呰鍦ㄦ櫘閫?adb shell 鐢?`pm disable-user --user 0 com.oplus.ota` 绛?
## 澶囨敞

- 涓?2201 鐩告瘮锛氬亸绉汇€侀厤缃€佸鍑?CRC銆佸叧閿嚱鏁颁唬鐮佸畬鍏ㄤ竴鑷达紝**浠呭唴鏍?release 涓蹭笉鍚?*锛屾墍浠ヤ袱涓増鏈繀椤诲悇鐢ㄥ悇鐨?`kernelsu-k11.ko` / `ghostlock54-k11`銆?- 璇︾粏鎺ㄥ銆佹ā鍧楅噸缂栨祦绋嬨€佹牎楠岃褰曡涓婄骇鐩綍 `..\README-K11.md`銆?
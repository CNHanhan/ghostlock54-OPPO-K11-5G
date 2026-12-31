# PJC110_15.0.0.2201(CN01) 鈥?GhostLock54

| 椤?| 鍊?|
|---|---|
| 鏈哄瀷 | OPPO K11 5G锛圥JC110 / sm7325锛?|
| 鐗堟湰 | PJC110_15.0.0.2201锛圕olorOS 15 / Android 15锛宍PJC110_15.0.0.2201_boot.zip`锛?|
| 鍐呮牳 | `5.4.254-qgki-gbf2b45819983` |
| 鐘舵€?| 鐢?2201 boot.img 鎻愬彇鏍稿鍚庣敓鎴愶紝涓?2001 浠呭唴鏍?release 涓蹭笉鍚?|

## 鏂囦欢

| 鏂囦欢 | 璇存槑 |
|---|---|
| `boot.img` | 2201 鍘熷巶 boot锛?01,326,592 B锛屼粠 zip 瑙ｅ嚭锛?|
| `PJC110_15.0.0.2201_boot.zip` | 鍘熷涓嬭浇鍖?|
| `ghostlock54-k11` | exploit锛宎arch64 闈欐€?ELF锛?,216,792 B锛夛紝宸插唴宓?2201 vermagic 鐨?`kernelsu.ko` |
| `kernelsu-k11.ko` | K11 婧愮爜閲嶇紪鐨?KernelSU 妯″潡锛?20,088 B锛夛紝vermagic = `5.4.254-qgki-gbf2b45819983 SMP preempt mod_unload modversions aarch64` |
| `src/` | exploit 婧愮爜锛堜笌 2001 鐩稿悓锛屼粎 `KERNEL_VERSION_STR` 鏀规垚 2201 涓诧級 |
| `Makefile` | `make` 鈫?鐢ㄥ悓鐩綍 `kernelsu-k11.ko` 鍐呭祵閲嶇紪 `ghostlock54-k11` |
| `boot_extract/` | `kernel.bin`銆乣vmlinux.elf`銆乣config.txt` |

SHA-256锛?
- `kernelsu-k11.ko`锛歚1A00C1E9F734AEF0220B7378D1A3E0FE0F64E0A384D3421C28CF280A779297D9`
- `ghostlock54-k11`锛歚4F6D8AA15F0049DD88BDD5D8F9B9E19B83B6768B33239DC1D0460989336F2485`

## 涓婃満

```bat
adb push "PJC110_15.0.0.2201(CN01)\ghostlock54-k11" /data/local/tmp/ghostlock54
adb push "PJC110_15.0.0.2201(CN01)\kernelsu-k11.ko" /data/local/tmp/kernelsu.ko
adb shell chmod 755 /data/local/tmp/ghostlock54
adb shell sha256sum /data/local/tmp/kernelsu.ko
adb shell -t /data/local/tmp/ghostlock54 -f
```

- 涓€瀹氬甫 `-f`锛堣鐩栬澶囦笂鏃х増鏈暀涓嬬殑 `/data/local/tmp/kernelsu.ko`锛夈€?- 浠呬复鏃?root锛歚adb shell -t /data/local/tmp/ghostlock54 -s`
- 鍙楠岃瘉锛歚adb shell -t /data/local/tmp/ghostlock54 --leak-only`
- 鎴愬姛鏍囧織锛歚[KSU] overwritten ... (420088 bytes)` 鈫?`[KSU] KernelSU loaded (finit_module)` 鈫?鎵撳紑 KernelSU Manager v3.3.2 鎺堟潈銆?
## 涓?2001 鐨勬牳瀵圭粨鏋?
| 椤?| 2001 | 2201 | 缁撹 |
|---|---|---|---|
| release | `5.4.254-qgki-g0be4cd886d85` | `5.4.254-qgki-gbf2b45819983` | 涓嶅悓 鈫?鏀?vermagic |
| IKCONFIG `.config` | 鈥?| 鈥?| 閫愯涓€鑷达紙diff 0锛?|
| `init_task`/`init_cred`/`selinux_state`/`__log_buf` | `0x2cb4ac0`/`0x2cc18b0`/`0x2f3a000`/`0x2f511bc` | 鍚?| 涓€鑷?|
| `task_state`/`futex_wait_requeue_pi`/`sel_read_enforce`/`kallsyms_lookup_name` | `0x5d1db4`/`0x358d00`/`0x7675b0`/`0x36a000` | 鍚?| 涓€鑷?|
| 涓変釜鍏抽敭鍑芥暟鍙嶆眹缂?| 鈥?| 鈥?| diff 0 琛?|
| 瀵煎嚭绗﹀彿 name鈫扖RC | 13875 涓?| 13875 涓?| 瀹屽叏涓€鑷?|

鎵€浠?`src/` 鐨勫亸绉伙紙鍚?`STAMP_VREG_OFF=0x148`銆乣WAITER_FROM_SYSCALL_SP=0x198`锛夊師鏍锋部鐢紱
`kernelsu-k11.ko` 鍙妸 `.modinfo` 鐨?vermagic 鍋氫簡绛夐暱鏇挎崲锛坄g0be4cd886d85` 鈫?`gbf2b45819983`锛夛紝鍏朵綑瀛楄妭鐩稿悓銆?
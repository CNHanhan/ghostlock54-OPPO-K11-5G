# PJC110_15.0.0.2201(CN01) — GhostLock54

| 项 | 值 |
|---|---|
| 机型 | OPPO K11 5G（PJC110 / sm7325） |
| 版本 | PJC110_15.0.0.2201（ColorOS 15 / Android 15，`PJC110_15.0.0.2201_boot.zip`） |
| 内核 | `5.4.254-qgki-gbf2b45819983` |
| 状态 | 真机实测通过（exploit 到 cred=init_cred、SELinux permissive、uid=0 全 cap；KernelSU 模块 `finit_module` 加载成功） |

## 文件

| 文件 | 说明 |
|---|---|
| `boot.img` | 2201 原厂 boot（201,326,592 B，从 zip 解出） |
| `PJC110_15.0.0.2201_boot.zip` | 原始下载包 |
| `ghostlock54-k11` | exploit，aarch64 静态 ELF（1,216,792 B），已内嵌 2201 vermagic 的 `kernelsu.ko` |
| `kernelsu-k11.ko` | K11 源码重编的 KernelSU 模块（420,088 B），vermagic = `5.4.254-qgki-gbf2b45819983 SMP preempt mod_unload modversions aarch64` |
| `src/` | exploit 源码（与 2001 相同，仅 `KERNEL_VERSION_STR` 改成 2201 串） |
| `Makefile` | `make` → 用同目录 `kernelsu-k11.ko` 内嵌重编 `ghostlock54-k11` |
| `boot_extract/` | `kernel.bin`、`vmlinux.elf`、`config.txt` |

SHA-256：

- `kernelsu-k11.ko`：`1A00C1E9F734AEF0220B7378D1A3E0FE0F64E0A384D3421C28CF280A779297D9`
- `ghostlock54-k11`：`4F6D8AA15F0049DD88BDD5D8F9B9E19B83B6768B33239DC1D0460989336F2485`

## 上机

```bat
adb push "PJC110_15.0.0.2201(CN01)\ghostlock54-k11" /data/local/tmp/ghostlock54
adb push "PJC110_15.0.0.2201(CN01)\kernelsu-k11.ko" /data/local/tmp/kernelsu.ko
adb shell chmod 755 /data/local/tmp/ghostlock54
adb shell sha256sum /data/local/tmp/kernelsu.ko
adb shell -t /data/local/tmp/ghostlock54 -f
```

- 一定带 `-f`（覆盖设备上旧版本留下的 `/data/local/tmp/kernelsu.ko`）。
- 仅临时 root：`adb shell -t /data/local/tmp/ghostlock54 -s`
- 只读验证：`adb shell -t /data/local/tmp/ghostlock54 --leak-only`
- 成功标志：`[KSU] overwritten ... (420088 bytes)` → `[KSU] KernelSU loaded (finit_module)` → 打开 KernelSU Manager v3.3.2 授权。

## 与 2001 的核对结果

| 项 | 2001 | 2201 | 结论 |
|---|---|---|---|
| release | `5.4.254-qgki-g0be4cd886d85` | `5.4.254-qgki-gbf2b45819983` | 不同 → 改 vermagic |
| IKCONFIG `.config` | — | — | 逐行一致（diff 0） |
| `init_task`/`init_cred`/`selinux_state`/`__log_buf` | `0x2cb4ac0`/`0x2cc18b0`/`0x2f3a000`/`0x2f511bc` | 同 | 一致 |
| `task_state`/`futex_wait_requeue_pi`/`sel_read_enforce`/`kallsyms_lookup_name` | `0x5d1db4`/`0x358d00`/`0x7675b0`/`0x36a000` | 同 | 一致 |
| 三个关键函数反汇编 | — | — | diff 0 行 |
| 导出符号 name→CRC | 13875 个 | 13875 个 | 完全一致 |

所以 `src/` 的偏移（含 `STAMP_VREG_OFF=0x148`、`WAITER_FROM_SYSCALL_SP=0x198`）原样沿用；
`kernelsu-k11.ko` 只把 `.modinfo` 的 vermagic 做了等长替换（`g0be4cd886d85` → `gbf2b45819983`），其余字节相同。

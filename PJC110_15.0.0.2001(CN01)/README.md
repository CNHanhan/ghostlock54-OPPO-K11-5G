# PJC110_15.0.0.2001(CN01) — GhostLock54

| 项 | 值 |
|---|---|
| 机型 | OPPO K11 5G（PJC110 / sm7325） |
| 版本 | PJC110_15.0.0.2001(CN01)（ColorOS 15 / Android 15） |
| 内核 | `5.4.254-qgki-g0be4cd886d85` |
| 状态 | 真机实测通过（临时 root 成功，KernelSU 模块 `finit_module` 加载成功） |

## 文件

| 文件 | 说明 |
|---|---|
| `boot.img` | 原厂 boot（201,326,592 B，v3 header） |
| `ghostlock54-k11` | exploit，aarch64 静态 ELF（1,216,792 B），已内嵌本版本 `kernelsu.ko` |
| `kernelsu-k11.ko` | K11 源码（`oppo/sm7325_v_15.0.0_k11`）+ 设备 config 重编的 KernelSU 模块（420,088 B，strip debug），vermagic 为本版本内核 |
| `src/` | 适配后的 exploit 源码（`kernel_offsets.h` / `futex.c`） |
| `Makefile` | `make` → 用同目录 `kernelsu-k11.ko` 内嵌重编 `ghostlock54-k11` |
| `boot_extract/` | `kernel.bin`（raw ARM64 Image）、`vmlinux.elf`（kallsyms 还原）、`config.txt`（IKCONFIG） |

SHA-256：

- `kernelsu-k11.ko`：`1477E48A988B3D148D17408742F92D50DE22DFEE6C62540047ACE08FBD4CDFC4`
- `ghostlock54-k11`：`14413AB3C17D34760A3EDCD9F0BD3A6527DDBD0363849CCFC9C8E520865EA1C1`

## 上机

```bat
adb push "PJC110_15.0.0.2001(CN01)\ghostlock54-k11" /data/local/tmp/ghostlock54
adb push "PJC110_15.0.0.2001(CN01)\kernelsu-k11.ko" /data/local/tmp/kernelsu.ko
adb shell chmod 755 /data/local/tmp/ghostlock54
adb shell -t /data/local/tmp/ghostlock54 -f
```

- 仅临时 root（不加载模块）：`adb shell -t /data/local/tmp/ghostlock54 -s`
- 只读验证：`adb shell -t /data/local/tmp/ghostlock54 --leak-only`
- 成功后装 KernelSU Manager v3.3.2，授权后 `su` 为 `u:r:ksu:s0`
- 在 exploit 的 `u:r:kernel:s0` shell 里 `pm/cmd/am` 不可用；禁用包请在普通 adb shell 用 `pm disable-user --user 0 com.oplus.ota` 等

## 备注

- 与 2201 相比：偏移、配置、导出 CRC、关键函数代码完全一致，**仅内核 release 串不同**，所以两个版本必须各用各的 `kernelsu-k11.ko` / `ghostlock54-k11`。
- 详细推导、模块重编流程、校验记录见仓库根目录 `README.md`。

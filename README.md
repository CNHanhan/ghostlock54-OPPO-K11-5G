# ghostlock54 for OPPO K11 5G（PJC110）

[ghostlock54-OPPO-Reno7-5G](https://github.com/qunbot/ghostlock54-OPPO-Reno7-5G)（v17.3，CVE-2026-43499 futex PI 任意写）
的免解锁临时 root 方案，已适配 **OPPO K11 5G（PJC110 / sm7325）ColorOS 15** 的两个版本：

| 版本目录 | 内核 release | 状态 |
|---|---|---|
| `PJC110_15.0.0.2001(CN01)` | `5.4.254-qgki-g0be4cd886d85` | 真机实测通过：exploit 到 `cred=init_cred`、SELinux permissive、`uid=0` 全 cap；KernelSU 模块 `finit_module` 加载成功 |
| `PJC110_15.0.0.2201(CN01)` | `5.4.254-qgki-gbf2b45819983` | 真机实测通过：exploit 到 `cred=init_cred`、SELinux permissive、`uid=0` 全 cap；KernelSU 模块 `finit_module` 加载成功 |

免解锁、不刷任何分区：临时把当前进程的 cred 换成 `init_cred`、SELinux 置 permissive，再由程序 `finit_module` 加载内嵌的 `kernelsu.ko`（重启即复原）。

**使用教程（adb shell / Shizuku 两种方式）：[TUTORIAL.md](TUTORIAL.md)**

## 仓库内容（按版本）

```
README.md                              本文件
tools/
  mksymvers_k11.py                     从 K11 Image 的 ksymtab/kcrctab（启动重定位表还原）生成 Module.symvers
  patch_module_for_k11.py              （旧）改 Reno7 ko 元数据的脚本，保留参考；该 ko 在 K11 上会 panic，勿用
PJC110_15.0.0.2001(CN01)/
  ghostlock54-k11                      exploit，aarch64 静态 ELF（1,216,792 B），已内嵌本版本 kernelsu.ko
  kernelsu-k11.ko                      K11 内核源码重编的 KernelSU 模块（420,088 B），本版本 vermagic
  src/                                 exploit 源码（kernel_offsets.h / futex.c 已适配）
  Makefile                             WSL/Linux 下 `make` 即可用同目录 kernelsu-k11.ko 重编
  boot_extract/config.txt              从 boot.img IKCONFIG 解出的设备内核配置
  README.md                            本版本速查
PJC110_15.0.0.2201(CN01)/
  ghostlock54-k11
  kernelsu-k11.ko
  src/  Makefile  boot_extract/config.txt  README.md
```

> `boot.img`（192 MB）、`boot_extract/kernel.bin`（49 MB）、`boot_extract/vmlinux.elf`（60 MB）体积太大未放进仓库，
> 可自行从对应版本固件提取；`boot_extract/config.txt` 已保留。

两个版本的 exploit 偏移完全相同，**唯一随版本变化的是内核 release 串（vermagic）**：
- `ghostlock54-k11` 各自内嵌对应 vermagic 的 `kernelsu.ko`（二进制不同；源码只差 `KERNEL_VERSION_STR` 宏）；
- 两个 `kernelsu-k11.ko` 逐字节只差 vermagic 那 10 个字符；
- 请使用对应版本目录里的两个文件，不要混用。

## 上机步骤

以 2201 为例（2001 换目录名即可）：

```bat
adb push "PJC110_15.0.0.2201(CN01)\ghostlock54-k11" /data/local/tmp/ghostlock54
adb push "PJC110_15.0.0.2201(CN01)\kernelsu-k11.ko" /data/local/tmp/kernelsu.ko
adb shell chmod 755 /data/local/tmp/ghostlock54
adb shell sha256sum /data/local/tmp/kernelsu.ko
adb shell -t /data/local/tmp/ghostlock54 -f
```

- `-f` 必须带：覆盖设备上旧版本留下的 `/data/local/tmp/kernelsu.ko`。
- 默认模式：exploit → 写 `selinux_state`、`cred/real_cred -> init_cred`、修 `init_cred.uid` → 释放内嵌 ko →
  `finit_module(..., "kln=0x<text_base+0x36a000> level=3")` → 提示打开 KernelSU Manager。
- 仅临时 root（不加载模块，最稳）：`adb shell -t /data/local/tmp/ghostlock54 -s`；`exit` 后 root 消失。
- 只读验证：`adb shell -t /data/local/tmp/ghostlock54 --leak-only`（应打印四项泄漏 + `Leak-only verification passed.`）。

成功标志：

```
[+] Child task->cred -> init_cred
[+] SELinux permissive verified
[*] [KSU] overwritten /data/local/tmp/kernelsu.ko (420088 bytes)
[*] [KSU] KernelSU loaded (finit_module)
[+] [KSU] done. Now open KernelSU Manager (me.weishu.kernelsu) ...
```

然后安装 **KernelSU Manager v3.3.2**（模块 KSU_VERSION 32767 / uapi 7），授权后 `su` 为 `u:r:ksu:s0`。

注意：exploit 出来的 `u:r:kernel:s0` root shell 里 `pm/cmd/am` 用不了（`cmd: Can't find service: package`）；
禁用 `com.oplus.ota` / `com.heytap.market` 请在普通 adb shell 执行 `pm disable-user --user 0 <包名>`，或装好 KernelSU 后在 `su` 里执行。

## 2201 是怎么定的（与 2001 对照）

从 `PJC110_15.0.0.2201_boot.img` 切出 kernel（偏移 4096，49,517,056 B，ARM64 Image，未压缩），`vmlinux-to-elf` 还原 194,970 个 kallsyms 符号后逐项对比：

| 项 | 2001 | 2201 | 结果 |
|---|---|---|---|
| 内核 release | `5.4.254-qgki-g0be4cd886d85` | `5.4.254-qgki-gbf2b45819983` | 不同（vermagic 需改） |
| IKCONFIG `.config` | — | — | 逐行完全一致（diff 0 行） |
| `init_task` / `init_cred` | `0x2cb4ac0` / `0x2cc18b0` | 同 | 一致 |
| `selinux_state` / `__log_buf` | `0x2f3a000` / `0x2f511bc` | 同 | 一致 |
| `task_state` / `futex_wait_requeue_pi` / `sel_read_enforce` | `0x5d1db4` / `0x358d00` / `0x7675b0` | 同 | 一致 |
| `kallsyms_lookup_name` | `0x36a000` | 同 | 一致 |
| 关键函数反汇编（task_state / futex_wait_requeue_pi / sel_read_enforce） | — | — | 字节级一致（diff 0 行） |
| 导出符号表 | 13875 个 | 13875 个 | 名称与 CRC 全部一致（0 差异） |

因此 2001 版的 `src` 偏移原样可用，仅把 `kernelsu.ko` 的 vermagic 由 `g0be4cd886d85` 改为 `gbf2b45819983`
（等长替换），重新编译 `ghostlock54-k11` 内嵌即可。

> 背景：两个版本之间确实有部分函数地址变化（例如 tipc 区域整体 +0x14），但本 exploit 用到的符号、数据段符号地址、
> 这些函数的代码都与 2001 一致；配置也完全一致，所以结构体布局、leak 窗口、栈几何全部沿用。

## 适配要点（两个版本通用）

- 内核源码：`github.com/oppo-source/android_kernel_oppo_sm7325` 分支 `oppo/sm7325_v_15.0.0_k11`（commit `2f4af00`，PJC110_15.0.0.701(CN01)）；
  vendor/oplus 来自 `oppo-source/android_kernel_modules_and_devicetree_oppo_sm7325` 同分支（内核树的 `kernel/sched_assist` 等 symlink 指向 `<ws>/vendor/oplus/...`）。
- `.config` 用设备 boot.img IKCONFIG 解出（两版一致）；`make olddefconfig` + `make modules_prepare`。
- exploit 关键偏移（`src/kernel_offsets.h`，相对 `_text=0xffffffc010080000`）：
  `OFF_INIT_TASK=0x2cb4ac0`、`OFF_INIT_CRED=0x2cc18b0`、`OFF_SELINUX_STATE=0x2f3a000`、`OFF_LOG_BUF=0x2f511bc`、
  `OFF_TASK_STATE=0x5d1db4`、`OFF_FUTEX_WAIT_REQUEUE_PI=0x358d00`、`OFF_SEL_READ_ENFORCE=0x7675b0`、`OFF_KALLSYMS_LOOKUP_NAME=0x36a000`；
  `task->cred=0x808`、`task->real_cred=0x800`、`cred->uid=0x04`、`task->seccomp=0x8d0`。
- 栈几何：`LEAK_WAITER_SP_OFF=0x230`、`WAITER_FROM_SYSCALL_SP=0x198`、`STAMP_VREG_OFF=0x148`（Reno7 是 0x108，必须改）。
- KernelSU 模块：K11 源码树 + K11 配置重编（KSU_VERSION 32767 / uapi 7），`Module.symvers` 用设备 Image 的 13875 个导出符号 CRC 生成；
  `__versions` 156 条、155 个未定义符号全部可解析；仅 `.modinfo` 的 vermagic 随版本改。配 **KernelSU Manager v3.3.2**。
- exploit 的“stamp→trigger”存在小概率调度竞态：偶发在 `waiter armed` 附近重启，重跑即可（与模块无关）。
- 使用自己的设备；本项目仅用于本机调试与研究。

## 校验值（SHA-256）

| 文件 | SHA-256 |
|---|---|
| `PJC110_15.0.0.2001(CN01)\kernelsu-k11.ko` | `1477E48A988B3D148D17408742F92D50DE22DFEE6C62540047ACE08FBD4CDFC4` |
| `PJC110_15.0.0.2001(CN01)\ghostlock54-k11` | `14413AB3C17D34760A3EDCD9F0BD3A6527DDBD0363849CCFC9C8E520865EA1C1` |
| `PJC110_15.0.0.2201(CN01)\kernelsu-k11.ko` | `1A00C1E9F734AEF0220B7378D1A3E0FE0F64E0A384D3421C28CF280A779297D9` |
| `PJC110_15.0.0.2201(CN01)\ghostlock54-k11` | `4F6D8AA15F0049DD88BDD5D8F9B9E19B83B6768B33239DC1D0460989336F2485` |

## 致谢 / 许可

- 原始 exploit： [qunbot/ghostlock54-OPPO-Reno7-5G](https://github.com/qunbot/ghostlock54-OPPO-Reno7-5G)（Apache-2.0）；KernelSU 源码派生自 [tiann/KernelSU](https://github.com/tiann/KernelSU)（GPL-2.0）。
- K11 内核源码： [oppo-source/android_kernel_oppo_sm7325](https://github.com/oppo-source/android_kernel_oppo_sm7325) 分支 `oppo/sm7325_v_15.0.0_k11`。
- 本仓库仅包含 K11 适配改动（偏移、栈几何、模块重编、版本目录）。

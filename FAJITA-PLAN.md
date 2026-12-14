# HakiOS 适配 OnePlus 6T（fajita）计划与进度

- 设备：OnePlus 6T，8G RAM + 128G UFS 2.1，SDM845，Adreno 630，1080x2340 AMOLED
- 型号：A6010 / A6013（T-Mobile 版需先解网络锁）
- 上游仓库：https://github.com/oosexgang/hakios-xnu-kernel ，本地克隆在 `hakios-xnu-kernel/`（基线 `63fc2b4`，2026-11-06）
- 设备资料：https://wiki.nura.eco/wiki/OnePlus_6T_(oneplus-fajita)
- 依据：`hakios-device-porting`、`hakios-safe-install-protocol` 两个 skill，以及仓库 `docs/porting/index.md`

## 维护规则

- 每完成或推进一项，更新下方「进度总览」里的状态，并在文末「进度日志」追加一行（日期 + 做了什么 + 结果/日志位置）。
- 状态只用：`待办`、`进行中`、`完成`、`受阻`、`跳过`。
- 只有在真机上亲眼看到的才写「完成」，这一点和 `device.conf` 的 `works` 规则一致。只写了代码、还没跑的写「进行中」。
- 地址和数值必须来自 `work/fajita.dtb` 或 Linux 主线源码，并注明来源。标了「DT 已核实」的已经对过，其余仍是初值。
- 手机上跑的是 Nura（原 postmarketOS），不是 Android。设备树取自 Nura 的主线内核包，节点名是主线风格。
  拉固件要从 Nura 的 `/lib/firmware/qcom/sdm845/OnePlus/enchilada/` 拿，或者从 OxygenOS 线刷包里提取。

## 用户指定执行顺序（2026-11-11）

1. 先完成当前三项的真实功能与真机验证：振动、摄像头、音频；只读预检/host mock/编译不算功能完成。基础马达PCM播放已在`logs/000717-run.log`及用户振感确认中通过；摄像头真实帧、音频实际输出/输入仍未完成。
2. 原顺序为当前任务完成后再适配 **蓝牙 → 三段式静音滑块 → 手电筒 / 闪光灯**；2026-11-11 用户另行明确执行这三项，现推进其代码与主机验证，保留尚未完成的音频／摄像头工作。不将列入队列、只读预检或编译通过当成真实功能完成。
3. 所有手机会话仍遵循逐次冷启动确认、RAM-first、禁写分区、有限时长及真实结果记录。

## 文件位置

按子系统查适配结论、验收缺口和具名轮次证据，见 [OnePlus 6T 适配记录](docs/README.md)。

**2026-11-15 第二批定向清理：** 按用户确认的约303MiB清单，删除两份下载失败的Linux源码归档、三轮显示追踪的12份衍生CSV、Source Lease r1–r3中间root及早期haptic root的一个重复副本，共18项、318,031,874字节。保留下载失败记录、原始追踪BIN、报告/摘要、生成工具及haptic r2副本；旧CSV路径须重新生成，Source Lease r1–r4 root现均已清理。证据 `work/priority-cleanup-20261115/`：原删除脚本因将3个待删root误列为保留项而返回1，删除本身无错误；独立复核 `verification-r2.json` 返回0，18项目标均不存在、真正保留项哈希及两仓库状态未变。不改变功能状态。

**2026-11-15 本地镜像清理：** 用户授权删除已测试镜像以释放空间，已删除旧 Metal probe system/三个 probe root、Source Lease r4 root、两轮 haptic-functional root，共7个文件、2,508,660,736字节。完整路径/删除前SHA256/结果见 `work/test-image-cleanup-20261115/manifest.json` 与 `result.json`；以下历史记录中的这些镜像路径不再可用，重做对应实验须重新构建并校验，不能把旧哈希当作现有产物。原始日志、源码、默认root/system、Metal CA回退基线、loader和待测产物保留；功能状态不变。

| 路径 | 内容 |
|---|---|
| `hakios-xnu-kernel/devices/fajita/` | 设备仓（本地 git 仓库，未推送；被上游 `.gitignore` 的 `/devices/*` 忽略）。`u-boot/`、`prebuilt/` 已提交（`50eb4da`） |
| `hakios-xnu-kernel/xnuloader/loader.c` | 上游代码的改动（本地分支 `fajita`，提交 `e8445d4`，未推送）：`platform_fajita`、`vtimer_intid`、`gic_timer_probe()` |
| `hakios-xnu-kernel/xnu/files/osfmk/arm64/gic_v3_irq.c` | 上游代码的改动（同在 `e8445d4`）：虚拟计时器中断号从 `/arm-io/gic` 的 `vtimer-intid` 读取 |
| `hakios-xnu-kernel/logs/` | 上机日志：`fajita-enter*.txt`、`fajita-memmap.txt`、`fajita-enter.png`、`012303-run.log`、`012614-run.log`、`093719-run.log`（1 核 Darwin）、`094519-run.log`（8 核到 SpringBoard 主屏）、`fajita-8c-120s.png` |
| `work/fajita.dtb` | 设备树，来自 `linux-postmarketos-qcom-sdm845-7.1_rc1-r4.apk` |
| `work/fajita-running.dtb` | 手机正在运行的设备树（Nura 6.14，经 ABL 修改过） |
| `work/nura-boot/` | Nura 的 `/boot/boot.img` 和其中附加的 DTB（`prebuilt/device-tree.dtb` 的来源） |
| `work/fajita-dt-survey.txt` | 设备树中各模块的地址清单，由 `work/dt-survey.py` 生成 |
| `work/bin/python3` | 转发到 `.venv/Scripts/python.exe`（Git Bash 里的 `python3` 是 Microsoft Store 空壳，xl 和 tools 需要它） |
| `.venv/` | uv 的 Python 3.12 环境 |
| WSL `~/hakios` | 构建用的克隆：`u-boot/`（v2026.07，含 build-fajita）、`xnuloader/loader.efi`、`logs/qemu-*.log`。改了 Windows 这边的文件要拷过去再编译 |

## 操作手册（每次上机前看）

```sh
# Git Bash，在 hakios-xnu-kernel/ 里
export PATH="$(cd ../work/bin && pwd):$PWD/tools/win-bin:/c/adb:$PATH" MSYS_NO_PATHCONV=1
export DEVICE=fajita XL_FIRMWARE=u-boot
./xl enter                       # 手机须已在原厂 fastboot
./xl log; ./xl memmap; ./xl screenshot logs/x.png
XL_HOME=fastboot XL_CMDLINE="bootcpu=1" XL_FOLLOW=5 XL_RAMDISK=prebuilt/userland/hello ./xl run
```

- **进 fastboot 要用户动手**：每轮需新的物理关机、冷启动到原厂 fastboot 确认；软件 reboot 不替代冷启动，不沿用旧轮次批准。
- **挂起或恢复不确定时停止自动操作**：由现场用户物理关机并确认；长按时长以实际关机状态为准，不能把 USB 应答、软件返回或定时参数当作硬件看门狗/关机证明。
- **xl 的状态判断在这台手机上不可靠**：它等的是 adb（Android），手机回到的是 Nura；挂住的 loader 在 USB 上看起来仍是 fastboot（序列号 `????????????`、`no link`）。用 `XL_HOME=fastboot` 并加 `timeout`，免得它无限循环
- loader 重启手机后停在原厂 fastboot，不会自动开进 Nura（和 `fastboot reboot` 的现象一样）
- **同一个 loader 会话不能跑第二次内核**：后续每轮必须重新物理冷启动并获得新确认，再核验 RAM-only loader；不得软件重启、删除标记或自动重试。system 是否上传取决于该轮已审查的 root 方案；健康专用 raw hello 轮次明确不上传 system。以上早期 xl 示例不作为当前健康轮次命令，使用 `work/hakios-health-phone-prep-20261115/runbook.md`。
- 改了 loader：Windows 改 → 拷到 WSL `~/hakios` → `make loader-open` → 把 `xnuloader/loader.efi` 拷回 Windows。**改 C 代码时不要用 sed 改格式串和参数**，用精确编辑，并核对每个 `print` 的格式符个数（见 11-08 的崩溃）

## 进度总览

| 阶段 | 内容 | 状态 |
|---|---|---|
| 0 | 环境与手机准备 | 完成（2026-11-08，QEMU 到 hello，IPSW 已解包；线刷包备选未下，不阻塞）|
| 1 | 设备仓 `devices/fajita/` 与 `sdm845` SoC 层 | 完成（2026-11-08） |
| 2 | 启动链：U-Boot（RAM 启动） | 完成（2026-11-08，U-Boot、loader、xl 在真机上可用；loader 重启后停在原厂 fastboot，不会自动回 Nura）|
| 3 | 空内核启动到 launchd / SpringBoard | 完成（2026-11-08，8 核真机到 iOS 16.5 SpringBoard 主屏并按时返回）|
| 4 | 驱动逐个点亮 | 进行中 |
| 5 | Metal（A630）| 进行中（2026-11-09：用户报告约60 FPS且壁纸正常，但快速横滑有黑横带与斜切；只读 PINGPONG / surface fence 诊断及RAM-only loader已构建；用户确认冷启动后已用fastboot boot进入禁写loader（ram-only=1），两轮RAM-only诊断均正常返回；第二轮logs/221106-run.log已核实CTL0→LM0→PP0→DSI0命令模式，PP0 external TE=0、tearcheck=0、autorefresh=0x80000001（10次一致）；复制前未完成fence样本首轮525/第二轮435次layer观测。TE配置核实完成；T01时间线已证实等待/复制写代际不一致，T03记录到CPU复制与DSI活动重叠，物理录像已收；Source Lease已实现并在两轮受测通过；用户报告主要症状消失、设置竖滚仍偶发小块撕裂；连续五分钟与性能/录像验收未完成。完整探针278/281；2026-12-02：GPU #1 退出 SMMU 恢复 PASS 与 GPU #2 `mi8_gpu_recover()` 硬件复位及复位后 SpringBoard 渲染均已真机验证通过）|
| 6 | 安装到存储（双系统）| 待办（可选，RAM 稳定后才做） |
| iOS 26 | 升级 XNU 并验证 23G90 用户态 | 进行中。[26.0 至 26.4 任务清单](#260-至-264-任务清单)已按证据勾选。26.2 受阻，QEMU 原厂 PID 1 可自行映射共享缓存，四核长测仍因找不到 AMFI 触发 panic。手机启动、XPC、首屏和 A630 实机执行待验。[分支适配计划](#ios-26-分支适配计划) |
| 显示专项 | 原生墙纸分辨率与画布 | 进行中（2026-12-08）。R8/R10 探针证实 `fbwidth=0 fbheight=0 fbscale=3` 下 `WKLogicalScreenClassString()='375w-812h@3x~iphone'`，直接命中原盘 `system-enriched-r17g.apfs` 内置变体。75 秒持久化抓包定位旧 `MobileGestalt` `scale=2` 缓存与 `PosterBoard` 缺 `ca_metallib` 崩溃；刷入只改 `boot_a` 的 `r17m`（逐字节读回通过）后，用户真机验收确认**原生 `@3x` 比例正常、持久化锁屏与桌面壁纸均正常出图**；「设置 → 墙纸 → 添加新墙纸」仍为空白无法换图，重启保留与换图待后续排查。[专项](hakios-xnu-kernel/docs/fajita-wallpaper-native.md) · [r17m 结果](work/fajita-r17-package-20261207/flash-r17m/result.json) |

## 和 redwood 的差异（决定改动量）

仓库唯一的真机是 redwood（SC7280），所有手机驱动的地址都是 redwood 专属的。SDM845 没有任何现成代码。
Metal 只认 Adreno 642L（chip ID `0x06030500`），A630 会被拒绝并退回 OpenGL ES。

| 部件 | redwood (SC7280) | fajita (SDM845) | 改动 |
|---|---|---|---|
| 启动固件 | Silicium redwoodPkg / U-Boot | 上游 U-Boot 有 `sdm845-oneplus-fajita.dts`；Silicium 只有 OnePlus 6 的 `enchiladaPkg` | 走 U-Boot |
| 帧缓冲 | `0xE1000000`（loader 靠它识别机型）| `splash@9d400000`，1080x2340 a8r8g8b8，stride 4320（DT 已核实）| loader 加 `platform_fajita`（已上机） |
| 计时器中断 | PPI 13/14/**11**/12，虚拟计时器 = INTID **27** | PPI 1/2/**3**/0，虚拟计时器 = INTID **19**（DT 已核实，真机已证实）| loader 传 `vtimer-intid`，内核 GIC 驱动读它（内核待编译） |
| GIC | GICv3，`0x17A00000` / `0x17A60000` | 同一地址；`GICD_IIDR 0x200243b`（型号未核实），8 个 GICR 帧、每帧 0x20000，`TYPER` 亲和性 = 核号 << 8（真机读出）| 无需改 |
| CPU 调频 | EPSS | `qcom,cpufreq-hw` `0x17d43000`/`0x17d45800`（DT 已核实）| 重写 |
| PMIC / SPMI | PM7325/PM8350C，arbiter v5 | PM8998 + PMI8998，`spmi@c440000`（arbiter 版本待核实）| 改 SPMI 层 |
| 触控 | Goodix / FocalTech（SPI）| Synaptics RMI4，`i2c@a90000` 地址 0x20（DT 已核实，IC 具体型号未知）| 新驱动 |
| GPU | Adreno 642L | Adreno 630 | 改地址和 GMU 流程 |
| 音频 | LPASS 宏 + SoundWire | WCD934x（SLIMbus）+ TFA9894 | 基本重写 |
| 电池 | 经 ADSP | PMI8998 电量计 | 新驱动 |
| Wi-Fi | WCN6750（WPSS）| WCN3990 / ath10k_snoc，固件在 MPSS 上 | 依赖 modem |
| Modem | PAS | q6v5-mss + MBA | 重写 |
| 振动 | AW86927 | PMI8998 haptics | 新驱动 |

## 阶段 0：环境与手机准备

- [x] 克隆上游仓库到 `hakios-xnu-kernel/`
- [x] 本机已有 git、adb、fastboot（`C:\adb`）
- [x] Python：uv 建的 `.venv`（CPython 3.12.13），在 `hackios/.venv`；用法 `../.venv/Scripts/python tools/xxx.py`
- [x] `tools/hakios-device.py sync`：redwood（`af52dfb`）和 hakios-uefi（`1c65228`）已克隆，作为参考
- [x] WSL 2 Ubuntu 的构建工具已装好（2026-11-08，`wsl -u root` 安装）：7-Zip 26.00、clang 21、lld、lz4、make、dtc、aarch64-linux-gnu-gcc 15.2
- [x] 在 WSL 自己的文件系统里再克隆一份用于构建（`~/hakios`），Git Bash 这份用来驱动手机（见 `docs/windows.md`）
- [x] Bootloader 已解锁：`unlocked: yes`；`Device critical unlocked: false`（正常，不需要动引导链）
- [x] A/B 双槽：`slot-count: 2`，当前槽是 **b**（`slot-successful:b: yes`，`slot-successful:a: no`）。到阶段 6 时，非活跃槽是 a
- [x] ~~进入 Android 并取得 root~~：手机跑的是 Nura，不需要；设备树改从 Nura 内核包取
- [x] `logdump` 分区存在：`/dev/sde71`，64 MiB，内容全零（HakiOS loader 每次运行写几 KB 日志到这里）
- [x] 查清 Nura 的安装位置（2026-11-08 经 ssh 只读查看）：
  - 当前从 **槽 b** 启动（`androidboot.slot_suffix=_b`）。`boot_b` 是 Nura 的 Android boot 镜像，cmdline 里有 `pmos_boot_uuid`
  - `boot_a` 不是 Android boot 格式，开头是 xz 压缩数据，里面能找到 `com.android.build.boot.fingerprint`。没有动它
  - Nura 系统装在 **userdata**（`/dev/sda17`，110 GiB）里。它是一张内嵌 GPT，含 `pmOS_boot`（ext2，236M）和 `pmOS_root`（ext4，109.8G，已用 3%）
  - `dtbo_a`、`dtbo_b` 全零；`vbmeta_a`、`vbmeta_b` 有 AVB0 头
  - **影响**：HakiOS 的 RAM 启动（`fastboot boot`）不写 boot，对 Nura 没有影响。阶段 6 时 userdata 里是 Nura 而不是 f2fs，`userdata-carve.py` 的流程**不适用**
- [x] 本机到手机的 ssh：`user@<device-ip>`（2026-11-12 用户更新并实连；仍以固定 `HostKeyAlias=<device-host-alias>` 严格核验既有主机密钥；地址使用前重新核实），专用密钥 `~/.ssh/fajita_ed25519`。当前经用户授权、独立控制台安全输入后user→su只读目录采集成功，UID0有日志；密码不保存，不能假定下轮已缓存认证。证据`work/smmu-nura-root-20261112/`；前轮普通只读取证和doas失败另留在`work/smmu-nura-readonly-20261112/`。历史脚本/地址/权限不替代当前核验。
- [ ] 下载对应型号的官方线刷包作为救砖手段；了解 EDL（9008）进入方法
- [x] 准备自己持有的 Darwin 16.5 IPSW（`iPhone10,3,iPhone10,6_16.5_20F66_Restore.ipsw`，已解包并构建 `system.apfs` / `root.apfs`）
- [x] 在 WSL 里跑通 `tools/doctor.sh`（12 ok / 4 warn / 0 fail）和 QEMU 开源路径：`Hello from user space on Darwin!`，随后 `initproc failed to start` 是 hello 退出的预期结果（`docs/u-boot.md`）
  - 内核用的是 `prebuilt/hakios-kernel`（没有 theos，不能从源码编内核）；loader 是 `make loader-open` 从源码编的。日志：WSL `~/hakios/logs/qemu-open-*.log`

完成标准：QEMU 里的开源内核能跑到 `hello`。
## 阶段 1：设备仓与 SoC 层

- [x] 设备树：手机跑的是 Nura，改为从 Nura 镜像的 `linux-postmarketos-qcom-sdm845-7.1_rc1-r4.apk` 里提取 `sdm845-oneplus-fajita.dtb`，放在 `work/fajita.dtb`
- [x] 生成骨架：`hakios-device.py new fajita --soc sdm845 ... --fdt ../work/fajita.dtb`，`check` 通过
- [x] 把 `devices/fajita/` 建成本地 git 仓库（2 个提交，强制 LF 换行，避免 soc.args 里混进 CR）
- [x] `soc/soc.conf`：Qualcomm，8 核，大核是 core 7，Adreno 630
- [x] `soc.args`：16 项逐项手工核对（`soc-args.py` 只认得 Android 风格的节点，自动只读出 3 项），来源写在 README 的表里
  - 和 redwood 不同、会传给内核的 8 项：`soc_rsc`、`soc_cmd_db`、`soc_mpss_mem`、`modem_ipa_fw_at`、`soc_smem`、`soc_ipa_stream`、`soc_ipa_stream_uc`、`soc_ipa_fw`
  - `soc_ipcc` 和 `soc_pas_mpss` 故意不设：SDM845 没有 IPCC，modem 走 MBA 而不是 PAS。所以 modem 驱动要专门为 SDM845 写一条路径
  - `soc_pas_ipa=0xf` 主线树里没有，沿用 Linux IPA 驱动的固定值
- [x] `metal.args` 改为 `bootcpu=7 cpus=8 fb_hz=60 fb_threads=3`
- [x] `fajita.config` 里关掉 `CONFIG_UFS`（common 默认是 `ufs=2`）；现在 `hakios-config.py args` 为空，即不开任何外设
- [x] README：SoC 地址表，以及其余硬件的地址表（GIC、cpufreq、tsens、SPMI、按键、触控、显示、GPU、UFS、modem、Wi-Fi、音频、振动、电池、USB、NFC）
- [x] 拉取手机正在运行的设备树 `work/fajita-running.dtb`（Nura 6.14.0-rc5），和 7.1 包里的版本对比：
  soc.args 用到的地址全部一致。不同的只有 imem 节点（`sram@146bf000`，仍在同一个 2 MB 块内）、固件路径（`qcom/sdm845/oneplus6/`）、
  帧缓冲节点（`/chosen/framebuffer@9d400000`），以及 memory：bootloader 实际填的是 `0x80000000+4G` 和 `0x180000000+~3.95G`，合计约 8 GB，和 8G 机型相符
- [x] CPU：MIDR 为 `0x517f803c`（core 0–3，Kryo 385 Silver，part `0x803`）和 `0x516f802d`（core 4–7，Kryo 385 Gold，part `0x802`）。CPU 节点是 `cpu@0` 到 `cpu@700`，说明 MPIDR 的 Aff1 就是核号，所以 `core_shift=8`，和 redwood 一样
  - 更正（11-08）：之前把两个 MIDR 对应的核写反了。依据：loader 跑在 core 0（MPIDR `0x81000000`，属于 `small_cores`），读到的 MIDR 是 `0x517f803c`
- [x] 写好 `devices/fajita/pull-firmware.sh`（走 ssh，只读，`.zst` 文件在手机上解压）并实际运行：
  fw-gpu 3 个文件、fw-modem 5 个、fw-wifi 3 个、fw-audio 3 个、fw-dsp 5 个、fw-video 1 个，都在 `hakios-xnu-kernel/fw-*/`，已确认被 git 忽略
  - 注意：这些是单个 `.mbn` 文件，不是 Android 那种拆分的 `.mdt`/`.bNN`。驱动里的固件加载代码需要支持这种格式
- [ ] 可选：从 OxygenOS 线刷包取一份 Android 设备树作为第二来源，对照核实

完成标准：`check` 通过，README 列出每个和 sc7280 不同的值和原因。

## 阶段 2：启动链（U-Boot，RAM 启动）

- [x] 以上游 U-Boot 的 `sdm845-oneplus-fajita.dts` 为基础，写 `devices/fajita/u-boot/...`
  - [x] 加 `hakios-payload` 保留区：`0xF0000000`，64 MiB（先确认 fajita.dtb 的 reserved-memory 没占这段）。已核实不重叠：下方最近是 ramoops `0xac300000`，上方是 rmtfs `0xf5b00000`
  - [x] simple-framebuffer：上游已有节点，但只写了 `memory-region`；U-Boot 的 `simplefb.c` 只读 `reg`，所以补了 `reg = 0x9d400000, 1080*2340*4`
  - [x] 按键、USB device 模式、UFS、全部 carve-out：上游 `sdm845-oneplus-common.dtsi` 已有（两个音量键都是 PM8998 GPIO 5/6，电源键是 PON），不用改。env 里按键名是 `Volume down`
- [x] 在 `xnuloader/loader.c` 里加 `platform_fajita`：在 `0x9d400000` 处识别（现在只认 `0xE1000000`，其他地址都当作 QEMU）。
  参数：GIC `0x17A00000` / `0x17A60000`，8 核，`core_shift=8`（已核实，CPU 节点 reg 是 0x000 到 0x700），`small_cores=0x0f`。
  这一处要改上游仓库的代码，最终需要给上游提 PR
- [x] `make u-boot DEVICE=fajita` → `make u-boot-img`：`u-boot.bin` 1.5 MB；`hakios-u-boot-fajita-hello.img`（header v1，含 loader 和 hello payload，sha256 `292f2968…`）
  - WSL 连不上 archive.ubuntu.com，装不了 `libssl-dev`；改用 build.sh 在 macOS 上的做法，关掉 `TOOLS_LIBCRYPTO`、`TOOLS_KWBIMAGE` 构建（只影响 FIT 签名工具）
  - 附加的 Android DTB 用 Nura `/boot/sdm845-oneplus-fajita.dtb`（6.14，117874 字节），与 Nura `/boot/boot.img`（刷进 `boot_b` 的镜像）里附加的那份逐字节相同；`boot_b` 分区本身要 root 才能读，没有直接比对。Nura 的 boot 镜像是 header v0、页 4096；我们的是 v1、页 2048，ABL 是否接受待上机确认
  - loader 里 `io_base` 沿用 redwood 的 `0x00400000`：GPU、Wi-Fi 驱动里写死了 `HAKIOS_SOC_BASE 0x00400000`。看门狗（hypervisor SMC）和充电协议仍只对 redwood 开
- [x] `fastboot boot hakios-u-boot-fajita-hello.img`：用户手动执行，报告出现预期结果（2026-11-08）。说明 ABL 接受 header v1、页 2048 的镜像
- [x] `xl` 连上 loader（`DEVICE=fajita XL_FIRMWARE=u-boot ./xl enter`）：约 10 秒 `loader is up`；`xl log` 有 `platform fajita`、`display 1080 x 2340 at 9d400000`，loader 跑在 core 0（Silver，MIDR `0x517f803c`），CNTFRQ 19.2 MHz；`xl memmap` 全部 carve-out 为 type 0，payload 区为 U-Boot 的 type 4，`0xF5D02000` 起 5505 MB 连续空闲；U-Boot 下 UFS 可用（Samsung KLUDG4U1EA，6 个 LUN）；logdump 写入并读回一致。日志：`hakios-xnu-kernel/logs/fajita-*`
- [x] `xl run` 能把预编译内核送上手机并启动（hello 负载，16 MB，USB 0.43 s）。内核在 6T 上挂起的问题归阶段 3，见下
- [x] loader 重启手机后**不**回 Nura，停在原厂 fastboot（和 `fastboot reboot` 的现象一致）；需要用户手动开进 Nura。不影响 RAM 启动的安全性
- 备选：参考 Silicium `enchiladaPkg` 做 fajitaPkg（需要 UEFIReader 从本机 xbl 提取驱动，作者也没重新验证过）

完成标准：U-Boot 能在 RAM 中启动，`xl` 能连上，重启后回到 Android。（已达成，回到的是原厂 fastboot 而不是 Nura）

## 阶段 3：空内核启动

### 3.1 内核在 6T 上挂起：现象（11-08，预编译内核 + hello）

| 次 | 方式 | 结果 | 日志 |
|---|---|---|---|
| 1 | core 0，`-v` | 内核起来了，BSD、MAC、mbuf 初始化完，最后一行 `MiniIOMobileFramebuffer: display 1125x2436 on a panel of 1080x2340`，之后不动；108 秒内没回 loader | 用户照片 |
| 2 | core 0，`XL_CMDLINE=""` | 同样挂住，屏幕停在 loader 的 `host: oem run`。所以不是 `-v` 屏幕滚动的问题 | 用户照片 |
| 3 | `bootcpu=7`（Gold），`XL_FOLLOW=5` | PSCI CPU_ON 返回 0，核到达，内核写了 heartbeat=1，之后日志 0 字节、heartbeat 不再变，50 秒判定挂起 | `logs/012303-run.log` |
| 4 | `bootcpu=1`（Silver） | 与第 3 次完全相同，所以和大小核无关 | `logs/012614-run.log` |
| 对照 | QEMU，`QEMU_SMP=2`、`bootcpu=1` | 正常到 hello 并返回，所以副核启动路径没问题，问题是 SDM845 特有的 | WSL `logs/qemu-bootcpu1.log` |

- 照片里的时间戳约 53 s 不代表内核慢：ARM 系统计数器从上电开始计数，包含 ABL、U-Boot、上传负载的时间
- 前两次 xl 报「回到 bootloader」是误判，手机其实一直挂着（见操作手册）。之前日志里「被重置」的说法是错的

### 3.2 原因：虚拟计时器的中断号（已找到并上机验证通过）

- 内核 `xnu/files/osfmk/arm64/gic_v3_irq.c` 把虚拟计时器写死成 `GIC_INTID_VTIMER 27`
- SDM845 的计时器是 PPI 1/2/3/0（`work/fajita-running.dtb` 的 `timer` 节点），虚拟计时器 = PPI 3 = **INTID 19**；redwood 是 PPI 13/14/11/12，虚拟 = 27
- 真机证实（loader 的 `gic_timer_probe()`，不跑内核）：虚拟计时器到期后（`CNTV_CTL 5`），27 号**不** pending，`GICR_ISPENDR0` 从 `0x10000000` 变为 `0x10080000`，多出的正是 bit 19
- 解释了全部现象：heartbeat 由 `EARLY_BOOT` 时直接调用一次写成 1，之后靠延时 thread_call，永不触发；`loader_return_after=8` 也是延时 thread_call；core 0 上内核一路跑完不需要等待的初始化，在第一个要睡眠等待的地方停住
- 探测还读到：`GICD_CTLR 0x10`（ARE_NS=1）；`GICR_IGROUPR0` 从 Non-secure 写不进（读回 0）但 `ISENABLER0` 能写；`ICC_SRE_EL1 1`，`ICC_IGRPEN1_EL1 0`，`ICC_PMR_EL1 0xf0`；8 个 GICR 帧 `WAKER` 都是 0
- 修复（已编译并在真机验证通过）：
  - loader：`struct platform` 加 `vtimer_intid`，fajita = 19，生成设备树时写到 `/arm-io/gic` 的 `vtimer-intid`
  - 内核：`gic_v3_irq_cpu_init()` 先读 DT 的 `vtimer-intid`，再读 boot-arg `vtimer_intid=`（后者优先，和 dipper-xnu 兼容），只接受 16–31，都没有时仍用 27；redwood 和 QEMU 行为不变

### 3.3 完成项

- [x] 装编内核的环境（用户 11-08 同意）：
  - [x] theos 本体：`git clone --recursive --depth 1` 到 WSL `~/theos`（`8167f59`）
  - [x] Linux iOS 工具链：`L1ghtmann/llvm-project` 的 `iOSToolchain-x86_64.tar.xz` → `~/theos/toolchain/linux/iphone`（用户开启跳过权限后执行）
  - [x] `iPhoneOS16.5.sdk`（233 MB）：直接取 `theos/sdks` 的 release 资产。theos 的 `install-sdk` 走 api.github.com，匿名额度 60 次/小时被用光（403）
  - [x] `xnu/apply.sh` → `xnu-deps/setup.sh` → `make fajita_defconfig` → `make kernel`：`hakios-kernel`（14.8 MB，`Sun Nov 8 02:06:38`），含 `vtimer_intid`
  - Ubuntu 上踩到的坑（都已写进 `work/build-kernel-env.sh`）：缺 `libncurses-dev`、`libcrypt-dev`（tcsh）、`uuid-dev`（内核主机工具）、`python-is-python3`（lldbmacros）；`setup.sh` 不链接 `dsymutil`，手动链到 theos 工具链的那个。apt 走临时清单指向阿里云镜像（清华 403、官方源不通），系统源配置没改
  - 注意：`make kernel` 第一次失败时 `hakios-kernel` 仍是预编译那份，脚本已加检查
  - [x] QEMU 回归（新内核 + hello）：默认到 hello 并返回，日志 `virtual timer on PPI 27`；传 `vtimer_intid=19` 则不到 hello（反向证明参数生效）。日志：WSL `logs/qemu-newkernel-*.log`
- [x] 编出带修复的内核，`xl run`（core 0 和 `bootcpu=1` 各一次）：均输出 `Hello from user space on Darwin!` 并按时返回
- [x] 副核上的「0 字节日志」：修好计时器后副核运行期间 `xl follow` 仍显示 0 字节，但跑完返回时完整内核+用户态日志一次取回（1 核 710 KB、8 核 1.44 MB），证实 dipper 注释所说：副核运行时计数器只反映屏幕输出
- [x] `configs/fajita.config` 保持所有手机驱动关闭
- [x] IPSW（用户提供，6 165 698 198 字节）→ `sysimage/unpack.sh`（2 分钟）→ `xnuloader/mkidentity.sh` + `xnuloader/build.sh`（正式 loader，72 KB）→ `PREBUILT=1 REST=1 SYSTEM=1 userland/build.sh`（`system.apfs` 2.48 GB，`root.apfs` 4 MB）
  - 坑：`make loader` 不会重新生成 `identity.h`，之前 `make loader-open` 留下的占位版本让 launchd 报 `failed to query hardware target: 22`。必须先跑 `xnuloader/mkidentity.sh`
- [x] QEMU 完整 Darwin（新内核 + 正式 loader）：launchd 拉起约 90 个服务，含 SpringBoard、backboardd，无 panic（WSL `logs/qemu-darwin.log`）
- [x] 真机第一次完整 Darwin（`logs/093719-run.log`）：`xl ramdisk` 2361 MB 用 60 s（39 MB/s）；`XL_CMDLINE="bootcpu=1" XL_SECS=90`。launchd 拉起 72 个服务，含 SpringBoard、backboardd、configd，无 panic，按时返回。屏幕在 70 s 时是**苹果 logo**（`logs/fajita-darwin-70s.png`），还没到锁屏
  - 和 redwood 的差别：redwood 文档的「60 s 到桌面」用的是 `cpus=8 cpufreq=1 bootcpu=7`；这次只有 1 个小核、软件绘制
  - `com.hakios.varstore` 退出 78：没开 UFS 写入，预期
- [x] 真机 8 核完整 Darwin（`logs/094519-run.log`）：先 `fastboot reboot` 重新 `./xl enter` 并上传 `system.apfs`，再跑 `XL_CMDLINE="bootcpu=7 cpus=8" XL_SECS=150`
  - 内核在 core 7（Gold）启动，依次通过 PSCI 拉起 core 6、5、4、3、2、1（`GenericARMPE: the slower cores started too: 7 processors running`，core 0 留在 U-Boot/loader 服务 USB 和块设备）
  - launchd 拉起 **132 个服务**（含 SpringBoard、backboardd、locationd、CommCenter、mediaserverd、wifid 等），全程 **0 panic**，150 s 到期干净返回 loader（日志 1 441 823 字节）
  - 120 s 截图 `logs/fajita-8c-120s.png`：**已完整进入 iOS 16.5 SpringBoard 主屏幕**（状态栏 9:41、天气/日历/时钟/新闻小组件、壁纸、主屏与 Dock 图标全部正常渲染）
- [x] `logs/last.log` 依次出现：loader banner、`kernel.ver=`、内核最初几行、`0 drivers built in`、launchd、超时后自动退出
- [ ] 给上游提 PR：`platform_fajita`、`vtimer-intid`（loader + 内核）

排查经验：banner 后没有输出，查帧缓冲和机型识别；内核早期挂掉，查 `soc.args`、GICv3（`0x17a00000`）和内存保留区；**内核跑一段后不动、heartbeat 不涨，先查计时器中断号**。

## 阶段 4：驱动逐个点亮

一次只开一个 `CONFIG_HAKIOS_<X>=y`，实测通过后在 `device.conf` 写一行 `status`。新驱动要求：没有 boot-arg 就不碰寄存器；
写 PMIC 的操作登记到 `tools/provenance.allow`；完成后跑 `drivers-check.py`、`boot-args.py --check`、`docs-gen.py`。

| 序 | 驱动 | 要做什么 | 工作量 | 状态 |
|---|---|---|---|---|
| 1 | `SOCINFO`、`THERMAL`、`PMIC` | tsens 两组（`0xc263000`、`0xc265000`）、SMEM（`0x86000000`）、SPMI arbiter v5（`0xc440000`），只读 | 小 | **完成**（11-08，`logs/103656-run.log`） |
| 2 | `CPUFREQ` | 适配 SDM845 OSM v1（`0x17d43000`/`0x17d45800`，32 字节行步长，`PERF_STATE 0x920`）与 RPMh DDR 投票（`0x85fe0000`/`0x179e0000`） | 中 | **完成**（11-08，`logs/105943-run.log`、`logs/110349-run.log`） |
| 3 | `BUTTONS` | SPMI arbiter v5（`0x50000000`）；PM8998 PON（`slave 0 0x0800`，type `0x01` subtype `0x04`）+ PM8998 GPIO5/6（`0xc400`/`0xc500`，音量下/上） | 中 | **完成**（11-08，`logs/110349-run.log`） |
| 4 | 触控 `SYNAPTICS_RMI4`（`S3706B`） | `drivers/input/hakios.goodix.c`（`TOUCH_SYNAPTICS`），SDM845 TLMM 分块（EAST `0x3500000`/NORTH `0x3900000`）+ RPMh `ldoa28` 3.0 V + `gpio88` 1.8 V + I2C12（`gpio49`/`50`，`0x20`）+ RMI4 F01/F12 | 大 | **完成**（11-08，`logs/112253-run.log`、`logs/112635-run.log`、`logs/113217-run.log`） |
| 5 | `UFS` | 控制器 `0x1d84000`、QMP PHY `0x1d87000` 已核实；经 U-Boot/loader 只读与 HCI 观察验证；原生接管另设门控 | 中 | **部分完成**（11-08，`logs/125243-run.log`、`logs/125420-run.log`；原生接管未测） |
| 6 | `ADRENO`（A630 GPU） | 适配 SDM845 A630 GMU（`0x506a000`）/GPUCC（`0x5090000`）/SMMU（`0x5040000`）/3D Core（`0x5000000`）/TrustZone PAS 13 Zap（`0x8c415000`）；`a630_sqe.fw`、`a630_gmu.bin`、`a630_zap.mbn` | 大 | **完成**（11-08，`logs/115743-run.log`、`logs/115923-run.log`） |
| 7 | 电池监测（BQ274xx） | TI 电量计 I2C10 `0x55`（gpio55/56）+ PMI8998 USBIN 只读状态；接入 HakiosBattery、powerd、IOPS | 中 | **基础监测完成**（11-08，`logs/131958-run.log`、`logs/132527-run.log`；真实充电及拔插切换待测） |
| 8 | `MODEM`（MPSS + MBA）、`QMI` | 基带 DMS/NAS 信号监控与 IPA 数据链路 | 大 | 待办（Wi-Fi 已调通基带引导与 WLFW，待接管蜂窝与数据通路） |
| 9 | `WIFI` | WCN3990 / ath10k_snoc，`wlanmdsp.mbn`；基带（MBA+MPSS）、GLINK、rmtfs、servreg、WLFW | 大 | **进行中**：`wifi_station=1` 下系统网络闭环已真机实测（`logs/190648-run.log`）：WPA2 5 GHz 关联、DHCP、系统 `getaddrinfo`、NSURLSession HTTPS 200（example.com、Apple 测试页），系统应用自发 443 连接，en0 收 32 MB 无丢包；状态栏图标/设置页、长时稳定性未验证；11-10 收尾补丁、47项主机回归、独立内核/验收程序/RAM root已准备，首次上机被显示专用RAM-only loader拒绝（152720，not-started），新内核未执行；后续r2只读首轮240秒已返回：预设AP未找到，前8状态样本FAIL、后28关联/路由/DNS配置PASS，截图见网络列表与Wi-Fi图标；Settings勾选/30分钟流量待验收，见4.9.1 |
| 10 | `ADSP` + 音频 | Hexagon PAS 1（`0x8c500000`，26 MiB）+ WCD9340/SLIMbus；TFA9894/QUAT_MI2S 扬声器独立路由 | 很大 | 进行中（2026-11-11：r4隔离180秒实机正常返回，但XO准入FA_BUSY、PAS/READY均未执行；资源mask0，未出声/录音。已补精确拒绝诊断，1239项provider主机断言通过，见4.12） |
| 11 | 振动（新） | PMI8998 haptics（slave 3 `0xc000`，LRA ~235 Hz 正弦波，4255 us） | 小～中 | 进行中（2026-11-11：基础haptic=5直接PCM播放/关闭已真机完成，logs/000717-run.log记录3次BUSY确认启动，用户明确感到三次并停止，最终plays=3/stops=5/capped=0；前两轮失败已留档。90项后端、23项电量保护、28项刺激程序检查通过；系统UI/CoreHaptics与校准仍待） |
| 12 | `BT`、`SLIDER`、`TORCH` | WCN3990 蓝牙、三段式 GPIO 滑块、PMI8998 手电／闪光 | 大 | 进行中（2026-11-11：设备后端、默认关闭的独立配置及主机测试已接入；蓝牙仅引脚预检/H4-QCA基础，滑块已有三档采样与通知但无原生静音策略，手电有≤100mA/2s软件限时控制但未实测发光；高电流闪光拒绝。第三轮logs/212547-run.log已正常运行75秒返回，无panic；蓝牙/闪光模块只读快照和受测失败清理通过。滑块GPIO126 CTL=0x1（mux0/pull1/oe0），继承下拉与DT bias-disable不匹配，安全停止且未采到档位；未点灯/启射频。受控配置首轮logs/223652-run.log已通过三引脚去下拉/读回、silent→vibrate→ring报告、60秒原值恢复和75秒正常返回；后两档出现在采样末尾，非长时稳定性或系统静音验收。slider升级partial，蓝牙/手电仍missing；见4.13与docs/fajita-peripherals-integration.md） |
| 13 | `CAMERA` / SDM845 CAMSS | IMX371、IMX376K、IMX519；CCI / CAMCC / CSI / VFE | 很大 | 进行中（2026-12-02：**r8 真机首次采出真实 IMX371 16MP RAW10 帧**，`work/imx371-r8-phone-20261202/observe/terminal.raw` 干净返回 `returned 26150 0`，无 panic/隔离；硬件字节计数 `0x132ea00` = `5820×3456`，`RWCAM001` 导出 `20,131,840` 字节，RAW10 抽样 `min=57 max=1023 std=98.89` 证实真实光学画面；`camera` 升级 `partial`，后摄/连续流/3A/Camera.app 仍待，见 4.13.1） |

第一里程碑：到达 launchd，屏幕有显示，触控可用，CPU 能调频。已达成！
第二里程碑：GPU 硬件加速（Adreno 630 Mesa 50 FPS）与基础外设（按键、电池监测）点亮。已达成！
第三里程碑：WCN3990 Wi-Fi 硬件链路、基带握手与 WPA2 握手打通。核心突破已达成，待网络流量闭环。

### 4.1 序号 1（`SOCINFO`、`THERMAL`、`PMIC`）：已上机验证通过（`logs/103656-run.log`）

- **`SOCINFO`**（`socinfo=1 soc_smem=0x86000000`）：
  - `socinfo: in the global partition: format 0xf, SoC 321 = SDM845, revision 2.1, board platform 8 (version 65536, subtype 0), foundry 0, 228 bytes, firmware build ""`
  - `socinfo: raw id 139, raw version 0x2; serial number ...3121`
- **`THERMAL`**（`thermal=1`，与 SC7280 共用 `0xc263000` / `0xc265000`）：
  - `thermal: 27 sensors in two blocks (0xc263000, 0xc265000), every 2000 ms; stop at 105 C`
  - `thermal: 21 of 27 sensors read; hottest cpu-0-0 at 37.4 C`（`aoss-0`、8 个 CPU 核、`cpuss-0/1`、`gpuss-0/1`、`nspss-0/1`、`video`、`ddr`、`mdmss-0` 读数均在 34.5–37.4 °C）
- **`PMIC`**（`pmic=1`）：
  - `pmic: PMIC arbiter version 0x50000000, 512 channels`（SPMI arbiter 为 v5，而非此前猜测的 v3，与 `hakios.pmic.c`/`hakios.buttons.c` 直接兼容）
  - 扫描出 243 个外设；确认 RTC 位于 `slave 0 0x6000 (channel 2, type 0x07, subtype 0x01)`，PM8998 PON 位于 `slave 0 0x0800 (channel 1, type 0x01, subtype 0x04)`，音量键 GPIO5/GPIO6 位于 `slave 0 0xc400/0xc500 (channels 189/190, type 0x10, subtype 0x10)`
- **历史连续运行记录（已废止为操作建议）**：早期曾观察 `bootcpu=7` 返回 loader，并尝试清除 host 标记后连续运行；这不能证明所有外设/固件资源已恢复。现行 AGENTS.md 明确禁止删除会话标记、同 loader 第二次内核和软件重启替代冷启动，后续不得复用该旧经验。

### 4.2 序号 2（`CPUFREQ` + `DDR`）与序号 3（`BUTTONS`）：已上机验证通过（`logs/105943-run.log`、`logs/110349-run.log`）

- **`CPUFREQ`（`drivers/power/hakios.cpufreq.c`）**：
  - 通过 `MIDR_EL1`（Qualcomm `0x51`，Kryo 385 `0x802`/`0x803`）及 `v_baseAddr == 0x9d400000` 自动识别 SDM845：
    - Domain 0（Silver 核 0–3，`0x17d43000`）：`row 15 -> 17 of the frequency table, 1766 MHz`
    - Domain 1（Gold 核 4–7，`0x17d45800`）：`row 0 -> 26 of the frequency table, 2803 MHz`（U-Boot 默认把大核留在 row 0 即 300 MHz，提频后 `core 7` 循环速度从 `165` 提升至 `529`，提升 **3.2 倍**）
  - **RPMh DDR 带宽投票（`0x85fe0000` `cmd-db` + `0x179e0000` `apps_rsc` DRV-2）**：
    - `ddr=1` 读出 `MC0`（`0x50000`）、`SH0`（`0x5003c`）、`ACV`（`0x5000c`）
    - `ddr=2`（默认随 `cpufreq=1` 开启）：`ddr: memory bandwidth vote 16383 on MC0 (0x50000) and SH0 (0x5003c)`，退出回 loader 时 `ddr: memory bandwidth vote 1024 for the loader: done`
    - `membench=1`（单核 core 7）：写 **14 226 MB/s**、读 **5 196 MB/s**、拷贝 **6 751 MB/s**
    - `membench=2`（7 核并发）：合计写 **28 745 MB/s**、读 **11 012 MB/s**、拷贝 **11 480 MB/s**
- **`BUTTONS`（`drivers/input/hakios.buttons.c`）**：
  - 当 SPMI 仲裁器表中不存在 SC7280 的 `0x013` 时，自动切换到 PM8998 外设：
    - 电源键 + RESIN：PM8998 PON `slave 0 0x0800`（channel 172，`type 0x01, subtype 0x04`，`KPDPWR=0x01`、`RESIN=0x02`）
    - 音量上：PM8998 GPIO6 `slave 0 0xc500`（channel 190，`type 0x10, subtype 0x10`，`mode 0 (input), pull 0 (up), enabled, level high (released)`）
    - 音量下：PM8998 GPIO5 `slave 0 0xc400`（channel 189，`type 0x10, subtype 0x10`，`mode 0 (input), pull 0 (up), enabled, level high (released)`）
  - `buttons: step 5: watching power volume-up volume-down, every 16 ms: power is the side button`
  - 10 秒统计：`1884 reads of the bus, 5 us each (the longest 9), 0 failed`；`press_power=4` 自动触发电源键按下/释放事件正常。

### 4.3 序号 4（触控 `SYNAPTICS_RMI4` / `S3706B`）：已上机验证通过（`logs/112253-run.log`、`logs/112635-run.log`）

- **SDM845 TLMM 分块映射（关键细节）**：
  - SDM845 的 `pinctrl@3400000` 并非平坦地址，而是分为 `EAST`（`+0x100000` = `0x03500000`）、`NORTH`（`+0x500000` = `0x03900000`）、`SOUTH`（`+0x900000` = `0x03d00000`）三个 Tile（对照 U-Boot `pinctrl-sdm845.c` 核实）：
    - `gpio49`（I2C12 SDA）、`gpio50`（I2C12 SCL）、`gpio99`（Touch Reset）位于 `NORTH` Tile（`0x03900000`）
    - `gpio88`（1.8 V VIO 使能）、`gpio125`（Touch IRQ，低电平有效）位于 `EAST` Tile（`0x03500000`）
- **上电与复位时序**：
  - 初始状态（bootloader 留下的状态）：`gpio49(sda)=cfg:0x1/io:0 gpio50(scl)=cfg:0x1/io:0 gpio88(vio)=cfg:0x1/io:0 gpio99(reset)=cfg:0x1/io:0 gpio125(int)=cfg:0/io:0`（芯片断电且处于复位态）
  - 通过 RPMh（`cmd-db` `0x85fe0000` + `apps_rsc` `0x179e0000`）查找并开启 PM8998 `ldoa28`（地址 `0x42100`，设 `3008 mV`、`enable=1`、`HPM=7`），拉高 `gpio88` 开启 1.8 V VIO，拉高 `gpio99` 释放复位并等待 200 ms
- **RMI4 页面描述符表（PDT）扫描与芯片识别（I2C 地址 `0x20`）**：
  - `page 0 PDT @ 0xe9: F34 (v2, irq 1) query=0x23 cmd=0 ctrl=0xc data=0`
  - `page 0 PDT @ 0xe3: F01 (v0, irq 1) query=0x2b cmd=0x22 ctrl=0xd data=0x6`
  - `page 0 PDT @ 0xdd: F12 (v0, irq 1) query=0x4a cmd=0 ctrl=0x13 data=0x8`
  - `page 1 PDT @ 0x1e9: F54 (v0, irq 1) query=0x43 cmd=0x42 ctrl=0xe data=0`
  - 从 F01 Query `+11` 读出触控 IC 精确型号：**`Synaptics S3706B`**（`synaptics: F01 product ID "S3706B"`）
  - 配置 F01（`ctrl=0x84` Normal + NoSleep + Configured，`irq_enable=0xff`），清除初始中断后 `gpio125(int)` 恢复高电平
  - 解析 F12 Data 描述符表（`Query+7..9`）：确认 2D 手指坐标数据包 `data[1]` 位于寄存器 `0x08`（80 字节，支持最多 10 指并发，分辨率 `0..1079` × `0..2339`）
  - 轮询统计：`synaptics: so far 500 reports in 500 looks (0 bad), 0 finger positions, the last at 0, 0; interrupt line high; a report takes 1352 us to read; the line looked at every 8000 us`
- **真机 SpringBoard 桌面手指触控 + 三键按压实测（`logs/113217-run.log`，180 s）**：
  - **触控实测**：`7609 reports in 7609 looks (0 bad), 206 finger positions`，完整捕捉手指左右滑动翻页（`raw 787 -> 28`、`raw 350 -> 1044` 等 DOWN/MOVE/UP 序列），0 丢包、0 错误
  - **三键真机按压实测**：
    - `buttons: volume down PRESSED ... released ... after 170 ms`
    - `buttons: volume up PRESSED ... released ... after 187 ms`
    - `buttons: power PRESSED ... released ... after 136 ms`（连续两次）
    - `22509 reads of the bus, 5 us each (the longest 15), 0 failed`
- **第一里程碑已达成**：到达 launchd / SpringBoard，屏幕显示正常，触控（Synaptics S3706B）与三颗实体按键真机交互全部验证通过，CPU 硬件调频（1.77 / 2.80 GHz）与 DDR 投票已激活。

### 4.4 序号 6（`ADRENO` A630 GPU）：已上机验证通过（`logs/115743-run.log`、`logs/115923-run.log`）

- **硬件地址与固件适配（`drivers/gpu/hakios.adreno.c`）**：
  - 集成 SDM845 Adreno 630（`chip_id = 0x06030001`）22 步唤醒与 `HakiosGPU` 服务后端：
    - `GPU_PHYS = 0x05000000`、`SMMU_PHYS = 0x05040000`、`GMU_PHYS = 0x0506a000`、`GPUCC_PHYS = 0x05090000`、`PDC_PHYS = 0x0b280000`/`0x0b480000`、`ZAP_REGION_PHYS = 0x8c415000`（PAS ID 13）、`G3D_FB_PHYS = 0x9d400000`（`1080 × 2340`）
    - 修正 `sqe` 区域大小：`0x8000` → `0xc000`（48 KB），容纳一加 6T 的 `a630_sqe.fw`（34 188 字节）
    - 直接支持单文件 ELF `a630_zap.mbn`（14 256 字节）：在内存中提取 `phdr[0]`（`0x94`）+ `phdr[1]`（`0x1988`）共 6 684 字节作为 `PAS_INIT_IMAGE(13)` 元数据，提取 `phdr[2]`（偏移 `0x3000`，`0x7b0` 字节）写入 `0x8c415000`
- **真机 22 步唤醒与全屏绘制验证（`adreno=22`，`logs/115743-run.log`）**：
  - Step 1–10：开启 `gpu_cx_gdsc` 与 GCC/GPUCC 时钟，测量 GMU 计数器为 `19187 kHz`，向 GMU TCM 写入 `fw/a630_gmu.bin`（32 KB）并全字校验 `0 of 8192 words read back wrong`
  - Step 11–17：配置 RSC/PDC 序列器与 GMU SMMU（CB2），释放 GMU Cortex-M3 复位（`FW_INIT_RESULT = 0xbabeface`），开启 GX 电源轨并完成 HFI 握手（`HFI version 0x10060000`，最高频率档 `perf GX[7] = 710000 kHz`）
  - Step 18–20：完成 `a630_hw_init`（HWCG、CORE、CP_PROTECT 共 184 个寄存器），建立 3D 核心 SMMU 页表（CB1，映射 `sqe`、`ring`、`memptrs` 与 `1080×2340` 帧缓冲共 2 489 页，ATOS 硬件翻译 `0 wrong`），启动 SQE CP 并消费 `CP_ME_INIT`（`RB_RPTR 9 WPTR 9`）
  - Step 21：TrustZone PAS 13 签名认证通过（`PAS_AUTH_AND_RESET: rc 0 result 0 0 0 -- ZAP AUTHENTICATED`），执行 `CP_SET_SECURE_MODE(0)` 退出安全模式（`SECVID_TRUST_CNTL: 0x1 -> 0 (NON-SECURE MODE)`），`CP_MEM_WRITE` 写入 `0xc0ffee21 0x0badf00d` 到达内存
  - Step 22：Adreno 630 3D 核心通过 422 次提交向 `0x9d400000` 绘制全屏 `1080 × 2340 = 2 527 200` 像素彩条（`4000 of 4000 sampled pixels are the CP's pattern, 0 are something else`），随后干净执行 GMU Slumber、GX/CX 下电与 `PAS_SHUTDOWN(13)`
- **真机 `gpu=1` 常驻与 `HakiosGPU` 服务自检（`logs/115923-run.log`）**：
  - `mi8gpu: THE GPU STAYS ON for the system to draw with: addresses 0x40000000..0xefffffff are the kernel's to give`
  - 200 次 Ringbuffer 连续提交自检：`200 submissions through the ring, 200 results right, 0 wrong; 96428 timer ticks (5.0 ms); fence 200, last 200`
  - 运行结束退回 loader 时：`slumber answered; GX is off, CM3 held, RSC awake: the restoration runs`。

### 4.5 Mesa freedreno (A630) 用户态 OpenGL ES 硬件渲染实测（`logs/123427-run.log`、`logs/123808-run.log`）

- **构建与注入（WSL `~/hakios`）**：
  - `tools/mk-mesa.sh` 编译 Mesa 25.0.7（`freedreno,softpipe`，针对 iOS 16.5 SDK 交叉编译），产出 `libOSMesa.8.dylib`（14.8 MB，1296 个 gl* 入口）；生成 `eagl_gen.h` 编译 `libhakios.gl.dylib`
  - `userland/build.sh`（`GL=1`）将 Mesa 库打入 `root.apfs` 与 `system.apfs`
- **SMMU 复杂图层缺页故障排查与修复**：
  - 首轮桌面测试中 SpringBoard 渲染模糊与阴影复杂材质切换至 GMEM 渲染时发生 `CB1 FSR 0x402 FAR 0x400`（GMEM 偏移落在 0x400，因 `MSM_PARAM_GMEM_BASE` 返回 0 被 UCHE 当作 DRAM 访问送入 SMMU）
  - **修复**：`mi8_gpu_parameter(0x06)` 纠正返回 A630 真实的 `0x100000`（1 MiB GMEM 基础地址）；在 CB1 映射第 0 页零页陷阱；在 SMMU `CB_SCTLR` 置位 `HUPCF`（`1u << 8`）
  - 修复后复测：**0 缺页故障、0 超时、0 丢帧，连续运行完全平稳**
- **真机桌面硬件加速指标**：
  - WindowServer (`backboardd`) 注入 `libhakios.gl.dylib`，成功获取 OpenGL ES 3 上下文：`OpenGL ES 3.2 Mesa 25.0.7; FD630; shaders OpenGL ES GLSL ES 3.20`
  - 单帧渲染耗时由软件渲染的 50–150 ms 缩短至 **6–14 ms**（每帧 50–100 次 draw、300–500 个三角形）
  - `MiniIOMobileFramebuffer` 统计输出帧率稳定在 **47 到 53 FPS**（实测 `268 frames in 5005 ms (53 a second)`）
  - 在会话活跃期间（t=40s）抓取真机运行截图（`logs/fajita-gpu-springboard-live.png`），SpringBoard 主屏、图标、小组件与 Dock 栏全部由 Adreno 630 硬件渲染成型。

### 4.6 序号 5（UFS）：loader 只读路径与控制器观察验证通过，原生接管尚未验证

2026-11-08 实测日志：`logs/124653-run.log`（loader survey）、`logs/125243-run.log`（首轮 XNU GPT 校验）、`logs/125420-run.log`（最终构建复测与 native=2 观察）。

- **地址已核对运行中的设备树**：`/soc@0/ufshc@1d84000`，寄存器 `0x01d84000` / `0x2500`，附加区域 `0x01d90000` / `0x8000`；QMP UFS PHY `0x01d87000` / `0x1000`。PHY 的上电、校准与链路初始化沿用 U-Boot，没有从 XNU 重新初始化它。
- **盘点结果**：6 个 raw unit，逻辑块均为 4096 字节，容量分别为 118896、4、4、32、3072、32 MiB。loader 枚举 103 个分区 handle，其中 2 个没有 GPT 名称；内核跳过这两项后注册 **101 对** `/dev/ufs_NAME` 与 `/dev/rufs_NAME`，只读。没有创建或挂载 Darwin 存储分区。
- **新增 `ufs_gpt_check=1`（`drivers/storage/hakios.ufs.c`）**：
  - 只经 loader mailbox 读取各 raw unit 的 GPT 主/备表头和分区项数组，不读取分区 payload。
  - 表头 CRC、表大小（上限 1 MiB）、entry size、设备边界与可用区隔离先验证，合法才读取分区表；主/备 disk GUID、可用区、表内容和表 CRC 必须一致。每个表头/表数组重复读取比对。
  - 真机：`ufs: GPT check: PASS, 6 units checked; 0 read errors; writes disabled=yes`。12 份表头与表数组全部通过；单个表为 32 或 96 项（4096 或 12288 字节）。
  - `tools/ufs-gpt-test.py` 在主机直接编译同一 C parser，19 项断言通过，覆盖错误签名/CRC、超长表头、LBA/长度溢出、表与数据区重叠、主备位置错误等。
- **`ufs_native=2` 观察模式（无接管、无 doorbell）**：
  - `CAP 0x1587031f`，32 个传输槽，64-bit DMA；`VER 0x210`（HCI 2.10），`HCE=1`、`HCS=0x10f`、`IS=0`、doorbell=0。
  - U-Boot 的传输表位于 `0x26c6a0400`，slot 0 命令描述符位于 `0x26c6a0800`，本次分配恰好落在同一 XNU 页；最后命令为 READ(10)。`ufs: native: as expected; ufs_native=2 asks for no more than this look`。
  - 返回 loader 校验：请求表切入/切出均 **0 次**，U-Boot 的表仍在原地址，running=1、doorbell=0。35 项内存内命令白名单自检通过；没有把这些自检命令发给硬件。
- **未完成，不冒充原生驱动已经可用**：
  - U-Boot 分别分配 transfer descriptor 与 command descriptor，当前 native 实现却假设它们位于同一 XNU 页。实测本次碰巧满足，不是稳定保证。
  - U-Boot 在 EFI SCSI device-path 中提供 LUN，loader 目前只识别 UFS 节点，原生映射仍依赖枚举顺序。需要先支持实际 LUN 并校验身份。
  - 请求表切换失败的恢复门控、IS/CNR completion 语义与 U-Boot 缓存读需要进一步审核；本次不执行 `ufs_native=3` 或 `=1`，不做原生吞吐测试。
- **配置与安全边界**：`CONFIG_HAKIOS_UFS=y`、`CONFIG_UFS=2`、`CONFIG_UFS_NATIVE=0`，`CONFIG_UFS_WRITE` 关闭；测试明确 `ufs_write=0`，未擦写分区、未改 A/B slot，未挂载 Nura。loader 既有 `logdump` 日志落盘仍存在，因此不称整场会话为“零闪存写入”。现有 survey 的固件 hash 长度是 redwood 专属，不能用于判定 6T 固件完整性。
- **测试条件**：3 次短 RAM 会话均返回 loader；最后两次 95 °C 温控阈值，起始最高传感器读数 48.5/48.2 °C。Nura SSH 当前不可达，电池百分比未能读取，未做持续压力测试。最终测试内核 SHA-256：`d6b5394fed4d98e80e9ec980fe534878347c59a405939fe61558168d74292b5a`。

### 4.7 序号 7：BQ274xx 电池基础监测已上机验证，充电控制未适配

2026-11-08：`devices/fajita/drivers/power/hakios.bq27441.c`，`driver BQ27441`（默认不编译，依赖 BATTERY）；fajita 开启 `CONFIG_HAKIOS_BATTERY=y`、`CONFIG_HAKIOS_BQ27441=y`，运行参数 `battery=1 battery_bq=1`。其他机型继续使用原来的 firmware/DSP 后端。

- **硬件来源**：运行 DT 的 `i2c@a88000/bq27441-battery@55`，compatible **`ti,bq27411`**；节点名称并非硅片型号鉴定。本次没有向 Control() 写 DEVICE_TYPE 子命令，称为兼容 BQ274xx 电量计，不冒称读出精确型号。
- **只读实现**：I2C10 的 gpio55/56 位于 TLMM NORTH（`0x03937000`/`0x03938000`）；GPIO 开漏采样，每次保存/恢复原 mux 与输出锁存，时钟延展有超时。不改 GENI、供电或时钟。仅发送标准测量寄存器的地址指针（`02/04/06/0c/0e/10/1c/3c`），不写测量值、Control、解封、配置、校准或 Data Memory。
- **USB 连接检测**：只读 PMI8998 SPMI observer channel 211（slave 2、`0x1300`，type `0x02` subtype `0x63`），读 `0x1310` bit 4 的 plugin 标志。它表示线缆插入，**不证明正在供电或充电**；没有写充电器寄存器。
- **真机数据**（`logs/131958-run.log` 60 s、`logs/132527-run.log` 55 s）：
  - SOC **100%**；待机电压约 **4299–4312 mV**，运行负载时约 **4047–4230 mV**。
  - 平均电流带符号，负载下约 **-156 到 -827 mA**，负号表示电池放电；一次启动读到 +39 mA。温度约 **29.4–30.2 °C**。
  - RemainingCapacity 约 **3355–3361 mAh**，FullChargeCapacity **3365 mAh**，DesignCapacity **3640 mAh**（全部来自寄存器，没有硬编码设计容量或虚构循环数）。
  - Flags `0x228/0x229`，FC 置位、SOC=100，沿用 Linux 的 FC 优先状态判定为 full。USB=1；Darwin 报 charging=0，不把插线等同于已实现充电。
- **系统集成验证**：`battery_valid=1`、`battery_from_gauge=1`、`battery_from_dsp=0`；`HakiosBattery` 注册 IOPMPowerSource。诊断程序 8 次读取均找到该服务，`IOPSGetPercentRemaining` 返回 0（成功）、100%、charging=0、full=1，powerd 的 `InternalBattery-0` 列表可见。
- **故障与退出处理**：坏样本不更新 SOC；sysctl 变 unknown，IOKit `BatteryDataValid=false`（UI 保留最后已知数值，而非伪造 0%）。连续 3 次失败、SOC<=20%（无论是否插 USB）、温度>=60 °C 或 OT 标志触发时退出 RAM 会话；退出 loader 并不等于切回 Nura 充电。`loader_return()` 在停止其他 CPU 后调用新 quiesce 钩子，恢复被中断的 I2C 事务引脚；关闭 BATTERY 的构建有 stub。
- **测试**：`tools/bq274xx-test.py` 编译同一 C 解码/阈值代码，**25 项断言通过**（单位换算、电流符号、坏样本、CFGUPMODE、低电/高温阈值等）。两次完整用户态周期采样均返回 loader，未见 invalid-sample/timeout/panic。真实低电、过热、连续总线故障退出没有在手机上刻意触发；未物理拔插 USB，也未验证非满电时实际充电状态转换。
- **首轮限制**：`logs/131241-run.log` 仅验证到一次采样；当时 resident system.apfs 是 md0，hello 被作为 md1，stage0 无法挂载它而主动关机，不能算 12 秒周期采样通过。之后换用正确 root.apfs 完成两轮验证。
- **最终测试内核** SHA-256 `f4c4bbdd0144cd93377ee504e6c7fb6a91bff1f2714dce71fd620eedfaad5467`。诊断镜像用 `RC_JOBS=rc.jobs.bq`；测试后恢复通常的 rc.jobs，保留 battery_test 程序供后续验证。设备 `battery` 仍标 partial，明确区分“监测可用”和“充电管理完整”。

### 4.8 序号 9（Wi-Fi，WCN3990）：已实现硬件启动与 WPA2 连网，待网络协议栈闭环

2026-11-08 实测日志：`logs/150359-run.log`（WLFW/FW_READY）、`logs/151229-run.log`（SMMU 穿透）、`logs/152603-run.log`（ath10k 固件启动与 en0 注册）、`logs/155134-run.log`（802.11 扫描与 WPA2 四次握手连网）。

- **代码与架构整合**：
  - 核心子系统位于 `devices/fajita/drivers/wifi/`：包含 `hakios.wcn3990.c`（SDM845 远程处理器 PIL、RPMh 5 路电源与 WLFW 上电时序）、`hakios.sdm845_glink.c/.h`（共享内存 FIFO 协议栈与 QRTR 通道）、`hakios.sdm845_hostsvc.c/.h`（提供 rmtfs 与 pd-mapper 宿主服务）、`hakios.sdm845_wlfw.c/.h`（QMI WLFW 状态机与 BDF 分段下发）。
  - Linux 7.0.14 ath10k 驱动由 `tools/mk-ath10k.sh` 基于 FreeBSD 15.1 LinuxKPI 兼容层编译为独立的 Mach-O 目标文件 `xnu-deps/build/ath10k/out/ath10k.o`（506 KB），`xnu-build.sh` 优先将其链接至 XNU 内核。
- **已核实 SDM845 物理地址与电源轨（来自 fajita.dtb / 运行中设备树）**：
  - 基带引导区：MBA `0x96500000`（2 MB）、MPSS `0x8e000000`（120 MB，28 个 ELF 段，动态解包自 modem 分区 FAT16 文件系统）。
  - 内存共享与服务：WLAN MSA 物理区 `0x8df00000`（16 KB 安全段 + 1008 KB 非安全段）、RMTFS 物理映射区 `0xf5b00000`（2 MB，供基带读写 NV/EFS 校验数据）。
  - Fajita 专属 5 路 RPMh LDO 供电时序：`ldoa5`（0.8 V）、`ldoa7`（1.8 V）、`ldoa17`（1.3 V）、`ldoa25`（3.3 V，PM8998 ch0）、`ldoa23`（3.3 V，PM8998 ch1）。
  - APPS SMMU（MMU-500，`0x15000000`）：Stream ID `0x40`，占用全局 Stream Match Register 9 与 Context Bank 44，阶段 1 根页表基地址 `0x21c3a8000`，配置 `HUPCF`（`1u << 8`），实现无线芯片对主机物理内存的无碰撞直通。
- **真机各阶段实测验证（全部 RAM 运行，零闪存写入）**：
  - **基带握手与 WLFW 鉴权（`logs/150359-run.log`）**：SCM `MP_ASSIGN`（`0x42000c16`）成功在 `VMID_HLOS=3` 与 `VMID_MSS_MSA=15` 间划转内存；MBA 校验通过（`PBL_STATUS 0x1`、`MBA_STATUS 2` 解锁 XPU）；MPSS 头部与 28 段 ELF 全部通过哈希鉴权（`MBA_AUTH_COMPLETE`）；基带拉起 `msm/modem/wlan_pd` 保护域（`0x1fffffff`）；WLFW 依次完成 `ind_register` → `msa_info` → SCM 所有权变更 → `msa_ready` → `cap`（chip_id `0x30214`，固件版本 `WLAN.HL.2.0.c8-00050`）→ 5 路 LDO 上电 → BDF 分段下发（19152 字节）→ `cal_report` → 收到基带 `FW_READY` 中断，耗时仅 3.2 秒。
  - **ath10k_snoc 驱动初始化（`logs/152603-run.log`）**：驱动进入 `wlan_enable` mission 模式，识别 `wcn3990 hw1.0`，从系统读取 `fw/firmware-5.bin`（API 5）并成功引导 **`firmware 1.0.0.570 booted`**；完成 HTC（Host Target Communication）控制信道、HTT 3.56 数据通道与 WMI 管理信道协商；向 Darwin 内核成功注册 `en0` 无线网卡（支持 2.4 GHz 14 信道与 5 GHz 27 信道）。
  - **802.11 频段扫描与 WPA2 四次握手（`logs/155134-run.log`，`wifi_join=1`）**：
    - 触发 41 信道主动扫描，发现 14 个无线 AP；
    - 精确匹配并锁定目标网络 `<test-ssid>`（5 GHz 信道 48，5240 MHz，信号强度 -52 dBm，802.11ac VHT80）；
    - 快速完成 Open System 认证（Status 0）及 Station 关联（Association ID: 4）；
    - 耗时 38 ms 顺利完成 WPA2-PSK CCMP 四次握手，单播与组播 PTK/GTK 密钥成功下发至网卡硬件：**`THE NETWORK IS JOINED: frames can pass`**！
- **关键操作规范与排障沉淀**：
  - **必须冷重启规范**：`mi8rp_hold` 会使基带子系统在 RAM 会话退出后保持运行；严禁在同一次 loader 会话中对已运行的基带进行二次加载或 `MP_ASSIGN`，否则破坏 TrustZone 状态机会直接引发 `QUALCOMM CrashDump Mode`。**规范：只要运行过带 `mi8rp_hold` 的内核，后续每次测试前必须长按手机电源键强制硬关机并重新进入 fastboot**。
  - **防误触保护**：`hakios.wifi.c` 增加了基于帧缓冲物理地址（`v_baseAddr == 0x9d400000UL`）的机型守卫，防止 fajita 误跑 redwood 的 WCN6750 驱动。
  - **完整服务镜像打包**：重新生成 `root.apfs` 时必须带 `REST=1`（`PREBUILT=1 REST=1 GL=1 userland/build.sh`），保证包含 `configd` 与 `IPConfiguration` 等完整后台守护进程。

---

## 阶段 4 未完成任务深度技术剖析（技术要点与系统依赖）

当前 OnePlus 6T 上的 HakiOS 已成功点亮屏幕（Adreno 630 GPU 50 FPS 硬件加速）、触控（Synaptics S3706B RMI4）、CPU 调频（1.77/2.80 GHz）、三颗实体按键、只读 UFS 观察、电池监测（BQ274xx）以及 Wi-Fi 硬件链路与 WPA2 握手。
以下为剩余未完成驱动与子系统的详细技术要点、寄存器地址、系统接入层及安全边界。

### 4.9 待办技术深度剖析：序号 9 Wi-Fi 闭环验证与系统网络栈接入

- **19:06 实测结果（`logs/190648-run.log` 与 16 份快照，`wifi_station=1`）**：station 文件 join 排队成功，关联 `<test-ssid>`（信道 48，-62 dBm，WPA2-CCMP），密钥在关联后 38 ms 下发；configd 3.4 s 接管 en0，DHCP `<lan-ip>`。系统 `getaddrinfo example.com` 0.01 s 解析，TCP/HTTP 200 888 字节；NSURLSession `https://example.com/` 200、577 字节、1.37 s，Apple 测试页 200、69 字节。`CURRENT_NETWORK` 90 次中 38 次应答（之前全部 ENXIO）。系统应用（MobileSafari/WebKit、imagent 等）自行发起多条 443 连接；en0 累计发 8287 帧 / 0.94 MB，收 23918 帧 / 32 MB，丢包 0/0。180 s 正常返回，0 panic，最高 71.7℃，SOC 100%。**系统 DNS/HTTPS 闭环完成**。仍未完成：状态栏 Wi-Fi 图标与设置页显示（`set 383` 103 次全部 102 未实现，`RATE`/`PHY_MODE`/`RSSI` 等未实现或拒绝）、长时稳定性与吞吐、SMMU 诊断分类修正。
- **此前状态**：最新 `logs/183616-run.log`（18:36，180 s RAM 测试）33.7 s 获得 DHCP 地址 `<lan-ip>/24`，NWI 中 `en0 flags=0x5`。`/etc/resolv.conf` 已可读且含 `nameserver <gw-ip>`，因此只读根上的链接缺陷已在真机确认修复，但它不是全部原因。直接 UDP DNS 仍可解析 `example.com`，TCP 0.18 s 建连，0.37 s 收到 HTTP 200 与 888 字节；系统 `getaddrinfo` 和 HTTPS 仍失败。旁路结果不算系统 DNS/TLS 验收，也不代表长时稳定性或吞吐验收完成。
- **QEMU 对照（同一轮修改前内核与修复链接的镜像）**：WSL `~/hakios/logs/qemu-native-dns-20261108-184243.log` 中系统 DNS、域名 TCP 和两次 NSURLSession HTTPS 均成功，`example.com` 为 HTTP 200、577 字节，Apple 测试页 HTTP 200、69 字节。QEMU 进程最终由预设超时结束（exit 124），不能写成内核干净退出。该对照降低了通用系统库/内核全面失效的可能性，但不能代替真实 Wi-Fi 接口和实际 DNS 环境的验证。
- **已确认的 station 桥接缺口**：`wifi_join=1` 走 ath10k 的 `lx_station_join()`，没有执行 `lx_station_offer()`/`hakios_sta_attach()`；Darwin 因而得不到真实 station 状态。最新日志 `CURRENT_NETWORK` 持续返回 ENXIO（6），且动态状态为 `AirPort STATE=0`，与此路径吻合。已在 fajita 的 `wifi_station=1` 下提前创建 BSD/IOKit 接口，并在 ath10k 注册 station 后通过 `hakios_sta_ask_join_standing()` 排队请求凭据文件中的网络，产生真实的关联/链路事件；保留旧测试路径，不伪造已关联状态，不新增底层寄存器访问。**该接入缺口已定位并实现修复，但尚未证明它是系统 DNS/HTTPS 失败的唯一原因。**
- **待真机验证的构建**：新内核 SHA256 `5e7cfa949420c893d10ced15a0db7aca91e70f862eceae39ac6f311121c7f242`；18:55 的 `root.apfs` 为 `fa897a26889c0f26d3d376ecf44acb910af98280a4aa4b90117f6dd6daded75e`，`system.apfs` 仍为 `648b59678880f225c803e34016c32ff3761b454de04f0b7ad87fef9fcb101f5c`。内核编译成功（仅已知 kext symbol-set 检查不适用，由 make-kernel judge 接受），新内核 QEMU hello 冒烟通过（`qemu-station-kernel-hello-185601.log`；hello 退出后的 initproc panic 为该测试预期）。用户态新增原生 DNS 默认/作用域解析器明细、直接 DNSServiceGetAddrInfo 错误、嵌套 CFNetwork 错误和网络路径诊断；严格编译/链接通过，所有 DNS 视图字段对照上游 dnsinfo header 的 ABI 编译断言通过，TCP 回环回归通过。49 个驱动文件检查与 353 个引导参数检查通过。新 station 模式及新增诊断尚未真机验证。
- **下一轮参数**：沿用已验证的 RAM 参数，但用 `wifi_station=1` 替换 `wifi_join=1`，保留 `wifi_lx=2 wifi=1`、全部 `mi8rp_*`、`thermal_stop=95 battery_stop=20`；不要只重跑旧 legacy join 参数。基带与固件加载路径不变。
- **安全与现场**：本轮正常返回，无 panic 标记，最高记录温度 70.4℃，电量记录 100%；未在该基带会话重跑。下一轮必须物理冷重启到原厂 fastboot。
- **技术要点与实施路径**：
  1. **DHCP 寻址闭环**：
     - 在已使用 `work/build-root-wifi.sh`（带 `REST=1`）生成的全新 `root.apfs` 下运行测试。
     - 验证 `configd` 随 launchd 正常启动，`IPConfiguration.bundle` 成功接管 `en0` 网卡接口。
     - 捕获并分析 DHCP Discover -> Offer -> Request -> ACK 状态转换，确保正确绑定路由器分配的 IPv4 地址、子网掩码、默认网关与 DNS 服务器地址。
  2. **TCP/IP 协议栈吞吐与网络流量验证**：
     - 配置运行参数 `RC_JOBS=rc.jobs.net`，在用户态执行端到端网络测试：
       * DNS 解析验证：通过 `getaddrinfo` 成功解析 `example.com` 域名；
       * ICMP / Ping 验证：ping 局域网网关，验证双向链路延迟与丢包率；
       * HTTP/HTTPS 数据流传输：通过原生 iOS `CFNetwork` 框架发起 HTTPS 请求，完成 TLS 握手并拉取网页数据，验证大吞吐量下的硬件 DMA 稳定性。
  3. **SMMU Context 44 日志判定核实**：
     - `logs/155134-run.log` 有一条 `CONTEXT 44 FAULT: fsr 0x400 far 0x42c3eaa58496`；`logs/164924-run.log` 未找到同条记录，不能写成“每次启动均发生页故障”。
     - 当前 `hakios.wcn3990.c:2671` 用 `cbfsr != 0` 判定故障，但 Linux v6.6 `drivers/iommu/arm/arm-smmu/arm-smmu.h` 的实际故障位掩码是 `0xc00001fe`，`0x400 & 0xc00001fe == 0`；因此该日志标签不足以证明存在真实翻译故障，FAR 也不能直接当成失败的 DMA 地址。
     - 后续应先修正并验证诊断分类、保留原始状态和真实故障位。禁止为未知 FAR 盲目扩大映射，或屏蔽真实异常来掩盖问题；本轮未修改 SMMU 页表或控制寄存器。
  4. **Darwin 系统 UI 状态桥接**（**已登记待办**，2026-11-08，依据 `logs/190648-run.log` 的 apple80211 统计）：
     - 未实现（返回 102）：`set 383` 103 次全拒；`get` `RATE`(8)、`PHY_MODE`(14)、`INT_MIT`(18)、`POWERSAVE`(5)、`MCS`(57)、`RSSI_BOUNDS`(106)、96、97。
     - 部分拒绝（返回 6，多在关联前）：`SSID`(1) 4/10、`CURRENT_NETWORK`(103) 38/90、`HW_SUPPORTED_CHANNELS`(254) 10/19、`RSSI`(16) 1/4、`CHANNELS_INFO`(207) 0/1。
     - 验收：状态栏出现 Wi-Fi 扇形图标，设置页显示 SSID 与信号；同时做长时（≥ 30 min）稳定性与吞吐测试。
     - 对接 `hakios.apple80211.c` 与 Darwin CoreWLAN 框架，实现 `apple80211_ioctl` 的 `SIOCGA80211` 接口。
     - 实时向 SpringBoard 状态栏及 iOS `Settings.app`（设置）暴露 SSID、BSSID、信道、加密类型与 RSSI 信号强度，点亮 iOS 原生 Wi-Fi 扇形图标。

### 4.9.1 Wi-Fi 收尾补丁与验收准备（2026-11-10，只读短测已返回，收尾验收进行中）

- **r2首次实测（16:28）**：用户重新确认冷启动及电量/温度；原厂fastboot核验sdm845/解锁/槽b/4292mV，配套哈希通过。一次成功fastboot boot后确认ram-only=1、profile=wifi-read-only-v1、session-used=0、idle；system上传2365MiB/73s后只跑一次240秒。logs/162854-run.log返回returned 1441823 0，返回后session-used=1，未重跑/刷写/切槽；532/607字符完整，UFS导出6分区、0 raw unit。
- **结果与限制**：24个日志文件覆盖样本1–36，无缺号/冲突；预设14字节名称AP三次扫描未找到，前8个样本未连接/扫描/认证中FAIL，随后ASSOCIATE请求1/1接受，样本9–36连续28次关联、主路由en0、DNS配置PASS。SCAN_REQ 12/12；截图short-screen-1见Settings扫描列表（无勾选），short-screen-2桌面可见Wi-Fi图标，连接后Settings勾选尚未拍到。未指定下载URL，无本轮实际DNS/HTTPS探针、无1800秒summary，不能把后段通过记为整轮零失败或30分钟验收。
- **安全与告警**：最高记录69.1℃、SOC100%，未见kernel panic/GPU HANG/Wi-Fi context实际FAULT/SMEM非法写/GLINK越界拒绝；Wi-Fi FSR0x400只保留原始状态不误报。退出仍有既有mi8gpu SMMU restoration FAIL -- retaining memory，不能说完全无异常退出，必须冷启动。GET POWERSAVE 5次均EINVAL(22)，实机调用形式仍未满足；未修改为伪成功。本轮未继续修改内核或诊断图形。证据work/wifi-readonly-20261110-r2/short-evidence.md与short-analysis.json。

以下为制作阶段与更早尝试的历史记录：

- **最新授权与制作结果**：用户明确要求“制作独立的Wi-Fi专用只读loader，保留所有写盘禁令，审查基带/RMTFS路径后，仅放行必要的只读和Wi-Fi参数”。本轮仅本地制作，不操作手机，不沿用上次冷启动确认。
- **审查**：hc仅接part/file只读回调；RMTFS WRITE修改RAM shadow，SYNC/CLOSE不落盘；tqftp WRQ丢弃数据后ACK；退出不保存shadow。发现并补齐SMEM读取溢出、item padding/水位/区域边界、写对齐及GLINK descriptor/FIFO总窗口上界。不新增硬件写寄存器或磁盘写路径。闭源基带固件自主DMA/硬件行为不属于完整可证明范围。
- **独立profile**：LOADER_RAM_ONLY=1 + LOADER_WIFI_READ_ONLY=1；保留日志USB-only及所有write/flush拒绝，不开放原生UFS或写能力。仅导出modem/modem_a/modem_b/modemst1/modemst2/fsg/fsc只读句柄，无raw unit或userdata/boot。完整精确参数白名单、必需项/重复项/控制字符校验；120–2100秒且hold=return；95℃/20%保护强制。profile=wifi-read-only-v1，单会话一次尝试，用后必须物理冷启动；xl新增profile与unused门控。
- **本地验证与产物**：171策略案例、100非法块op、11实际payload解析；显示/Wi-Fi预处理均无固件write/flush/set-variable调用，普通版负对照保留；46项SMEM/GLINK/RMTFS/TFTP ASan/UBSan通过；16项xl门控、8项结果/会话mock通过。49驱动、364参数、设备仓检查通过。内核重新链接（仅既有symbol-set失败，judge通过），冻结源码首尾及原稳定镜像哈希一致。
- **最终使用r2**：work/wifi-readonly-20261110-r2/，boot img SHA256 4bb0c698fb0f268c9349c443e5fb2fffad12b614673d1378230c8f5e94c9730a；配套内核5c184826ab19338c3048bf76e058a1eaee5e185f59266cf86dc7af00fe8c8aa8。复用独立root8953593e…与设备侧system648b5967…；short.env只设置参数，preflight.py本地哈希预检已通过，无手机命令。旧无r2目录为中间制品，不用于测试。完整安全边界、清单见hakios-xnu-kernel/docs/fajita-wifi-readonly-loader.md。

以下是首次受阻与更早准备的历史记录，不代表当前授权仍缺失：

- **首次上机结果（15:27）**：用户确认原厂fastboot及冷启动/电量/温度；只读检查sdm845、unlocked=yes、slot b、4315mV。首次boot因Windows本地路径错误在发送前失败，改正路径后仅一次成功RAM-only boot；确认ram-only=1/result=idle，system上传2365MiB/73s。单次xl run返回not-started 0 0，logs/152720-run.log仅6行，明确拒绝storage/root/remoteproc参数。新内核/基带/Wi-Fi未执行，不计硬件或UI验收。
- **准备疏漏与保护边界**：当前ramonly.h是显示诊断专用策略，禁止ufs前缀（仅ufs=0例外）及mi8rp/wifi/rmtfs/modem前缀，ufs_write=0亦拒绝；此前只校验哈希而未核对参数策略，不能把该loader视作Wi-Fi可用版。没有切换普通loader、没有放宽保护、没有同会话重跑。需另行明确Wi-Fi专用只读loader授权与UFS/基带/RMTFS写入边界后再安排冷启动。
- **xl结果处理修复**：旧xl把not-started作为shell成功并写.ran；现改为非零返回2、保留日志、不新建.ran、不自动重试/重启。5项实际run函数mock回归通过，不访问手机。此前.ran警告不能推翻新loader已确认idle的事实。证据：work/wifi-closeout-20261110/short-evidence.md。以下为首次尝试前的本地准备记录。

- 以19:06的真实系统DNS/HTTPS成功记录为基线，更正device.conf中的旧待测描述，仍标partial。旧日志已有Settings扫描请求/结果，不能把所有EOPNOTSUPP都当成UI故障根因。
- Apple80211：取消硬编码WCN6750身份；GET POWERSAVE按已知ABI如实返回disabled，撤下未实现的省电能力位；扫描请求及BSS结果增加长度检查。RATE/PHY_MODE/MCS/RSSI_BOUNDS/SET383等未核实接口继续明确拒绝，不伪造成功。
- WCN3990：SMMU context FSR按0xc00001fe分类，0x400不再误报FAULT或读取无有效故障意义的FAR；保留原始状态和真实故障。不改SMMU映射、不新增硬件写入。
- 新增wifi_check：关联/电源/SSID长度/RSSI/认证类型与系统主路由/DNS检查，失败非零退出；支持最长3600秒的状态观测和显式指定授权URL的有界下载。默认不生成测试HTTP流量，不打印SSID/密码/URL，不将有效下载速率当PHY速率。
- 验证：实际源码host mock在ASan/UBSan下33项Apple80211+14项SMMU检查通过；49驱动与364启动参数检查通过；验收程序arm64严格编译/链接通过；内核重新链接成功，仅已知symbol-set检查失败且judge通过。QEMU完整Darwin启动新内核/root，无无线电时验收程序正确返回样本FAIL/ENXIO，宿主正常退出，未检出panic；不是Wi-Fi或30分钟通过证明。
- 独立产物在work/wifi-closeout-20261110：内核0dd34b18…、wifi_check beceb8cf…、root8953593e…；完整SHA256SUMS同目录。root基于fa897a26…，491条目只新增/bin/wifi_check和替换/etc/rc.jobs（等待60秒后1800秒状态观测），原稳定内核/root/system未覆盖。构建日志WSL ~/hakios-wifi-closeout.4gJwbf/；QEMU用WSL system bf2d68c1…，设备现有system仍648b5967…，不混称同镜像。
- **本轮未上机**：图标、Settings显示/操作、断开重连、错误密码反馈、30分钟数据流量与吞吐均待真机验收。必须用户物理冷启动、确认电量≥20%和温度，再走RAM-only；保持wifi_station=1、thermal_stop=95、battery_stop=20，不复用基带会话。当前实际station只支持WPA2-PSK/CCMP，不能宣称OPEN/WPA3/企业认证/漫游/省电已支持。
- 详细范围、产物和验收标准：hakios-xnu-kernel/docs/fajita-wifi-closeout.md。显示排查仍保持停止，本轮不改图形链路。

### 4.10 振动 / 触觉反馈：基础马达播放真机完成，系统触觉仍待（2026-11-11）

**最新结果（11-11）**：实际功能测试经过三次独立冷启动。233545和235229两轮用户均报告无振动，PLAY写0x80读回0导致原校验停机；第二轮确认owner=1/busDONE/read成功/back0，并隔离了HAL自动输入。对照固定SDM845 Linux源改为命令成功+5ms内STATUS.BUSY确认，配置/关闭仍精确读回，限幅不变。`logs/000717-run.log`第三轮100秒正常返回，三次peak16384/24576/32767对应VMAX812/1276/1624mV，程序result0，最终off plays3/stops5/capped0；**用户明确确认三次短振动均能清楚感觉到且随后停止**。这是基础真实播放通过，不是CoreHaptics/UI/校准/持续使用通过；设备haptic改partial。内核SHA25602410a39…1523cf5；目录`work/haptic-functional-20261111-r3/`。

同时修复通用电量保护读取：XNU内核sysctl要求CTLFLAG_KERN，给battery_soc/present/charger_present三节点加标记；23项主机回归及三轮真机证实battguard读100%而非-1%，未物理触发低电停机。专用会话gpu=0避开退出SMMU告警，不代表GPU退出已修复。最高已记录芯片71.4℃；稳定镜像未替换、未写分区。

**最新真机结果**：`logs/230617-run.log`，用户确认冷启动/电量/温度后一次联合90秒RAM-only会话正常返回。haptic=1读到APID250/EE0、type0x15/subtype0x09，10个寄存器完整，STATUS/EN/PLAY=0，`survey complete; no PMIC writes`。没有haptic=5或马达播放；整项仍missing。最高已记录芯片70.4℃、BQ274xx SOC100%，但battguard读数-1%无保护动作依据；退出有既有GPU SMMU restoration FAIL，不复用会话。证据`work/three-preflight-20261110/evidence.md`。以下“尚未上机”描述为实现阶段历史记录。

- **硬件依据与旧计划勘误**：`fajita.dtb` 的 `/soc@0/spmi@c440000/pmic@3/haptics@c000`，SID3、基址0xc000；正弦、**buffer mode=1（不是direct）**、周期4255us（约235Hz）、刹车[3,3,2,1]。SPMI的0x50000000是版本号，不是访问地址；core=0x0c440000、chnls=0x0c600000、observer=0x0e600000、cnfg=0x0c40a000。
- **寄存器更正**：公开2022-10-10 PMI8998 Linux补丁对应VMAX=**0xc051**、AUTO_RES_CTRL=**0xc04b**、刹车波形=**0xc05c**，0xc048仅为刹车使能。此前0xc041/0xc049的猜值已撤销。参考补丁不在所查Linux v6.12主线文件中，文档明确区分；APID与PMIC身份校验来自Linux v6.12。
- **实现**：设备仓新增`drivers/haptic/hakios.haptic_pmi8998.c`和`fajita-haptic.config`；公共init/pretend/quiesce分派到专用后端，不执行Redwood AW86927 GPIO/I2C路径。复用`CoreHaptics/系统反馈 → HakiosAudio Actuator → /dev/hakios-haptic`，无需新增冒充Apple驱动的IOKit节点。修复HAL首次open失败不再重试的问题；PMI8998配置不再要求AW的fw-haptic。
- **门控**：默认fajita配置不变；显式fragment默认`haptic=1`，只用observer读取，不写PMIC数据、不映射写通道。`haptic=5`才允许服务；还须fajita帧缓冲/MIDR、PMI8998身份、v5和有界APID、EE0所有权全部通过。模式2/3/4及非法值拒绝，不降级为另一机型路径。
- **限幅与停机**：初期固定频率、关闭自动谐振跟踪，VMAX≤1624mV、400mA；20ms最短脉冲、200ms软件截止、每次至少200ms休息，5ms轮询有调度/总线延迟，不能称硬件精确截止。只写haptic白名单寄存器且读回；短路/自动谐振状态错误、总线/读回失败后锁死本轮并尝试同时清PLAY和EN。退出不依赖可能被停核占用的锁；停机未确认明确报错。CPU或总线挂死不能靠软件保证停机，不再描述为“风险极低”。已登记`tools/provenance.allow`。
- **验证**：实际C源码82项ASan/UBSan检查通过；HAL延迟节点、限频重试、短写与错误处理专项通过；设备fragment/默认关闭/固件豁免专项通过；49公共驱动、364参数和设备仓检查通过。独立内核重新编译链接、HAL严格arm64编译通过；构建原始退出2仅既有kext symbol-set校验，项目judge确认链接产物。通用配置测试仍有4项失败，使用本次改动前工具和排除新后端的隔离视图复现同样4项，未伪报全绿。
- **用户态回归结果**：上一版内核的360秒QEMU完整Darwin测试正常返回，HAL确实收到Actuator波形，PMI8998在QEMU上拒绝访问且未发现panic。但CoreHaptics引擎创建返回`-4810 / CHHapticErrorCodeServerInitFailed`，不是播放成功，也尚未证明仅由QEMU无马达导致；系统反馈到HAL的观测与CoreHaptics端到端验收必须分开记录。设备仓回归Windows因临时Git对象只读清理失败，WSL重跑全部通过。
- **边界**：尚未上机，device.conf仍为`haptic missing`，本表为“进行中”。当前仅PCM包络映射，不保证Apple波形/强弱/锐度等价；200ms休息会抑制快速双击，长振动截断、力道、刹车、功耗、自动谐振校准与日常UI体验均未验收。必须人工确认冷启动后先做haptic=1探测，再决定独立会话haptic=5；本轮没有手机命令或分区写入。详细范围与验收规范：`hakios-xnu-kernel/docs/fajita-haptic-bringup.md`。

### 4.11 待办技术深度剖析：序号 8 蜂窝基带与 QMI 核心服务（MODEM / MPSS / DMS / NAS / IPA）

- **当前状态**：在 Wi-Fi 移植过程中，已跑通基带第一层引导（MBA + MPSS）、GLINK 共享内存通道与 RMTFS 虚拟存储服务；基带已处于稳定驻留运行状态，但尚未接管蜂窝网络管理。
- **技术要点与实施路径**：
  1. **QMI 协议客户端与服务注册**：
     - 在 `hakios.sdm845_glink.c` 之上扩展高通 QMI（Qualcomm MSM Interface）协议客户端，通过 GLINK `IPCRTR` 端点进行数据打包与解析。
     - 监听基带服务列表，接入两大核心服务：
       * **DMS（Device Management Service，QMI Service 2）**：查询基带固件版本、射频硬件工作状态、读取手机国际移动设备识别码（IMEI）；
       * **NAS（Network Access Service，QMI Service 3）**：查询 SIM 卡网络注网状态、运营商 PLMN、网络频段（LTE Band 1/3/5/8 等）、基站信号质量（RSSI / RSRP / RSRQ / SNR）。
  2. **状态导出与 Darwin 用户态对接**：
     - 将读取到的基带参数通过 sysctl 节点导出（如 `kern.hakios.cellular_imei`、`kern.hakios.cellular_rsrp` 等），供自测工具快速读取。
     - 探索适配 Darwin 原生 `CommCenter` 守护进程，向 SpringBoard 状态栏投送蜂窝信号格数与运营商名称。
  3. **高通 IPA（IP 加速器，`0x1e40000`）探索**：
     - SDM845 蜂窝数据报文不走 CPU 软转发，必须依赖硬件 IP 加速器（IPA）与 GSI（Generic Software Interface，`0x1e04000`）。
     - 硬件与固件依赖：需在 TrustZone 加载 `ipa_fws.mbn` 固件，利用预留内存 `ipa-fw@8c400000`（64 KB）与 `ipa-gsi@8c410000`（20 KB）。
     - 数据流封装：实现高通 QMAP（Qualcomm Multiplexing and Aggregation Protocol）链路层解包，将数据泵入 Darwin 虚拟网卡 `en1`。
  4. **关键安全边界（绝对红线）**：
     - **严禁向物理闪存 EFS 分区（`modemst1`、`modemst2`、`fsg`）写入任何数据**！
     - 基带运行所需的一切 NVRAM 校验与校准数据，必须由 APPS 端位于物理地址 `0xf5b00000` 的 RMTFS 共享内存服务统一拦截与提供，杜绝基带基带写坏射频校准导致手机变砖。

### 4.12 序号 10 音频：原生 ADSP 生命周期推进（进行中，2026-11-11）

**最新实机结果：仍未启动 ADSP、未出声或录音。** r4 的180秒隔离RAM-only会话 `logs/110616-run.log` 正常返回，31份日志已归档；stage2/result=-3（FA_BUSY）/phase9/events=0xf400，INIT/AUTH/READY/STOP_ACK均0，native resources=0，最高记录40.1℃、SOC100%，未见panic。失败位于XO投票准入，现有日志不足以确定具体忙分支；不清空继承的TCS或猜测旧投票。详见 `work/adsp-lifecycle-20261111-r4/evidence.md`。随后仅补齐XO拒绝原因、寄存器偏移/原始值与slot索引诊断，1239项provider主机断言、222项生命周期断言及40项入口/停止用例通过。诊断版r5已完成独立链接和QEMU门控回归，`work/adsp-lifecycle-20261111-r5/hakios-kernel-adsp` SHA256 `6887bb685ff9d529cf12cf1d513182246ee957673a11d10464051ca72801d7bc`；未上机，没有重用手机会话。

以下为最初只读预检及后续实现记录：**只读预检已上机通过，未启动 ADSP、未出声或录音。** `logs/230617-run.log`联合90秒RAM-only会话中，audio_probe=2验证13段MBN/26MiB及7个GPIO，明确记录未认证/未启动DSP。设备状态保持 `audio missing`。证据见`work/three-preflight-20261110/evidence.md`，以下独立构建描述是先前实现阶段记录。详细设计、边界和测试证据见 `hakios-xnu-kernel/docs/fajita-audio-bringup.md`。

- **重新核实硬件与修正旧计划**：`work/audio-dt-evidence.py/json` 独立解析两份 Nura DT。ADSP PAS 1，`0x8c500000+0x01a00000`（26 MiB），正好截止于 Wi-Fi MSA `0x8df00000`；GLINK remote PID 2、`lpass` / `apr_audio_svc`。SLIMbus NGD v2.1 `0x171c0000+0x2c000`，INTID195、SID0x1806；WCD9340 reset GPIO64、IRQ54、MCLK9.6MHz。`reg=<1 0>`是枚举地址，不是已分配的SLIM逻辑地址。
- **扬声器不是 WCD9340→TFA9894 串联**：两份DT都仅声明一个TFA9894节点（I2C4 `0x890000:0x34`，reset GPIO69），`speaker-dai-link`走q6afe DAI22（QUAT_MI2S，GPIO58–61）→TFA9894 DAI0。没有“双功放”依据。WCD9340/SLIMbus是另一条codec/麦克风路由；ASM SID是0x1821，不能沿用Redwood的0x1801。
- **实现**：设备仓新增 `AUDIO_SDM845` 与 opt-in `fajita-audio` fragment；默认不编入正常fajita。`audio_probe=1`延时只读7个TLMM引脚，`=2`先在普通RAM验证MBN后再读引脚；`audio_after=0..120`默认20。严格机型检查、非法参数/映射/读数/文件错误立即停止。不写GPIO/PMIC，不访问LPASS/SLIMbus寄存器，不发I2C/SMC，不做DMA或注册音频sink。
- **MBN适配**：新增可主机测试的ELF32/Hexagon结构解析器，校验程序头、文件/元数据边界、内存/文件重叠、26MiB保留区。实际本地 `adsp.mbn` 11,128,744字节、13加载段、范围0x1a00000、metadata532+6920；SHA256 `d7be2977…95dc923`。只表示结构正确，不表示签名通过。查找 `/redwood/fw/adsp.mbn` 后 `/fw/adsp.mbn`，没有分区回退；主文件校验失败不会改用另一份。userland打包支持MBN，保留现有split MDT路径。
- **平台隔离与旧实验边界**：公共ADSP、AW88261 probe/prepare、TDM sound与WCD938x mic入口在SDM845拒绝。Wi-Fi目录里旧Mi8 ADSP实验仍写30MiB，已修正为26MiB，并补MDT头/表及对齐写入边界检查；本轮未开启该实验。现有HAL→字符设备→sink链可复用，无需新造IOAudioEngine。
- **验证**：135项实际C/ASan/UBSan主机测试及45项配置/三路MBN打包/RAM-only策略检查通过；驱动、设备、366参数目录及参数回归通过。通用配置测试4项失败在移除本次音频改动的隔离视图复现，不能说全套测试通过。公共Redwood隔离分支与独立预检内核均编译链接成功，原始build exit2只有既有kext symbol-set检查失败。
- **独立产物**：`work/audio-preflight-20261110/`；RAM root完整逐条目比对，仅新增 `/fw/adsp.mbn` 与清空自动任务，无自动声音/网络/振动；root SHA256 `31a7bae0…b9df915`。最终配置移除UFS/native-UFS及无线电启动参数，启用电量保护20%与温控95℃。没有覆盖稳定内核/root/system或改loader策略；真机仍需重新确认冷启动、电量、温度及RAM-only加载链。
- **11-11 原生生命周期推进**：已实现独立SDM845 PAS1/SMEM/QMP/XO/IRQ provider、RAM MBN装载、READY/FATAL/STOP_ACK与逐阶段清理，显式隔离profile强制ddr=0，保留kernel AO基线票到冷重启。完整内核链接及QEMU hello/错机型拒绝回归通过；一般退出在停核前取消/等待新媒体worker，panic只采样资源，unsafe状态保留RAM且不跳回loader。独立审阅发现并修复准入/stop竞态、IRQ active-before-handler竞态、TCS trigger/enable分步撤销问题。
- **首次原生ADSP真机结果**：`logs/074540-run.log`，经用户新冷启动确认，一次180秒RAM-only会话正常返回，SOC95%。mode2读到11,128,744字节真实MBN，但结果-6/phase9/events0x8000（仅lease释放），INIT/MEM/LOAD/AUTH/READY全部0，native resources=0；**没有启动DSP，不计音频功能通过**。资源申请失败未输出足够细分原因，不能猜测为固件认证失败。随后补齐metadata/IRQ拒绝诊断，并修正bounded GIC在DS=0/Non-secure时错误要求IGROUPR读回1的问题（架构规定RAZ/WI；不改DS，不绕过路由/配置/enable检查）。49项GIC及286项native provider主机回归通过，修订内核待新会话验证。
- **仍未完成**：ADSP真机认证/启动；APR/GLINK/Q6协议代码已在主机测试，但native hold-ready/transport与受限SID1821 DMA桥未接通，TFA9894安全输出、SLIMbus/WCD9340录音仍未完成。当前没有虚假sink或播放成功。后续必须验证DSP与功放关闭下的流，再低幅输出及系统声音/音量/静音验收；不能把PCM写入成功当出声。

### 4.13 待办技术深度剖析：序号 12 蓝牙、三段式物理滑块、手电筒与相机子系统

- **硬件来源与技术要点（来自 fajita.dtb 已全面核实）**：
  1. **蓝牙子系统（WCN3990 Bluetooth）**：
     - *硬件接口*：连接于高通 QUP SE6 GENI UART 串口（`0x00898000`，中断 SPI 607），最高传输速率 `0x30d400`（3.2 Mbps）。
     - *固件依赖*：`OnePlus/enchilada/crnv21.bin`（NVM 射频校准）与 `crbtfw21.tlv`（RAM 运行补丁）。
     - *实际实现与限制（2026-11-11）*：`hakios.bt_fajita.c`仅在`bt=1`读GPIO45–48，禁止访问未获时钟／电源所有权的GENI；H4命令/事件与QCA版本/TLV解析已实现并经主机测试。Linux顺序是先电源脉冲与版本查询、切换工作波特率，再下载patch/NVM，不能沿用旧记录的“下载后提速”。GENI、共享LDO生命周期、IBS及Darwin控制器桥均未实现，不能扫描／配对；旧运行DT的NVM名为`oneplus6/crnv21.bin`，新DT为`OnePlus/enchilada/crnv21.bin`，补丁后缀须由实测ROM版本决定。
  2. **一加独有三段式物理滑块（Alert Slider）**：
     - *硬件映射*：挂载于 TLMM GPIO 控制器（`0x03400000`）的三根独立物理引脚：
       * 上段（Silent 物理静音）：GPIO 126（`0x7e`，EAST Tile `0x03500000`）；
       * 中段（Vibrate 物理震动）：GPIO 52（`0x34`，NORTH Tile `0x03900000`）；
       * 下段（Ring 响铃模式）：GPIO 24（`0x18`，**SOUTH Tile `0x03d00000`**，配置寄存器 `0x03d18000`；2026-11-11 按 Linux `pinctrl-sdm845.c` 更正，旧 NORTH 记录错误）。
     - *实际实现与限制（2026-11-11）*：独立`hakios.slider_fajita.c`，`slider=1`只读轮询继承GPIO输入状态，双扫描+40ms/3样本去抖，默认60秒后停止；非法组合报告未知，不改mux/pull/IRQ。输入事件type6保留Silent/Vibrate/Ring，用户态发布`com.hakios.slider.position`；未找到可核实的原生SilenceSwitch契约，**不能宣称静音横幅、响铃或仅振动策略可用**。
  3. **手电筒闪光灯（Torch / Flashlight）**：
     - *硬件映射*：挂载于 PMI8998 PMIC slave 3 的 `led-controller@d300` 节点。
     - *参数*：常亮手电模式最大电流 `0x7a120`（500 mA），瞬间闪光模式最大电流 `0x16e360`（1.5 A）。
     - *实际实现与限制（2026-11-11）*：`0xd300`是外设基址，不是开启寄存器；PMI8998与Redwood布局不同。`hakios.fajita_torch.c`新增六寄存器白名单、PMIC/EE0身份校验和逐写读回：`torch=1`只读，`torch=2/3`显式授权后仅通道0、≤100mA、2秒软件期限+2秒休息，故障/退出独立清通道和模块。需要真实电池/温度读数；CPU卡死时软件期限不保关灯，采样新鲜度仍有限制。根用户设备节点未接通控制中心；`flash_fajita=1`仍返回ENOTSUP，无高电流闪光。已登记provenance，未真机验证。
  4. **摄像头子系统（CAMSS / Titan 170 ISP）**：
     - *硬件映射*：`camss@acb3000` 包含 CSID0-2、CSIPHY0-3、VFE0-1、VFE_lite 共 10 组寄存器，预留物理内存 `camera-mem@8bf00000`（5 MB）。
     - *复杂度评估*：高通 Spectra 280 / Titan 170 ISP 架构极其庞大，需要复杂的 CCI I2C 传感器探测、MIPI CSI-2 接收器配置与 3A 算法微码支持，作为长期远期规划。

#### 蓝牙／滑块／手电交付与实测记录（2026-11-11）

**最新受控滑块首轮基础通过（logs/223652-run.log）**：用户在获知临时GPIO配置/恢复测试后确认新fastboot，解锁/槽b/4282mV；单次RAM-only boot/run独立18驱动内核b7d98bdf…f713295，无BT/torch/GPU/无线电参数。三根原始CTL均0x1，bias-disable写后读回通过；内核时间180.841619 silent、240.184207 vibrate、240.332943 ring，240.779067采样到期并确认继承pull恢复/读回；后两档接近60秒窗口末端，不算每档3秒或反复往返稳定性。到hello、75秒定时返回21166字节，15份日志无panic/恢复失败/隔离。SOC100%、电池27.8–28.1℃、芯片最高已记录37.1℃；稳定镜像哈希不变，未点灯/启射频/写分区/重跑。证据`work/slider-phone-20261111/`，基础GPIO配置/三态报告/正常恢复通过，slider状态partial；静态hello未运行用户态输入桥或SpringBoard，原生静音/仅振动策略仍未实现，长期/故障路径实机验收未做。以下保留实现及早期轮次记录。

**继续滑块适配：受控配置版已本地交付，未上机。** 用户要求继续适配后新增独立`slider_configure=1`：与slider=1同时出现才允许只清三根GPIO输入的pull位；先验证三引脚及IRQ空闲、保存原值，逐写读回，错误/期限/正常退出恢复。写前标记pending，CPU停驻后补做恢复；恢复不确定保留映射并阻止交还loader，禁止猜值或覆盖未知写者。保持只读片段/默认关闭，不改mux/OE/驱动强度/IRQ，无PMIC/分区写入。4K/16K各177场景、loader门控108场景和3项负向回归通过，独立审查未发现已确认遗漏（快照式所有权/有界日志spin/实际MMIO与SMP仍为限制）。18驱动滑块内核及17驱动默认内核重编链接通过，原始构建仅既有symbol-set失败；QEMU四种门控/默认场景均到hello定时返回，无panic。产物`work/slider-configure-20261111/`，内核SHA256 `b7d98bdf421e0217306be91a599354484c1b1f8725c48ca74e4706cd8f713295`；稳定镜像哈希未变，未来session.env已主机校验但未执行。新的GPIO写入、三档物理采样及原值恢复仍需新的冷启动会话验收，原生iOS静音/仅振动策略仍未实现。

**第三轮历史记录：正常定时返回（logs/212547-run.log）**：用户再次确认新fastboot，解锁/槽b/4275mV；单次禁写loader boot确认idle后，仅运行一次同参数r3（dba9189c…92221172）。到hello，75秒结束返回21038字节，14份保存日志未见panic；蓝牙引脚快照和闪光observer survey再次完成，两个受测映射清理问题未重现。滑块明确拒绝GPIO126 CTL0x0357e000=0x1（mux0/pull1/oe0，内部下拉），不同于DT bias-disable；未写引脚，未发布档位。下拉编码由本机U-Boot pinctrl-qcom.c参数表/掩码核对。SOC100%、电池30.8–30.9℃，芯片最高已记录样本40.4℃。STATUS3仍c0，未点灯/放宽保护。证据`work/peripherals-phone-20261111-r3/`，稳定镜像哈希不变；会话/失败清理子项通过，完整三项预检和功能仍未完成。没有新的配置写入授权或当前会话重跑。

**第二轮历史记录：失败（logs/210256-run.log）**：用户再次确认新fastboot，单次RAM-only boot/run r2（5841368c…）。蓝牙快照及释放完成，闪光模块只读survey完成（SID3:d300/APID252/EE0、10寄存器、MODULE/CHANNEL=0，STATUS3=c0未放行）；BQ SOC100%、28.7℃，日志芯片最高样本38.4℃。滑块未发布档位，因继承引脚状态/读取不符合要求停止，清理随后触发`write_pte_fast: PTE write is unaligned`并返回；未到hello/75秒结束，非整轮通过。实际回溯定位poll_slider→ml_io_unmap；XNU16KiB软件VM页/4KiB硬件页，GPIO126寄存器视图有0x2000页内偏移，不能以视图+固定4KiB释放。r3按VM页对齐分配并分别保存base/span/view，新增具体CTL/IO拒绝诊断；4K/16K各56场景、三项旧错误负向测试、重编链接及QEMU三门控通过，仅既有symbol-set失败。产物`work/peripherals-20261111-r3/`，内核SHA256 `dba9189c9e6ecdeabba2bb1adc575e76b9b60da8b3f3a12feb0db74192221172`；未复测，仍需新冷启动确认。证据`work/peripherals-phone-20261111-r2/`，稳定镜像哈希未变，未点灯/写分区/重跑。以下按时间保留先前记录。

**后续首轮真机失败（logs/204726-run.log）**：用户确认fastboot后单次RAM-only boot/run；四个蓝牙GPIO读出，但快照清理触发`Attempting to remove permanent VM map entry`，返回loader；未到hello、滑块／手电／电池／温度采样。实际符号回溯定位`bt_fajita_init+0x224`，XNU源码确认`ml_io_map`永久映射不能配对`ml_io_unmap`。蓝牙和滑块改用`ml_io_map_unmappable(..., VM_WIMG_IO)`；mock补上真实API约束，两项旧API负向测试通过。修正版已构建/QEMU三种门控回归通过，产物`work/peripherals-20261111-r2/`，内核SHA256 `5841368c0f07851056bc37825cd89aa867f7602840fd7c23dc6ee09ee669b81e`；尚未复测手机，没有当前会话重跑。首轮证据`work/peripherals-phone-20261111/`，稳定镜像哈希未变。以下为先前代码集成记录。

- 独立配置`fajita-bluetooth`、`fajita-slider`、`fajita-torch`已集成；默认关闭，三个`device.conf`状态均为`missing`，不替代物理验收。
- 主机回归最终11组全通过：蓝牙35+33平台/10018协议断言，滑块56场景及用户态桥测试，手电1448场景；含默认关闭、依赖、空桩、设备工具和文档一致性检查。
- 最终外设内核及默认配置内核重新编译链接成功，原始构建仍有既有kext symbol-set检查失败（已保留日志，不能称完整make零错误）；`libhakios.dylib`独立交叉编译成功但未装入root镜像。
- 最终内核QEMU三轮：默认关闭、错误机型、错误模式均到hello并返回，硬件路径正确拒绝；hello退出的initproc panic为轻量负载预期，非完整Darwin/外设功能测试。
- 产物、日志、源码快照、哈希清单位于`work/peripherals-20261111/`。外设内核SHA256 `c79e60b37b9b16254a2a2816406fc47eea3b27aa666316e93cef4318fe16210d`；WSL稳定内核/.config/root/system哈希未变。报告：`hakios-xnu-kernel/docs/fajita-peripherals-integration.md`。
- 全仓检查并非全绿：来源检查在未修改的`mkdatavol.py:7`、`sparse-split.py:8`已有flash示例处失败；生成TSV空末列触发尾部空白检查，排除TSV后格式通过。未扩大白名单，输出保存在`repository-checks.json`及日志。
- 未操作手机、写分区或改loader；物理测试仍需逐次冷启动确认。蓝牙原生链路、系统静音策略、高电流闪光尚未完成；手电软件期限不保证CPU卡死时熄灭，不能无人值守。

### 4.13.1 摄像头适配（2026-12-01，真实捕获尚未成功）

**r5 单轮 RAM-only 真机实测完成（2026-12-01，越过 r4 S2CR9，新首错在 CB7 `CB_TCR2`/`CB_FSR`，无帧并隔离停机）。** 原厂 fastboot 核验 `sdm845`/`unlocked=yes`/槽 `b`/`4192 mV`，6 项输入哈希一致，fresh epoch=`1796138043` 打包（SHA256 `fe8748f3…3b288`，373/607 字符，不传 system）；单次 RAM-only boot 确认 `xnuloader`/`ram-only=1`/`idle`/`0x03f00000` 后仅运行一次 r5 内核 `f4fc69df…b79cd62`。终态 `hung 6360 0`，保存 `terminal.raw`（11318 字节）与 17 份 live 日志；无 kernel panic，SOC 82%、电池 25.7–26.3℃、21/21 TSENS 最高 34.8℃，`health capture-ready` 与 6 组 RPMh ACK 通过。r5 成功越过 r4 的 `S2CR9` 占位失败且 `CB_SCTLR=0`/`CBA2R7=1`/`CBAR7=0x1f300` 读回一致；绑定新首错为 `off=0x47010`（`CB_TCR2`）期望 `0x38012`、有效读回 `0x38072`（bits `[6:5]` 差 `0x60`）；恢复首错为 `off=0x47058`（`CB_FSR`）期望 `0`、有效读回 `0x400`（`CBA2R7=1` 期间 AArch64 format 只读位），触发 `MEDIA QUIESCENCE UNCONFIRMED camera=0x59` 停机并已提示物理关机。稳定产物 4 项前后哈希不变，未重跑/刷写/提交。证据 `work/imx371-r5-phone-20261201/evidence.md`、`result.json`、`observe/terminal.raw`；camera 保持 `missing`。

**r5针对r4首错的功能修复已落地并构建采集候选（2026-11-15，未上机）。** 不再扩建通用只读诊断：删除inactive槽先写20000的FAULT占位步骤，先CB/TLB及六条TRANS全字核验，再发布SMR；退出仍需DMA quiet/非EXID/原锁，先撤销所有尝试SMR到精确原invalid，再恢复CB/TLB/S2CR。只在旧200ff、当前及直接FAULT写后均精确为本次TRANS时，重新核实invalid后使用公开SDM845 QCOM的100ff逻辑FAULT编码，要求全字200ff；不接受活动匹配BYPASS，不放宽mask、不标通用quirk、不覆盖未知SMR或伪造所有权。自然r4模型复现旧bind=-5/c24/20000→200ff，新bind/restore=0且快照相等；专项77、CAMSS405、实际provider1471/1244故障点通过，含r4槽9/CB7模拟采集到RAW导出及恢复失败禁止导出。模型帧不是真机帧。独立XNU采集配置八可选驱动、cam=2/power/raw/baseline/isolation=1，真实链接raw2/judge0、源/对象新鲜，kernel SHA f4fc69df…b79cd62；本地RAW-root包14938464字节、120秒返回请求/hello180、373字符模型/策略118通过，不上传system。work/imx371-r4-fix-20261115保留原始失败/负对照/源/目标/hash，稳定八项不变。下一硬件验收目标为真实RAW内容及退出恢复，而非再做健康测试；仍需新冷启与相机主动操作授权，固件行为/所有权/恢复未硬件确认，camera missing，未提交推送。

**HakiOS健康专用首轮真机基础观测完成（2026-11-15，Camera未启动）。** 新当轮GPIO测量/单次RAM明确授权后，固定RAM-only loader一次boot，ram-only=1/result=idle/普通下载模式；仅一次stage/run内核8f127497…21c114f，实际六可选驱动/md0/hello与322字符参数一致，不上传system。50条健康记录：首条status3未就绪，1001ms首次READY，其后49条READY至49050ms，window_complete；SOC82%、电池26.3–26.4℃、21/21 TSENS最高35.2℃，mask=1fffff，BQ代次4→22、TSENS3→51。定时标记后returned 34392 0，raw总39267/内核34392字节一致，8份live＋terminal未见panic/恢复失败/隔离标记；host取证约61.78秒。标准PE/日历/swap告警仍保留，不称无告警或系统端到端通过。输入和稳定八项hash前后不变。host初始状态错误要求idle0/0已按固定源初始化idle核实，保留失败且没有第二boot/run或删标记。证据work/hakios-health-phone-live-20261115-r1/run-01/observe/terminal.raw、closeout/result.json；基础健康就绪/持续更新/正常返回子项完成，真实低电/过热保护、GPIO恢复及物理关机未验收，battery/thermal partial、Camera missing及SMMU阻塞不变。本会话已用，后续必须新物理冷启和确认；未提交推送。

**健康专用轮次原厂fastboot只读检查通过（2026-11-15，未boot）。** 用户新报告物理冷启动、电量≥20%和温度正常；仅记用户现场报告，不填造仪器读数。本轮共7条只读查询：单一预期设备、serial/product=sdm845、unlocked=yes、secure=yes、下载容量536870912；版本明确为空，沿用此前用户接受记未知。内核/root/固定RAM-only镜像/策略及冻结工具9项hash匹配。预检r1的CRLF解析和r2的Windows默认文本编码错误均保留；r3以保存的身份响应完成10项本地解析检查，再查询剩余5项，没有重发成功查询。证据 `work/hakios-health-phone-live-20261115-r1/metadata-r3/result.json`。尚缺本轮在场/单次RAM及BQ GPIO55/56测量范围的明确批准，未boot/stage/run、未消耗启动尝试标记；不要求重复冷启动或进入Nura。Camera仍missing，无提交推送。

**Camera关闭的HakiOS健康观测软件准备完成（2026-11-15，未上机）。** 独立六可选驱动profile排除Camera/GPU/无线电/音频执行器/存储驱动，真实XNU链接raw make2（既有symbolset）/judge0，kernel `8f127497…21c114f`。新增默认关闭health_diag，仅读软件快照每秒记录50秒，配套原60秒返回请求；静态16528字节hello raw root/hello_wait=120，不上传system、不复用旧APFS jobs。固定RAM-only策略118断言、logger实际C15场景、分析器11、collector12全mock及打包器8测试通过；最终本地XNUP `02804c69…041fd8`/14885168字节，fresh现场epoch必须重新打包。修正日志流程：终态直接get_staged，不能先oem log覆盖最终kernel段；raw长度按klog_len内核段核对，不去NUL。host截止150秒不保证手机关机；运行后GPIO恢复/保护动作仍未验收，必须新的物理冷启动、现场健康事实和本轮GPIO测量范围确认。work/hakios-health-phone-prep-20261115保存runbook、冻结工具、证据与hash，稳定八项完整性通过。没有手机命令、未改Linux300秒策略/loader、未提交推送；battery/thermal partial、camera missing，SMMU归属恢复阻塞不变。早期软件重启/删除标记连续运行建议已废止。

**HakiOS健康快照与Camera同步门控已实现并目标链接（2026-11-15，未上机）。** 公共health核心按来源保存一致快照/采集开始结束/代次，丢失发布也推进epoch撤销旧资格；设备Camera明确检查BQ+SDM845完整21路、SOC>20、电池<60℃且无OT、SoC<95℃及软件更新期限（BQ10秒/TSENS4秒，两名义周期，不是硬件转换保证）。GPIO/BQ采样前后失效/发布、线程失败/停止撤销；thermal改为构建选择的准确13+8数据，保留thermal=1唯一硬件开关，不新增loader参数。全invalid/部分缺失清除旧最大值；补测确认整字ffffffff原会被当作−0.1℃并发布，已拒绝该哨兵且保留合法负值。Camera在capture/prepare/arm/wait重查，初始拒绝零Camera映射/读写/分配，晚期拒绝仍走原清理；单次USED不重置。最终host：67健康断言＋4万并发读（ASan/UBSan与TSan）、BQ16、thermal54编译/运行命令、Camera1470/1244故障点、battguard23均通过。真实XNU六对象重编译并全链接r2 raw make2（既有symbolset）、judge0/freshness0，最终kernel SHA256 cd8d5aca602cf852f522a1870e549bbaf6c3e77cef20d4350c6c19dc38502f0f；cam=0的fajita-health-linkcheck仅链接验证，不是获准上机profile。r1产物及原始失败保留，Win/WSL稳定kernel/.config/root/system八项哈希不变。work/hakios-health-gate-20261115保存源码/日志/输入哈希与独立产物，专题/设备状态/审查记录同步。仅新增运行期必要条件，硬件新鲜度/恢复、SMMU槽位归属仍未验收；thermal/battery partial、camera missing。未操作手机、未改Linux转场工具/300秒窗口、未提交推送。

**健康准入复核完成：暂停将Linux绕行作为必经步骤，回到HakiOS健康契约（2026-11-15）。** 本轮未操作手机、不修改驱动或300秒窗口。源码/11-08与11-11日志确认HakiOS已有真实BQ电量及TSENS读数；固定DT为13+8=21路SoC传感器，当前27项通用表涵盖实际ID但含多余项/错误功能名，Nura的23区含额外PMIC/电池，不是HakiOS必需节点数。实际C ASan/UBSan复现thermal先30℃后全invalid仍保留30000且reads增加；三次95℃只证明调用mock loader_return。已有23项battguard测试通过：通用guard跳过charger/unknown，BQ专用guard另有<=20%/60℃/3次失败退出，不混淆；BQ异步启动与cam_after延时没有构成同步健康准入，相机physical_authorized仍不检查健康。退出可能隔离WFI而非关机，HakiOS监测不能保护Linux早期启动。历史fastboot SOC/温度查询不支持，本轮没重测；电压不能替代。300秒是软件策略、未找到物理有效期依据，不因此放宽或把旧样本当新样本。当前Linux包及Camera/SMMU写实验均未获新准入；下一项集中代码范围为HakiOS准确映射、失效撤销、来源/采样代次与主动入口同步门控，先以不启动Camera的健康诊断验证，槽位归属/恢复仍独立阻塞。thermal验收收窄partial并由docs-gen同步；work/hakios-health-admission-20261115保存源码/host/DT映射/历史证据，未目标重建/上机/提交推送。

**空bootloader版本的当轮处理已获用户同意并验证（2026-11-15）。** 用户明确选择“接受版本未知，继续准备”。现场入口仅在绑定会话的ram_trial.bootloader_version_policy=ACCEPT_EMPTY_BOOTLOADER_VERSION_AS_UNKNOWN时接受明确返回的空版本，记录UNKNOWN_USER_ACCEPTED，不作版本/硬件验证通过；缺失/重复响应、其他空getvar、健康超窗/身份/解锁/容量/哈希/单次标记仍拒绝。35项全mock测试通过，未运行手机命令；新工具冻结在work/smmu-attended-live-20261115-r2/frozen-tools-v2，实际原包的本地session-v2已prepare，旧冻结工具及boot.img未改。首轮冻结脚本因Git换行提示被当错误而exit1，原日志保留，后续只读关闭autocrlf转换检查通过。当前仅待真实新健康采样与本轮新冷转场确认，不能使用r2过期健康启动；记录version-policy-acceptance.json和version-policy-final.json，无boot/上传/分区写或提交推送。

**r2真实fastboot元数据已观察，RAM启动仍未执行（2026-11-15）。** 用户重新确认在场/物理冷启动并批准单次试验；首个本地时效检查时health-01已297.4秒，未能在300秒窗口内完成启动准入。随后只进行独立的只读fastboot元数据观察（不是有效启动预检）：7命令均exit0，serial与期望匹配、product=sdm845、unlocked=yes、secure=yes、max-download-size=536870912，但version-bootloader明确返回空。现有非空版本要求仍未放宽；需用户决定是否接受版本未知这一首轮试验限制，并真实重采健康。当前不再要求盲目来回重启，先保持fastboot；无boot/内核上传/分区写。work/smmu-attended-live-20261115-r2/fastboot-observations-01/result.json及hold-01.json保存事实，camera missing，未提交推送。

**Nura重新启动后的r2健康重采通过（2026-11-15）。** 使用上次地址`<device-ip>`且严格host-key/model校验，exit0；新boot_id与r1不同、本次采集前后一致，运行6.14.0-rc5-sdm845。UTC16:33:33.016504Z真实采样：SOC77%、电池28.7℃、23区最高35.8℃、直接PMIC IIO31.835℃。证据work/smmu-attended-live-20261115-r2/；旧样本和判停记录保留，新值按实际采样开始计龄，仍受300秒最大转场窗口约束。仅健康采集，未USB查询/重启/boot/分区写；等待本轮重新确认的物理冷转场和试验批准，camera missing，未提交推送。

**本轮RAM启动前因健康超窗停止（2026-11-15）。** 用户已明确报告在场/物理冷启原厂fastboot并批准单次native RAM试验；但本地检查UTC16:27:37时，health-02（16:06:08采样）已1289.1秒，超过300秒短转场上限。未执行fastboot命令或内核上传、无preflight/boot-attempt标记，工具哈希一致；没有修改时间戳/放宽窗口/自动重启。原厂fastboot状态仅用户报告，待新真实健康采样及重新确认冷转场后再核验。work/smmu-attended-live-20261114-r1/hold-01.json保存原确认和判停事实；camera missing，未提交推送。

**当前Nura健康预检通过，等待当轮冷启动与RAM试验确认（2026-11-15）。** 固定SSH身份连接用户当前`<device-ip>`，普通user采集exit0，OnePlus6T/6.14.0-rc5-sdm845，boot_id前后一致。SOC78%、电池26.8℃、23温区完整/最高32.2℃、直接PMIC IIO ADC28.859℃，非37℃默认回退。首样本UTC11-14T16:01:18Z；交接前另采health-02（16:06:08Z）同boot_id，SOC77%、电池26.4℃、最高31.9℃、直接PMIC27.829℃，latest-health.json指向新receipt，旧值/时间保留。证据work/smmu-attended-live-20261114-r1保留开始日期；数据仅PRE_TRANSITION_NURA且有短时窗口，不能当fastboot实时值或续写时间。冻结工具/bundle校验及本地session prepare通过；未USB预检、未重启/boot诊断内核，尚无当轮执行授权。仍需人在现场、物理冷启原厂fastboot及设备/解锁/容量核验，超窗须真实重采。无分区写/提交推送，camera missing，未读真实quirk。

**有人值守RAM试验的软件准备完成（2026-11-14，下一轮进入真机预检，尚无手机执行授权）。** 用户明确选择有人值守/必要时物理冷恢复，允许准备共享初始化及ADC采样写；不再把无人值守零PMIC写作为这次候选的承诺。独立Linux源码整核构建/链接exit0，Stage-A+GCC+受控PMIC三补丁合入新clone；PMIC只允许SID0/base3100/channel6原生采样写、polling、错误latch，不改alarm阈值/使能或注册外设IRQ，禁止37℃/stage假值。恢复23区及电量I2C所需GPI，仍禁Camera/存储/网络/模块入口。新profile21项静态正负检查、PMIC297实际C断言、现场入口30项mock、健康解析6组通过；原样Image的QEMU只观察guest-shutdown，强制MSM console在virt不存在，不冒充fajita验收。真实bundle已由Windows现场入口反向解析验证；boot.img=6467584字节/SHA256 8378571c…d497733，manifest pin a3bedd77…e88dfcb，build ID1676fcdb4d0793224788c834bf5dd91ff6eb63f8。work/smmu-attended-ready-20261114含bundle、冻结现场工具、RUNBOOK/route-review、命令日志/哈希；下一轮先Nura新鲜健康（含直接PMIC IIO而非alarm默认），再用户物理冷启原厂fastboot/设备预检/接收器/当轮特定bundle批准后唯一RAM尝试，失败或超时耗用、不重试。原厂ABL放置/USB/真实退出仍待首次现场兼容性验证，须显式接受native路线，不能冒用XNULoader marker或假造健康。共享SMMU/GDSC/RPMh初始化保留，非只读启动、非原r4单槽/Camera抓图实验。provenance登记窄ADC范围，既有两项全仓失败未掩盖。无手机连接/刷写/切槽，旧产物未覆盖，camera missing，未提交推送。

**共享provider整改第一步：GCC局部门控已实现，PMIC真温度禁写矛盾已确认（2026-11-14）。** tools/linux-smmu-gcc-diag.patch新增默认n、内建依赖及boot-only smmu_ram_diag=1门控，仅fajita/SDM845生效；非法/重复参数和身份/分配错误在MMIO映射前拒绝。克隆时钟表不注册Camera AHB/AXI/XO，跳过两处MMSS/GPU probe写，原静态表/flags不改，其他初始化及GDSC/RPMh并未隔离。27实际C ASan/UBSan场景、真实Kconfig n/y单符号差异与AArch64内建对象编译通过；首轮Kconfig包装语法失败make2保留并在r2修正。未应用到旧基线完整树/profile或生成新完整内核/boot包。PMIC固定源码审计确认get_temp实际需ADC配置/触发写（SID0 3142–3147），alarm/IRQ还另有写；无ADC默认37℃/stage估值不能证明低于95℃，不能用来补齐23区。共享RPMh查询只是初始未知的软件缓存，GDSC原生初始化仍有写，未伪造已上电/成功。work/smmu-provider-guard-20261114保存补丁/host/target-r1,r2/PMIC证据；真实测温需受限写授权及所有权/恢复契约或已证新鲜只读源，当前仍BLOCKED_SAFETY、camera missing，无手机操作/提交推送。

**诊断隔离软件组件已交付，完整安全RAM包受阻（2026-11-14）。** work/smmu-ram-safe-20261114保留独立DT/配置（329节点禁用，52静态检查通过）、最小静态AArch64 PID1（788 JSON/45参数/890实际C场景，ASan/UBSan通过）、精确newc/gzip initramfs、离线CRC帧解析与打包闸门。5组包装/解析测试通过，首轮mode越界异常已修正并保留失败事实。新PID1+旧11-13诊断Image在无磁盘/网络/USB passthrough的QEMU中真实执行，BOARD_ERROR拒绝后虚拟PSCI关机exit0；不代表隔离profile已完整编译或手机健康/USB/退出验收。gate-r1按预期exit3，未生成手机boot.img：GCC Camera AHB/XO critical-clock、MMSS/GPU及GDSC/RPMh早期副作用未隔离；profile禁用pm8998 thermal但PID1要求23类型，当前组合必然健康集合拒绝，未削弱策略掩盖；电量GENI固件模式、真实日志/恢复/ABL放置仍缺证。须先决定是否授权独立诊断源码的共享provider/PMIC观测门控范围，不能仅冷启动后直接测。专项文档已同步，旧诊断/稳定产物未覆盖，无手机操作/提交推送，camera missing、BLOCKED_SAFETY。

**RAM打包/启动安全审查：NO_GO（2026-11-14）。** 历史Nura包离线确认为Android v0/page4096、gzip内核+DTB、Zstd/newc ramdisk，payload SHA1 ID吻合；低地址头字段不当作实际RAM落点，原boot.img也未与boot分区逐字核对。原initramfs会进入udev、fsck/resize、RW根挂载及switch_root，失败可无限等待，不能复用成RAM-only用户态。当前DT还存在独立于Camera模块的内建fixed-regulator路径：前摄TLMM GPIO117/104带boot-on，其他相机供电GPIO也会初始化；所以仅不加载CAMSS/sensor模块不满足“不碰相机”。UFS/PHY/SCSI内建、块写入口未隔离；95℃/20%策略、日志回收、watchdog/实际退出仍未形成验证闭环。xnuloader只接受Mach-O，HKUB不是Linux cpio，不能沿用xl run或把ram-only marker/XNU保护参数当Linux沙箱。完整审查与缺失条件见docs/fajita-camera-bringup.md、work/smmu-ram-boot-review-20261113（开始13日、收尾14日）；仅评估与文档归档，无新boot包/DT修改/手机操作。后续需单独授权诊断DT/配置隔离与最小RAM PID1，再复审，不能仅补头或冷启动后直接运行。camera missing，BLOCKED_SAFETY，未提交推送。

**独立A级诊断Linux镜像已构建（2026-11-13，未启动手机）。** 完整vmlinux/Image、fajita DTB及935个匹配模块已完成构建和离线验收；release=6.14.0-rc5-sdm845-smmu-a-20261113，新build ID=ea3119d2e0959654c3123d854f38023ae8ed1cb5。Image.gz SHA256=f0c5a615…e637874，产物work/smmu-diag-kernel-20261113/artifacts-r1含Image/Image.gz/Image.gz-dtb/DTB/vmlinux/模块包/配置/清单。初次最终链接因Clang21将SMB宽字符循环优化为不存在的wcslen而退出2；保留原件并复现，只对smb2pdu.o加-fno-builtin-wcslen，未改源码/关功能，增量完整重链退出0。模块仅在新隔离目录未压缩staging并真实depmod，935个vermagic均匹配；配置比已验证LLVM profile只改独立release两项。已验内嵌配置、ARM64头、GNU ID、A级符号/启动参数记录/默认flag0、DTB与Nura基线逐字一致及导出hash。不是Android boot.img，未复用Nura ramdisk、未提供定制启动用户态，保留原驱动配置并未证明排除Camera初始化；不得直接作为安全上机命令。无上传/启动/分区写/系统模块安装，未读真实quirk、未提交推送；camera missing、硬件BLOCKED_SAFETY。

**A级Linux软件状态导出已实现（2026-11-13，未部署/未读真机quirk）。** 主仓交付tools/linux-smmu-sw-state-a.patch及实际C主机测试工具；固定Linux commit a4a685e2…的7文件补丁新增默认关闭、boot-only arm_smmu.sw_state=1、fajita Apps门控的root只读info。正常probe完成后一次性冻结quirk/条件CB/静态能力，open只复制约2KiB文本，无动态表或MMIO/PM；false时CB=null，权限只在open检查，最多4独立open快照，remove/晚release安全清理。34实际C ASan/UBSan模型场景、CONFIG-off空桩/JSON/集成检查通过；完整Git树真实Linux头文件+Kbuild n/y两档均组件编译、内建归档、AArch64可重定位链接通过，仅开关一项相异，LLVM相对原Nura配置差异已存。对象检查证实early setup/ro_after_init，无运行期参数或硬件/PM外部调用；独立静态复核无确认缺陷。非vmlinux/整机镜像、未KUnit/KCSAN/phone。一次Git获取完整88032文件树且fsck通过，解决完整源码树缺口；同时发现旧raw Kconfig截断，保留原件并以Git版本纠正，其他4基线输入一致。work/smmu-sw-state-a-20261113保存补丁/源码/日志/对象/哈希和原失败；稳定HakiOS产物不替换，B级未实现，真实SMMU所有权/恢复仍BLOCKED_SAFETY，camera missing，未提交推送。

**只读软件状态导出方案已完成（2026-11-13，未实现/编译/上机）。** 固定Linux commit a4a685e2…补审私有结构、IOMMU core与debugfs生命周期。确认stream_map_mutex不覆盖attach更新，CB位图另走atomic分配，不能直接持一把锁打印全表。推荐内建独立、默认关闭的诊断：A级只复制probe后固定的quirk/能力；B级完整覆盖native软件写者、回滚和释放后，维护值类型镜像与在途计数/generation，open只取一次CPU快照，read/seek/release不追随live指针。只读0400接口、root capability、无write/ioctl/mmap/PM/MMIO，未知/繁忙/容量不足不得伪装完整；debugfs移除要等活跃open/read，release不得碰inode私有数据。方案给出writer覆盖、生命周期、错误语义及实际代码并发/无额外硬件调用测试门槛；这些测试本轮未执行。独立Linux诊断内核正常boot仍有硬件初始化，部署/RAM链/新buildID与冷启动授权须另核。详细设计放现有docs/fajita-camera-bringup.md，证据work/smmu-sw-export-design-20261113；本轮无手机操作/驱动补丁、camera missing，硬件仍BLOCKED_SAFETY，未提交推送。

**Nura当前运行内核身份联系已补齐（2026-11-13）。** 用户确认SSH可连后，普通user密钥/严格主机校验完成一次只读采集，exit0、boot_id前后一致。当前/sys/kernel/notes的GNU build ID为64dce034f4ea57b0728eecaeac143b5e26438fba，完整84字节notes在公开APK内核Image中唯一匹配；实时配置SHA256=0b341133…907ee4f与包内嵌配置及固定配方一致，安装包C:Q1/版本/构建记录和banner均匹配。已核验本地待比对内核哈希，7项notes解析用例通过，证据work/nura-runtime-link-20261113。此项补齐运行构建身份到分发包的联系，不是运行内存逐字校验/可复现构建；完整源码大归档、dirty diff和签名验签仍未完成。无root/MMIO/Camera/重绑/新内核，slot9/quirk/CB状态与安全恢复仍未知；camera missing、写实验BLOCKED_SAFETY，未提交推送。

**Nura内核来源基线已定位（2026-11-12，当前运行身份闭环仍待补）。** 固定pmaports包目录提交17a3e6f15cede05523f450cb346bd73f0b1af4d8的APKBUILD确认6.14.0_rc5-r2，Linux tag sdm845-6.14-rc5-r2解析到a4a685e21b3a97d5b2ee39ac612929c1a868fd20。包层仅一个LG UART补丁（不改fajita/SMMU），配置/补丁SHA512一致，patch check通过；Linux fork既有改动包含在commit树，不能用上游内核加这一个补丁代替。公开APK控制区与手机installed C:Q1一致、负载datahash通过；包内核与历史work/nura-boot/boot.img内核逐字相同，fajita DTB也相同；内核嵌入配置与配方配置逐字相同。实际abuild3.15源码说明dirty默认来自APKBUILD目录状态，具体dirty diff仍未恢复。完整源码大归档两种下载器均中断且服务器不支持续传，未通过完整归档SHA512；固定commit关键源码已独立下载核对。当前SSH读取运行build ID连接超时255，未远端执行，不冒充已证明当前运行二进制或可复现构建。已解释preserved0是IORT RMR计数而非固件全空；QCOM_DEBUG含硬件诊断写入，不是只读状态导出开关。证据work/nura-kernel-provenance-20261112；无生产改动/新内核/手机寄存器操作，SMMU仍BLOCKED_SAFETY、camera missing，未提交推送。

**Nura root目录取证完成（2026-11-12，仍BLOCKED_SAFETY）。** 用户授权后，独立控制台安全认证、user密钥登录再su，日志实见UID0。仅列debugfs目录元数据，四个候选SMMU目录明确不存在；不是先前的权限不足，但不声明所有可能接口都不存在。本轮boot_id不同于前次Nura采集，root前后和补充user元数据采集同boot_id；当前仍6.14.0-rc5-sdm845、QCOM_DEBUG关闭、Apps76槽/45CB、Camera group12/Wi-Fi group10。SOC100%，23温区最高41.4℃。未取到quirk值/slot9租约/CB bitmap，没有读未知debugfs文件、MMIO、Camera、重绑/复位或分区写命令。root访问障碍已解除，驱动安全导出/准确运行源码与硬件所有权/恢复契约仍缺；不启用写实验、不改部署Linux。成功证据su-attempt-20261112-220452、前次失败/等待终止及总记录在work/smmu-nura-root-20261112；生产源码未变、camera missing，未提交推送。

**当前Nura只读取证（2026-11-12，写实验仍BLOCKED_SAFETY）。** 用户提供`<device-ip>`后，严格核验既有SSH主机密钥，3次只读采集boot_id一致。确认OnePlus6T、6.14.0-rc5-sdm845、postmarketOS25.06；首个健康样本SOC100%/电池23.4℃/最高温区29℃。已有dmesg本次Apps SMMU76槽/45CB，CAMSS当前group12/DMA、Wi-Fi group10/DMA，group11是video-codec；当前DT仍CAMSS四组SID/mask、Wi-Fi40/1。ARM_SMMU_QCOM=y，但QCOM_DEBUG关闭，disable_bypass=Y不等于bypass_quirk。未取得slot9/CB分配/quirk值；debugfs普通用户受限，doas非交互列目录要求认证，原始失败保留，不改权限/调试开关。已核对包6.14.0_rc5-r2及dirty构建记录，不冒充唯一运行内核源commit。无SMMU寄存器访问、Camera调用或写分区/驱动重绑；当前Nura已运行不等于物理断电过程已确认。源码和安全门槛不变，证据work/smmu-nura-readonly-20261112；camera missing，未提交推送。

**最小SMMU实验准入复核（2026-11-12，仍受阻/BLOCKED_SAFETY）。** 复用上轮journal修复与已测hash，仅补查归属/恢复缺口。历史logs/144235-run.log:667确认Apps SMMU IDR0=4c017e4c/IDR1=5000002d，即76槽/45CB；logs/151229-run.log:3300-3303曾用槽9映射Wi-Fi SID40/CB44，槽9不是Camera专属。DT SID/TBU范围和Linux软件allocator不能证明跨boot所有权，当前租约/固件保留/冷启动与异常恢复仍缺。单次BYPASS+ff探测无需编程CB，但原值200ff→写100ff→读200ff不能区分转换与忽略，不得当正向证明。新增纯离线snapshot检查器和24项测试、Python编译均通过；三份历史快照分会话保存，始终write_authorized=false。独立cam_smmu只读入口仅设计、未实现或链接，不代用cam=2；无生产C/配置/启动参数修改、无手机操作/新内核/QEMU。替代方向为用户冷启动后现有Nura的已有只读状态/准确内核源码，不重跑probe/写寄存器。证据work/smmu-admission-20261112及docs/fajita-camera-bringup.md；camera仍missing，未提交推送。

**SMMU专项软件收敛，硬件受阻（BLOCKED_SAFETY，2026-11-12）。** 暂停Camera全链路。先审计r4调用链/原始live.10及Linux v6.14、与本地内容一致的v7.1-rc1实现；确认restore=-9发生于重复FAULT20000，尚未恢复原快照200ff，不能解释成原值恢复已失败。已修复S2CR/SMR/CB写入尝试journal：只恢复本轮尝试过的资源，未发布SMR时先确认旧invalid快照，原值严格写回/读回；未编程CB不再触碰。primary=-5保持，不放宽字段比较、不移植quirk、不改映射/电源/CCI/CSI/VFE。相同r4忽略写模型旧回归退出1、新回归退出0；新模型仍bind=-5，只有restore从-9变0，不能当硬件恢复验收。ASan/UBSan下386项CAMSS、1457项provider（1244访问故障点）、25项SMMU专项通过，生产AArch64对象编译通过；无新内核链接/QEMU/手机操作。invalid SMR与disabled CB不证明所有权，r4后冷启动、固件quirk、在途事务及无人干预恢复路径仍未证明，禁止写入实验。下一唯一假设是经确证空闲且归属明确的单槽BYPASS+ff是否被转FAULT；cam_smmu入口尚不存在，设计不是可执行runbook。完整八节报告见docs/fajita-camera-bringup.md，证据work/smmu-convergence-20261112；camera仍missing，不提交/推送，稳定产物未替换。

**最新真机结果：第四轮r4无帧，但已取得真实首错（2026-11-12）。** 用户新确认冷启动/原厂fastboot/电量≥20%/温度正常后，核验sdm845/解锁/槽b/4299mV；单次禁写loader boot、两次idle核验、system RAM上传2365MiB/76秒，仅一次120秒run。`logs/003845-run.log`结果hung 1310720 0/退出2；live.10:3411-3420记录ARM phase6、primary=-5、restore=-9：Apps SMMU基址0x15000000、S2CR9偏移0xc24（物理0x15000c24），bind与restore均期望0x20000、有效读回0x200ff、mask=ffffffff。槽9–14旧SMR均0/旧S2CR均200ff；选context7不代表已编程。冻结源码表明本轮在首个S2CR读回检查即失败，未到TLB同步/stream-on；两值TYPE均FAULT，只差CBNDX低字节，不能仅凭此区分固件忽略写入与字段归一化，也未验证任何放宽读回的修复。最终8999行明确MEDIA QUIESCENCE UNCONFIRMED、camera0x59、禁止返回loader。已提示物理关机，**本轮运行后关机尚未确认**；无重跑/软件重启/分区写入。31份日志、实际379字符参数及真实载荷哈希保存在`work/imx371-r4-phone-20261112/run-01/`；最高已记录芯片41.4℃、SOC100%、电池30.5–30.9℃，无kernel panic标记但不是安全返回。稳定产物/工具哈希未变；本地主机监视器v1语法失败及v2补救已留原始证据，不能声称全程在线监视。camera仍missing，本轮未改驱动/构建/提交/推送。

**r4上机前准备记录（2026-11-12，历史快照；实测见上）。** `work/imx371-r4-phone-20261112/`已保存环境文件、8项输入哈希、工具哈希、本地预检脚本、仅本地使用的载荷和逐步检查表。运行范围保持r3同参数：120秒、cam_after=20、相机隔离、ddr/gpu/cpufreq/touchscreen/ufs关闭，95℃/20%保护；只选择r4新内核。8项哈希/载荷内核及root核对通过，环境8个错误变体被拒绝，保存的RAM-only策略115项主机断言通过；按既有loader前缀估算379/607字符，不能代替实际参数核验。未查询USB或执行手机命令，当前设备/健康/新idle均未核实；下一轮仍需新的物理冷启动、原厂fastboot、电量/温度和相机主动操作确认，不能复用上轮关机确认。详见该目录`runbook.md`和`preflight.json`；不自动boot/run/重试/重启，不上传本地预检载荷，camera仍missing。

**r4诊断构建阶段记录（2026-11-12，当时未上机；后续实测见上）。** 保留原bind错误，并独立记录bind/restore首个read/write/readback/sync/quiescence失败的操作、offset、mask、expected/observed及有效性；打印context/CB/GR1与原SMR/S2CR。没有改变寄存器值、时限、映射范围或隔离，最终清理失败仍-9；两种host模型可区分primary=-5/-6但均restore=-9/state0x59。CAMSS380/provider1457（1244访问故障点）/协议3154/预检分发93/停止门控108/GIC49项通过；同305项旧回归的r3/r4 MMIO/读回/延迟160887事件摘要一致。独立新内核`work/imx371-capture-20261111-r4/hakios-kernel-camera` SHA256 `49efc5b5e4e667ad5824bbe5d2b1730523aa4ff276fba405e8c366145b337613`，已重新编译链接；raw make退出2，仅既有symbolset/check_all_exports失败，judge通过。两次QEMU实用该哈希内核，错机型拒绝及cam=0不启动均到hello/返回，均有预期hello退出initproc panic，不是完整Darwin无panic验收。Windows/WSL稳定内核/.config/root/system哈希未变，默认生成选择已恢复；证据见该目录`evidence.md`/`validation.json`及`work/imx371-diagnostics-r4-20261111/`。本任务未操作手机/改loader/提交/推送，硬件首错和出帧仍待实测，camera仍missing。provenance全仓检查退出1，mkdatavol.py/sparse-split.py两项既有文本问题已核对HEAD，未扩大白名单；不将其与本轮通过的局部验证混为全绿。

**历史第三轮r3：无帧，定位到ARM阶段失败及资源隔离停机。** 用户重新明确物理冷启动、电量≥20%、温度正常后，原厂fastboot核验sdm845/解锁/槽b/4292mV；一次RAM-only boot确认ram-only=1/result=idle，仅运行一次120秒r3内核。`logs/231831-run.log`结果为hung 1310720 0（run退出2），live.5:3413记录`phase=6 primary=-9 cleanup stop=0 reset=0 dma=0 cci=0 restore=-9`；最终日志8991行明确`MEDIA QUIESCENCE UNCONFIRMED ... camera=0x59 ... no loader return; physical cold power-off required`。没有RAW导出，camera保持missing，**用户随后已确认本轮运行后的物理关机**；无软件重启或重跑。

**诊断边界：** 冻结源码phase6为ARM；按控制流推断，之前的prepare/CCI/传感器ID校验和配置/分配路径已返回成功，但没有独立ID原始值日志，更不代表出帧。ARM primary=-9及dma=0进一步指向SMMU绑定失败后的回滚失败；具体首个寄存器与原始bind错误仍【待核】，该分支会用清理错误覆盖原bind错误。最终隔离原因本轮已可见；0x59表示保留baseline/context/cleanup/buffer，不是完整恢复。31份主/live日志未见kernel panic标记，最高已记录芯片41.4℃、SOC100%、电池31.2–31.5℃，不代表挂起后的状态或保护触发验收。证据、完整参数379字符、实际载荷和前后哈希：`work/imx371-r3-phone-20261111/`。稳定内核/.config/root/system均未变，未修改驱动、构建新内核、写分区、提交或推送。

**关机后本地排查（2026-11-11）：** 用户确认物理关机后，冻结实际C代码在WSL独立目录通过CAMSS305项/provider1457项（原1455+2个新模型），未改生产驱动或启动手机。公开Linux v6.14记录某些高通固件忽略S2CR FAULT写入；该模型与持续TLB-sync超时模型均复现r3的phase6/primary=-9/restore=-9/state0x59，说明不能凭现有报告唯一确定硬件根因。已确认`physical_arm()`回滚失败覆盖原bind错误，SMMU层也未保留失败寄存器读回；具体真机首错仍【待核】，不盲目放宽读回或隔离。历史本机Apps-SMMU空闲槽0x200ff支持候选值但不替代本轮实测。证据`work/imx371-smmu-investigation-20261111/`；无需再次物理操作，camera仍missing。

**历史与候选来源：** 首轮`logs/092938-run.log`在TITAN供电失败后返回；第二轮`logs/101307-run.log`以清理失败-9挂起，用户已确认该轮物理关机。r3内核`work/imx371-capture-20261111-r3/hakios-kernel-camera` SHA256 `191cedef7d2474567559f78f3bddde411c7f8cae264111a1882b3ce3ba175220`，既有3154事务/1455provider主机回归及QEMU错机型拒绝/hello返回不能代替相机成功。本轮较早的预检曾因健康确认不足停止（`work/imx371-r3-phone-precheck-20261111/`），随后用户补齐本轮确认才执行上述唯一测试；上电入口没有有效健康样本同步门控的限制仍未改变。system清单差异已查明为WSL/Windows既存文件不同，Windows648b5967…101f5c与先前真机一致。任何新实机轮次仍需独立物理冷启动与授权。

**历史只读预检结果**：`logs/230617-run.log`联合90秒RAM-only会话中，cam=1完整读取11个CAMCC寄存器与18个GPIO，出现`snapshot complete (read-only)`；没有供电/I2C/DMA/ID读取/出帧，整项仍missing。证据见`work/three-preflight-20261110/evidence.md`；后文未操作手机的表述为首版开发时的历史记录。

- **当前状态：进行中，不代表相机可用。** 已有摄像头 CCI/ISP/用户态实现面向 Redwood，不能直接给 fajita 开 `cam=2..5`。
- 直接解析 `work/fajita-running.dtb`（6.14）和 `work/fajita.dtb`（7.1_rc1-r4）：两者均描述 IMX371（CCI0:0x10）与 IMX376K（CCI1:0x10）；**新包 DT 另含 IMX519 主摄（CCI0:0x1a、三 trio C-PHY）**。旧运行树缺主摄不代表硬件缺失。证据：`work/camera-dt-evidence.py` / `.json`。
- IMX376K 的 `vana-supply` 指向 GPIO79/1.05 V，`vcore-supply` 指向 GPIO78/2.8 V，与 pinctrl 的模拟/数字命名矛盾；两份 DT 都如此。只记录，未猜测交换或上电。传感器寄存器表、供电时序和 LC898217XC 对焦仍待核实。
- common camera 入口在任何分配/线程/硬件动作前拦截 SDM845，未编译专用后端也拒绝误走 Redwood。设备层新增 `drivers/camera/hakios.camera_sdm845.c`；仅 `cam=1` 且 Kryo385+fajita framebuffer 同时匹配时，延时 0–120 秒读取 11 个 CAMCC / 18 个 GPIO 配置状态。没有任何硬件写入、CCI/I2C/ISP/SMMU 访问、DMA、设备节点或假帧。
- 默认摄像头关闭；实验片段 `devices/fajita/configs/fajita-camera.config` 显式开启 `CAMERA` / `CAMERA_SDM845`。`device.conf` camera 保持 `missing`（未经真机验证）。
- 70 项 ASan/UBSan 主机测试通过（24 后端 + 23×2 公共入口），模拟 MMIO 用只读页，覆盖全部 GPIO tile/offset、门控、边界、映射/线程失败与全 1 读数。49 common 文件、设备仓和364参数检查通过，生成文档已更新。
- WSL 独立内核编译/链接通过，原始 make 返回2仅为既有 kext symbol-set 检查失败；两摄像头入口符号均在产物中。最终文件：`work/camera-preflight-20261110/hakios-kernel-camera-preflight`，SHA256 `1c96f274b93ead4da7f33f79fdcf371cc22b1df70526ccc9d742e1de1df420bb`；同目录包含构建日志/配置/哈希。稳定内核、默认 `.config`、root/system APFS 哈希不变，生成的驱动选择已恢复默认。
- **本轮未操作手机，未修改 loader 安全策略。** 尚未读取 sensor ID、RAW 捕获或相机 App 验证。后续真机预检须用户重新确认冷启动/电量/温度，并单独核查 RAM-only loader 参数组合；不可直接把实验片段当即用启动命令。
- 详细实现、安全边界和证据索引：`hakios-xnu-kernel/docs/fajita-camera-bringup.md`。

### 4.14 待办技术深度剖析：阶段 5 Metal 原生硬件加速栈与 DPU 原生显示接口

- **已验证路径**：历史 GLES 轮达到约 50 FPS；随后 `223453` 轮 WindowServer 已走 A630 Metal。命令模式显示沿用 boot framebuffer，生产配置与 GPU #4–#6 的进度见阶段 5 清单。
- **初期实施计划（历史）**：
  1. **A630 AIR（Apple Intermediate Representation）着色器翻译引擎**：
     - 基于 Mesa `freedreno_devices.py` 与 freedreno 编译器架构，在 `hakios-metal` 项目中建立 Adreno 630 的 SQE 指令发射表。
     - 开发着色器编译前端：将 Apple Metal 着色器字节码（LLVM bitcode / Metallib）实时降解翻译为 Adreno 630 的本地 GPU 机器码。
  2. **SDM845 DPU 原生显示时序与垂直同步（VSync）**：
     - 调研 SDM845 DPU（`0xae01000`）与 DSI0 控制器（`0xae94000`）的硬件寄存器状态。
     - 接管 `fb_beam`（电子束扫描线探测器）与 `fb_measure`（VSync 周期测量），评估由当前 CPU 写入单块 boot framebuffer 的路径改为高通 DPU CTL/Ping-Pong 完成事件驱动。2026-11-09 源码核实：原计划所称“双缓冲乒乓翻页”不符合当前实现；先只读诊断，不在根因未明时接管显示时序。

- **2026-11-08 调研结论（未改代码、未上机）**：
  - **面板是 DSI 命令模式**：fajita 面板 `samsung,s6e3fc2x01`（`work/fajita-running.dtb`），sdm845-mainline 6.12 驱动 `panel-samsung-s6e3fc2x01.c` 不设 `MIPI_DSI_MODE_VIDEO`，并调用 `set_tear_on(VBLANK)`；时序 1080+124 × 2340+54，60 Hz。命令模式下 INTF 的时序引擎不运行，现有 `fb_beam`/`fb_measure` 读 `INTF_LINE_COUNT`/`INTF_FRAME_COUNT` 会报「timing engine is off」并退回节拍模式。
  - **地址（Linux v6.6 `dpu_4_0_sdm845.h`，基址相对 DT `mdp` 0xae01000；sc7280 的 INTF_1 0xae36000 = 0xae01000+0x35000 印证此约定）**：INTF_1（DSI0）`0xae6b800`；PINGPONG_0 `0xae71000`（`PINGPONG_SDM845_TE2_MASK`）。行位置要从 pingpong tear check 读：`PP_VSYNC_INIT_VAL` 0x010、`PP_INT_COUNT_VAL` 0x014（低 16 位读指针行、高 16 位帧计数）、`PP_SYNC_CONFIG_HEIGHT` 0x008、`PP_LINE_COUNT` 0x02C（`dpu_hw_pingpong.c`）。需要给 `MiniIOMobileFramebuffer.cpp` 加命令模式读法，只读。哪个 pingpong 接 INTF_1 待上机读 CTL 确认。
  - **A630 是 Mesa 的 a6xx gen1，不是 A635 的 gen4**：`freedreno_devices.py` `GPUId(630)`：`[a6xx_base, a6xx_gen1]`，`num_ccu=2`、`num_vsc_pipes=32`、`fibers_per_sp=128*16`、`instr_cache_size=64`、`reg_size_vec4=96`、无 `has_lpac`，magic 寄存器 13 项全部不同（如 `TPL1_DBG_ECO_CNTL 0x00108000`、`UCHE_UNKNOWN_0E12 0x10000001`）。hakios-metal 的 `a6xx.hpp` 是单芯片 constexpr，`compiler.cpp`、`texture.cpp`、`c_api.cpp`、`compute.cpp`（gen4 的 HLSQ 副本）、`command.cpp` 都直接用 A635 值，需要改成按芯片选表并补 gen1 路径。
  - **前置缺件**：`tools/ca-metallib.py` 需要较新 CoreAnimation 的 `default.metallib`（只能从 Mac 获取，由用户自备）；本机和 WSL 都没有 `~/ca-share`。没有它，WindowServer 无法走 Metal。

#### 2026-11-09：黑横带 / 斜切首轮诊断（进行中）

- 用户反馈：Metal 约60 FPS、壁纸正常，快速左右滑动出现横贯黑带与平行四边形斜切。不能直接定性为 TE 或 Shader 问题。
- Linux v6.6 对照：`PP_SYNC_CONFIG_VSYNC` bit19 是 counter enable、bit20 才是 external TE；PP `+0x014` 高/低16位分别为 RD frame/line，`+0x02c` 低16位为 WR line；RD_PTR_IRQ/WRCOUNT 是配置。LM0/1/2/5→PP0/1/2/3；不默认 PP0 活跃。PP_DONE、RDPTR、CTL_START 锁存 IRQ 不是事件次数。
- 新增默认关闭的 `fb_pp_diag=1`（只在SDM845图形运行中启用），以及 `fb_pp_start=60 fb_pp_secs=300 fb_pp_every=60`。正常 show() 的复制前后只读四个PP与CTL/IRQ，打印路由/TE配置；记录每层enqueue/wait/copy/end的drawn/submitted/completed/faults/ready。`gpu_log=1` 增加实际submit的sid/fence/flags关联。没有TE/IRQ/CTL寄存器写入，没有改显示延时、Shader或GPU超时策略。
- 源码发现需验证的第二条链：deferred Metal commit 可能先发scheduled通知，后才实际提交；`drawn`变化也可能来自GPU读引用，必须用时间线核实，不能直接说覆盖。旧日志无明确GPU超时/恢复报错，但不足以排除错等旧fence。
- 独立诊断内核：`hakios-xnu-kernel/hakios-kernel-ppdiag-20261109-r2`，SHA256 `95787b2ad4921014e45a0ecd42d7c0088c836ef59b9d5dc867cff34022e65bbd`。构建成功链接；原始make退出2，仅已知kext symbol-set检查失败，工程judge通过。构建日志/备份：WSL `~/hakios-display-diag-backup.aJiia0Nf/`（首轮原始源备份在 `...ICXhx3bb/`）。7项解析测试及boot-args回归通过。
- 稳定内核、loader、Metal root/system原件未替换；哈希清单 `work/display-diag-stable-20261109.sha256`。用户随后授权制作RAM-only loader：`LOADER_RAM_ONLY=1`条件编译移除所有Block I/O写/flush调用，保留USB日志，不开放UFS/native共享区域；危险存储/root/remoteproc参数与命令行截断均拒绝。构建/25参数+10写操作+读/日志路径测试通过，11种xl模拟设备门控通过。新镜像 `work/loader-ramonly-20261109/fajita-ramonly.img`（SHA256 `afca9d4e…c9dfb26e`）；普通分支语法检查也通过，正常loader原件未覆盖。
- 用户确认冷启动到fastboot、电量≥20%、机身正常后，只读验证unlocked=yes、槽b、电压4290mV。单次fastboot boot后实测product=xnuloader、ram-only=1、version=0.5。稳定Metal system镜像上传RAM（2367MB/76s）；用独立诊断内核与root-metalca启动240秒采集，参数保持最近225731渲染配置，另加ufs=0及fb_pp_diag=1/start=60/secs=170/every=60，thermal_stop=95、battery_stop=20，日志每10秒保留副本。**已正常返回loader**：`logs/215449-run.log`（另存21份live副本）。诊断窗口3310帧、timeout_layers=0、changed_layers=3151、pending_layers=525；后两者是layer观测次数，不等价于GPU写覆盖/撕裂次数。例swap921：queued/wait.drawn=1119，copy.drawn=1121而completed=1120，end均为1121；显示等待后至复制前引用fence发生变化。PP0的RD line采样在4–2300变化，其余PP均0；所有采样RD frame高16位=0、WR line=0，不能据此称Frame Done。MDP IRQ enable两组均0、sticky状态0x101100/0x200。所见faults=0、无500ms超时或panic记录，最高记录温度69.4℃、SOC100%。
- **TE确认仍未完成**：首轮config/route只打印一次，未保留到最终IOLog环形缓冲；21份live副本都没有fbdiag，说明此路径实时读取不能保存这部分IOLog。已仅修正日志保留：每300帧和窗口结束重读/打印配置（不写TE寄存器、不改调度），构建 `hakios-kernel-ppdiag-20261109-r3`，SHA256 `d253ffc9b304b30f25109132ef7110c2c341acf0f3886bd55b0d0dc24129f46b`，构建日志WSL `~/hakios-display-diag-backup.MOH5Jqni/build.log`。用户再次确认冷启动后已完成180秒补采，未在同一loader会话直接跑第二次。
- **第二轮TE配置核实完成**：`logs/221106-run.log` 正常返回。10次完整PP0配置一致：tear=0、sync=0x80088（counter bit19=1、external TE bit20=0）、autorefresh=0x80000001（enabled、配置frame_count=1）、height=0x955、init=0、threshold=0x50004、start=0x13、rd_irq_cfg=0x925、wr_count_cfg=0。CTL0 TOP=0x20020（command、INTF1/DSI0），仅LM0有源路由layer=0x1000005；结合PP0 RD line在8–2389变化和其他PP读数0，确认本轮活动通路CTL0→LM0→PP0→DSI0。证据在日志26566–26595行。**活动PP0没有启用外部TE/Tearcheck同步，硬件autorefresh开启；不是HakiOS每16.67ms执行CTL_START。** 这不证明面板没有TE电气输出，也不等价于完整症状根因。
- 第二轮窗口3087帧，timeout_layers=0、changed_layers=2892、pending_layers=435；faults采样0，日志未见panic/GPU恢复，最高记录67.4℃、SOC100%。未启用gpu_log，因此不能单凭drawn变化判为写覆盖。两轮都未修改TE/显示延时/Shader；没有做最小修复或连续五分钟目视验收。稳定5个镜像文件最终SHA256全部一致；手机已返回loader，不自动重启或再次运行。
- 详细字段、限制、Linux来源及验收步骤：`hakios-xnu-kernel/docs/fajita-display-diag.md`。日志工具 `tools/fajita-display-diag.py` 不把缺日志或sticky IRQ当成功。不覆盖所有settle/客户端CPU写路径；证据不足继续诊断。
- 根因确认、最小修复、连续左右滑动300秒无黑带/撕裂/斜切且近60 FPS：**待办**。

#### T01–T05：Autorefresh / Buffer Ownership（2026-11-09）

- 本轮边界：只读诊断，不写TE/Autorefresh/CTL/IRQ寄存器，不改Shader、GPU Recovery或显示节拍；T04/T05先设计不执行。详见 `hakios-xnu-kernel/docs/fajita-tearing-t01-t05.md`。
- T01 **进行中**：新增不复用的surface object_id、按GPU submission去重的reference/declared-write generation、确切wait target fence、CPU每个helper行区间begin/end，以及settle/清黑/CPU seed事件。generation是声明/观测，不是像素版本或写排他lease；不把READ引用当数据覆盖。
- T02 **进行中**：核对用户指定2021-01-09 LKML补丁与Linux v6.6；历史prepare_commit先断开TE、禁用autorefresh、等待WR指针空闲，再重连TE，不能直接照搬超时/寄存器流程。新采样核对DSI 6G 4字节寄存器偏移，major=3/minor=0x20020001才读MDP_BUSY与IRQ状态；只输出采样转换区间，精确Frame Done时间仍未知。
- T03 **进行中**：新增默认64MiB、不覆盖旧记录的二进制RAM时间线（fb_timeline=1，沿用PP诊断窗口），每条128字节、sequence最后发布。记录GPU进度、PP/DSI状态、VIG0 SRC0_ADDR与CPU framebuffer PA；程序地址数值相等不自动证明地址转换恒等。通过独立RAM-only loader的oem displaytrace导出，丢失/未提交slot明确报错。
- T04 **待办**：已写设计草案；须先确认source lease、DPU地址位宽/IOMMU/cache属性与传输完成判据，再实施独立A/B缓冲实验。当前没有切换scanout地址。
- T05 **待办**：已写接管原则，不能直接开TE bit20；当前WR line为0不能单独作为idle证据。
- 本地验证：两处编译问题（私有头文件路径、C++ goto跨初始化）已修正；最终内核链接成功，只有既有kext symbol-set检查失败。内核 `hakios-kernel-timeline-20261109-r2` SHA256 `da595d4db4bfd7e91b6464d475f31e680452ea832f44074550615e1cfcd63423`，WSL日志 `~/hakios-timeline-backup.b7KADs9g/build.log`。新RAM-only loader镜像 `work/loader-timeline-20261109/fajita-ramonly.img` SHA256 `837dc5ebf6a6e27b1ade46dd0b9633fb6466640d54bfc67c1ffe54358a2b2496`。未覆盖任何稳定镜像。
- 解码器12项测试、实际appender的4线程/40000记录并发测试、满容量/冻结/越界canary/传输边界测试、RAM-only禁写测试和11项xl模拟设备门控，以及361个boot-args的目录校验及回归均通过。
- 用户随后确认冷启动、电量/温度正常，并选择用另一设备拍摄物理屏幕（视频随后已收到，见下方结果）。只读确认原厂fastboot、unlocked=yes、电压4304mV后，单次fastboot boot新时间线loader；实测product=xnuloader、ram-only=1、display-trace=1，稳定system镜像上传RAM（2367MB/77s）。本轮240秒T01–T03采集参数：fb_pp_start=60、fb_pp_secs=170、fb_pp_every=600、fb_timeline=1、fb_trace_mb=64、fb_trace_us=1000，其他渲染参数保持上一轮。**已正常返回，实测数据完整导出**：`logs/235410-run.log`、`logs/235410-displaytrace.bin`（64MiB，SHA256 `a4cc9b62c81be198953179fc91c91c04223d1c6aeb0de947b3ed4936d7b8a235`）；337380条记录全部提交、0 dropped、0未提交slot，12723段copy全部配对。完整CSV/JSON和人读证据在 `logs/235410-timeline/`。RAM-only主机脚本遇无响应或hung不再自动重启，保留现场。
- **2026-11-10 T01实测**：4234个正常swap中，2373个至少一个helper复制时声明write generation不同于实际等待fence对应代际；525个至少一个helper复制前write_fence未完成；1049个至少一个复制区间内有新声明写提交。逐helper口径分别为7093、1549、3122，不能当损坏帧数。显示路径watched对象为SID/object_id 1/1与2/2，GPU_REF flags均2或3（含WRITE），并非只读引用前进。代表swap249：等待447/gen123成功后，449/gen124提交；CPU三个行区间均在449未完成时复制，复制结束后仍观察到completed448，之后才观察到449。**等待代际与复制代际的同步契约缺口已实测证实**；实际像素损坏数量与视觉贡献仍需对照。
- **T02/T03实测**：DSI major3/minor0x20020001，147441条硬件采样中127585条STATUS0=0x5（MDP busy），而WR line active predicate始终为false；当前tearcheck关闭状态下不能用WR=0断言idle。PP_DONE锁存位全为1，不计完成次数。CPU PA、VIG0 SRC0_ADDR均0x9d400000，双方stride均4320；12184/12723段CPU复制期间有DSI busy且地址数值相等的采样。源地址转换恒等尚未单独核实，busy也不等同逐拍内存读取；最大硬件采样间隙78.238ms，不能提供精确Frame Done时间。
- 本轮faults有效快照189831条均0，日志未见panic/GPU Hang或恢复，最高记录70.7℃、SOC100%。显示统计10–54FPS包含静止/操作混合，属于重诊断，不作近60FPS性能验收。
- 用户已提供物理录像 `<local-downloads>/2026-11-09_235808_860.mp4`，隔离副本 `work/physical-video-20261110-235808/input.mp4`，SHA256 `b51c52e3359f71f497b34271e7228133bb8cce62d0cd4b188866fe3bd777f8a1`。约46.33s/720×1280/HEVC/30fps、无creation_time。原尺寸10.5s/25.5s帧可见图标/壁纸水平内容缺口与几何断裂，保留相机/重编码因素限定；没有把它们强行绑定某个swap。证据报告 `logs/235410-timeline/evidence.md`。**未修复、没有修复后录像/日志，五分钟验收未执行。**
- 输出工具 `tools/display-timeline.py` 将生成完整timeline.csv、buffer-states.csv、copy-intervals.csv、DSI busy区间和summary.json；没有修复后录像/日志可提供。内置录制是源IOSurface而非物理面板，需要外部拍摄才能验收黑带/斜切。连续5分钟验收仍待办。

#### Phase 1：Source Surface Ownership（2026-11-10，进行中）

- 用户明确本轮只修源Surface，不进入DPU双scanout；DPU/TE/autorefresh、目标framebuffer地址/stride、shader和recovery不改。
- 已实现按物理页集合识别backing的generation-aware读取lease；enqueue原子绑定并保留对象/存储/identity/generation/write-fence/fault-epoch，等待准确fence和CPU copy期间禁止后续复用。producer在cache维护和ring提交之前阻塞，等待时释放GPU锁，醒来重查BO serial防ABA。正常/settle/超时/验证失败路径释放；错误帧不再“未完成也显示”。
- producer侧修deferred发布：实验CA插件在真实CPU commit/内核submission返回后才发布scheduled，而非排入deferrer即发布；不等待GPU完成。同步失败/完成回调生命周期有专门gate。未满足的CPU事件依赖和deferred队列重入明确拒绝，不能靠阻塞commit形成循环等待。
- **支持边界**：本实验为当前native Metal GPU-owned输出；CPU-owned/wrapped源、涉及kernel backing的部分/外部别名不被假装支持，已有原始可写映射上的任意越权store不是VM级防护。CPU写锁及CA replaceRegion对已纳管输出拒绝。unsupported路径若实机出现，兼容性验收必须失败/解释。
- 本地测试：生产backing registry提取测试、相同物理页别名/反向导入/释放重分配、fault epoch/回绕/中断清理；ASan/UBSan压力5000次读取=5000次释放，最后一轮556次producer阻塞、1917次无关提交在lease期间进入，0代际/测试像素错误，元数据分配归零。真实C API提交屏障3项通过；C API回归16项0失败（无Mesa的AIR/shader分支明确跳过）。lease审计8项与旧时间线12项通过，363个boot-args目录校验通过。
- 最终短轮构建：内核 `hakios-kernel-sourcelease-20261110-r4` SHA256 `1b1cf910e75619c6bcdd99607bbde15d42ec3bb38f4b831380792a02b661e1ff`，WSL构建日志 `~/hakios-timeline-backup.WDkjasd9/build.log`；小root `userland/root-sourcelease-20261110-r4.apfs` SHA256 `66209a1fe9627a017b41639f969cadd7a3c6164d0ead1f9d414f75de7dec503d`，构建目录 `~/hakios-sourcelease-root.jWnSYa0g/`。r1–r3为中间产物，未上机。
- 小root从固定哈希的root-metalca镜像读取重建，492条目仅Metal可执行文件替换；系统镜像不变。Metal archive仅替换c_api对象，render/compiler/compute等既有对象SHA256保持一致。稳定五个镜像最终哈希核验全部通过，未覆盖。
- 用户已确认冷启动到原厂fastboot、电量≥20%、机身温度正常；只读验证product=sdm845、unlocked=yes、电压4311mV。核对独立r4内核/root与RAM-only loader哈希后，单次fastboot boot；稳定system镜像上传RAM（2367MB/73s）。已启动240秒短压力：`fb_source_lease=1 fb_lease_hold_ms=10`，trace窗口60–230s、采样5000us、64MiB默认容量；删除仅用于旧INTF测频的fb_measure参数以保证命令行长度，其他渲染设置保留。**短压力轮已正常返回并通过受测source契约审计**：`logs/103656-run.log`、`logs/103656-sourcelease.bin`、`logs/103656-sourcelease/`。107003条记录完整，0丢失/洞；10731段copy全部配对、准确fence完成且object/generation/backing/epoch不变，无reader持有时的新写提交。窗口内3577 READY、1938 blocked/allowed；1个窗口前已取得的lease和1个窗口末端仍排队的lease被明确标边界。全程统计invalid/failed/timeouts/aborted/alias_refused=0，acquired-released始终等于active（最多2），backings 2–4无持续增长。producer标记在live.1–3确认，未见unsupported路径；最高65.5℃、SOC100%，未见panic/GPU Hang。例lease557/backing4/gen277/fence758：复制期间复用被阻塞，release后才提交gen278/fence760。证据见 `logs/103656-sourcelease/evidence.md`。压力下FPS10–49含静止/操作，不作性能结论；仍有DSI活动重叠，不是DPU修复。用户随后确认再次冷启动、电量/温度正常，选择“暂不能录像”。只读核实原厂fastboot/解锁、电压4304mV，校验相同r4内核/root及禁写loader后再次单次boot；system镜像上传73s。420秒无人工延迟会话已正常返回：`logs/111121-run.log`、`logs/111121-sourcelease.bin`及解码目录。180407条记录完整、0丢失/洞，15765段copy全配对且0 lease/fence/generation/backing/epoch违规，85次阻塞/获准复用，末端open lease/copy均0（首个READY来自窗口前acquire）。全程错误计数0、引用账目平衡、active≤2、backings≤4；最高63.9℃、SOC100%，未见panic/GPU Hang。PP tear=0、sync=0x80088、autorefresh=0x80000001、目标0x9d400000/stride4320均未变。
- **五分钟验收未完成**：虽然会话420s、trace约329.93s，但明显活动仅集中约一分钟，其余多为10FPS静止；用户明确回答“只滑动了一段时间”。一个60FPS窗口不能代替持续近60FPS验证。本轮用户选择暂不能录像，修复后物理录像待补。
- **用户目视反馈**：已操作区间内“无黑带、斜切和卡顿，滑动流畅”，但设置页竖向滚动时偶发小块撕裂；次数、位置和时刻未量化。不能直接把残余归因DPU，也不宣称全视觉问题解决。证据见 `logs/111121-sourcelease/evidence.md`。当前状态：Phase1受测源协议通过、主要症状改善；完整连续300秒/性能/残余小块撕裂验收仍进行中。
- 生命周期图、修改范围、边界、测试和回滚见 `hakios-xnu-kernel/docs/fajita-source-lease-phase1.md`；分析工具 `tools/source-lease-audit.py`。

#### Phase 2：目标复制与残余小块撕裂（2026-11-10，用户已结束排查）

- 用户明确要求结束当前问题排查。停止后续诊断、代码修改及手机测试，不自动推进B或T2.3。保留现有代码、镜像和日志；问题未闭环，不标记修复或验收通过。以下保留各阶段历史记录。

- 用户中断“临时启动可用版”并改为Phase 2；该使用会话未启动，临时改动的无定时退出xl监视逻辑已撤回，沿用已验证的有限测试会话流程。
- Source Lease关键源码和r4内核/root由 `work/phase2-source-baseline.sha256` 固定，校验均未变；不重新改协议。不写DPU/TE/autorefresh，测试将明确 `gpu_recover=0`。
- 代码核实当前只有layer source/destination几何，没有独立damage ABI。A/B采用相同CPU-only暂存合成、像素比较和history更新：`fb_target_copy=1`全帧目标写；`=2`只写合成后目标像素精确差分的包围矩形，无变化跳过。CPU暂存不是第二scanout，不提供DPU地址；两组相对legacy都多了相同暂存路径，不能把共同改善归因damage。
- T2.1新增TARGET_BEGIN/END/SKIP/INVALID及外部目标writer事件，记录PA/offset/stride/逐行范围/字节数/present ID；记录原始与实际应用图层几何、缩放裁剪。Source复制到staging有单独标志，不再误计为scanout写。只读autorefresh/锁存IRQ无法可靠归属Frame Done，明确unknown，DSI busy不冒充行级取数或帧完成。
- 本地验证：ASan/UBSan 5000组full/damage等价与边界；3000组几何中2248可见区域实际drawRows对照、752完全屏外；14项传输解码、9项目标分析、8项旧lease审计均通过。补强非法极值源矩形的64位加法边界检查，不将其当残余撕裂根因。生成目录364项boot args校验通过；曾有空说明列的格式警告，已修正。
- 独立实验内核 `hakios-kernel-targetcopy-20261110-r3` SHA256 `91761a1592e8df10c63e16238ad8f6aff84e672bc4149196e8b1003d2fc66f3c`，构建日志WSL `~/hakios-timeline-backup.FTPYMoSg/build.log`；链接成功，仅已有symbol-set检查失败。复用r4 root和稳定system，不覆盖任何镜像。
- 分析工具 `tools/target-copy-analyze.py` 输出target-writes.csv、5秒FPS窗口及P95/P99；默认整段含静止，不能当持续手势性能。详细方案、限制及回滚见 `docs/fajita-phase2-target-copy.md`。
- A01已运行但未形成有效对照数据：`logs/141631-run.log`显示内核returned，后续loader拒绝导出，原始错误 `no valid frozen display trace`；没有取得二进制时间线，不能完成lease逐段或目标写范围审计。只读核查已排除旧loader仅支持64MiB、记录ABI不兼容及r3缺少初始化调用等静态解释；运行时哪道初始化/导出校验失败仍未知，不能直接等同panic或128MiB分配失败。B未运行，T2.3仍未进入。
- A01文本快照所见lease错误计数均0、active≤2、backings≤3，最高记录67.1℃/SOC100%，FPS窗口10–29（含静止）；无法确认完整五分钟手势，用户明确本轮无法录像。退出有SMMU restoration FAIL，Phase1旧日志也有，保持冷启动门控，不在本会话再run。证据与限制见 `work/phase2-A01-evidence.md`；运行后Source Lease及稳定镜像哈希仍全部匹配。
- A组准备（2026-11-10）：已保存 `work/phase2-A-full.env`，仅设置环境、不执行手机命令。r3/r4 root/稳定system/RAM-only loader哈希复核通过；只读USB查询显示原厂fastboot、product=sdm845、unlocked=yes、slot b。配置480秒会话、启动后60秒起390秒诊断、128MiB trace、full copy=1、source lease=1、gpu_recover=0、thermal_stop=95/battery_stop=20；lease hold沿用源码默认0。按上一轮loader前缀估算命令行599/607字符，实际启动仍须核对完整传参。尚缺本轮物理冷启动及电量/温度确认，未boot loader或运行内核。

### 4.15 待办技术深度剖析：阶段 6 双系统持久化安装与防变砖安全体系

- **绝对准入原则**：只有在 RAM 引导模式下所有核心外设（屏幕、触控、CPU 调频、电源按键、电池监测、Wi-Fi 网络）连续稳定运行数小时且 0 panic、0 内存泄漏后，方可开展持久化规划。
- **严格分步防变砖门控（Gate 0–6）**：
  - **门控 0（环境与状态基线）**：
    * 手机必须处于 Bootloader 已解锁状态；
    * 保持双槽结构（Slot A/B）完好，电池电量维持在 60% 以上；
    * 用户在 Nura 系统内的关键个人数据已完成离线备份。
  - **门控 1（全量分区镜像与三重校验）**：
    * 运行 `tools/backup-partitions.py --out backup/ --with-bootchain`，通过 UFS 块设备只读读取所有底层固件分区；
    * 连续执行 3 次读取，确保 SHA-256 校验和 100% 一致后归档保存。
  - **门控 2（无损分区缩容与容器划分）**：
    * Nura 系统安装于 `sda17`（`userdata`），容量约 110 GB；
    * 使用 `e2fsck` 与 `resize2fs` 在 Nura 环境安全无损缩小根文件系统；
    * 运行 `tools/userdata-carve.py --size 16G`，仅在 `userdata` 分区末尾截取空闲空间，建立独立的 `darwin` 容器分区，绝对不破坏 Nura 系统主干。
  - **门控 3–4（Darwin 系统刷入与冷启动验证）**：
    * 运行 `tools/darwin-write.py` 将预生成的 `system.apfs` 与 `root.apfs` 写入 `darwin` 分区；
    * 保持 boot 分区原样，先使用 RAM loader 指定 `rootdev` 挂载内部闪存中的 `darwin` 分区，完成至少 3 次无故障冷启动测试。
  - **门控 5–6（槽位切换与双系统回退通道）**：
    * 严格遵循 A/B 槽位隔离：Nura 当前运行于 Slot B，HakiOS 的引导内核仅写入非活跃的 Slot A（`boot_a`）；
    * 确认一加 ABL 对 `boot_a` 的签名验证行为；
    * 验证若需要切回 Nura，只需在 fastboot 下执行 `fastboot set_active b` 即可秒级无损回到原主系统。
  - **防变砖核心红线（全生命周期禁止触碰）**：
    * **永远严禁擦写、修改或覆盖以下底层核心固件与工厂分区**：
      `xbl`, `abl`, `tz`, `hyp`, `aop`, `modemst1`, `modemst2`, `fsg`, `persist`！

---

## 阶段 5：Metal（可选）

- [x] 参考 Mesa `freedreno_devices.py`，在 `hakios-metal/include/hakios-metal/a6xx.hpp` 加入 A630 的表（`a6xx::Chip`，运行时按 CHIP_ID 选；现场编译的计算与绘制真机通过，`logs/210754-run.log`）
- [x] 用 A630 重编的 fixture 跑完整探针：278/281 通过，3 项是 A635 写死的预期，已修（`logs/221341-run.log`）
- [ ] A630 GPU 复位：`mi8_gpu_recover()` 已写好并编进内核，但还没在真机上触发过；可用探针 `--recover` 故意制造挂起来验证
- [x] WindowServer 走 Metal，历史手势 50～60 帧/s（`logs/223453-run.log`）。后续用户报告壁纸正常。第三行标签证据见 GPU #6。
- [x] GPU #4 说明与设备参数对齐。历史 `221106` 轮已核实 CTL0→LM0→PP0→DSI0 命令模式、PP0 autorefresh 开启、external TE 与 tearcheck 关闭。保留 60 Hz 软件复制节拍，`metal.args` 不填 video-mode `fb_intf`。
- [x] GPU #5 RAM-only Metal 种子（M1）实机冷/暖对照通过（2026-12-05）：WSL 构建 `libair.a` + `libhakios-metal.a`（`IOS_CACHE_BUILD=4d6d489fec8fa551b916c2fe`）及隔离冷/暖 `root.apfs`；冷组 300 s RAM-only（`work/gpu5-cold-phone-20261205/`）导出并经 SHA-256 `bb49db452c41…e217663` 校验还原 88 个真实 A630 `.stage` 种子（341,454 B）；暖组 180 s RAM-only（`work/gpu5-warm-phone-20261205/`）在第 20 s 内命中 `first read-only stage seed hit 32d367d5b62f828a3b33244c776f75fb.stage (pid 13, chip table 0x6030000)`，`backboardd[13]` 启动期 15 s/20 s CPU 峰值由 98%/58% 降至 <17%/<12%，`swap 1/2` 由 `live-036` 提前至 `live-020`，手势窗口最高 57 FPS（冷组 47 FPS），两轮均 `SMMU restoration PASS`、0 panic。见[显示专项](hakios-xnu-kernel/docs/fajita-display-diag.md)。
- [ ] GPU #6 第三行标签：12 月 5 日 RAM-only 真机运行的第 178、209 秒主屏截图中四个标签均完整，标签区域相差 32 行且逐字节相同。11 月历史结束截图的第 5 MiB USB 分块两侧对应不同的画面偏移。物理面板复现与 GLES `sb3` 的独立视觉效果待核。见[显示专项](hakios-xnu-kernel/docs/fajita-display-diag.md)。
- [ ] **图形与显示后续适配路线（M1–M5，参考 K90 annibale，2026-12-05 规划）**：按“可借鉴度 × 现有进度”排期为 **M1** GPU #5 RAM-only 着色器种子冷/暖对照 → **M2** T2.3 `splash@9d400000`（36 MiB）命令模式双缓冲翻页（`fb_flip=2`）与干净帧录制 → **M3** `AppleARMBacklight` + DSI0 `0x0ae94000` TPG FIFO 发 DCS `0x51` 亮度控制 → **M4** `fb_rows` 四路标量 FNV 脏行更新与 `fb_beat=0` 对照 → **M5** `hakios.gpu.cpp`/`hakios-metal` 缓冲池 1.25× 复用、SMMU 容量与 `DontCare` 审计；DPU 直扫 IOSurface / UBWC / 硬件 TE 中断暂缓。详细方案与安全门控见[显示专项](hakios-xnu-kernel/docs/fajita-display-diag.md#后续图形与显示适配计划m1m5参考-k90-annibale2026-12-05)。

## 阶段 6：安装到存储（可选）

只在 RAM 模式完全稳定后做，按 `hakios-safe-install-protocol` 的门控 0 到 6 执行。

- [ ] 门控 0：双槽、解锁状态、电量 ≥ 60%、个人数据已备份
- [ ] 门控 1：`tools/backup-partitions.py --out backup/ --with-bootchain`，三重 SHA-256 一致
- [ ] 门控 2：`tools/userdata-carve.py --size 16G`（userdata 在 `sda17`），人工复核后执行，回 Android 确认正常
- [ ] 门控 3–4：`tools/darwin-write.py` 写入，RAM 启动挂载 `darwin`，连续成功 3 次
- [ ] 门控 5：确认 AVB/vbmeta 和 dtbo 的行为后，只写非活跃槽
- [ ] 门控 6：验证 `fastboot set_active <原槽>` 能回到 Android
- 红线：永远不碰 `xbl`、`abl`、`tz`、`hyp`、`aop`、`modemst1/2`、`fsg`、`persist`

### 6.1 系统与用户数据分卷无损更新计划（保留照片和 App，2026-12-06 规划）

**目标**：建立与 iPhone 一致的“只读系统卷 + 独立可写用户数据卷”维护规范，确保后续更新内核、`/redwood` 补丁或升级 `system.apfs` 系统卷时，始终保留 `/private/var` 中的照片、第三方 App、Wi-Fi 密码与系统配置。

**当前已就绪的分卷底座（截至 r15）**：
- `boot_a`（64 MiB 上限）：存放 U-Boot、`loader-install.efi`、XNU 内核与 `root.apfs`（`/redwood` 补丁与按需服务）。日常更新内核/驱动/`/redwood` 仅刷新 `boot_a`，零触碰 `darwin`。
- `darwin` 前部（偏移 `0 .. +12 GiB`，块 `0 .. 3145727`）：只读 APFS 系统卷 `system-install-zhcn.apfs`（约 2.43 GiB）。
- `darwin` 后部（偏移 `+12 GiB .. 32 GiB`，块 `3145728 .. 8389114`，20 GiB）：可读写带日志 HFSX 数据卷 `/dev/ufs_darwin_data`（由 `ufs=2 ufs_write=1 ufs_data_first=3145728 var_hfs=ufs_darwin_data` 挂载至 `/private/var`），承载照片（`/private/var/mobile/Media`）、已装 App（`/private/var/containers`）与系统偏好。
- **防清数据红线**：严禁对已安装设备重跑含 Stage 2b（`mkdatavol.py` + `fastboot flash darwin data-vol.simg`）的首次安装脚本；严禁在未迁移数据的情况下修改 `darwin` 起始 LBA（`22048256`）或 `ufs_data_first=3145728`。

**待办清单（按优先级）**：
- [x] **U1 · 专用“保留数据更新系统卷”脚本**（高优先级，**2026-12-07 离线交付**）：已实现独立 `work/native-ufs/n7-lossless-update/update_system_keep_data.py`（默认 `DRY_RUN`，需 `--apply --confirm-write` 才执行写入），仅执行 `xnuloader` Stage 3（`oem darwinstart` / `darwinpiece` / `darwinfinish`）及可选 `--boot-only`（`boot_a` 逐字节读回核验、保留 `boot_b`），强制 3 道防线（APFS `NXSB` + `< 10 GiB` 默认 / `< 12 GiB - 1 MiB` 硬上限；写前读回 `darwin + 12 GiB` HFSX 日志卷头；写后逐字节比对一致）。7 项故障注入单测、真实 r16 `vol-hdr.bin` 校验与真实 r16 Dry-Run 全通过；真机实刷待实际升级时单独授权。[U1 离线证据](work/native-ufs/n7-lossless-update/evidence.md)
- [x] **U2 · 用户数据卷备份与恢复方案**（高优先级，**2026-12-07 离线交付**）：已实现 `work/native-ufs/n7-lossless-update/backup_user_data.py`（默认 `DRY_RUN`，恢复需 `--apply --confirm-restore`），覆盖逻辑级（`mobile/Media` + `containers` 逐文件 SHA-256 清单与防篡改校验）和块级 `darwin + 12 GiB` HFSX 日志卷头快照归档；7 项主机故障注入单测（含真实 `vol-hdr.bin`）全绿。[U2 离线证据](work/native-ufs/n7-lossless-update/evidence.md)
- [x] **U3 · 跨 iOS 版本升级的缓存清理与迁移**（中优先级，**2026-12-07 离线交付**）：新增 `userland/src/hakios.cache_migrate.h` 并接入 `userland/src/init.c`（`var_kept == 1` 路径），自动比对 `/private/var/.hakios_sys_ver` 与 `SystemVersion.plist`/`hakios_kver`；版本变化时仅清理 5 项白名单可再生系统缓存、拒符号链接逃逸并完整保留用户数据。GCC+ASan/UBSan 5/5 通过、ARM64 `xnu-clang` 编译 `init.c` 零警告。[U3 离线证据](work/native-ufs/n7-lossless-update/evidence.md)
- [x] **U4 · 数据卷扩容与全盘规划**（**2026-12-07 实机完成 105 GiB 扩容**）：经用户确认移除 `userdata` 中的 Nura 系统，使用 `work/u4-expand-110g-20261207/expand_to_105g.py` 在保留 `slot a` 属性与全部底层关键分区前提下将 `darwin` 扩至 `105.00 GiB`（`LBA 2,911,744..30,437,370`，留 5 GiB `userdata` 占位符合 loader 防变砖下限），格式化 `93.00 GiB`（`99.86 GB`）日志 HFSX `/private/var`，写入系统卷并刷入修复 `write_first` 后的 `r17b`。[扩容结果](work/u4-expand-110g-20261207/run-01/result.json)

## SDM845 Native UFS Storage & APFS Root Boot

当前安装归档为 r16，r13 的实机显示状态继续作为回归基线。N0 核验的路径为 U-Boot EFI Block I/O → loader 把系统 APFS 读进 RAM → XNU 用 md0 挂载 APFS → PID 1 按 `var_hfs` 挂载数据卷。现有 U1–U4 继续负责分卷更新、备份、缓存与扩容。N7 接入同一流程。[r16 组件、功能与证据](work/native-ufs/n0-audit/storage-architecture.md) · [启动调用链](work/native-ufs/n0-audit/boot-flow.md)

| 阶段 | 状态 | 本阶段验收 |
|---|---|---|
| N0 · Storage Architecture Audit | 归档审计 `PASS`。R2 确认当前 LUN 和 `darwin` 几何 | r16 XNUP、`boot_a` 归档读回、主 GPT、APFS 全量 SHA-256、HFSX 头。R2 当前主备 GPT 均通过。常规系统挂载样本与内存采样待核。 |
| N1 · Native UFS Read-Only Bring-up | R2 真机原生只读 `PASS`。常规 RAM Boot 回归由 N4 R4 对照通过。 | LUN 0、`darwin` 首末 LBA、主备 GPT、卷头、散读、1 GiB 原生只读和控制器交还通过。N1 R2 在挂载前返回。R4 对照从 `md0` 到实体屏主屏。[R4 常规 RAM](work/native-ufs/n4-phone-20261207-r4-control/evidence.md) |
| N2 · Native Block Storage | 完成。R2 单次 RAM-only 真机验收通过。 | 系统和数据的块及原始节点、几何、读一致、尾部短读、EOF、只读门控与控制器交还均通过。[R2 真机](work/native-ufs/n2-phone-20261206-r2/evidence.md) · [R1 真机](work/native-ufs/n2-phone-20261206-r1/evidence.md) |
| N3 · APFS Native Read-Only Mount | 完成。R1 单次 RAM-only 真机验收通过。 | 在 md0 根旁路只读挂载原生 system slice，4 个文件的 13 个读取范围一致，正常卸载，UFS 控制器交还通过。[R1 真机](work/native-ufs/n3-phone-20261206-r1/evidence.md) · [离线证据](work/native-ufs/n3-apfs-readonly/evidence.md) |
| N4 · Native APFS Root Boot | 完成。R4 原生组与同内核常规 RAM 对照均在真机到实体屏 SpringBoard。 | 原生组只读 APFS 根、RAM `/private/var` 和 `/private/preboot` 保留通过。两组首个硬件翻页、VM 心跳及 DPU／GPU 交还通过，原生 UFS 交还通过。常规组外部计时为现场粗估，精确冷启动与重复性能测试留至 N6。[R4 配对结项](work/native-ufs/n4-phone-20261207-r4-control/evidence.md) |
| N5 · Persistent Data Volume | 进行中（N5.1 只读、N5.2 写入/持久化、N5.3 64 MiB 独立原生可写 HFSX 均已真机结项；**N5.4 生产 `+12 GiB` 五重内核门控与安全手册已离线交付并通过 7/7 ASan/UBSan 单测**）。 | 默认 `ufs_native_write=0` 零改动；生产开启需 U2 全量备份与单独真机授权。[N5.3 R2 结项](work/native-ufs/n53-phone-20261207-r2-closeout/evidence.md) · [N5.4 切换手册](work/native-ufs/n54-prod-hfsx/runbook.md) |
| N6 · Performance & Stability | **完成**（R2 常规 RAM 重复轮 + **R4 300 秒原生只读 APFS 长稳全绿通过**，10 组真机基线报告结项）。 | 原生显示组（n=4，含 300 s 长稳）均值 31,794 读 / 0 错误、249.6 µs 平均延迟、113.9 MiB/s 有效吞吐、峰值温 32.2–44.0 °C；R4 300 s 长稳 2,198 翻页 / 0 超时、170–290 s 可用内存稳态 4,171–4,198 MiB 零泄漏、峰值 43.3 °C；常规 RAM（n=2）首个翻页 15.824 s、USB 传卷 76.750 s、50/110 s 可用内存 2,505.5 / 1,780.5 MiB。[R4 长稳证据](work/native-ufs/n6-phone-20261207-r4-soak300/evidence.md) · [10 组结项报告](work/native-ufs/n6-perf/report.md) |
| N7 · Native Installation & Lossless Update | **完成**（U1 无损系统更新首次真机 `APPLY_PASS` + U2 备份/恢复与 U3 `init.c` 缓存迁移均已交付验证 + U4 105 GiB 扩容真机完成）。 | U1 实机 Stage 3 写入 `system-slim-r17e.apfs`（`2,234.9 MiB`），写前后读回 `LBA 6,057,472` 93 GiB HFSX 卷头逐字节一致（`7fdcf5f7...4997`），零触碰用户数据与 `boot_a`/`boot_b`。[U1 真机报告](work/fajita-r17-package-20261207/u1-slim-apply/update-report.json) · [N7 离线证据](work/native-ufs/n7-lossless-update/evidence.md) |

N1 R1 在磁盘头解析处停止，安装归档重建的首块 FNV 与两路真机读取一致。R2 验证修正后的 `KHSYSIMG` 解析，经真实容量和 GPT 核对得到 `darwin` LBA 22,048,256–30,437,370。手机轮次按 RAM-first 逐次确认，初始结果值为 `idle`，并需通过 `ram-only=1`、`native-ufs-read-only-v1` 和 `ufs-session-used=0` 门控。[R1 真机](work/native-ufs/n1-phone-20261206-r1/evidence.md) · [R2 真机](work/native-ufs/n1-phone-20261206-r2/evidence.md) · [存储与恢复](hakios-xnu-kernel/docs/fajita-storage-native-ufs.md)

## iOS 26 分支适配计划

2026-12-14 · 进行中。26.0 至 26.4 已分层开展离线适配，真机仅完成部分原厂 Fastboot 只读预检。下一步核对原厂启动所需的 Preboot、完整性验证服务和失败退出，同时完成手机禁写 USB、内存与交还条件，再验 XPC 和图形链。首个真机里程碑是用禁写 RAM 会话进入 iOS 26.6.2 的 SpringBoard，在实体屏上验证触控和打开「设置」，并完成受控退出与硬件交还。随后恢复 A630 硬件渲染并回归已验收功能。持久化单独验收。

### 版本与分支

- 供体锁定为 iOS **26.6.2（23G90，`iPhone18,3 / V57AP`）**，公开源码基线为 **`xnu-12377.121.6`**（`ac9718f`）。`25.6.0` 是 K90 构建脚本指定的 Darwin 版本，不能据此认定公开源码就是供体原厂内核。已按[输入清单](scripts/ios26/inputs.json)从同一 BuildIdentity 读取 `OS`、`Cryptex1,SystemOS` 和 `Cryptex1,AppOS`，并完成[缓存与选定启动任务的静态核对](#260-供体与用户态静态核对)。NX789J 的 `iPhone18,1 / V53AP` 用于比对。切换供体时重新做整套依赖回读和 ABI 核对。[K90 开发指南](https://github.com/iola1999/hackios-redmi-k90-annibale/blob/6135146/docs/development.md) · [NX789J XNU 基线](https://github.com/GIT-LINCC/nx789j-hakios-ios26/blob/8889cc7/patches/xnu-12377/BASE.txt)
- 顶层仓和内核仓各有 `iOS26` 分支，分别从 `main@8820127`、`fajita@ae2978b` 建立，设备子模块固定 `69b606c`。相关改动在各自仓库的 `iOS26` 分支提交。需要改动设备仓时开同名设备分支，再在内核和顶层逐级更新子模块指针。参考 K90 的 `xnu26/` 与 `xnu-deps/26/` 组织版本化源码与依赖，单独设置构建树、配置、loader、XNUP 和 APFS 产物路径。Windows 编辑，WSL 独立构建目录，arm64e 动态产物先用已验证的 Apple clang 工具链打样，再评估本地复现。[K90 26 线路线图](https://github.com/iola1999/hackios-redmi-k90-annibale/blob/6135146/docs/plan/2026-10-26-roadmap.md) · [arm64e 构建与产物检查](https://github.com/iola1999/hackios-redmi-k90-annibale/blob/6135146/docs/analysis/2026-10-28-arm64e-userland-build-path.md)
- iOS 16.5 回归基线以真机验收过的 `r17m` 为准。`r17n` 有逐字节读回和启动记录，体验回归【待核】。`ae2978b..e601511` 的五文件差异与 12-10 记录的摘要相同，不能从源码差异推出包内字节一致。12-13 发现稳定工作区原归档缺失，现保留删除前三个整包哈希和 16 项评级。完整合成参数、包内 kernel 与 loader 哈希需从原归档复核。WSL 默认产物仅用于保护检查。[基线快照](work/ios26-26.0-20261213-r1/baseline.json) · [r17m 验收记录](hakios-xnu-kernel/docs/fajita-wallpaper-native.md) · [适配记录](docs/README.md#进度记录)

### 首批可行性检查

1. **内核 ABI。** 当前版本为 `xnu-8796.121.2`。K90 对 `23G90 / iPhone18,3` 的静态对账发现旧版缺 7 项 BSD 调用、2 个 Mach trap、11 个 MIG 编号，约 5.04 GiB 的缓存映射也超出旧版 4 GiB 的共享区。分支从 12377 的 ABI 出发，用实际 donor 核对 syscall/MIG、`posix_spawn` 结构、16 KiB 用户页、slide info 和共享区。运行中核对接口语义与退出状态。[当前 XNU](hakios-xnu-kernel/xnu/README.md) · [K90 ABI 对账](https://github.com/iola1999/hackios-redmi-k90-annibale/blob/6135146/docs/analysis/2026-10-26-ios26-27-kernel-abi.md)
2. **SDM845 执行 arm64e【待核】。** 两台参考机均为 SM8750。先查 SDM845 核心能力资料和实际选用的 Mach-O 分片，检查 CPU subtype、LIB64、chained fixups 及实际执行路径中的 PAuth 指令。用 QEMU 做有无 PAuth 的最小动态程序对照。在获得单独授权的 fajita RAM 轮次核实 CPU 能力和异常 PC，再验最小 arm64e 进程确实经 23G90 dyld 装载并运行。若硬件指令不兼容且兼容路径未证实，把用户态阶段标记为受阻。[K90 arm64e 构建](https://github.com/iola1999/hackios-redmi-k90-annibale/blob/6135146/docs/analysis/2026-10-28-arm64e-userland-build-path.md)
3. **8 GiB RAM 预算【待核】。** NX789J 的近全量系统卷本身已达 7.720 GiB，走只读 UFS。fajita 先做最小诊断盘，实测 loader 可用连续内存、USB 装载、内核与两卷峰值驻留、到首屏剩余内存及 jetsam。若最小首屏系统仍超预算，将 26.5 的只读根验证提前，使用获准独立暂存的 26 系统卷和 RAM `/private/var`。现役 HFSX 用户卷保留给 iOS 16.5。[NX789J 系统卷](https://github.com/GIT-LINCC/nx789j-hakios-ios26/blob/8889cc7/docs/system_full_t119.md) · [fajita N4 RAM/UFS 对照](hakios-xnu-kernel/docs/fajita-storage-native-ufs.md#n4-read-only-apfs-root-boot)

### 实施顺序与验收

| 阶段 | 工作内容 | 验收 |
|---|---|---|
| 26.0 · 固定版本（进行中） | 已锁定源码、参考补丁和 23G90 三卷，核对 7 个 BSD、2 个 Mach、11 个 MIG 编号和 248 B spawn 布局。四核实测触达 trap 88，当前实现返回不支持。待核调用方处理与 16.5 旧包内容。[输入复核](scripts/README.md#ios-26-输入复核) | 干净目录可重放补丁，关键产物的 Mach-O/ABI 与 SHA-256 可追溯。保留当前三仓基线和已验收功能清单。 |
| 26.1 · 空内核与启动链（进行中） | 12377 已链接板型、GIC、PSCI 和可选 BQ、TSENS 诊断。主机与 QEMU 错误机型提前停止通过。待接入本机禁写 USB、内存与交还，完成单次授权 RAM 测试，核实 INTID 19 和电池、温度及 GPIO 恢复。 | 主机检查、目标链接、QEMU hello 按顺序通过，记录原始退出码、构建判定和链接产物。真机先单核 hello 再多核，采集 CPU 能力、心跳、panic/恢复结果和零写入证据。 |
| 26.2 · 23G90 最小用户态（受阻） | QEMU 双盘、RAM `/private/var`、两种动态父子进程通过。三卷只读冷起已由原厂 launchd 自行建立共享区，四核到达 27 项任务。原厂 launchd_cache_loader 找不到 AMFI 并触发 panic。错误软链触发的卸载等待已定位，修复待验。 | QEMU 验证同一组镜像挂载和服务依赖。fajita 真机最小 arm64e 进程有可观测输出，PID 1 和所需 XPC 服务能在时限内稳定运行，全部目标链路异常已归因。 |
| 26.3 · 可交互首屏（进行中） | 已核对 45 个入口、SpringBoard、backboardd 和「设置」依赖。下一步验证服务和软件合成路径，接入 MiniIOMobileFramebuffer、IOSurface、IOHID、DPU 和 Synaptics RMI4，校准 `1080×2340 @3x` 画布及触控。 | 真实面板显示锁屏和主屏，触控可解锁并打开「设置」，无目标链路崩溃循环、空画布或未解释的服务查找失败。到时返回且交还通过。 |
| 26.4 · A630 与累积回归（进行中） | 23G90 QuartzCore 的 189 项通过 LLVM 读取对照，173 项已由主机 ir3 为 A630 编译。核查 16 个 imageblock 内核的运行选择与实际回退，再验 HakiosMetal、DPU 翻页、调光休眠、壁纸、字体、文件、按键及外设。 | 实体屏可用，记录翻页、帧时间、GPU/DPU/SMMU 交还和热稳态。逐项核对包内驱动、插件、服务、字体、App 与 boot-args，并以真机证据回填 26 的功能状态。 |
| 26.5 · 原生只读系统与独立数据卷（待办） | 沿用 fajita N1–N4 顺序验证只读 UFS → BSD I/O → APFS 挂载 → 原生根。HFSX 与跨版本持久化放在独立候选卷验证，复用 U1/U2 的备份、回读和恢复流程。 | 对照 RAM 组，验证首屏、系统只读、保留区哈希、冷启重进和 UFS 交还。经单独确认后才进入可写数据卷验收，用测试数据验证冷启保留和回退。现役 `boot_a`、Nura 与 16.5 用户数据纳入保护清单。 |

K90 优先用于核对 12377 补丁组织、23G90 的 ABI、启动服务和 IOMobileFramebuffer 契约。本轮在独立 WSL 目录取得 K90 内核子模块的固定提交，未改动原参考仓，用户态子模块待核。NX789J 用于对照 APFS/HFSX 分卷、主机回归和退出前收束。fajita 的寄存器、供电、触控、SMMU 和 UFS 边界按本机源证据确定。[K90 启动任务](https://github.com/iola1999/hackios-redmi-k90-annibale/blob/6135146/docs/analysis/2026-10-28-ios26-icon-model-and-launchd-cache.md) · [K90 IOMFB 契约](https://github.com/iola1999/hackios-redmi-k90-annibale/blob/6135146/docs/analysis/2026-10-28-iomfb-selector-names.md) · [NX789J HFSX 验证](https://github.com/GIT-LINCC/nx789j-hakios-ios26/blob/8889cc7/docs/hfs_s2_t117.md)

### 26.0 至 26.4 任务清单

2026-12-14。勾选只覆盖该项写明的验证范围。阶段状态和真机验收条件见[实施顺序与验收](#实施顺序与验收)。

**26.0 · 固定版本**

- [x] 记录三仓基线和 16.5 已验收功能，分别在两个干净目录重放 K90 与 Linux 参考补丁。[R1](work/ios26-26.0-20261213-r1/evidence.md)
- [x] 校验 23G90 整包、同一 V57AP 身份的三个成员、还原后三卷及 dyld 主缓存与 83 个子缓存。[R2](work/ios26-26.0-20261214-r2/evidence.md)
- [x] 静态核对 7 个 BSD、2 个 Mach、11 个 MIG 编号和 248 B 的 spawn 布局。[R3](work/ios26-26.0-20261214-r3/evidence.md)
- [ ] 复核 16.5 原包内核、loader 与完整参数，确认 trap 88 的实际调用方和返回处理。

**26.1 · 空内核与启动链**

- [x] 完成板型、GIC、PSCI 的主机检查，验证 ARM64 构建、链接、judge 和单核、四核 QEMU 启动。[R3](work/ios26-26.1-20261214-r3/evidence.md)
- [x] 验证健康诊断的 83 个主机用例、200 次并发退出和 8 次 QEMU 对照。[R4](work/ios26-26.1-20261214-r4/evidence.md)
- [x] 只读核对原厂 Fastboot 的平台、解锁状态、槽位和电压。设备未提供电量百分比与芯片温度。[预检记录](work/ios26-26.0-20261214-r3/stock-parser-r2.json)
- [ ] 打通手机禁写 USB、连续内存与硬件交还，验证单核和多核 RAM 启动、计时器、真实采样及引脚恢复。

**26.2 · 最小用户态**

- [x] 在单核、四核 QEMU 验证[双盘与 RAM 数据卷](work/ios26-26.2-20261214-r1/evidence.md)，运行 [arm64e 和 arm64 动态父子进程](work/ios26-26.2-20261214-r2/evidence.md)并核对退出状态。
- [x] 在 QEMU 完成三卷只读切根和 V57AP 机型回读。[R3](work/ios26-26.2-20261214-r3/evidence.md)
- [x] 验证原厂 launchd 冷起时自行映射 84 个缓存文件，四核观察到 27 项任务开始。[R4](work/ios26-26.2-20261214-r4/evidence.md)
- [x] 用原错误软链镜像复现并定位 `/dev` 卸载时的设备引用等待。[R5](work/ios26-26.2-20261214-r5/evidence.md)
- [ ] 编译并复测 APFS 候选补丁，确认错误交接能正常结束，正确冷起仍通过。
- [ ] 解决 Preboot 查询错误和 AMFI 缺失导致的 panic，验证任务缓存、XPC 注册、插件 ABI 及真机动态进程。

**26.3 · 可交互首屏**

- [x] 静态核对 SpringBoard、backboardd、「设置」等 45 个入口的强依赖，列出 12 个未找到的弱依赖路径。[R1](work/ios26-26.3-26.4-20261214-r1/evidence.md)
- [ ] 验证实际服务和软件合成，在真屏完成锁屏、触控解锁、打开「设置」与受控退出。

**26.4 · A630 与累积回归**

- [x] 解析 QuartzCore 的 AIR64 切片，189 个函数均通过规范化后的 LLVM 读取对照。[解析记录](work/ios26-26.3-26.4-20261214-r1/evidence.md) · [读取对照](work/ios26-26.4-20261214-r2/evidence.md)
- [x] 通过新旧纹理读取签名的 20 组 softpipe 像素回读及 6 个拒绝用例。[测试结果](work/ios26-26.4-20261214-r2/final/sampler.log)
- [ ] A630 主机编译当前通过 [173/189](work/ios26-26.4-20261214-r2/summary.json)，仍需核实 16 个 imageblock 内核的运行选择和回退路径。
- [ ] 验证实机 GPU 渲染、DPU 翻页、热稳态、资源交还和 16.5 已验收功能的累积回归。

### 26.0 首轮离线结果

2026-12-13 至 14 日，K90 `6d82333` 的 92 个补丁和 [HakiOS Linux 上游](https://github.com/oosexgang/hakios-xnu-kernel/tree/f6255b626910bede2f147b91f763af359119fd9f) `f6255b6` 的 7 组补丁各在两个新目录重放，结果树各自一致。Linux 上游支持现有 WSL 工具链，暂作编译对照。它为后续系统扩大了共享区并增补了 spawn 处理，采用独立的板级表和 payload。两个参考实现都固定虚拟计时器为 27，不能直接用于本机。[本轮证据](work/ios26-26.0-20261213-r1/evidence.md)

| 层次 | 本轮核对与后续约束 |
|---|---|
| Common | Apple 和 K90 的 ARM64 共享区为 6 GiB，Linux 对照为 7 GiB。对照内核 `_posix_spawnattr` 为 `0xf8`，7 个 BSD 和 2 个 Mach 表项指向预期符号。其中 trap 88 实际返回 `KERN_NOT_SUPPORTED`，需核实 23G90 调用路径是否依赖其语义。11 个 MIG 编号尚未对本机供体实测。[ABI 证据](work/ios26-26.0-20261213-r1/host/control-results.json) |
| SDM845 | 保留 [SoC 配置](hakios-xnu-kernel/devices/fajita/soc/configs/sdm845.config)的 8 核与 bootcpu 7。迁入 [GIC 的 DT 读取与范围校验](hakios-xnu-kernel/xnu/files/osfmk/arm64/gic_v3_irq.c)，用 QEMU 默认 27 和本机 19 分别回归。PSCI、SMMU、内存窗口和退出交还仍需本机验证。 |
| fajita | [设备配置入口](hakios-xnu-kernel/devices/fajita/configs/fajita_defconfig)依次合成 Common、SoC 和设备片段。[现有 loader](hakios-xnu-kernel/xnuloader/loader.c) 的 `platform_fajita` 提供 `vtimer-intid=19`。保留禁写策略、XNUP、USB 日志与单次运行限制。Linux 对照的 UEFI loader 只用于 QEMU。 |

QEMU 的静态测试程序在 1 核、4 核下均成为 PID 1，读到只读 APFS 和 16 KiB 页，串口命令返回。当前没有 23G90 的原厂 launchd、动态 arm64e 或 fajita 启动结果。26.1 保持待办。

### 26.0 供体与用户态静态核对

2026-12-14 · R2。用户自备的 23G90 整包（11,481,186,987 B）与 r1 预期 SHA-256 一致。复核了 V57AP 同一身份的三个成员和还原后的 APFS。三卷原始大小合计 14.002 GiB，超过本机 8 GiB RAM，不能把三份原卷直接作为全驻留方案。最小诊断盘的峰值驻留仍待测。[输入清单](scripts/ios26/inputs.json) · [本轮证据](work/ios26-26.0-20261214-r2/evidence.md)

| 项目 | 实测与后续约束 |
|---|---|
| 共享区 | [主缓存与 83 个子缓存](work/ios26-26.0-20261214-r2/cache-2.json)的 UUID 和映射匹配。4,315 个映像，106 段映射，其中 13 段有 v5 滑移信息，页大小 16 KiB。共享区需求 `0x142cf8000` 加最大滑移 `0x20000000` 约 5.544 GiB，落在 12377 的 6 GiB 虚拟区内。不能用虚拟跨度估算 RAM 占用。 |
| ABI | [供体 libsystem_kernel](work/ios26-26.0-20261214-r2/abi-r3.json)有 515 处系统调用指令，辨出 449 个不同的正 BSD 编号、63 个 Mach 编号，另有间接和平台入口。r1 的 7 个 BSD 和 2 个 Mach 编号均可见。trap 88 的包装入口存在，r1 对照内核仍返回不支持。未证实启动时会走该调用。 |
| 启动任务 | [原厂缓存与独立 plist](work/ios26-26.0-20261214-r2/jobs-r2.json)抽查 34 项，含[当前默认 21 项](hakios-xnu-kernel/userland/build.sh)，声明 149 个不同 Mach 服务。保留两个容器服务、两个会话的偏好服务及各自条件。原厂 `syslogd` 默认禁用。16.5 的 [init](hakios-xnu-kernel/userland/src/init.c) 和打包逻辑排除系统任务缓存，26.2 须验证任务缓存实际加载及注册。 |
| Cryptex | `/System/Cryptexes/{OS,App}` 指向 `/private/preboot/Cryptexes/` 下对应目录。九个任务使用 App 卷，一个使用 SystemOS 卷。抽查的 43 个 Mach-O 有 174 条不同的必需库路径，其中 `pkd` 依赖的 `PlugInKitDaemon` 位于 SystemOS 卷，裁剪时要单独保留并验证路径解析。三项未找到的弱链接见本轮证据。 |
| arm64e | 43 个样本及单独回读的框架均为 `0x80000002`，chained fixups 为 ARM64E_USERLAND24。原厂 dyld 和 launchd 可见 `retab`。[QEMU 动态 ELF 对照](work/ios26-26.0-20261214-r2/probe-1.json)在关闭 PAuth 时仅 `retab` 组触发 SIGILL。未运行 Apple 用户态，也未验证 SDM845 的指令能力或本机兼容路径。 |

26.1 保持待办。本轮没有修改启动链、系统卷、进程权限、注入或持久化缓存，也没有上机或调整功能评级。

### 26.0 至 26.4 分层验证

2026-12-14 · 最新为 26.1 R4、26.2 R5 与 26.4 R2。[任务清单](#260-至-264-任务清单) · [构建和复测说明](hakios-xnu-kernel/xnu26/README.md) · [直接冷起](work/ios26-26.2-20261214-r4/evidence.md) · [着色器编译](work/ios26-26.4-20261214-r2/evidence.md)

| 范围 | 已有证据 | 下一步 |
|---|---|---|
| 26.0 R3 | [MIG、spawn 与只读预检](work/ios26-26.0-20261214-r3/evidence.md)。实读供体 11 个 MIG 调用编号与链接表一致。原厂 launchd 有三处 Exclaves 包装调用。 | 链接的 trap 88 返回不支持。观察到 exclaves-boot 任务启动，仍未证明具体调用及完整语义。16.5 原归档仍缺失。 |
| 26.1 R1–R3 | [首次定位](work/ios26-26.1-20261214-r1/evidence.md)簇类型和 4500 B 行跨度引起的异常，虚拟行跨度改为 4512 B。[重建](work/ios26-26.1-20261214-r2/evidence.md)使用真实 UTC。[R3](work/ios26-26.1-20261214-r3/evidence.md)通过 18 项主机测试、原始构建、judge、ARM64 链接、板型表与 QEMU。 | QEMU 使用 PPI 27，fajita 仅进入板型表，功能位为 0。保留 SDM845 的 19，补 BQ27441、两组 TSENS、停止策略、RAM-only USB 与交还。 |
| 26.1 R4 | [电池与温度诊断](work/ios26-26.1-20261214-r4/evidence.md)通过 83 个实际驱动主机用例、200 次并发退出、ARM64 构建、judge 与链接。修正错误发布电池邮箱后，8 次 QEMU 验证单盘、双盘、动态程序和机型不符提前停止。 | 虚拟机没有真实采样，EFI 仅限 QEMU。手机需要独立的禁写 USB 通道、连续内存、实测 GPIO55/56 恢复和硬件交还。当前不能用于启动手机。 |
| 26.2 R1–R2 | [静态双盘](work/ios26-26.2-20261214-r1/evidence.md)与 [23G90 dyld](work/ios26-26.2-20261214-r2/evidence.md)在单核和四核均通过。arm64e 与 arm64 两种父子进程均正常退出。 | 该组 PID 1 是诊断程序。需在实际 SDM845 验证指令、内存和用户态，不能外推 QEMU。 |
| 26.2 R3 | [三卷只读切根](work/ios26-26.2-20261214-r3/evidence.md)已复现。补同一供体的机型字段后，hw.target 从 EINVAL 变为 V57AP。直接启动原厂 PID 1 仍发生 Preboot 25、无 dyld 缓存和 panic。先运行动态程序的对照观察到 27 个不同启动任务开始，约 192 秒时原厂 launchd_cache_loader 报 `Unable to find AMFI` 后触发 panic。 | 先区分卷角色、文件系统查询与共享区首次映射，复测直接冷起。保留原厂校验要求，待具备兼容的完整性验证条件后再验任务缓存加载、两个容器服务、runningboardd、XPC 与退出。 |
| 26.2 R4、26.0 运行核对 | [查找跟踪与只读挂载](work/ios26-26.2-20261214-r4/evidence.md)保留根卷原条目，原厂 PID 1 首次打开并映射主缓存和 83 个子缓存。四核直接冷起同样到达 27 项任务，[跟踪](work/ios26-26.2-20261214-r4/long/selected.log)命中 trap 88 入口。 | Preboot 25 仍在。原厂任务缓存加载器报缺 AMFI，信号 6，panic 后还有早期异常。错误软链拒绝交接后，卸载最后见 /dev，靠限时器返回。需查完整性服务、trap 调用方和正常结束路径。 |
| 26.2 R5 | [两次负例跟踪](work/ios26-26.2-20261214-r5/evidence.md)定位到切根后根卷持有的设备 I/O 引用。卸载 `/dev` 时同一节点计数为 2，进入 vnode_drain 等待。 | 两次均由限时器收回。候选补丁只在隔离目录完成源码组装，差异文本比较失败，尚未编译或复测。 |
| 26.3、26.4 R1 | [依赖与着色器](work/ios26-26.3-26.4-20261214-r1/evidence.md)。45 个入口无未定位强依赖，12 个弱路径未找到。修复主机通用 metallib 切片和失败清理，实物 189 个函数两种解析一致。 | 核实服务条件与弱路径的实际使用，先验真屏软件合成、RMI4 和设置，再验 A630 编译、渲染、交还和历史功能。未部署 26 插件。 |
| 26.4 R2 | [23G90 编译与像素对照](work/ios26-26.4-20261214-r2/evidence.md)。修正基本块标签、LLVM 参数属性对照和新版二维纹理读取。189 个函数读取一致，A630 主机编译由 157 个增至 173 个，20 组 softpipe 像素和 6 个拒绝样本通过。 | imageblock 仍有 16 个计算内核不支持。旧版 featureProfile 不能证明 23G90 的路径选择。没有实机插件、GPU 渲染或恢复验收。 |

手机本次在原厂 Fastboot 只查到电压与电量状态标志，实际电量百分比和芯片温度均不支持。没有本轮物理冷启动确认。当前 EFI 明确拒绝手机，未执行 boot、切槽或分区写入，未改 `device.conf`。14.002 GiB 原卷采用 QEMU 文件映射，不能在 8 GiB 手机上照搬全驻留方案。

### 每轮门控

- 改镜像、内核或配置前先归集同链路全部异常，逐层核对静态产物、启动挂载及 LaunchDaemons/XPC、权限与进程注入、`/private/var` 缓存、最终消费进程。图形链单独回读 `/etc/inject.conf`（< 511 B）和 `ca_metallib` 配套。用 `hakios.cache_migrate.h` 按影响范围处理可再生的 MobileGestalt、LaunchServices 和图形缓存。持久化独有异常先用候选数据卷的真实状态做短时零刷写抓包，再决定修复。[工作区约定](AGENTS.md) · [显示专项](hakios-xnu-kernel/docs/fajita-wallpaper-native.md)
- 真机逐轮确认新物理冷启动，核验设备、哈希、合成参数、禁写 loader 的 `ram-only=1`、新会话和时限。每个会话只运行一次内核。记录电量与温度，未知读数标【待核】，电量低于 20% 或芯片温度超过 95 ℃ 时停止。每轮独立保存命令、主/live 日志、异常、截图、资源交还与前后完整性到 `work/ios26-<阶段>-<轮次>/`。先解决目标链路的全部异常并用证据归因其余报错，再申请持久化验收。[既有适配操作手册](#操作手册每次上机前看) · [原生存储与恢复](hakios-xnu-kernel/docs/fajita-storage-native-ufs.md)

## 参考：dipper-xnu（小米 8，SDM845）

https://github.com/youzjuzi/dipper-xnu ，提交 `4e82c70`（2026-10-31），浅克隆在 `../ext/dipper-xnu`（项目目录外一层，只读，未运行其中任何脚本）。
同为 SDM845 + A630 + WCN3990，已到 SpringBoard，触控、GPU、Wi-Fi、亮度、音量键、手电、振动、电量可用。启动走 edk2-sdm845 UEFI，不是 U-Boot。

- **基线不同**：基于上游 `8e61187`（10-22），这个提交不在上游现在的历史里（上游改写过历史）；驱动当时在 `bsd/dev/redwood_*.c`，现在上游是 `drivers/hakios.*.c`。补丁不能直接打：试打 `hackios-kernel.patch` 到 `63fc2b4`，新增文件能打上，`loader.c`、`efi.h`、`xnu-build.sh`、`lx_base.c` 共 17 个 hunk 冲突。只能按功能手工移植
- **许可**：内核和 loader 改动是 APSL 2.0（与上游相同）；`mi8_a630_hw_init.inc` 来自 Linux，GPL-2.0，和 APSL 内核组合后不能分发二进制（自己编自己用可以）

已经印证的：
- 计时器：它的 `gic_v3_irq.c` 修复和我们的几乎一样（它用 boot-arg `vtimer_intid=`，我们用 DT 属性），19 号是它实测的（EXP-0028）。可以改成同时支持两种，方便将来合并
- 它的 loader 注释说，副核运行时「`the kernel has logged 0 bytes`」只反映内核的屏幕输出，所以它对 dipper 关了 `log_other_cpu`。我们 `bootcpu=1/7` 的「0 字节」很可能也是假象，不代表内核没跑
- 核类型：part `0x803` = Silver（core 0–3），`0x802` = Gold（core 4–7）
- 它对 dipper 设了 `no_log_write`（小米 8 的 logdump 存着 Android 数据）。6T 的 logdump 原本全零，暂时保留写入，但记一笔

可移植到 6T 的（阶段 4 时逐个搬，地址一律对照 6T 的 DT 重新核实）：

| dipper 文件 | 内容 | 对 6T |
|---|---|---|
| `osfmk/arm/io_map.c` | `IO_MAP_SIZE` 8 MB → 32 MB（GPU + 显示 + modem + Wi-Fi 同开时 panic，EXP-0214）| 必需，阶段 4 开多个驱动前就要改 |
| `mi8_adreno.c`、`mi8_a630_hw_init.inc` | A630 GPU 唤醒和初始化 | 同一颗 GPU，直接相关；GPL 部分注意许可 |
| `mi8_rproc.c`、`mi8_glink.c`、`mi8_hostsvc*`、`mi8_wlfw*` | SDM845 远程处理器（MBA/MPSS）、GLINK、WCN3990 的 WLFW | 同 SoC、同 Wi-Fi 芯片，直接相关 |
| `hackios-kernel.patch` 的 `wifi/lx/*ath10k*` | ath10k 兼容层 | 能直接打上 |
| `MiniIOMobileFramebuffer.cpp` | 参考机型的 SDM845 DPU 原生翻页 | fajita 实测为 CTL0→LM0→PP0→DSI0 命令模式，沿用单块 boot framebuffer；PP0 external TE=0，见 `logs/221106-run.log` |
| `redwood_buttons.c` | PM8998 PON + PM8998 GPIO6 | 6T 音量上也是 PM8998 GPIO6，电源键是 PON；音量下 6T 是 GPIO5 |
| `redwood_haptic.c` | PMI8998 haptics（LRA） | 6T 同为 PMI8998，参数要按 6T 核对 |
| `redwood_torch.c`、`redwood_cpufreq.c` | 手电、调频 | 待看 |

不能用的：
- `mi8_fts.c`（小米 8 的触控），6T 是 Synaptics RMI4
- 电量：它读 PMI8998 电量计；6T 上游 DT 用的是 `bq27441_fg`（TI，I2C）。这解释了「主线 DT 里 PMI8998 电量计是 disabled」
- 分区布局、edk2 平台补丁（我们走 U-Boot，已经能用）

## 参考 `pixel3-ios`（SDM845 + iOS 16）可借鉴适配路线（P1–P6 及扩展项）

基于本机只读参考仓 `pixel3-ios`（同款 SDM845 / Adreno 630 + iOS 16），将对 `fajita` 移植有直接收益的项目纳入分阶段计划：

| 编号 | 模块 | 参考补丁 | 状态 | 当前结论与待办 |
|---|---|---|---|---|
| **P1** | 控制中心原生亮度滑块（`fb_dcs=3` `AppleARMBacklight`） | `0150` / `0170` / `0179` | `进行中` | 已按 iOS 16 契约裁剪 `AppleARMBacklight` 属性表，但 `p1p2-phone-20261206` 实测 `backboardd` 仍在 `CBU_ShouldWaitForALS` 5 秒超时后立刻 `SIGSEGV`（`fb_dcs=2` 稳定可进桌面）；需进一步对照 `0170` 与 `CoreBrightness` 缺失 ALS 路径根治崩溃 |
| **P2** | Adreno 630 GPU 动态调频 + 完成中断 + 延迟清理 | `0198` / `0151` / `0162` | `进行中` | `0198` `gpu_dcvs=1`（257–710 MHz + 1 s 触控提频）已在真机日志证实拉起（`mi8gpu: DCVS dynamic thread active`）；待补 `0151` 硬件完成中断替代 200 µs 轮询与 `0162` 延迟清理 |
| **P3** | SDM845 空闲功耗与隐藏 CPU 杀手排查 | `0200` / `0210`–`0213` | `部分完成` | 已核实 `init.c` 已屏蔽 `BTAudioHALPlugin.driver`（无 1.2 核空转）、`hakios.buttons.c` 无 `delay(1)` 唤醒风暴，`cpufreq=2` 动态调频已生效；`0210` `PSCI CPU_SUSPEND` 因 RAM-only 模式下 Core 0 驻留 `xnuloader` 无法整簇掉电，留待持久化阶段评估 |
| **P4** | SDM845 ADSP 音频外放（解阻 `FA_BUSY` + TFA9894） | `0186` / `0187` / `0190` / `0191` | `进行中` | 已在 `devices/fajita/drivers/audio/hakios.adsp_sdm845.c` 新增 opt-in `audio_adsp_xo_skip=1`（绕过 RAM-only 下 XO `FA_BUSY`）；待编独立音频内核实测 ADSP `READY`，随后联调 GLINK/APR/Q6 与 6T 单颗 TFA9894（I2C4 `0x34` / QUAT_MI2S） |
| **P5** | SDM845 DPU 4.0 零拷贝直扫 IOSurface | `0145` / `0154` / `0157` / `0159` / `0160` / `0189` | `待办` | 需改造 `MiniIOSurface` 4 GiB 以下物理连续缓冲池 + 6T 单 LM QSEED3 硬件缩放（`750×1624 → 1080×2340`）与退出恢复；当前 M2+M4（`fb_flip=2 fb_rows=1`）空闲 `driver_us` 已降至 2.7–4.6 ms，作为后续独立专项推进 |
| **P6** | SDM845 USB CDC-ECM 实时网口 + `bluesh` 热调试 | `0108` / `0122` / `0124` / `0176` | `跳过（RAM-only 互斥）` | DWC3 `0x0a600000` / QUSB2 / SMMU `0x740` 参数可复用，但 RAM-only 下 Core 0 的 `xnuloader` 独占 USB 提供日志与 `oem stop`，留待持久化启动模式启用 |
| **P7** | Keychain 持久化、自签名 App 安装（`installd`）与 8 核启动页表修复 | `0111` / `0181`、`0164` / `0214`、`0117` | `待办` | 逐项核对与 `hakios-xnu-kernel` 现有 userland/pmap 差异后择优合入 |

## 待核实

- [ ] 仓库 `tools/` 下的脚本还没全部读过（GitHub API 目录树截断在 1000 条）
- [ ] Silicium 有没有 fajita 分支或社区移植
- [ ] 计划里列出的所有寄存器地址，用 fajita.dtb 核对
- [x] 触控的总线：Synaptics RMI4，I2C，`i2c@a90000`，地址 0x20（IC 具体型号仍未知）
- [x] 主线设备树里 PMI8998 电量计是 `disabled`：6T 用的是 `bq27441_fg`（TI，I2C，上游 `sdm845-oneplus-fajita.dts`），见「参考：dipper-xnu」
- [ ] SPMI arbiter 的版本（v3 还是 v5）：要读硬件寄存器才能确认
- [ ] `fastboot reboot` 之后为什么停在 fastboot：11-08 用 xl 观察到，loader 的 `fb reboot` 也一样停在原厂 fastboot，用户手动开机才进 Nura。可能和 ABL 的 reboot reason / misc 有关，未查
- [ ] 6T 的 hypervisor 是否提供 loader 用的看门狗 SMC（`VIRT_WDT_*` `0x86000005`–`0x86000008`）：目前对 fajita 关闭，挂住只能手动重启
- [ ] 其余硬编码了 SC7280 中断号或寄存器的内核代码：计时器之外，还要查 `MiniIOMobileFramebuffer`（已确认只在 `-sc7280-` 时读 DPU）和各驱动的 SPI 中断号
- [ ] GIC 的具体型号（`GICD_IIDR 0x200243b`）
- [ ] `boot_a` 里到底是什么（xz 压缩数据，带 Android 构建指纹）。槽 a 标为不可启动，暂时不碰
- [ ] 阶段 6 的分区方案：userdata 里已经是 Nura，f2fs 缩容不适用。可选办法是缩小 Nura 的 ext4 再切出空间，或者干脆跳过阶段 6

## 进度日志

| 日期 | 内容 | 结果 |
|---|---|---|
| 2026-12-14 | iOS26 分支提交前复核 | [7 个补丁的严格应用检查](work/ios26-publish-20261214-r1/check-patches.log)通过，[9 个目标文件](work/ios26-publish-20261214-r1/assembled.sha256)与对应源码一致。R5 的差异文本比较失败记录保留。APFS 修复尚未编译、运行，阶段状态不变。 |
| 2026-12-14 | iOS 26 任务标记与 26.2 R5 | 按证据勾选[26.0 至 26.4 的子任务](#260-至-264-任务清单)。[R5](work/ios26-26.2-20261214-r5/evidence.md)定位卸载等待，修复待验。26.2 仍受阻，其他四阶段进行中，未升级设备评级。 |
| 2026-12-14 | iOS 26.1 R4、26.2 R4、26.4 R2 | [健康保护](work/ios26-26.1-20261214-r4/evidence.md)通过主机与 QEMU 对照。[原厂 PID 1](work/ios26-26.2-20261214-r4/evidence.md)可直接加载缓存，观察到 trap 88 入口。四核长测仍因缺 AMFI 触发 panic。[A630 主机编译](work/ios26-26.4-20261214-r2/evidence.md)通过 173/189，未上机。三卷和五个稳定产物哈希一致。 |
| 2026-12-14 | iOS 26.0–26.4 分层适配 | ABI 核对、ARM64 链接、单核和四核 QEMU 静态及动态样本通过。原厂 launchd 冷起失败，对照组在任务缓存加载时因找不到 AMFI 触发 panic。首屏与 Metal 仅查资源和主机解析。手机仅原厂 Fastboot 只读查询。[记录](#260-至-264-分层验证) · [原厂 PID 1](work/ios26-26.2-20261214-r3/evidence.md) |
| 2026-12-14 | 26.0 R2 供体复核 | 整包、三个成员和 APFS 哈希通过，核对 83 个子缓存、34 个启动任务和 9 个 ABI 表项。Windows 与 WSL 各 15 项测试通过。QEMU 的 Linux 动态程序完成 PAuth 对照。原厂用户态未运行，未上机。[静态结论](#260-供体与用户态静态核对) · [证据](work/ios26-26.0-20261214-r2/evidence.md) |
| 2026-12-14 | 26.0 首轮离线验证 | 23G90 清单核对通过，整包待核。Windows 和 WSL 各 9 项合成测试通过，补齐清单所列 redwood 后项目检查 4/4 通过。K90 和 Linux 参考树各重放两次。Linux ARM64 对照内核链接、judge、单核和四核 QEMU 通过。trap 88 功能、16.5 包内基线及本机启动链仍待核。[分层结论](#260-首轮离线结果) · [证据](work/ios26-26.0-20261213-r1/evidence.md) |
| 2026-12-10 | 建立 iOS26 分支与适配计划 | 顶层及内核仓已建立本地 `iOS26`，设备指针固定 `69b606c`。记录 23G90 / XNU 12377 候选基线和 26.0–26.5 验收顺序。版本输入待冻结，构建与上机待验证。[适配计划](#ios-26-分支适配计划) |
| 2026-12-08 | **原生墙纸 RAM R6 两页锁屏出图** | 约第 89 秒 slot 0 与第 80 秒的暗帧逐字节相同，slot 1 已有彩色墙纸。约第 103 秒两页壁纸区 21,240 点逐点相同。再次确认 `360×780` 宿主与 `1080×2340` 快照。R5 的 7 条目标异常和两次 CoreTelephony 查找失败仍在。设备按时返回，交还通过，芯片最高 38.4 °C，零分区写入。[R6 证据](work/wallpaper-ram-native-20261208-r6/evidence.md) |
| 2026-12-08 | **原生墙纸 RAM R6 双缓冲诊断包备妥** | R6 在禁写 loader 增加严格校验的第二页读取，沿用 R5 内核、载荷和原生参数。主机命令、两路截图、UEFI 链接及防写预检通过。待新物理冷启动做两页对照与终态核对。[R6 手册](work/wallpaper-ram-native-20261208-r6/runbook.md) |
| 2026-12-08 | **原生墙纸 RAM R5 出现完整锁屏画面** | 三张截图显示默认锁屏壁纸，前景层遮住部分时钟。SpringBoard 的锁屏宿主图层为 `360×780`、不透明度 1，显示路径中快照为 `1080×2340`。R5 末次实际选槽为 1，原截图只读 0，R4 近黑原因仍待核。墙纸验收脚本仍受阻，R5 交还正常且零分区写入。[R5 证据](work/wallpaper-ram-native-20261208-r5/evidence.md) |
| 2026-12-08 | **锁屏图层诊断 R5 离线通过** | 复用 R4 loader、内核和 system APFS，仅在 RAM root 启动既有 SpringBoard 图层诊断。arm64 探针链接、通知失败路径、root APFS 逐项读回、XNUP 与运行器预检通过。下一轮核对锁屏图层透明度、尺寸、宿主 context 和提交次数。待新物理冷启动与单次 RAM 授权。[R5 手册](work/wallpaper-ram-native-20261208-r5/runbook.md) |
| 2026-12-08 | **原生墙纸 RAM R4 锁屏验收受阻** | 同内核与系统卷关闭自动解锁。第 100 秒锁屏时钟和控件近黑，整帧 RGB 最大值 2/255，墙纸区 21,240 个样本均为零。日志显示已解除消隐，亮度系数报告为 1。重现 R3 的墙纸链异常。完整终态返回，GPU/DPU 交还通过，SOC 100%，芯片最高 37.4 °C，零分区写入。锁屏、最终画布和持久化待验收。[R4 证据](work/wallpaper-ram-native-20261208-r4/evidence.md) |
| 2026-12-08 | **原生墙纸 RAM R3 主屏出图，R4 锁屏包备妥** | R3 禁写运行 120 秒。第 102 秒原生主屏壁纸可见，扩展分配未见 `1×1`，WallpaperKit 精确类名与最终画布仍缺证据。PosterBoard 描述符、配置、快照与 Proactive 异常已归集，更新后的检查器在 R3 日志复放捕获 11 条墙纸错误。GPU/DPU 交还通过，SOC 为 100%，芯片最高 36.5 °C。R4 复用同一内核和卷，关闭自动解锁，禁写回归与最长参数 607 字节均通过。两轮均无物理分区写入，R4 待单独真机确认。[R3 证据](work/wallpaper-ram-native-20261208-r3/evidence.md) · [R4 手册](work/wallpaper-ram-native-20261208-r4/runbook.md) |
| 2026-12-08 | **墙纸禁写 RAM R2 截断保护触发** | 候选卷在 64.125 秒内进 RAM。准备脚本漏计 `battery_shared_pa` 前缀，完整参数为 `614/607 B`，loader 以 `not-started 0 0` 拒绝启动，锁闩已用，无分区写入。R3 用实际 C 片段校验参数，复现 R2 拒绝并覆盖容量边界，保持 R2 flags 和原镜像、缩短诊断版本字段。R3 待新物理冷启动。[R2 原始日志与原因](work/wallpaper-ram-native-20261208-r2/evidence.md) |
| 2026-12-08 | **墙纸禁写 RAM R1** | 真机 `ram-only=1`，完整候选系统上传至 `md0`，`/private/var` 在 RAM。WindowServer 实测 `1080×2340 @3x`，`backboardd` 获得原生 surface。`buttons=0` 未发布只读 PMIC 读取函数，运行期 SOC 缺失，约 34 秒 stop。终态 `returned 632892 0`，完整日志、GPU SMMU 与 DPU 恢复通过。R2 准备 `buttons=1 buttons_steps=2`。墙纸可见性和持久化仍待验证，未刷写。[R1 证据](work/wallpaper-ram-native-20261208-r1/evidence.md) |
| 2026-12-08 | **`wallpaper-native-20261208` 原生墙纸候选** | 已从实装读回和内置参数核对 `750×1624 @2x` 用户态模式与缺失的 `wallpaper_freeze=1`。从 iOS 16.5 `7400` 的 `375×812 @3x` 模板生成 `360×780 @3x`，保持集合索引，复核候选 APFS 原有 `67,104` 个条目并仅加 `22` 项。启动镜像候选保留原 loader、内核与 ramdisk，仅追加真实面板几何参数。U1 候选与原基线干跑通过。真机零部署，`1×1` 上游触发、可见画面、配置持久化与 GPU/触控回归均待验收。[根因与依赖](work/wallpaper-native-20261208/ROOT_CAUSE_ANALYSIS.md) · [验收状态](work/wallpaper-native-20261208/FINAL_STATUS.md) |
| 2026-12-08 | **精简增强版系统卷真机验收通过（`r17g` + `system-enriched-r17g.apfs`）与壁纸排查暂搁置（`r17h`/`r17i`/`r17j`）** | ① 35 s 只读诊断（[final-log-var-caches.txt](work/diag-var-caches-20261207/final-log-var-caches.txt)）拿到 `/private/var` 真实缓存路径后，`r17g`（`ebbfa11c...76cb`）在 `hakios.cache_migrate.h` 补齐 `/Applications` 指纹与 6 处 `lsd`/`IconsCache`/`InternalDaemon`/`FrontBoard`/`IconState`/`installd` 缓存路径，GCC+ASan/UBSan 6/6 通过并刷新 `boot_a`，23 个已删 Apple App 图标清除且原有数据完好；② U1 无损刷入增强系统卷 `system-enriched-r17g.apfs`（`2,524.4 MiB`，SHA-256 `c0e56484...64e4a`，`APPLY_PASS`，[报告](work/fajita-r17-package-20261207/u1-enriched-apply/update-report.json)），用户真机验收中文拼音词库、辅助功能、完整高清 Emoji 与相册基础编辑均好用；③ 桌面壁纸与 Safari 长按 `SIGSEGV`：95 s 抓包定位 `PosterBoard` 缺 Metal 循环崩溃与 `CollectionsPoster` 缺 `com.apple.mobileassetd.v2`，`r17h`/`r17i` 依次修复 `PosterBoard` 零崩溃（`metal_poster=1`）并移除循环崩溃的 `syncdefaultsd`、补齐 `mobileassetd`，`r17j`（`1625cf25...d363`）在 `inject_sb.c` 接入 `1080×2340` 静态 PNG 壁纸与 `wallpaper_freeze=1`，但真机实测壁纸仍未显示，暂搁置留档；④ 完成工作区 Git 仓库化文件（`README.md`/`.gitignore`/`.gitattributes`/`LICENSE`/`SECURITY.md`/`scripts/`）与 `AGENTS.md` 第 9 条三道硬性门控升级。未执行 `git init` / `git commit` / `git push`。 |
| 2026-12-07 | **N7 / U1 无损系统卷更新首次真机全绿通过（移除 23 个 Apple App，`APPLY_PASS`，N7 结项）** | `update_system_keep_data.py` 仅执行 Stage 3 写入精简系统卷 `system-slim-r17e.apfs`（`2,234.9 MiB`，缩减 200 MiB），三道防线实机全绿：写前后读回 `LBA 6,057,472` 93 GiB 日志 HFSX 卷头（`HXv5`、`0x80002100`）SHA-256 `7fdcf5f7...4997` 逐字节一致，`boot_a`（`r17e`）、`boot_b`、`userdata` 与 GPT 均零改动。已重启进入精简版独立 iOS 16.5；未提交推送。[真机无损更新报告](work/fajita-r17-package-20261207/u1-slim-apply/update-report.json) |
| 2026-12-07 | 抓包定位「文件/地图/天气」根因并无损刷入 `r17d`（`boot_a` 读回通过） | 120 s 真机日志定位：①「文件」缺 `com.apple.bird`/`com.apple.kvsd` LaunchDaemon，已补入 `com.apple.bird.plist` 与 `com.apple.syncdefaultsd.plist`；②「地图」因未开 `metal_all=1` 拿不到 GPU 设备，已开启 `metal_all=1`；③「天气」报 `failed lookup: com.apple.fairplayd`，确认为 Apple WeatherKit 硬件 FairPlay 鉴权限制。`hakios-fajita-install-r17d.img`（`4efd4cc4...1733`）刷入 `boot_a` 并逐字节读回一致（`4273 mV`），已重启进入独立 iOS 16.5，`darwin`/`boot_b` 零改动。待用户现场验收；未提交推送。[刷入结果](work/fajita-r17-package-20261207/flash-r17d/result.json) |
| 2026-12-07 | 无损刷新 `boot_a` 为 `r17c`（修复「iPhone 储存空间 / 关于本机」真实容量显示）并读回通过 | `inject_tweaks.c` 新增 `STStorageDiskMonitor`/`STStorageSpace` 与 `MGCopyAnswer("DiskUsage")` 实时 `/private/var` 容量桥接，ARM64 编译零警告并打包 `hakios-fajita-install-r17c.img`（`7c3d8873...9e8b`）；`flash_boot_a_r17c.py` 退出码 `0`（`4284 mV`），`boot_a` 逐字节读回一致并重启进独立 iOS 16.5，`darwin`/`boot_b` 零改动。待用户现场验收容量显示；未提交推送。[刷入结果](work/fajita-r17-package-20261207/flash-r17c/result.json) |
| 2026-12-07 | 修复 `r17` `write_first` 兼容 bug（`r17b`）+ 完成 U4 全盘扩容至 `105 GiB`（`~100 GB` `/private/var`） | 修复 `hakios.ufs.c:2931` 兼容 `loader-install.efi` 的 `write_first=2042368`（5 套 UFS 主机测试通过），编出 `r17b`（`ac68f4f3...8ede`）；经用户确认执行 `expand_to_105g.py` 退出码 `0`：主备 GPT 双副本验证 `darwin=2911744..30437370`（105 GiB）+ `userdata` 5 GiB 占位、格式化 93 GiB（`99.86 GB`）日志 HFSX、Stage 3 写入系统 APFS（`fnv f000348b00b40477` + 写前后 HFSX 头一致）及 `boot_a` `r17b` 逐字节读回全通过，已自动重启进独立 iOS 16.5。待用户核验储存空间显示与持久化；未提交推送。[扩容结果](work/u4-expand-110g-20261207/run-01/result.json) |
| 2026-12-07 | 无损刷新 `boot_a` 为 `r17` 并逐字节读回验证通过，已切槽 `a` 重启 | 原厂 fastboot 核验 `sdm845`/`unlocked=yes`/`4292 mV`，`flash_boot_a_r17.py` 退出码 `0`，经 `xnuloader` 读回 `boot_a`（`33,366,016 B`，SHA-256 `0a8f451d...b7a`）逐字节一致，已设槽 `a` 重启进入独立 iOS 16.5；`boot_b`、`darwin`（含 `+12 GiB` HFSX 用户数据）、`userdata` 与 GPT 均未改动。待用户反馈独立开机验收结果；未提交推送。[刷入结果](work/fajita-r17-package-20261207/flash-r17/result.json) |
| 2026-12-07 | 新一代装机基线 `r17` 离线构建、打包与 U1 Dry-Run 校验通过 | 完整继承 r16 基线并合入 N5.2 HFSX 日志同步修复、N5.2–N5.4 原生 UFS 五重门控（默认 `ufs_native_write=0`）及 U3 `init.c` 跨版本缓存迁移；`hakios-kernel-opios-r17`（`judge=0`）通过 15 项特征校验，`root-install-zhcn-r17.apfs` 完整保留 587 条目（仅更新 `/sbin/init`），打包产物 `hakios-fajita-install-r17.img`（`33,366,016 B`，SHA-256 `0a8f451d...b7a`）通过 Android v1/HKUB/XNUP 回读与 U1 `--boot-only` `DRY_RUN_PASS`，七份 r16 归档未变。未触碰手机，未提交推送。[r17 离线证据](work/fajita-r17-package-20261207/evidence.md) |
| 2026-12-07 | N5.4 生产 `+12 GiB` 原生可写 HFSX 五重内核门控与安全手册离线交付 | 在 `hakios.ufs.c` 新增默认关闭的 `ufs_native_write=1` 生产数据卷门控（需 `ufs_write=1` + `BLOCK_UFS_N5_BOUNDED_WRITE` + 系统/数据零重叠 + 双路 `HXv5` 日志卷头与精确块数匹配 + 硬件 LBA 白名单锁定，`/dev/ufs_darwin_sys` 保持只读）。5 套 UFS GCC+ASan/UBSan 单测（含 `ufs-n54-prod-gate-test.py` 7/7）与 4 项仓库检查（408 参数）全绿。未触碰手机，生产切换待 U2 备份与单独授权。[N5.4 切换手册](work/native-ufs/n54-prod-hfsx/runbook.md) |
| 2026-12-07 | N7（U2 备份/恢复 + U3 `init.c` 跨版本缓存迁移）离线交付与验证 | U2 `backup_user_data.py` 7/7 故障注入单测通过（含真实 `vol-hdr.bin`）；U3 `hakios.cache_migrate.h` 接入 `init.c`，GCC+ASan/UBSan 5/5 通过、ARM64 `xnu-clang` 编译零警告、4 项仓库检查全绿（`boot-args` 407 参数同步更新）。未触碰手机，待后续实机升级验收。[离线证据](work/native-ufs/n7-lossless-update/evidence.md) |
| 2026-12-07 | **N6 R4 300 秒原生只读 APFS 长稳真机全绿通过（N6 结项）** | R3（`pack-01`）因误用 `mkidentity.py --placeholder` 导致 `launchd.darwin` 报 `hw.target: 22` 提前返回（UFS 5/5 与 DPU 恢复完好）；R4（`pack-02`）嵌入真实 `D22AP` 身份表后单次 300 秒 RAM-only 长稳全绿通过（`returned 1442041 0`，退出码 `0`，0 panic，七份 r16 归档一致）：`total_setup=6.797 s`、首个硬件翻页 `17.223 s`、UFS `31,949` 读 / `0` 错误（`239.6 µs`、`119.2 MiB/s`、5/5 交还）、DPU `2,198` 翻页 / `0` 超时、GPU SMMU/GMU 交还通过、峰值温 `43.3 °C`，170–290 s 稳态可用内存 `4,171–4,198 MiB` 无泄漏。10 组真机结项报告已生成。[R4 长稳证据](work/native-ufs/n6-phone-20261207-r4-soak300/evidence.md) · [10 组结项报告](work/native-ufs/n6-perf/report.md) |
| 2026-12-07 | N6 R2 常规 RAM 对照重复轮真机完成与 9 组基线汇总 | 单次 120 秒 RAM-only 对照轮完成（`returned 1442042 0`，0 panic，最高 39.4 °C，DPU 402 翻页零超时 + 恢复通过，GPU SMMU/GMU 交还通过，七份 r16 归档未变）。实测 `stage_system=77.359 s`、`total_setup_to_run=86.969 s`、首个硬件翻页 `15.818 s`（与 R4 仅差 12 ms）、50/110 s 可用内存 `2,504 / 1,767 MiB`。冻结脚本因非 verbose 无 `BSD root: md0,` 行退出，独立核验 `resident image ... 0x982f4000` 与全部指标通过。`analyze.py` 已更新 9 组基线报告。[R2 证据](work/native-ufs/n6-phone-20261207-r2-control/evidence.md) · [基线报告](work/native-ufs/n6-perf/report.md) |
| 2026-12-07 | N7 / U1 无损系统更新工具离线交付与故障注入验证 | 交付 `work/native-ufs/n7-lossless-update/update_system_keep_data.py`（默认 `DRY_RUN`，Stage 3 三道防线 + `--boot-only` 保留 `boot_b`），7 项主机故障注入单测、真实 r16 `vol-hdr.bin` 校验与真实 r16 产物 Dry-Run（余量 10.33 GB）全通过。未触碰手机，真机 `--apply` 待实际升级时单独授权。[离线证据](work/native-ufs/n7-lossless-update/evidence.md) |
| 2026-12-07 | N6 R1 性能与稳定性分析工具及 8 组真机基线汇总交付 | 编写 `work/native-ufs/n6-perf/analyze.py` 及单测，汇总 8 组真机终态日志（全零 panic、100% 交还）：原生显示组 3 轮均值 31,742 读/0 错误、延迟 252.9 µs、有效吞吐 112.2 MiB/s、峰值温 32.2–44.0 °C；R4 配对原生可用内存多 +2,451/+2,525 MiB。常规 RAM 重复轮次与长稳待补测。[N6 基线报告](work/native-ufs/n6-perf/report.md) · [N6 手册](work/native-ufs/n6-perf/runbook.md) |
| 2026-12-07 | N5.3 R2 真机静默闭环复测全绿（N5.3 结项） | 补齐 `fsync(dev_fd)` 后单次 45 秒会话全绿通过（`returned 32231 0`，退出码 `0`，0 panic，无 `MEDIA QUIESCENCE UNCONFIRMED`），完成 64 MiB 原生 HFSX 稀疏建卷、RW 256 KiB/`F_FULLFSYNC`、RO 校验与清零恢复，6/6 交还，最高 37.1 °C，七份 r16 归档一致。[R2 结项证据](work/native-ufs/n53-phone-20261207-r2-closeout/evidence.md) |
| 2026-12-07 | N5.3 R1 Phase B 真机跨冷启动 HFSX 持久化验真通过（静默门控告警退出 2） | 独立冷启动后确认 `pre=hfsx-64m`、只读挂载日志干净且元数据（`0640`）与 256 KiB 文件逐字节保留，完成二次读写与清零脚本（`returned 32278 0`，0 panic，6/6 交还，`36.5 °C`，七份归档未变）。因块设备清零 `pwrite` 后未先 `fsync(dev_fd)` 导致 `close()` 尾部脏写触发 `MEDIA QUIESCENCE UNCONFIRMED`（脚本如实退出 2，已在 `probe.c` 补齐 `fsync`）。[Phase B 真机证据](work/native-ufs/n53-phone-20261207-r1-phase-b/evidence.md) |
| 2026-12-07 | N5.3 R1 Phase A 真机 64 MiB 原生可写 HFSX 挂载与写入通过 | 单次 45 秒 RAM-only 会话（`returned 32103 0`，0 panic）。`/dev/ufs_darwin_data`（64 MiB，`LBA 24,669,696..24,686,079`，`pre=zero`）完成稀疏建卷、日志 HFSX 读写挂载、256 KiB + 元数据写入、`F_FULLFSYNC`、干净卸载与 6/6 控制器交还，无 `MEDIA QUIESCENCE UNCONFIRMED`，最高 34.8 °C，七份 r16 归档未变。待冷启动执行 Phase B 跨重启验真与清零。[Phase A 真机证据](work/native-ufs/n53-phone-20261207-r1-phase-a/evidence.md) |
| 2026-12-07 | N5.3 R1 64 MiB 独立原生可写 HFSX 验证包离线通过 | 新增 `native-ufs-hfsx-scratch-rw-v1`（`ufs_native_check=6`，64 MiB `darwin + 10 GiB` 空闲带），QEMU 通过 Phase A（稀疏建卷 + RW 日志 HFSX + 256 KiB/`F_FULLFSYNC` + 卸载）与 Phase B（跨引导 RO 持久化校验 + 二次 RW + 清零恢复），零 panic；主机、4 项仓库检查与封装回读全通过，待用户单独授权上机。[离线证据](work/native-ufs/n53-hfsx-scratch/evidence.md) · [方案手册](work/native-ufs/n53-hfsx-scratch/runbook.md) |
| 2026-12-07 | N5.2 R3 Phase B 跨冷启动持久化验真与清零恢复通过（N5.2 结项） | 独立物理冷启动后执行 `native-ufs-bounded-restore-v1`（`returned 30293 0`，0 panic）。确认 Phase A 荷载（`d03b662c856a031e`）跨冷启动 100% 持久保留，随后原生 `WRITE(10)` + `SYNCHRONIZE CACHE(10)` 恢复清零（`eb05052ea5b62325`），原生与 UEFI 独立读回及全部哨兵/HFSX 卷头一致，交还 6/6，最高 32.2 °C，七份 r16 归档未变。[Phase B 真机证据](work/native-ufs/n5-phone-20261207-r3-phase-b/evidence.md) |
| 2026-12-07 | N5.2 R3 Phase A 真机受限 64 KiB 原生 UFS 写入通过 | 单次 RAM-only 会话（`native-ufs-bounded-write-v1`，`returned 30259 0`，0 panic）。`darwin + 10 GiB` 64 KiB（`LBA 24,669,696..24,669,711`）前像全零，3 项越界负向自检拒写，真机原生 `WRITE(10)` + `SYNCHRONIZE CACHE(10)` 写入 `HKN5W01`（`d03b662c856a031e`），原生与 UEFI 独立读回及全部哨兵/HFSX 头 FNV 一致，交还 6/6，最高 30.9 °C，七份 r16 归档未变。待冷启动执行 Phase B 跨重启验真与清零恢复。[Phase A 真机证据](work/native-ufs/n5-phone-20261207-r3-phase-a/evidence.md) |
| 2026-12-07 | N5.2 R3 真机受限 64 KiB 写入/恢复方案与包离线通过 | 离线备妥 Phase A（`native-ufs-bounded-write-v1`）与 Phase B（`native-ufs-bounded-restore-v1`）两套独立 RAM-only 诊断包（EFI 写/刷缓存编译期排除，限定 `darwin + 10 GiB` 64 KiB 空闲带 `LBA 24,669,696..24,669,711`，前像防覆盖门控、越界负向自检、原生+EFI 双路读回及哨兵核验）。5 项主机测试、4 项仓库检查、`build-02` 链接与回读校验全通过，待用户单独授权上机。[离线证据](work/native-ufs/n5-write-r3/evidence.md) · [方案手册](work/native-ufs/n5-write-r3/runbook.md) |
| 2026-12-07 | N5.2 R2 HFSX 日志同步失败根治与 BSD 数据节点接入离线通过 | 根治 `hfs_journal.c`（提交前/释放空间后 `DKIOCSYNCHRONIZE` 失败设 `JOURNAL_INVALID` 并返回错误、`check_free_space`/`end_transaction`/`journal_flush` 传播 `EIO`）与 `hfs_vnops.c`（`hfs_fsync` 传播 `hfs_flush` 错误）；将原生写入后端接入 `/dev/ufs_darwin_data` 并加逐块目标范围审计（空范围保持只读）。主机 ASan/UBSan、4 项仓库检查、`build-04` arm64 链接与 `qemu-04` 8 组 HFSX 故障注入/重挂载一致性回归全通过（零 panic，七份 r16 归档未变）。真机写入待独立可弃用测试区授权。[离线证据](work/native-ufs/n5-write-r2/evidence.md) |
| 2026-12-07 | fajita r16 装机基线离线重打包 | 重封启动镜像并与 r16 装机归档逐字节核对，ZIP 中的启动镜像和 `darwin` 系统 APFS 读回 SHA-256 均通过，七份源归档校验一致。本轮只验证离线产物。[打包产物及证据](work/fajita-r16-package-20261207/evidence.md) |
| 2026-12-07 | N5.2 R1 写入后端和门控离线通过 | 原生 WRITE(10/16) 及范围内 SYNCHRONIZE CACHE、门铃前范围和 DMA 描述符校验、并发顺序、失败停用及超时槽隔离通过主机测试与目标链接。旧 EFI 代理统一数据写入下界，并传播 flush 失败。QEMU virtio 合成 HFSX 样本跨引导读回，脏日志仍拒绝。当前原生 profile 只读，现有 HFSX 用户数据范围未授权作测试区。[离线证据](work/native-ufs/n5-write-r1/evidence.md) |
| 2026-12-07 | N5 R1 真机原生 HFSX 只读通过 | 单次 45 秒 RAM-only。`darwin` +12 GiB 处的 HFSX 数据卷容量 21,476,913,152 B，从 `/dev/ufs_darwin_data` 只读挂载到诊断 `/private/var`。读取固定样本并正常卸载，`md0` 根保留。60 次原生读零错误、交还 5/5，终态完整无 panic。最高芯片温度 31.6 °C，运行期 SOC 缺有效样本。七份 r16 归档哈希一致。N5.2 写白名单与故障注入仍待。[真机证据](work/native-ufs/n5-phone-20261207-r1/evidence.md) |
| 2026-12-07 | N5 R1 原生 HFSX 只读验证包离线通过 | 复用 N2 R2 已验收的内核和 RAM-only loader。QEMU 从干净的 HFSX 测试卷只读挂载 `/private/var`，确认容量、读取固定样本并正常卸载。带待回放日志的对照卷拒绝挂载，`md0` 根保留，测试卷与七份 r16 归档哈希一致。真机数据后端及控制器交还待单次 45 秒验收。原生写入、barrier/flush 与持久化另验。[离线证据](work/native-ufs/n5-hfsx-readonly/evidence.md) |
| 2026-12-07 | N4 R4 常规 RAM 对照通过并结项 | 两组同内核单次 120 秒，均到实体屏 SpringBoard 并通过交还。对照整卷 USB 76.141 秒，首个硬件翻页为 XNU +15.830 秒。原生组 50／110 秒可用内存多 2,451／2,525 MiB。冻结脚本因 `BSD root` 缺行退出 2，依据选根代码与原始启动证据复核 `md0`。对照外部耗时为现场粗估，七份 r16 归档哈希一致。[R4 配对结项](work/native-ufs/n4-phone-20261207-r4-control/evidence.md) |
| 2026-12-07 | N4 R4 原生组真机通过 | 单次 120 秒 RAM-only 从只读 UFS APFS 根到实体屏 SpringBoard。用户计时约 2 分钟，首个硬件翻页观测为 XNU +17.245 秒并在终态留存。DPU 扫描地址恢复且 flush 清零，GPU 与 UFS 交还通过，31,561 次原生读零错误。七份 r16 归档哈希一致。下一轮测常规 RAM 对照的启动和 VM。[R4 原生组证据](work/native-ufs/n4-phone-20261207-r4-native/evidence.md) |
| 2026-12-06 | N4 R4 首个翻页留存离线通过 | 将第一条 DPU latch 样本发布到退出路径并写入终态。保留 R3 已验收的 loader、根盘和参数。主机分支、arm64 链接、两组封装读回和本地预检通过，待真机。[R4 离线证据](work/native-ufs/n4-r4/evidence.md) |
| 2026-12-06 | N4 R3 真机原生组确认 DPU 交还 | 单次 120 秒 RAM-only 从原生 UFS 的只读 APFS 根到实体屏主屏。DPU `SRC0_ADDR` 从 `0x9de00000` 恢复为 `0x9d400000`，`CTL_FLUSH=0`。GPU 收净，32,300 次原生读零错误，UFS 交还 5/5。完整日志无 panic，七份稳定归档一致。首个 latch 缺失导致验收脚本退出 2，实体屏计时与常规 RAM 对照待测。[R3 真机证据](work/native-ufs/n4-phone-20261206-r3-native/evidence.md) |
| 2026-12-06 | N4 R3 配对诊断包离线通过 | DPU 退出验证 flush 清位和扫描地址读回，记录首个翻页观测。原生与常规 RAM 组使用同一份内核与 r16 用户态，均通过封装读回和本地预检。QEMU 常规 RAM 路径拉起 SpringBoard 并完整返回。真机交还、实体屏计时、配对 VM 数据待测。[离线证据](work/native-ufs/n4-r3/evidence.md) |
| 2026-12-06 | N4 R2 真机只读 APFS 根到实体屏 SpringBoard 通过 | 单次 120 秒 RAM-only。A630 从 md0 读到三份固件，639 次 GPU 提交、407 次翻页、零超时，用户看到主屏。GPU 队列收净、GMU 复位和 SMMU 13 项恢复通过。31,365 次原生 UFS 读零错误、交还 5/5，终态完整无 panic。内核 uptime 274 ms 时移交 init。DPU 回退读回、首次可见画面计时与同条件 RAM 对照待测。[R2 真机证据](work/native-ufs/n4-phone-20261206-r2/evidence.md) |
| 2026-12-06 | N4 R2 原生只读根与显示测试包离线通过 | 复用 N2 R2 内核、R1 启动程序和 r16 小盘。将三份 A630 固件放入首个 APFS 容器，冻结内核的宿主读取代码逐字节比对通过。沿用 r16 Metal 和 DPU 双缓冲配置，完整启动参数最多 595/607 B。六种 RAM-only profile、目标封装与本地预检通过。R2 实体屏、GPU/DPU 恢复及并行 UFS 交还待真机。[R2 离线证据](work/native-ufs/n4-root-boot/r2-evidence.md) |
| 2026-12-06 | N4 R1 真机通过原生 APFS 只读根启动 | 单次 120 秒 RAM-only 从 `/dev/ufs_darwin_sys` 换根，PID 1 接手，RAM `/private/var` 挂载，launchd 拉起 SpringBoard PID 8。31,511 次原生读、0 错误，UEFI 列表交还 5/5，定时返回且完整终态无 panic。R1 实参为 `gpu=0 metal=0`，backboardd 未能初始化图形上下文，用户只看到启动画面或日志。内核 uptime 749 ms 时移交 init，真机内存差值与实体屏首帧待测。[R1 真机证据](work/native-ufs/n4-phone-20261206-r1/evidence.md) |
| 2026-12-06 | N4 R1 原生 APFS 根启动离线通过 | 复用 N2 R2 内核，QEMU 从小型 md0 换根到只读 r16 系统卷，既有 init 接手 PID 1 并用 RAM 挂载 `/private/var`。SpringBoard 在 guest epoch 后约 37.655 秒拉起，120 秒轮完整返回。常规 RAM 对照与错误指纹回退通过。QEMU RAM 盘映射减少 2,549,039,104 B。R1 真机包封装回读及本地预检通过，真机 UFS 交还、实体屏、可用内存和冷启动耗时待测。[离线证据](work/native-ufs/n4-root-boot/evidence.md) |
| 2026-12-06 | N3 R1 真机原生 APFS 旁路只读通过 | 单次 45 秒 RAM-only 会话从 `/dev/ufs_darwin_sys` 只读挂载 r16 系统卷，4 个文件的 13 个读验范围一致。卸载后 md0 仍为根。原生 UFS 累计 90 次读、0 错误，交还 5/5，终态无 panic。运行期电量无有效样本。[R1 取证](work/native-ufs/n3-phone-20261206-r1/evidence.md) |
| 2026-12-06 | N3 R1 APFS 旁路只读挂载 | 复用 N2 R2 内核与 RAM-only loader，目标探针独立链接和封装。QEMU 以只读 virtio 挂载 r16 系统归档，4 个文件的 13 个读取范围一致。指纹不符时退出验收并完成卸载，md0 根保留。首轮 `root_device` 名称判断已按 BSD 设备号修正。原生 UFS 真机旁路挂载待验收。[N3 离线证据](work/native-ufs/n3-apfs-readonly/evidence.md) |
| 2026-12-06 | N2 R2 单次真机只读验收 | 专用 mockfs 的 PID 1 完成两个 BSD 切片的读验。EFI 与原生 294,912 B 一致，累计 46 次原生读、0 错误，列表切入与交还 5/5。45 秒定时返回，终态日志无 panic。TSENS 最高记录 39.4 °C，运行期电量无有效样本。常规 RAM 启动、原生 APFS 挂载和持久化待验收。[R2 取证](work/native-ufs/n2-phone-20261206-r2/evidence.md) |
| 2026-12-06 | N2 R1 单次真机与 R2 探针修正 | 发布系统和数据切片，294,912 B 双路一致，42 次原生读、0 UFS 错误，交还 5/5。PID 1 在 `pread` 返回后访问被 XNU 清零的 `x1`，以 `SIGSEGV` 退出并触发 panic。真实 arm64 指令模拟复现 R1 故障，修正后的 R2 探针通过边界与只读检查并完成封装。R2 真机待新冷启动和单次 45 秒运行确认。[R1 取证](work/native-ufs/n2-phone-20261206-r1/evidence.md) · [R2 回归](work/native-ufs/n2-block-storage/build-03/evidence.md) |
| 2026-12-06 | N2 R1 原生只读 BSD 块设备离线实现及打包 | 当前内核以 BSD 注册为入口。系统/数据切片基于 N1 的 EFI 与原生双读核验发布，保留既有数据节点兼容性。主机验证边界、并发、只读和失败回滚，目标内核及 RAM probe 链接并独立打包。当轮仅完成离线验证。[R1 离线证据](work/native-ufs/n2-block-storage/evidence.md) |
| 2026-12-06 | N1 R2 真机原生 UFS 只读通过 | LUN 0、主备 GPT 与 `darwin` 实测几何、APFS/HFSX 卷头和散读均通过。294,912 B 两路逐字节一致，1 GiB 原生压力读，原生累计 4,136 次读且 0 错。列表切入与交还 5/5，`returned 28387 0` 长度与 kernel log 一致。R2 常规 RAM 启动回归、原生挂载及持久化待验收，`storage` 维持 `partial`。[R2 取证](work/native-ufs/n1-phone-20261206-r2/evidence.md) |
| 2026-12-06 | N1 R1 单次真机原生只读与 R2 格式修复 | 读取 LUN 0 的容量，校验主备 GPT 与首块，原生读取 5 次、比较 20,480 B。切入和交还 4/4，完整日志中无 panic 标记。R1 的 `HKSYSIMG` 解析与 r16 写入的 `KHSYSIMG` 不符，0 压测字节。重建的首块吻合两路 FNV，旧解析器的回归失败，修复后通过。R2 单独打包，等待新冷启动确认。[R1 取证](work/native-ufs/n1-phone-20261206-r1/evidence.md) · [R2 离线证据](work/native-ufs/n1-readonly/build-04/evidence.md) |
| 2026-12-06 | N0 审计及 N1 原生 UFS 只读诊断离线交付 | r16 的 `boot_a` 全镜像与归档读回前缀一致。系统 APFS 全量 SHA-256、主 GPT 双 CRC 和 HFSX 归档卷头复算通过。独立 N1 实现并测试 SCSI LUN 解码、容量与卷头校验、写拒绝和传输表归还失败路径。WSL 内核链接、RAM-only loader 和 XNUP 打包通过。原始 XNU 退出 2，仅既有 kext symbol-set 检查。真机 `NOT_TESTED`，保持 storage `partial`。[N0 审计](work/native-ufs/n0-audit/storage-architecture.md) · [N1 证据](work/native-ufs/n1-readonly/evidence.md) |
| 2026-12-06 | 新增阶段 6.1「系统与用户数据分卷无损更新计划」（U1–U4）+ `r15` 隐私页缺失“定位服务”离线初查 | 1. 在[阶段 6.1](#61-系统与用户数据分卷无损更新计划保留照片和-app2026-12-06-规划)登记系统/数据分卷现状（`boot_a` + `darwin` 前 12 GiB 只读系统卷 + 后 20 GiB HFSX `/private/var`）、防清数据红线及 U1–U4 待办（无损更新 `system.apfs` 脚本、用户数据备份、跨版本缓存清理、扩容/独立双分区演进）。<br>2. 针对用户在 `r15` 实机反馈「设置 → 隐私与安全性」未见“定位服务”，离线核验 `system-install-zhcn.apfs` 已含 `PrivacySettingsUI.framework/Privacy.plist`（其中 `LOCATION` 无静态 `requiredCapabilities`），并从 iOS 16.5 `dyld_shared_cache` 定位到 `PUIPrivacyController` 通过 `refreshLocationServicesAvailable` / `LocationServicesAvailable`（涉及 `CLLocationManager`、`com.apple.locationd/Restrictions`、`SBParentalControlsCapabilities`）动态控制显示；具体返回 `NO` 的根因待真机/RAM 诊断抓取 `mg_test location-services` 与 `Preferences` 日志确认。纯文档规划与离线分析，未触碰手机，未提交推送。 |
| 2026-12-06 | 持久化 r7 归档完整性核验完成，功能继承验收进行中 | 读回前缀覆盖完整 boot 镜像，系统 APFS 的 SHA-256 符合安装清单、全量 FNV 符合 loader 历史记录。APFS 内容与 ccfix-r4c 和音频触觉基线定向对照，控制中心、音频等组件保留，另有 53 个铃声文件。r7 翻页门控失败、局部重绘关闭、Wi-Fi 选网失败；旧滑块和 IMX371 专项配置未集成启用。未连接手机，本轮无新增硬件验收。参见[逐项清单与复核方法](work/install-r7-audit-20261206/evidence.md)。 |
| 2026-12-06 | 持久化 r7 屏闪、左右下拉卡顿及 Wi-Fi 加入失败排查（进行中） | 归档读回的 r7 缺少显示翻页要求的 SoC 版本标记。用同轮配置显式生成版本标签后重包，旧标签对照逐字节复现 r7，新包只变更 XNUP 的 `kernel.ver` 和随之更新的容器校验。待实机核对翻页启用、计数递增和滑动目测，并按手势对齐首次/再次下拉耗时。Wi-Fi 点选标为 WPA 的网络立即报错，需区分设置页拒绝、关联和握手。见[显示专项](hakios-xnu-kernel/docs/fajita-display-diag.md#持久化-r7)、[Wi-Fi 专项](hakios-xnu-kernel/docs/fajita-wifi-closeout.md#持久化-r7)、[核验日志](work/install-r7-triage-20261206/repack.log)。本轮仅离线核验。 |
| 2026-12-06 | **OnePlus 6T（fajita）全功能持久化刷入完成（Stage 1–4 全部读回校验通过，已切槽 `a` 独立开机）** | 1. **Stage 1 只读备份**：`work/install-20261206/stage1_backup.py` 双次读回校验 `gpt-head/tail`、`boot_a/b`、`dtbo_a/b`、`vbmeta_a/b`、`persist`、`modemst1/2`、`fsg` 共 12 项并归档于 `work/install-backup-fajita/SHA256SUMS.json`。<br>2. **Stage 2–4 落盘**：`work/install-20261206/stage2_to_4_install.py`（退出码 0）切出 32 GiB `darwin`（`22048256..30437370`）并双副本 GPT 读回验证；写入 20 GB 带日志 HFSX `/private/var`（`magic=HX` 验证）；分 5 块（2,434 MB）写入含 75 MiB 苹方、53 个 `Library/Ringtones/` 铃声、8.7 MB 修复版 `HakiosMetalCA`、ADSP 固件与 `PerfMon.app` 的 `system-install-zhcn.apfs` 并逐块读回（`darwinfinish fnv f000348b00b40477`）；仅向非活跃槽 `boot_a` 刷入 21.5 MB `hakios-fajita-install.img`（含内置全参数 `hakios-kernel-opios-r3`：Wi-Fi + 音频 TFA9894 + 震动 `haptic=5` + 控制中心亮度/手电 + 1 A 充电 + RMI4 抗噪 + Adreno 630 Metal），读回逐字节校验通过后执行 `set_active a` 自动重启。原 `slot b` 未改动（`fastboot set_active b` 可一键回退）。未提交推送。 |
| 2026-12-06 | **累积基线里程碑 `opios-ccfix-r4c` 真机全通过（干净屏幕 RAM-only loader v2 + 控制中心亮度/手电筒/0崩溃 + 1 A 充电 + RMI4 抗噪 + Adreno 630 Metal + 完整简体中文）** | 真机单轮 `opios-ccfix-r4c`（`work/opios-ccfix-r4c/live-latest.raw`，103 s+，用户确认“都好用了”）：`fajita-ramonly-v2.img`（`c2afc04b…`，`ram-only=1` 确认）+ `hakios-kernel-opios-r1`（`7f67b44c…`）+ `root-zhcn-ccfix-r3.apfs`（`628b0f77…`）+ `system-zhcn-ccfix.apfs`（`19eade0c…`）实测 `rmi4=True fg=True torch=True br=True irq=True bb_crash=0 refused=0`，`SOC=82%`（`fg_charge=1` 持续充电）、最高 `70.4℃`、0 panic，`hakios: brightness:` 捕获 `BrightnessSystem`/`BrightnessSystemClient` 共 43 条日志。按 `AGENTS.md` 第 8 条登记为当前累积打包基线；后续仅在完整继承此基线之上增量合入音频、Wi-Fi、蓝牙、相机与触觉。未提交推送。 |
| 2026-12-06 | **控制中心 Metal 管线修复真机验收通过（`opios-ccfix-r3` 手电筒可用、0 崩溃）+ 控制中心亮度桥 & `fajita-ramonly-v2.img` 就绪** | 1. **真机 `opios-ccfix-r3`（`work/opios-ccfix-r3/`）**：完整配对 `hakios-kernel-opios-r1` + `root-zhcn-ccfix-r2.apfs` + `system-zhcn-ccfix.apfs`（含 `link.cpp` `kInterpZero` 8.7 MB `HakiosMetalCA` + 75 MiB `PingFang.ttc`）在真机运行满 600 s：**`backboardd_crashes=0`、`metal_refused=0`、SOC 81%（`fg_charge=1` 1 A 充电生效）、最高 70.1℃、0 panic**；用户实测确认**下拉控制中心正常、手电筒（`torch=3`）可用**，仅控制中心亮度滑块未生效。<br>2. **亮度滑块根治**：将 `CoreBrightness` `CBBrightnessControlAvailable` + `DisplayBrightness`（gamma 2.2 → `0..1023`）→ `sysctl kern.hakios.brightness` 桥接迁入 `userland/src/inject.c`，重打 4 MB `work/opios-merge-20261206/root-zhcn-ccfix-r3.apfs`（SHA-256 `628b0f77…`，二进制核验两处符号命中）。<br>3. **新版安全 Loader**：按用户要求采用 `hakios-fajita` 干净屏幕（`setenv stdout serial`）+ 自动回 ABL fastboot（`pmic write 0x88f 0x04`）的 `u-boot.bin`，与本仓硬防写锁 `loader-ramonly.efi`（`ram-only=1`）封装成 `work/opios-merge-20261206/fajita-ramonly-v2.img`（SHA-256 `cbb1af7b…`），冻结 `work/opios-merge-20261206/run_opios_r4.py` 待冷启动复测。稳定产物未覆盖、未提交推送。 |
| 2026-12-06 | **四批硬件驱动一次性迁移整合（`hakios-kernel-opios-r1`，离线编译链接通过，未上机）** | 从 `kiwiiiii-eth/hakios-xnu-kernel`（`fajita` 分支，`work/ref-hakios-fajita-kernel/` 只读参考）一次性迁移 12 个自包含驱动并接入本仓，完整保留本仓 Adreno 630 Metal / `gpu_irq=1` / `gpu_dcvs=1` / `gpu_lazy_clean=1` / `fb_flip=2` / `fb_rows=1` / `fb_source_lease=1` / `cpufreq=2` / `surf_rowpad=1` / `MiniAMFI` / 75 MiB 简体中文镜像优势：<br>1. **Batch 1 音频**：`ADSP845`（`drivers/audio/hakios.adsp845.c`，ADSP + APR/AFE/ADM/ASM + QUAT_MI2S 48 kHz + TFA9894 扬声器 −20 dBFS 限幅 + WCD9340/SLIMbus 麦克风）及 `hakios.platform.c` 跨子系统 `hakios_rpmh_shared()`。<br>2. **Batch 2 亮度/手电/充电/触控抗噪**：`DSIBL`（`hakios.dsibl.c`，`dsibl=1`，`kern.hakios.brightness`，将 `MiniIOMobileFramebuffer.cpp` 调试 sysctl 改名为 `kern.hakios_fb_brightness` 消除符号冲突）、`TORCH8998`（`hakios.torch8998.c`，`torch=1`，100 mA / 30 s）、`FG8998`（`hakios.fg8998.c`，`fg8998=1`，PMI8998 电量计 + 1 A 充电 + 45℃ 截断）、`RMI4`（`hakios.rmi4.c`，`rmi4=1 rmi4_charger=2`，USB 抗噪位与 `hakios_gpu_boost()`→`mi8_gpu_input_boost()` 联动），并在 `hakios.buttons.c` 暴露只读 `hakios_pmic_reader`。<br>3. **Batch 3 Wi-Fi 自动重连 + 蓝牙**：`hakios.apple80211.c` 补入 `case 106 RSSI_BOUNDS`（`-90/-20/-80`）、`case 19 wifi_power_early`、TKIP/MIC 位 `{1, 12}`；迁入 `BT3990`（`hakios.bt3990.c` / `bthci.c` / `btsk.c` / `bluetooth.cpp`）与 `HIDRESOURCE`（`hakios.hidres.c` / `hidresource.cpp`）。<br>4. **Batch 4 相机**：`CAMERA845`（`hakios.camera845.c`，IMX519 AF/OIS + IMX371 30 FPS）。<br>验证：4 项仓库检查（`drivers-check` 63 文件、`hakios-device check fajita`、`boot-args --check` 405 参数、`docs-gen --check`）全部退出 0；`provenance-check.py` 对新迁移文件 0 新增告警（仅保留既有 2 项上游 `mkdatavol.py`/`sparse-split.py` 告警）。WSL 独立编译链接出 `work/opios-merge-20261206/hakios-kernel-opios-r1`（16,020,384 B，SHA-256 `7f67b44c7837d06e5894aef1b9488c254c75f0924a4be004b5a21903056a528c`，raw=2/judge=0），Mach-O 二进制内 15 项新旧特征字符串全部命中；已冻结 RAM-only 启动脚本 `work/opios-merge-20261206/run_opios_r1.py`（未上机，稳定产物未覆盖，设备评级不变，未提交推送）。固件前置：`DSIBL`/`TORCH8998`/`FG8998`/`RMI4`/Wi-Fi 自动重连无需新固件；`ADSP845` 需 `adsp.mdt`+`adsp.b00..b13`（可由已有 `fw-audio/adsp.mbn` 拆分或取自手机 `modem` 分区），`BT3990` 需手机 `bluetooth` 分区 `crbtfw21.tlv`/`crnv21.bin`，`CAMERA845` 需 `fw-camera/` `RWCTAB02` 校准表。 |
| 2026-12-06 | **夜间离线批量落地（P1/P2/P4/P5/P7 + 简体中文 R2 镜像，未上机）** | 1. **P1**：`MiniIOMobileFramebuffer.cpp` 将 `fb_dcs=3` `AppleARMBacklight` 延后至第 60 帧 vsync 注册（对齐 `pixel3-ios 0150`）、保持全局引用并补齐 `SPLCGetBrightness`（sel 67）。<br>2. **P2**：`hakios.adreno.c` 新增 opt-in `gpu_irq=1`（GIC SPI 300 / INTID 332 完成中断 + 20,000/s 风暴保护 + 退出 `detach`），`hakios.gpu.cpp` 对接弱符号 `mi8_gpu_wait_irq()` 并新增 `gpu_lazy_clean=1`（`0162`）。<br>3. **P4**：`hakios.adsp_sdm845.c` 新增 `audio_adsp_xo_skip=1`（绕过 RAM-only XO `FA_BUSY`），全部 6 项音频主机 ASan/UBSan + AArch64 回归通过（1239 + 222 + 40 + 135 + 534 + 365 + 45），独立编译 `work/p4-audio-20261206/hakios-kernel-adsp-xo-skip`（SHA-256 `b0b1efa7…`）。<br>4. **P5**：`MiniIOSurface.cpp` 新增 `surf_rowpad=1`（`0189` 4 行对齐）。<br>5. **P7**：核实 `MiniAppleKeyStore.cpp` 已具备 `0111/0181` Keychain 持久化；在 `kern_minimac.c` 补入 AMFI `0x5f` 与 `MiniAppleKeyStore.cpp` 补入 `AppleMobileFileIntegrity` IOService（sel 6，`0164`）。<br>6. **简体中文 R2**：`sysimage/select-system.py` 补入 `zh_CN`/`zh-Hans`/`zh-Hans-CN`（1,748+9 项）并打包含完整 75 MiB 原版 `PingFang.ttc` + 修复版 `PerfMon.app` 的 `work/zhcn-20261206/system-zhcn-r2.apfs`（`c44cade2…`）及 `root-zhcn.apfs`（`e7ec3c2d…`）。<br>4 项仓库检查（403 参数）与 4 项显示/调频 ASan/UBSan 回归全通过；统一交互内核 `work/nightly-20261206/hakios-kernel-nightly-r1`（SHA-256 `c856f9f0…`，raw=2/judge=0）链接完成；稳定镜像未覆盖，待用户醒后冷启动确认上机验证。未提交推送。 |
| 2026-12-06 | **P1+P2 首轮 RAM-only 真机验证（`work/p1p2-phone-20261206/`）：`gpu_dcvs=1` 拉起成功，`fb_dcs=3` 仍触发 `backboardd` `SIGSEGV`** | 独立内核 `work/p1p2-20261206/hakios-kernel-p1p2-r1`（SHA-256 `bd09a37c…`，4 项仓库检查与 4 项 WSL ASan/UBSan 回归全通过）+ `system-k90adopt.apfs`（含修复版 `PerfMon.app`）。单轮 300 s RAM-only（243 s 用户取消，SOC 83%，最高 66.8℃，0 panic）：`cpufreq=2` 动态调频与 `gpu_dcvs=1`（`mi8gpu: DCVS dynamic thread active (gpu_dcvs=1, 257..710 MHz, 1s touch boost)`）均在真机成功拉起；但 `fb_dcs=3` 下 `backboardd` 在 `[Backlight] instantiating BrightnessSystem` 约 5 秒后输出 `(CBU_ShouldWaitForALS) error: timeout waiting for ALS arrival` 并立即 `SIGSEGV`（累计 22 次重启，未能进入 SpringBoard）。确认为 `fb_dcs=3`（而非系统镜像）导致未进桌面；回退 `fb_dcs=2` 即可正常进桌面。未提交推送。 |
| 2026-12-06 | **M4（`fb_rows=1`）R3 剔除 `stride` 后真机验收通过：72.6% 局部重绘、行拷贝减半、轻载驱动耗时降 60–76%** | 独立内核 `work/m4m5-20261206/hakios-kernel-m4m5-r2`（SHA-256 `7d6ccb92…`，raw=2/judge=0，含交替 stride + 填充污染 ASan/UBSan 回归通过）单轮 180 s RAM-only 真机实测（`work/m4m5-r2-phone-20261206/`，`returned 1441823 0`，SOC 84%，最高 49.8℃，0 panic，`SMMU restoration PASS`）：`fbrows: frames=2453 skipped=139 partial=1780 full=534 hash_skipped=220 avg_rows=1128 key_chg=73 catchup=106 span=135`（局部更新占比 72.6%，平均每帧拷贝行数由 2340 降至 1128，降幅 51.8%）；轻载 10 FPS 窗口 `driver_us` 由 M2 的 11.5 ms 降至 **2.7–4.6 ms**（降幅 60–76%），活跃窗口峰值 50 FPS。同轮 `fbflip` 2384 flips 零超时（`wait_max_us=15322 us`）、`sourcelease` 2524/2523 零违规、`HakiosGPU` `kept` 复用 169 次（8.4%）。用户确认画面无残影/缺行。未提交推送。 |
| 2026-12-06 | **M5（GPU `kept` 1.25× 复用 + A630 SMMU 页表扩容）真机通过；M4 R2 经细分计数锁定 `stride` 交替真因** | M5 实现 `hakios.gpu.cpp` `kept` 池 1.25× 最小适配复用（修正 `fBufferBytes`/`fKeptBytes` 记账）与 `hakios.adreno.c` `keep_tables[512→1536]`（覆盖完整 2.75 GiB VA 空间）；审计确认 `hakios-metal/src/render.cpp` 已实现 `MTLLoadActionDontCare` 跳过 GMEM load、`struct msm_gem_new` 保持 16 B DRM ABI 兼容。独立构建 `work/m4m5-20261206/hakios-kernel-m4m5-r1`（`c8d89172…`，raw=2/judge=0），单轮 180 s RAM-only 真机（`work/m4m5-phone-20261206/`，`returned 1441823 0`，SOC 84%，最高 46.6℃，0 panic，`SMMU restoration PASS`）：`fbflip` 2291 flips 零超时，`sourcelease` 2298/2297 零违规，`HakiosGPU: buffers:` 累计命中 175 次 `kept` 复用（单 5 s 窗口最高 52 次，保留池峰值 57–88 MB 低于 M3 的 123 MB）。同时新增的 `fbrows` 细分计数 `key_chg=2209 / frames=2210` 精确锁定 M4 `partial=0` 的真正根因：`backboardd` 逐帧交替默认 `surface 1`（`MiniIOSurfaceCreateSimple` 对齐 `stride=3008`）与 `surface 2`（GPU 对齐 `stride=3072`），导致把 `stride` 放进 `hkdr_geom_key` 比较时每帧必触发 `key_changed`。已从 `hkdr_key_equal()` 剔除 `stride` 并补齐交替 stride 回归测试，待编 R2 复测 M4。未提交推送。 |
| 2026-12-06 | **M4（`fb_rows=1`）四路标量 FNV 逐行哈希首轮真机跑通但未触发局部更新（`partial=0`）** | 新增 `hakios.display_rows.h`、`MiniIOMobileFramebuffer.cpp` opt-in `fb_rows=1` 与 ASan/UBSan 双缓冲像素等价主机测试（204 帧 0 差异）；4 项仓库检查（398 参数）通过；独立构建 `work/fbrows-20261206/hakios-kernel-fbrows-r1`（`24949d51…`）。单轮 180 s RAM-only 真机（`work/fbrows-phone-20261206/`，`returned 1441823 0`，SOC 84%，最高 47.9℃）开启 `fb_source_lease=1 fb_flip=2 fb_beat=0 fb_dcs=2 fb_rows=1`：0 panic、`SMMU restoration PASS`、`fbflip` 1986 flips 零超时（`wait_max_us=16341 us`），但 `fbrows` 仅记 `frames=1909 skipped=2 partial=0 full=1907 hash_skipped=0 avg_rows=2337`，未实现局部重绘 CPU 减负（`driver_us` 7.6–12.9 ms 与 M2 持平）。高概率根因定位为 `struct hkdr_geom_key` 尾部存在 2 字节未命名对齐填充，栈初始化后 `memcmp(&st->last_key, key, sizeof(*key))` 在绝大多数帧误判 `key_changed=true`（待改为逐字段比较并补诊断计数后做 R2 复测）。未提交推送。 |
| 2026-12-06 | **M3（`fb_dcs=2`）SDM845 DSI0 屏幕亮度控制与 iOS 16.5 滑块桥接首轮真机跑通** | 新增 `hakios.display_dcs.h`、`MiniIOMobileFramebuffer.cpp` opt-in `fb_dcs=1/2`（splash 末尾 4 KiB `0x9f7ff000` 命令 DMA 发 DCS `0x51` 2 字节大端 `2..1023`、`sysctl kern.hakios_brightness`、`hakios_display_dcs_quiesce()` 退出恢复）与 `inject.c` `-[BrightnessSystem setProperty:forKey:]` 钩子；ASan/UBSan 主机测试、4 项仓库检查（397 参数）通过；独立构建 `work/fbdcs-20261206/hakios-kernel-fbdcs-r1`（`c99d5709…`）+ `root-fbdcs-warm.apfs`（`b8660069…`，88 种子）。单轮 180 s RAM-only 真机（`work/fbdcs-phone-20261206/`，`returned 1441823 0`，SOC 84%，最高 47.6℃）同步开启 `fb_source_lease=1 fb_flip=2 fb_beat=0 fb_dcs=2`：成功挂钩 `BrightnessSystem`，连续捕获滑块拖动下发 `level=254→190→178→145→134→111` 全部 `dma=ok status=0 ack=0`，同轮 `fbflip` 2183 flips 零超时、`sourcelease` 2118/2117 零违规、0 panic、`SMMU restoration PASS`。**用户确认“设置 → 显示与亮度”物理调光有效，下拉控制中心滑块暂未接通**。未提交推送。 |
| 2026-12-06 | **M2（T2.3 `fb_source_lease=1 + fb_flip=2 + fb_beat=0`）完整源/目标双端闭环真机验收通过** | 复用 `hakios-kernel-fbflip-r1`（`9590f2b2…`）+ M1 暖组 88 种子，单轮 180 s RAM-only 真机（`work/fbflip-lease-phone-20261206/`，`returned 1441823 0`，SOC 84%，最高 49.5℃，无 `oem screenshot`）：实测 `sourcelease: acquired=2247 released=2246 active=1 invalid=0 failed=0 blocked=367 allowed=367 timeouts=0`、`fbflip: flips=2248 waits=2231 wait_max_us=15062 timeouts=0`，活跃窗口最高 49 FPS，0 panic、`SMMU restoration PASS`。**用户现场肉眼确认实体屏幕闪烁、黑色横条与撕裂已消失**。未提交推送。 |
| 2026-12-06 | **M2（T2.3 `fb_flip=2`）SDM845 命令模式双缓冲翻页首轮真机通过** | 新增 `hakios.display_flip.h`、`MiniIOMobileFramebuffer.cpp` opt-in `fb_flip=2`（`splash@9d400000` 36 MiB 内 Slot 0 `0x9d400000` / Slot 1 `0x9de00000`，`VIG0 SRC0_ADDR` + `CTL0_FLUSH` bit 0）与 `loader_return.c` `hakios_display_flip_quiesce()`；ASan/UBSan 主机测试、4 项仓库检查（396 参数）通过；独立构建 `work/fbflip-20261205/hakios-kernel-fbflip-r1`（SHA-256 `9590f2b2…37aeac6`，raw=2/judge=0）。单轮 180 s RAM-only 真机（`work/fbflip-phone-20261206/`，`returned 1441823 0`，SOC 84%，最高 44.6℃，无 `oem screenshot`，配合 M1 暖组 88 种子）：实测 **`fbflip: flips=2883 waits=2867 wait_max_us=16582 timeouts=0`**（精准对齐 60 Hz 物理刷新周期，零超时）、0 panic、`SMMU restoration PASS`、`PAS_SHUTDOWN(13): rc 0`。肉眼无黑横条/闪烁确认、退回 loader 画面复核及 `fb_beat=0` 满帧对照待续。未提交推送。 |
| 2026-12-05 | **M1（GPU #5）RAM-only 着色器种子真机冷/暖对照完成** | 恢复 WSL Ubuntu 26.04.1 构建环境（`tools/doctor.sh` 13 ok / 0 fail）、解包 iOS 16.5 IPSW、编译 `libair.a` 与 `libhakios-metal.a`（`4d6d489f…`），构建隔离冷/暖镜像（注：冷组首次软链不慎覆写 `userland/system-metalca.apfs`，已独立备份为 `work/gpu5-seed-20261205/system-gpu5-20261205.apfs`，其余稳定镜像完好）。冷组 300 s（`work/gpu5-cold-phone-20261205/`，`returned 1441823 0`，SOC 84%，最高 43.0℃）导出 88 个真实 A630 `.stage`（341,454 B，去交错副本通过 SHA-256 `bb49db45…` 校验）；暖组 180 s（`work/gpu5-warm-phone-20261205/`，`returned 1441823 0`，SOC 84%，最高 48.9℃）20 s 内命中 `first read-only stage seed hit … (pid 13, chip table 0x6030000)`，`backboardd` 15 s/20 s CPU 占用从 98%/58% 降至 <17%/<12%，`swap 1/2` 提前至 `live-020`，手势峰值 57 vs 47 FPS；两轮均 0 panic、`SMMU restoration PASS`。未提交推送。 |
| 2026-12-05 | 参考 `iola1999/hackios-redmi-k90-annibale` 制定图形与显示适配计划（M1–M5） | 只读浅克隆参考仓至 `work/ref-k90-annibale/`，对照现状输出并落盘 M1–M5 分阶段计划（GPU #5 种子 → `fb_flip=2` 双缓冲 → DSI0 DCS 亮度 → `fb_rows`/`fb_beat` → GPU/Metal 热路径），见 `hakios-xnu-kernel/docs/fajita-display-diag.md`。纯文档规划，未改源码、未运行硬件测试、不改变任何功能状态。 |
| 2026-12-05 | GPU #4–#6 本地准备 | 对齐 SDM845 命令模式说明；RAM-only 缓存路径完成主机传输回归和实际 C++ 缓存查找验证；在既有 PNG 锁定标签位置的 USB 分块截断，GLES 第 40 项另有拒绝日志。证据 `work/gpu-456-offline-20261205/`。无新目标镜像、真机运行或性能结论。 |
| 2026-12-05 | GPU #6 第三行标签真机预检 | 原厂 fastboot 枚举到单台预期 SDM845，已解锁，当前槽 b。8 项主机文件 SHA-256 与本轮清单一致。设备报告电池电压 4198 mV；电量百分比及芯片温度查询返回变量不存在。此时尚未启动 loader。原始响应见 `work/gpu6-label-phone-20261205T131757Z/usb-20261205T132531Z/stock.json`。 |
| 2026-12-05 | GPU #6 单次 RAM-only 真机运行 | 240 s 返回，自动采得电量 84%、最高 47.2℃。12 份 live 日志及终态日志未检出 panic 标记；稳定四项哈希一致。运行中两张主屏截图的第三行标签完整，第二行有重影或缺字；物理面板表现待现场反馈。本轮为既有 Metal 镜像。见 `work/gpu6-label-phone-20261205T131757Z/kernel-collection/verification.json`、`screen-178.png`、`screen-209.png`。 |
| 2026-12-05 | GPU #6 同轮截图离线复核 | 第二行重影与缺字均出现在同一 USB 第 5 MiB 断点，第 178 秒重复 32 行，第 209 秒跳过 32 行。原始 BGRX 已含断面。画面中的 U-Boot 上传进度和分块读取活动 framebuffer 支持采集期间画面发生滚动的解释；物理面板表现待核。见 `work/gpu6-label-phone-20261205T131757Z/kernel-collection/usb-seams.json`。 |
| 2026-12-05 | GPU #6 真机现场反馈 | 用户确认操作手机时实体屏幕闪烁并出现黑色横条。未提供症状时间戳或第三行标签的目测结果。与 USB 进度输出、驱动拷贝和 DPU 读帧的关系待对照。 |
| 2026-12-02 | Camera r9 连续流、3A 曝光/增益与 `/dev/hakios-camera`（`cam=5`）实现与独立内核链接（未上机） | 新增 `fajita_imx371_set_exposure()`（`0x0104` 组锁、`0x0202`/`0x0204`/`0x0340`、Sony SMIA 1x–16x 线性映射）、`fajita_camss_rearm_wm()`（清中断+重装 WM0）与 `cam=5` `/dev/hakios-camera` 字符设备（完整对接现有 `camera_isp.c` 3A/ISP 与 `camera_device.c`/`inject_media.c` iOS `Camera.app` 桥接，保留健康门控与退出清理）。主机回归 3154 IMX371 + 79 SMMU + 408 CAMSS + 1471 provider（ASan/UBSan + AArch64）全通过；独立 r9 内核 `work/imx371-r9-stream-20261202/target-r1/hakios-kernel-camera-r9`（SHA256 `1e66c6af…eab3ec`，raw=2/judge=0）链接完成并核实 5 项新符号，稳定 8 项哈希不变；尚未真机测试连续流/`Camera.app`，后置 IMX519/IMX376K 待 Phase B，未提交推送 |
| 2026-12-02 | **IMX371 r8 单轮 RAM-only 真机实测：首次采出真实 16MP RAW10 帧！** | 原厂 fastboot 核验 `sdm845`/`unlocked=yes`/槽 `b`/`4186 mV`，fresh epoch `1796141644` 打包 r8 内核 `5c6be049…768edb`；**终态 `returned 26150 0` 干净定时返回，无 panic/隔离**。`WM0+SOF/EOF, no known CSI/VFE/SMMU error, all rows changed, guards intact`，硬件字节计数 `0x132ea00`（`20,113,920 = 5820×3456` 逐字节吻合）；成功拉取 `RWCAM001` `observe/recording.raw`（`20,131,840` 字节，SHA256 `96ae4cdd…eb81ad`），RAW10 抽样 `min=57 max=1023 mean=120.79 std=98.89 unique=241/1024`，证实真实光学场景；`camera` 升级 `partial`（后摄/连续流/3A/Camera.app 仍待）。证据 `work/imx371-r8-phone-20261202/`，稳定 4 项不变，未提交推送 |
| 2026-12-01 | IMX371 r7 单轮 RAM-only 真机实测：捕获 `phase=8` 原值，MIPI 4-lane 数据已入 CSID/VFE | 原厂 fastboot 核验 `sdm845`/`unlocked=yes`/槽 `b`/`4194 mV`，fresh epoch `1796140119` 打包 r7 内核 `9244e0ca…2b059`；**连续第二轮干净返回 `returned 26939 0`**，无 panic/隔离，SMMU 绑定/恢复全 0。实测 `camss completed=0 rx=4000ff rdi=1110 vfe=8000220/0 bus=4/0/0 smmu_fault fsr=400 gfsr=0`：SMMU/VFE/Bus 均零故障，4 条 MIPI lane 活跃且 RDI 收到 `INPUT_SOF`（bit 12），`phase=8` 的 `FC_IO` 精确命中 CSID `rx` bit 22（`0x400000`）与 `rdi` bit 8（`0x100`）；待核实两位在 `cam_ife_csid_core.h` 中的确切含义并推进 r8。证据 `work/imx371-r7-phone-20261201/`，稳定 4 项不变，未提交推送，camera 仍 `missing` |
| 2026-12-01 | IMX371 r6 单轮 RAM-only 真机实测：SMMU 绑定/恢复与干净返回首次通过 | 原厂 fastboot 核验 `sdm845`/`unlocked=yes`/槽 `b`/`4182 mV`，fresh epoch `1796139260` 打包（`e73acdc5…7a62`），单次 RAM-only boot/run r6 内核 `8ac01c4a…5741c8`；**终态 `returned 26795 0` 干净定时返回，无 panic/隔离**。健康 `capture-ready`（SOC 82%、21/21 TSENS 最高 35.5℃）、6 组 RPMh ACK、CB3(`0x43000`)+槽 9–14 完整绑定(`s2cr=3f smr=3f bind_result=0`)、IMX371 stream-on 与完整清理/恢复(`cleanup stop=0 reset=0 dma=0 cci=0 restore=0`, `NO_PENDING_SMMU_RESTORE`)全部真机通过；捕获推进至 `phase=8` 返回 `primary=-5`（`FC_IO`），尚无 RAW，待补 phase 8 寄存器原值诊断。证据 `work/imx371-r6-phone-20261201/`，稳定 4 项哈希不变，未提交推送，camera 仍 `missing` |
| 2026-12-01 | Camera r6 修复与独立采集内核构建（未上机） | 依据固定 Linux `arm-smmu.h` 与本机实测日志，修复 `hakios.camera_camss845.c`：`CB_TCR2` 仅接受 `0x38012`/`0x38072`、`CB_FSR` 按 `0xc00001fe` 排除只读 `FORMAT=0x400`、恢复时先还原 `CBAR`/`CBA2R` 再还原 `CB_TCR2..MAIR1`、`CB_SCTLR` 启用改为 `0x127`。主机回归 79 SMMU + 406 CAMSS + 1471 provider（ASan/UBSan）与 4 项仓库一致性检查全通过；独立 r6 采集内核 `work/imx371-r6-fix-20261201/target-r1/hakios-kernel-camera-r6`（SHA256 `8ac01c4a…5741c8`，raw=2/judge=0）链接完成，稳定 8 项哈希不变；未上机、未提交推送，camera 仍 `missing` |
| 2026-12-01 | IMX371 r5 单轮 RAM-only 真机实测 | 原厂 fastboot 核验 `sdm845`/`unlocked=yes`/槽 `b`/`4192 mV`，fresh epoch `1796138043` 打包（`fe8748f3…3b288`），单次 RAM-only boot/run r5 内核 `f4fc69df…b79cd62`；终态 `hung 6360 0`，无 RAW。健康 `capture-ready`（SOC 82%、21/21 TSENS 最高 34.8℃）、6 组 RPMh ACK 与 CB7 `SCTLR`/`CBA2R`/`CBAR` 均通过，越过 r4 `S2CR9` 首错；绑定首错 `off=0x47010`（`CB_TCR2`）期望 `0x38012` 读回 `0x38072`（差 `0x60`），恢复首错 `off=0x47058`（`CB_FSR`）期望 `0` 读回 `0x400`，触发 `camera=0x59` 隔离停机；已提示物理关机。证据 `work/imx371-r5-phone-20261201/`，稳定产物哈希不变，未重跑/刷写/提交，camera 仍 `missing` |
| 2026-11-07 | 读完 hakios skill、上游仓库文档和 Nura wiki，制定计划 | 本文件 |
| 2026-11-07 | 克隆上游仓库到 `hakios-xnu-kernel/`（`63fc2b4`）；检查本机环境 | 有 git/adb/fastboot；缺 Python、make、dtc、WSL；手机未连接 |
| 2026-11-07 | 建 uv 环境 `.venv`；sync 出 redwood 和 hakios-uefi；读 fastboot 信息（只读） | 已解锁，双槽，当前槽 b，`product: sdm845`；WSL Ubuntu 在运行但没有构建工具 |
| 2026-11-07 | 执行 `fastboot reboot` 想进 Android 拉设备树 | 200 秒后仍在 fastboot，adb 看不到设备，原因待查 |
| 2026-11-08 | 用户说明手机跑的是 Nura（postmarketOS），不是 Android | 改从 Nura 内核包 7.1_rc1-r4 提取 `sdm845-oneplus-fajita.dtb` |
| 2026-11-08 | 写 `work/dt-survey.py`，读出设备树中各模块地址 | `work/fajita-dt-survey.txt`；查出触控是 Synaptics RMI4（i2c@a90000，0x20），帧缓冲在 `0x9d400000` |
| 2026-11-08 | `hakios-device.py new fajita --soc sdm845`；手工填 soc.args、soc.conf、metal.args、README；关掉 UFS | `check` 通过；`.config` 共 28 个符号，boot-args 为空；本地提交 `06f9435`、`f8933c0` |
| 2026-11-08 | 读 loader 源码 | 发现机型识别只认 `0xE1000000`，fajita 需要新增 `platform_fajita`（阶段 2） |
| 2026-11-08 | ssh 进 Nura 只读查看：分区、槽、正在运行的设备树、CPU | 槽 b；Nura 装在 userdata；logdump 在 sde71；运行中的设备树和 7.1 版地址一致；`core_shift=8` |
| 2026-11-08 | 写好并运行 `pull-firmware.sh` | 6 个 fw 目录共 20 个文件；设备仓提交 `8f7652f` |
| 2026-11-08 | 用 `wsl -u root` 安装构建工具 | 全部装好：7-Zip 26.00（`7z`）、clang 21.1.8、lld、lz4、make、dtc、aarch64-linux-gnu-gcc 15.2、python3、git |
| 2026-11-08 | WSL `~/hakios`：doctor.sh、`make loader-open`、QEMU（预编译内核 + hello） | 0 失败；到 `Hello from user space on Darwin!`；阶段 0 完成 |
| 2026-11-08 | loader 加 `platform_fajita`（`0x9D400000` 识别） | WSL 编译无警告，QEMU 回归仍是 `qemu-virt` 并到 hello；改动在上游克隆里，未提交 |
| 2026-11-08 | 设备仓加 `u-boot/files/`（`sdm845-oneplus-fajita-hakios.dts`、defconfig、env）和 `prebuilt/`（device-tree.dtb、mkbootimg.py） | U-Boot v2026.07 构建成功；DTB 中帧缓冲 reg 和 payload 保留区已确认 |
| 2026-11-08 | ssh 只读拷出 Nura `/boot/boot.img` 分析 | header v0、页 4096、gzip 内核 + 附加 DTB；该 DTB 改作 `prebuilt/device-tree.dtb`；拷贝在 `work/nura-boot/` |
| 2026-11-08 | `make u-boot-img DEVICE=fajita UBOOT_PAYLOAD=hello` | `hakios-u-boot-fajita-hello.img`，17.6 MB，尚未上机 |
| 2026-11-08 | 用户手动 `fastboot boot` fajita U-Boot 镜像（hello） | 用户报告出现预期结果；ABL 接受 header v1 |
| 2026-11-08 | `xl enter`、`xl log`、`xl memmap`、`xl screenshot` | 全部成功，`platform fajita`；loader 经 USB 可用 |
| 2026-11-08 | `xl run`（预编译内核 + hello，`-v`） | 内核在 6T 上启动到 MiniIOMobileFramebuffer（约 53 s），未在期限内返回；手机其实是挂住了（xl 误判为 fastboot），用户手动重启回到 Nura |
| 2026-11-08 | `xl run`（hello，`XL_CMDLINE=""`） | 同样挂住，屏幕停在 loader 的 `host: oem run`；确认没有重置，前面「被重置」的判断是错的 |
| 2026-11-08 | `xl run`（hello，`bootcpu=7`，实时日志） | 7 号核启动了但内核 0 字节日志就挂住；loader 正常应答并拿回日志，之后由 loader 重启手机 |
| 2026-11-08 | `xl run`（hello，`bootcpu=1`）；QEMU 2 核 `bootcpu=1` 对照 | 手机上同样 0 字节挂起；QEMU 正常。挂起是 SDM845 特有的；阶段 2 记为完成，内核问题转阶段 3 |
| 2026-11-08 | loader 加 `gic_timer_probe()`（只在 fajita 上，启动时运行，不跑内核） | 虚拟计时器到期后 PPI 27 **不** pending，pending 寄存器从 `0x10000000` 变成 `0x10080000`，多出来的是 **19 号**。设备树证实：SDM845 计时器是 PPI 1/2/3/0（虚拟 = INTID 19），SC7280 是 13/14/11/12（虚拟 = 27）。内核 GIC 驱动写死 27 → 6T 上收不到任何计时器中断，这就是四次运行都挂起的原因 |
| 2026-11-08 | 修复：loader `platform.vtimer_intid`（fajita = 19）写进 `/arm-io/gic` 的 `vtimer-intid`；内核 `gic_v3_irq.c` 读这个属性，没有时仍用 27 | loader 已编译、QEMU 回归正常；**内核改动需要 theos 才能编译，尚未编译、未上机** |
| 2026-11-08 | 第二版探测上机时 loader 崩溃（U-Boot `Synchronous Abort`） | 我的错：sed 改了参数没改格式串，`%s` 读到数字 19。已修正并核对全部 print 的参数个数；手机需长按电源重置 |
| 2026-11-08 | 整理文档：新增「操作手册」，阶段 3 分成现象 / 原因 / 待办，差异表加计时器和 GIC 两行，待核实加 4 项 | 更正：core 0–3 是 Silver（MIDR `0x517f803c`），之前写反了 |
| 2026-11-08 | 分析 dipper-xnu（小米 8，SDM845） | 独立印证计时器 19 号；副核「0 字节」是假象；A630、WCN3990、rproc、DPU、PMIC 按键/振动可移植；补丁基线不同，需手工搬；触控和电量计不能用 |
| 2026-11-08 | 内核 GIC 驱动加 boot-arg `vtimer_intid=`；WSL 克隆 theos | 下载 Linux iOS 工具链（外部预编译二进制）被权限检查拦下，等用户处理 |
| 2026-11-08 | WSL 装好 theos 工具链 + iPhoneOS16.5 SDK，从源码编出内核（含计时器修复） | `hakios-kernel` 新编；QEMU 默认路径到 hello，`vtimer_intid=19` 反向测试按预期卡住；新内核和 loader 已拷回 Windows，待上机 |
| 2026-11-08 | 新内核上机：core 0 和 `bootcpu=1` 各跑一次 hello | 都到 `Hello from user space on Darwin!` 并按时返回；**6T 上第一次跑通 XNU 到用户态**。阶段 3 剩下 launchd（需要 IPSW） |
| 2026-11-08 | 本地提交：上游克隆新建分支 `fajita`（`e8445d4`：loader + GIC）；设备仓 `50eb4da`（U-Boot + prebuilt） | 都未推送。下一步要用户提供 iOS 16.5 IPSW（仓库规定由用户自己获取） |
| 2026-11-08 | 解包 IPSW、生成正式 loader 和系统镜像；QEMU 跑完整 Darwin | launchd 拉起约 90 个服务含 SpringBoard；镜像和 loader 已拷到 Windows，待上机 |
| 2026-11-08 | 真机完整 Darwin（1 个小核，90 s） | launchd 起来，72 个服务含 SpringBoard，无 panic，按时返回；屏幕停在苹果 logo，下一次改 8 核 |
| 2026-11-08 | 真机完整 Darwin（`bootcpu=7 cpus=8`，150 s） | 7 个 XNU 处理器运行，launchd 拉起 132 个服务，120 s 截图 `logs/fajita-8c-120s.png` 完整显示 iOS 16.5 SpringBoard 主屏幕，0 panic，150 s 干净返回 loader（`logs/094519-run.log`）；**阶段 3 完成** |
| 2026-11-08 | Wi-Fi：移植 dipper 的基带/GLINK/WLFW，真机逐步测试 | WLFW 到 `FW_READY`（`logs/150359-run.log`）；一次 CrashDump（同会话重复加载基带），复位后无影响 |
| 2026-11-08 | Wi-Fi：SMMU、ath10k、真机连上 WPA2 网络 | `firmware 1.0.0.570 booted`，`THE NETWORK IS JOINED`（`logs/155134-run.log`）；DHCP 待 configd |
| 2026-11-08 | 工程整理与待办技术全景梳理 | 重构 `root.apfs`（带 REST=1 包含 configd）；系统梳理 Wi-Fi、振动、基带、音频、外设及安装技术规范 |
| 2026-11-08 | 补录 DHCP 已实测，准备全局网络状态提升 | `logs/164924-run.log`：租约 `<lan-ip>/24`、网关/DNS `<gw-ip>`，全局 IPv4 缺失导致应用离线；`net_test` 路由结构布局对照 XNU 8796 源码一致，`-Wall -Wextra -fsyntax-only` 通过 |
| 2026-11-08 | Wi-Fi 闭环单轮 RAM 实测（180 s） | `logs/174326-run.log`：正常返回 loader，无目标 5 GHz SSID（连续三次扫描无 5 GHz AP），关联返回 `rc=2`；60.2 s 无 DHCP 地址、DNS/TCP/HTTPS 失败，服务提升未执行。保留 `partial`；后续测试须物理冷重启并确认目标网络可见 |
| 2026-11-08 | 用户态提升逻辑取消猜测配置 | 删除固定 DHCP 服务 UUID、固定网关/DNS 和伪造的 `local` 域名；缺少真实 DHCP 配置时不再发布全局状态。编译及告警检查通过，17:49 重建 `root.apfs`（4 MiB、407 个守护进程，SHA256 `f9bd56d2bf0881a7123d9fc399001d210d3dde79d8577f7292a8392309f605d0`）；WSL/Windows 预构建 `net_test` 已同步，脚本语法检查通过；新镜像尚未真机验证 |
| 2026-11-08 | 校正 SMMU Fault 待办依据 | 对照 Linux ARM SMMU 故障位掩码：`fsr=0x400` 未命中 `0xc00001fe`；现有 `cbfsr != 0` 标签可能误报，撤销未知 FAR 补映射/屏蔽异常建议，未改动硬件配置 |
| 2026-11-08 | 新镜像真机网络复测（17:54，180 s） | `logs/175443-run.log` 与 16 份快照：WPA2 关联、36.5 s DHCP `<lan-ip>/24`、默认路由写入、Global IPv4/DNS 回读成功，SC `reachable`；系统 DNS 仍失败、域名 TCP 未建连、两次 HTTPS `-1009`。正常返回，无 panic 标记，最高记录 72.3℃、SOC 100%。后续 USB 未枚举到手机，原因未确定；未重复启动 |
| 2026-11-08 | 补充独立传输和原生配置诊断 | 新增 `probe IF NAME`：只读 NWI/DNS 快照、resolver/socket 检查，以及向已发布 DNS 发 UDP 查询后按 A 记录探测 HTTP；旁路结果不算系统 DNS/TLS 成功。补充发布/文件错误日志和 8 s TCP 连接超时；严格编译与链接通过，18:07 的 4 MiB `root.apfs` 已构建并同步（SHA256 `432c25480ccf3b1a8a365f73e9d9ca17d40c6b77fe2d53bd795802a146e9bc6c`），当时未真机验证，后续结果见下一行。`work/test-net-connect.py` 的 Linux 回环测试通过：阻塞/非阻塞连接、模拟超时、拒绝连接、无效描述符与标志恢复 |
| 2026-11-08 | 独立 DNS 与 HTTP 真机验证（18:12） | `logs/181228-run.log`：NWI `en0 flags=0x5`、原生 DNS 快照与 responder socket 存在；UDP DNS 得到 `104.20.23.154`，TCP 0.18 s 建连、0.36 s 收到 HTTP 200 和 888 字节，基础无线数据通路通过。系统 DNS 与 HTTPS 仍失败；定位只读根上 resolver 链接创建失败。180 s 正常返回，无 panic 标记，最高记录 71.4℃、SOC 100% |
| 2026-11-08 | 修复只读根上的 resolver 链接与系统镜像同步 | 在 sysroot 中预置 `/private/etc/resolv.conf -> /var/run/resolv.conf`，删除运行时根目录删建链接；build.sh 变更会触发系统镜像重建，辅助脚本同步大小两镜像。18:22/18:23 重建、严格编译与 APFS 镜像读回验证通过，加入 CFNetwork 网络路径错误诊断；当时尚未真机验证，保持 `partial` |
| 2026-11-08 | resolver 修复真机复测（18:36） | `logs/183616-run.log`：能读取正确的 resolv.conf，直接 DNS 与 TCP/HTTP 200 再次成功，系统 getaddrinfo 与 HTTPS 仍失败；180 s 正常返回，无 panic 标记，最高记录 70.4℃、SOC 100%。不能把 resolver 链接缺失当作全部根因 |
| 2026-11-08 | QEMU 完整系统网络对照 | WSL `logs/qemu-native-dns-20261108-184243.log`：virtio 网络下系统 DNS、域名 TCP、两次 NSURLSession HTTPS 均成功，说明该通用栈可以工作；QEMU 进程最后因预设超时 exit 124，不计作干净内核退出 |
| 2026-11-08 | fajita station 状态桥接 | 定位 legacy `wifi_join` 未注册 station，`CURRENT_NETWORK` 返回 ENXIO；为显式 `wifi_station=1` 补齐早期 IOKit/BSD 注册与固件就绪后的 standing join 请求。修正新增头文件 dev_t 依赖后，内核构建成功（仅已知 symbol-set 检查警告）；49 文件驱动检查、353 boot-args 检查通过。新内核 QEMU hello 冒烟通过，用户态严格编译及 native DNS ABI 断言、TCP 回环通过。新内核/诊断镜像已同步，实际 station 模式及系统 DNS/HTTPS 仍待下一轮物理冷启动实测 |
| 2026-11-08 | `wifi_station=1` 冷启动真机实测（19:06，180 s） | `logs/190648-run.log`：station 桥接生效（`CURRENT_NETWORK` 38/90 应答），5 GHz WPA2 关联、DHCP `<lan-ip>`；系统 getaddrinfo、NSURLSession HTTPS 200（example.com 577 字节、Apple 测试页 69 字节），系统应用自发 443 连接，en0 收 32 MB 无丢包。**系统 DNS/HTTPS 闭环完成**。0 panic，最高 71.7℃，SOC 100%。UI 图标、长时稳定性未验证；用过 `mi8rp_hold`，下次上机前须冷重启 |
| 2026-11-08 | 阶段 5 启动（用户选择只做 Metal，DPU 暂缓）：从 iPadOS 17.0 `iPad_10.2_2021_17.0_21A329` IPSW 取 CoreAnimation 库 | 根文件系统 `097-83632-002.dmg` 中的 `QuartzCore.framework/default.metallib`（8 741 744 字节，universal，含 air64 切片）；`tools/ca-metallib.py` 与 iOS 16.5 `default.pipelinelib` 合并，得到 WSL `~/ca-share/QuartzCore-default.metallib`（1 088 330 字节，167 个函数，其中 4 个 uber shader 来自本镜像，SHA256 `a8dfcfcc…eadbcb6`）。只留在本机，不进仓库；中间 dmg 已删除。DPU 命令模式的调研结论见 4.14 |
| 2026-11-08 | 阶段 5：hakios-metal 支持 A630（只改代码，未上机） | 新增 `a6xx::Chip` 表，A635 与 A630 两项均取自 Mesa 25.0.7 `freedreno_devices.py`（A630 = `[a6xx_base, a6xx_gen1]`）；按内核 CHIP_ID 选择（`0x06030001` 命中 A630），并核对内核的 GMEM 大小与基址（1 MiB、`0x100000`），不符就拒绝。A630 的流：13 个 magic 寄存器用其自身取值；不写 LPAC 副本（`SP_CS_CNTL_0/1`、`HLSQ_CS_CTRL_REG1`）和 `RB_UNKNOWN_8A00..8A30`；`RB_RENDER_CNTL` 改走 `CP_REG_WRITE`；2D blit 前后切换 `RB_DBG_ECO_CNTL`（`0x05100000`）；间接绘制前加 `CP_WAIT_FOR_ME`；指令缓存 64、每 SP 2048 fiber；GMEM CCU `0x7c400000`；帧缓冲读取描述符加 GMEM 基址；拒绝 bicubic；编译器和 UBWC 布局按芯片号创建，着色器缓存键在非 A635 时混入芯片号。假 GPU 按 A630 内核的取值应答，并会拒绝写入 A630 上不存在的寄存器。验证：主机 268 个测试全过（新增 `tests/a630_test.cpp` 7 个），ASan 无报错；`HAKIOS_METAL_TEST_CHIP=a630` 下 15 个旧测试失败，核对后都是写死了 A635 数值的断言。iOS `libhakios-metal.a`、`hakios-metal-probe`（`MESA=1`，9.6 MB）交叉编译成功。改动在上游克隆中，未提交 |
| 2026-11-08 | A630 Metal 探针首次上机（20:50，120 s，不开基带与 Wi-Fi） | `logs/205045-run.log`：探针按内核 CHIP_ID `0x06030001` 选中 A630 表，GMEM `0x100000` 字节、基址 `0x100000` 与内核一致；CP 级检查全部通过（1 MB `CP_MEMCPY` 逐字节一致、各长度 fill、40 个命令缓冲按序完成、16 MB 拷贝 477 MB/s）。第一个计算派发（`chain160_air`，preload 截到 64）就让 GPU 挂起：`no answer: submission 1027 ... the core has done 1002; RBBM_STATUS 0xe41005; CB1 FSR 0x400`。A630 路径的 `mi8_gpu_recover()` 只是返回 false，`gpu_recover=1` 不生效，所以之后所有派发和绘制都超时，结果作废。疑点：该派发用的是按 A635 编译的 fixture 机器码，A630 是另一代 ISA；手机上为 A630 编译的 `fill_id.ll` 字与主机（A635）的不同，说明编译器确实按 A630 创建了，但它运行时 GPU 已挂住，无法判断对错。120 s 到期正常返回 loader，0 panic |
| 2026-11-08 | A630 `--native` 探针上机（21:07，90 s） | `logs/210754-run.log`：只跑手机上为 A630 现场编译的程序，**6 项全过，0 失败**。`fill_id.ll` 现场编译（64 字、instrlen 1、constlen 12）；派发 1 组 64：64/64 字正确，后面 960 字 canary 未被改动，436 us；16 组：1024/1024 字正确，485 us。`tri_flat` 现场编译并链接，sysmem 中画一个三角形：内部 2016/2016 像素为该颜色，外部 2016/2016 仍是 canary，1597 us；先 Clear 成红色再画：内部 2016/2016、外部 2016/2016 为红，283 us（A630 的 `RB_DBG_ECO_CNTL` blit 切换和 `CP_REG_WRITE` 都在路径上）。FAULTS 0、0 panic，最高 70.4℃。**A630 上第一次跑通 Metal 计算与绘制**。说明上一轮的挂起与 A635 预编译 fixture 一致（未单独证实），A630 的 GPU 复位仍未实现 |
| 2026-11-08 | 阶段 5：A630 GPU 复位与 A630 fixture（代码与构建，未上机） | 上游两条 GPU 路径都没有实现复位（`gpu_recover=1` 原本只出现在文档和用户态里）。新增 `mi8_gpu_recover()`，按 Linux v6.6 `a6xx_recover()` 的 A630（VBIF、无 GBIF）做法：`CP_SQE_CNTL`=3 停 SQE → `VBIF_XIN_HALT_CTRL0`=0xf 等 `CTRL1` 回 0xf（≤100 ms）→ `RBBM_SW_RESET_CMD` 1/读回/200 us/0 → `gpu_init()` + `gpu_cp_start()`；不做 GMU 对 GX 的断电重启。复位后若核心重回 secure 模式就放弃，不再写 SECVID（set-once，二次写会让手机复位），也不重载 zap；失败即 `keep_dead`，此后拒绝所有提交。成功则 fence 置为最后一次提交，FAULTS（param 9）加 1。只有 `gpu_recover=1` 才生效；`hakios.gpu.cpp` 在 "no answer" 报告后调用。内核构建通过（`6513392c…`，仅已知 symbol-set 告警），49 文件驱动检查、354 个 boot-args 检查通过（目录重新生成，新增 `gpu_recover`）。主机 Mesa（`tools/air/mk-host.sh`，装了 llvm-21、libdrm-dev）建成；`hakios-metal/tools/a630-fixtures.sh` 按 chip id `0x06030001` 生成 61 个 fixture 到 `out/fixtures-a630`（仓库里的不动），其中 27 个机器码与 A635 不同（各 chain、纹理、tg_arg 等）；只有 bitcode、没有 A635 fixture 的 kernel 不生成。A630 探针 `out/ios-a630/hakios-metal-probe` 带 `HAKIOS_PROBE_FIXTURE_CHIP`，遇到别的 GPU 就拒绝；原探针遇到非 A635 的芯片时只跑 `--native` |
| 2026-11-08 | A630 完整探针上机（22:13，150 s，复位内核 `6513392c…` + A630 fixture，`gpu_recover=1`） | `logs/221341-run.log`：**281 项中 278 项通过**，GPU 一次也没挂，FAULTS 0，复位代码没有被触发（因此复位本身仍未经真机验证）。0 panic，最高 71.0℃。20:50 让 GPU 挂住的 `chain160_air` 改按 A630 编译后正确（1024/1024 字），chain220、long_chain（500 units，preload 截到 64）、444 units 的片元程序也都正确：**证实上一轮挂起是 A635 机器码导致的**。GMEM 分块、硬件分仓（VSC）、帧缓冲读取、Clear、纹理、混合、私有内存、argument buffer、现场编译均通过；8 次全屏混合绘制 sysmem 4484 us、GMEM 2067 us（2.17 倍）。3 项失败都是探针写死了 A635 的预期：bicubic 在 A630 上按设计被拒；两项全屏 GMEM 检查结果与 sysmem 0 像素差异，但断言要求 24 块，而 A630 的 1 MiB GMEM 只分 12 块。探针已改为按芯片判断（bicubic 被拒算通过，块数按 `gmemPlan` 计算），已重建，未再上机 |
| 2026-11-08 | **WindowServer 首次在 A630 上走 Metal**（22:34，180 s，`METAL_PLUGIN=ca` 镜像 + iPadOS 17 metallib，复位内核，不写存储） | `logs/223453-run.log`：backboardd 打开 `Adreno (hakios-metal, chip 0x6030001)`，QuartzCore 使用 `ca-share/QuartzCore-default.metallib`，451 个 uber shader 变体、986 条管线，没有任何 refused，没有 GPU 挂起和复位，0 panic，最高 70.4℃，SOC 100%。着色器没有缓存，约 121 s 才出第一帧；之后静止时 10 帧/s。帧率测试 16 个手势（`tools/frames.py`）：翻页 54.5、设置打开 59.6、滚动 59.8、Home 键 49.9、回翻 59.0 帧/s；全部 1842 个帧间隔中 5% 超过 16.7 ms，2% 超过 33 ms（面板 60 Hz，`fb_hz=60`）。GPU 繁忙 7%～20%。结束后截图 `logs/fajita-metal-223453-after.png`：主屏图标、小组件、Dock 都正确，但第三行图标（TV、播客、App Store、地图）的名字只画出上半截，原因未查（可能是 GMEM 分块边界，未证实）；壁纸为黑色，可能和 `wallpaper_freeze=1` 有关，未查。插件的 `presented` 计数一直是 0，帧数取自显示驱动。为链接通过，`userland/build.sh` 在没有 `M2V=1` 时给 5 个 weak_import 符号加了 `-Wl,-U` |
| 2026-11-09 | 快速横滑黑带/斜切：只读PP/TE/CTL与GPU fence诊断首轮实现及构建 | 独立内核 `hakios-kernel-ppdiag-20261109-r2`（SHA256 `95787b2a…e65bbd`），未替换稳定镜像；Linux v6.6字段/路由核对、7项解析测试和boot-args回归通过；编译链接完成，仅已知symbol-set检查失败。无TE寄存器写入、无延时/Shader调整。未操作手机：原loader自动写logdump，须先解决RAM-only安全门控。活动PP/外部TE实测、根因、最小修复及五分钟验收均待完成；详见4.14及 `docs/fajita-display-diag.md` |
| 2026-11-09 | 用户授权RAM-only诊断loader，完成构建/禁写测试并启动首轮TE采集 | `LOADER_RAM_ONLY=1`编译移除分区写/flush、拒绝写代理/native UFS与危险参数，USB日志保留；25参数/10写拒绝/读与日志测试、11项xl模拟设备门控通过。稳定镜像哈希不变。用户确认冷启动后getvar只读验证解锁、槽b、4290mV，单次fastboot boot成功，实测ram-only=1；稳定system镜像上传RAM，独立PP诊断内核开始240秒采集。首轮已正常返回，结果见下一行；不计作显示验收完成 |
| 2026-11-09 | 首轮PP/fence实机结果与TE日志缺口 | `logs/215449-run.log`：3310帧，timeout_layers=0、changed_layers=3151、pending_layers=525，fault采样0。PP0 RD line活动，其余PP读数0；TE/route一次性配置被IOLog环形覆盖，21份live均不含fbdiag，external TE状态仍未知。仅修正配置日志保留并构建r3（`d253ffc9…129f46b`）；用户再次确认冷启动，验证解锁/原厂fastboot/4277mV后单次boot相同RAM-only loader，ram-only=1，启动180秒补采（start60/secs110/every60）。第二轮结果见下一行；未修显示机制、未作五分钟验收 |
| 2026-11-09 | TE补采完成：活动PP0未启用外部TE、Tearcheck关闭、autorefresh开启 | `logs/221106-run.log`：180秒正常返回；CTL0 TOP=0x20020、LM0 layer=0x1000005，PP0 sync=0x80088（bit20=0）、tear=0、autorefresh=0x80000001，10份完整配置一致；PP0 RD line活动、PP1–3全0。窗口3087帧，timeout_layers=0、changed_layers=2892、pending_layers=435，faults采样0，最高67.4℃、SOC100%。已完成TE配置事实核实，不证明面板无TE输出，不等价于黑带/斜切根因完全确定。所有测试仅fastboot boot + RAM系统镜像，无TE写入/Shader或延时更改，稳定镜像SHA256最终核验不变。最小修复及连续5分钟无黑带近60 FPS验收仍待办 |
| 2026-11-09 | T01–T03二进制时间线实现、本地验证与首轮启动 | 核对2021 LKML autorefresh补丁及v6.6 DSI 6G寄存器偏移；记录对象/声明generation、exact wait fence、逐helper CPU复制、PP/DSI/VIG0状态，不改显示同步策略。独立内核timeline-r2 `da595d4d…fcd63423`、禁写loader镜像 `837dc5eb…8a2b2496`；12项解码测试、4线程40000记录并发/边界测试、禁写/参数回归通过。用户确认冷启动并选择外部拍屏，验证解锁、4304mV和ram-only/display-trace=1后开始240秒RAM采集；运行与输出结果见下一行。T04/T05只有设计，未写TE/autorefresh/CTL，未作五分钟验收 |
| 2026-11-10 | T01–T03时间线完整导出及物理录像核对 | 235410轮正常返回：64MiB二进制、337380条全部提交、0丢失/洞、12723段copy全配对。2373/4234正常swap存在等待/复制声明写代际不匹配；swap249确证等447/gen123后复制449/gen124，复制结束449仍未完成。147441条HW采样中127585条DSI MDP busy，而WR predicate全false；12184段copy内有busy且CPU PA/SRC0_ADDR都0x9d400000，stride都4320。完整CSV/JSON与evidence.md位于logs/235410-timeline。用户物理录像46.33s/30fps已隔离，10.5s和25.5s帧可见内容断裂，未做微秒强行对齐。faults全0、最高70.7℃、SOC100%，未见panic/GPU Hang；该轮仍只读，未修复、无修复后录像或五分钟验收 |
| 2026-11-10 | Phase 1源Surface Lease实现、主机压力测试与短压力启动 | backing按物理页集合识别，原子绑定对象/代际/write fence/epoch并保留；producer在cache维护与提交前等待reader释放，睡眠释放GPU锁，重查handle serial。CA真实提交屏障防deferred提前发布，unsupported CPU/事件路径明确拒绝。主机ASan/UBSan 5000读/5000释放、0代际/像素错误，无关提交可进展；3项提交屏障、16项C API回归（shader分支部分跳过）、8项lease审计与12项旧trace测试通过。独立r4内核1b1cf910…、root66209a1f…，492项仅插件替换、旧render/compiler对象及稳定镜像哈希不变。用户确认冷启动后验证解锁/4311mV，开始240秒hold=10ms压力轮；结果见下一行；尚未五分钟验收，无DPU/TE/autorefresh/目标scanout更改 |
| 2026-11-10 | Source Lease短压力实机审计通过（受支持路径） | 103656轮正常返回；107003记录0丢失，10731段CPU copy均在ready且未释放的lease内，0代际/backing/fence违规，1938次阻塞与获准复用。全程引用账目平衡、active≤2、backings 2–4，invalid/failed/timeout/abort/alias拒绝均0，producer标记已确认。最高65.5℃、SOC100%，未见panic/GPU Hang。真实lease557证明下一代写在释放后才提交。压力延迟10ms，未据此做性能或DPU结论；无延迟五分钟轮随后启动，见下一行 |
| 2026-11-10 | 启动Source Lease无人工延迟的五分钟验证 | 用户确认再次冷启动，允许约420秒会话并选择暂不能录像；只读核验解锁和4304mV，单次RAM-only引导相同r4内核/root，稳定system镜像不变。hold=0、trace60–390s、5000us采样，要求从内核启动约70s连续滑动300s并反馈黑带/斜切次数。该轮结果见下一行；修复后视频仍待 |
| 2026-12-02 | GPU #2 真机验证通过：`mi8_gpu_recover()` 硬件复位 + 复位后 578 次提交与 SMMU 恢复全通 | 在 `drivers/gpu/hakios.adreno.c` 新增 opt-in `gpu_recover_test=1`（默认关，需配合 `gpu_recover=1`）在 `gpu_keep_begin()` 末尾执行 reset 前 `CP_MEM_WRITE` → `mi8_gpu_recover()`（SQE halt → VBIF drain `XIN_HALT_CTRL1=0x1f000f` → `RBBM_SW_RESET_CMD` → `SECVID_TRUST_CNTL=0` → `gpu_init()+gpu_cp_start()`）→ reset 后 `CP_MEM_WRITE` 校验；4 项仓库校验（395 参数）全通。独立构建 `work/gpu-recover-r2-20261202/target-r1/hakios-kernel-gpu-r2`（SHA256 `ae0b8b52…b372cbd`，`raw=2`/`judge=0`），经 90 秒 RAM-only + `system.apfs`/`root.apfs` 真机实测（`work/gpu-recover-r2-phone-20261202/`，`returned 1441823 0`，无 panic，稳定 4 项不变）：日志明确输出 `pre-reset fence=1 done=1 data=0x11223344/0x55667788`、`mi8_gpu_recover()=PASS keep_faults=1`、`post-reset fence=2 done=1 data=0x55aa1234/0xdeadbeef result=PASS`；复位后 WindowServer/SpringBoard 正常完成 578 次 GPU 提交（1483 command buffers），退出输出 `mi8gpu: SMMU restoration PASS (13 registers)` 与 `PAS_SHUTDOWN(13): rc 0 result 0`。未提交推送 |
| 2026-12-02 | GPU #1 修复并真机通过：`mi8gpu` 退出 SMMU 恢复 PASS | 修复 `drivers/gpu/hakios.adreno.c` 中 `gmu_smmu_restore()` 与 `g3d_smmu_restore()`：`a630_smmu_restore_s2cr()` 在 `SMR==0` 下对 `0x200ff` 走高通 SDM845 `0x100ff` 逻辑 FAULT 编码，并在 Stage-1-only Adreno SMMU（`ID0.S2TS==0`）确认 `SCTLR=0`/`SMR=0`/`S2CR=0x200ff` 时放行保留的 `CBAR=0x1f300`。独立构建 `work/gpu-smmu-fix-20261202/target-r1/hakios-kernel-gpu-r1`（SHA256 `eeae4237…d90ea6ba`，`raw=2`/`judge=0`），经 90 秒 RAM-only + `system.apfs`/`root.apfs` 真机实测（`work/gpu-smmu-r2-phone-20261202/`，`returned 1441823 0`，无 panic，稳定 4 项不变），退出日志明确输出 `3D core SMMU put back: SMR 0 S2CR 0x000200ff (was 0x000200ff)`、`put back S2CR: wrote 0x000200ff, read 0x000200ff` 与 `mi8gpu: SMMU restoration PASS (13 registers)`，彻底消除既有退出 SMMU 恢复告警与内存滞留。未提交推送 |
| 2026-12-02 | Camera r14 SpringBoard + iOS `Camera.app` 首次前台实时取景成功 | 预分配 20 MiB DMA/SMMU/ready 池并修复早期退出 `physical_quiesce()`；独立 12 驱动内核 `hakios-kernel-camera-r14`（SHA256 `e158b6d0…9a1813eb`）+ `system.apfs`/`root.apfs` 单次 RAM-only 300 秒干净返回（`returned 1441823 0`，1,446,728 B，无 panic，稳定 4 项不变）。连续 4 次会话零碎片失败；前台打开 `Camera.app` 后置主摄 IMX519（C-PHY 3-trio）累计 195 帧，向 `PrimaryScaler` 实时输出 17 幅 `1504×1128` 420f ISP/3A 取景画面（`15.3 ms / 1.0x / R1.03 B1.22 / 4475 K`）；随后因 BQ27441 短暂 `status=3` 触发 `stage=1` 锁死 `faulted`（`smmu_dirty=0`）。证据 `work/imx519-r14-phone-20261202/`，未提交推送，`camera` 保持 `partial` |
| 2026-12-02 | Camera r13 SpringBoard + iOS `Camera.app` 首轮实测 | 独立 12 驱动内核 `hakios-kernel-camera-r13`（SHA256 `594f0e52…8fb6b9d54`）+ `system.apfs`/`root.apfs` 单次 RAM-only 300 秒干净返回（`returned 1441823 0`，1,446,728 B，无 panic，稳定 4 项不变）。`mediaserverd`/`libhakios.media.dylib` 自动接入 `/dev/hakios-camera`：后置 IMX519 2 帧切前置 IMX371 75 帧（共 77 帧）进入 `camera_isp.c` 软件 ISP/3A（`11.5 ms / 1.0x / lux 127 / 5351 K`）。前台打开 `Camera.app` 发起第 3 次会话时在 `armed==0` 阶段返 `err=-5`（`kmem_alloc_contig(20 MiB)` 受碎片化影响），且 `teardown` 未调 `physical_quiesce()` 致 `hw.dma_quiet=0` 未关 PLL0。证据 `work/imx519-r13-phone-20261202/`，未提交推送，`camera` 保持 `partial` |
| 2026-12-02 | Camera r12 真机全通：IMX371 连续流+3A、热切后置主摄 IMX519（C-PHY 3-trio）连续流+3A+导出 | 修复 r11 克隆树旧 `doconf` Makefile 编入旧源问题及 `camdev_read` 切摄等待；独立 r12 内核 `work/imx519-r12-verified-20261202/target-r1/hakios-kernel-camera-r12`（SHA256 `3ced198e…4592ae0e`，`raw=2`/`judge=0`）经 `.d` 与二进制核验后单次 RAM-only 上机（`work/imx519-r12-phone-20261202/`）。前摄 IMX371 连续 7 帧 `4656×3456` + `set_exposure(2000,512)` 实时提亮（`err=0 smmu_dirty=0`）→ 热切后置主摄 IMX519 C-PHY 3-trio 连续 6 帧 `2328×1748` + `set_exposure(1500,512)` + `HAKIOS_CAMERA_KEEP` 导出 `observe/recording.raw`（`5,095,424` B，SHA256 `2405fcf6…cba121c7`，`camraw.py` 解码 `1164×874`）（`err=0 smmu_dirty=0`）→ 干净定时返回 `returned 26883 0`（SOC 83%、电池 28.8–28.9℃、TSENS 最高 37.1℃）。稳定 4 项哈希不变，未提交推送，`camera` 保持 `partial`（待 `system.apfs` iOS `Camera.app` 端到端与 IMX376K DT 澄清） |
| 2026-12-02 | Camera r10-r2 真机实测 + r11 多帧重武装修复 | r10-r2 单次 RAM-only 实测干净返回（`returned 24583 0`，17 份 live + `terminal.raw` 29,489 B，SOC 83%、电池 27.1–27.3℃，`smmu_dirty=0`，无 panic），**首次经 `/dev/hakios-camera` 向用户态 `cam5_hello` 读出完整 16MP IMX371 RAW10 帧**（`got=20127864`，`4656×3456`）；第 2 帧超时 `err=-6` 定位为 `fajita_camss_rearm_wm()` 误写 `0x2040` 而非 `VFE_BUS_IRQ_CLEAR_GLOBAL 0x2068`（核对 `camss-vfe-17x.c` L131/L349），且超时后锁死 `faulted` 阻断了 IMX519 切换。r11 修正为 `0x2068=1`、补齐 `cam=5` 异常寄存器日志并在 `dma_quiet && !smmu.dirty` 时允许干净重置会话；48+408+1471 项主机回归通过，独立 r11 内核 `work/imx519-r11-rearm-20261202/target-r1/hakios-kernel-camera-r11`（SHA256 `1d800b3c…f2434ac`，`raw=2`/`judge=0`）链接完成。证据 `work/imx519-r10-phone-20261202-r2/`，稳定 4 项哈希不变，未提交推送，`camera` 保持 `partial` |
| 2026-12-02 | Camera r9/r10：连续流、3A/ISP 桥接与后置主摄 IMX519（C-PHY 3-trio）离线完成 | r9 实现 `cam=5` `/dev/hakios-camera` 连续流、`fajita_camss_rearm_wm()`、`fajita_imx371_set_exposure()` 并桥接既有 `userland/src/` 软件 ISP/3A/iOS `Camera.app`（r9 内核 `1e66c6af…0eab3ec`）；r10 进一步导出参数化 CCI、新增 `hakios.camera_imx519.h/.c`（272+28+23+5 寄存器、`2328×1748@30fps` RAW10 RGGB、Sony 1024-base 增益）、`fajita_camss_arm_cphy()`（CSIPHY0 3-trio + CSID0 `0x01032102`）及 `HAKIOS_CAMERA_SENSOR` 前/后摄切换，IMX376K 因 `GPIO78/79` DT 命名矛盾显式阻塞。5 组主机 ASan/UBSan（3154+79+408+1471+48）与 4 项仓库校验全通；独立 8 驱动 r10 内核 `work/imx519-r10-multisensor-20261202/target-r1/hakios-kernel-camera-r10`（SHA256 `32b68045…484b7ff`，`raw=2`/`judge=0`）链接完成。稳定 4 项哈希不变，未上机、未提交推送，`camera` 保持 `partial` |
| 2026-11-10 | Source Lease无延迟长轮审计通过，五分钟视觉验收未完成 | 111121轮420s正常返回；180407条记录完整，15765段copy的准确fence/对象/代际/backing/epoch全通过，0提前复用；85次阻塞与获准，0错误/超时/中断/别名拒绝，引用账目有界，最高63.9℃、SOC100%。用户确认只滑动一段时间，报告大黑带/斜切/卡顿未见、滑动流畅，但设置竖滚偶发小块撕裂。活动约一分钟，不能把单个60FPS窗口或420s会话记成连续5min验收；无修复后视频。DPU/TE/autorefresh/目标地址与stride未变，残余撕裂不直接定因；所有稳定镜像最终哈希一致 |
| 2026-11-10 | Wi-Fi收尾补丁、本地回归与独立验收镜像 | 修正Apple80211身份/省电能力报告及输入输出边界、SMMU FSR误报；33+14项ASan/UBSan主机测试、49驱动/364参数检查、arm64验收程序编译、内核重新链接通过（仅已知symbol-set失败）。wifi_check与独立RAM root已导出work/wifi-closeout-20261110，491条目仅检查器/任务两处变化，原镜像未覆盖。QEMU完整Darwin启动且无无线电时正确拒绝，不计硬件通过。本轮未操作手机；UI、重连和30分钟流量验收仍待用户冷启动与实际操作，Wi-Fi保持partial。详见4.9.1和docs/fajita-wifi-closeout.md |
| 2026-11-10 | Wi-Fi首次RAM上机被loader策略拒绝，未启动内核 | 用户已确认冷启动/电量/温度，原厂fastboot解锁/槽b/4315mV；只有一次成功RAM-only boot，system上传后单次run返回not-started。logs/152720-run.log明确拒绝storage/root/remoteproc参数：现有显示专用策略禁止ufs/mi8rp/wifi等，不能拿哈希通过当兼容。未放宽保护、未换普通loader、未重跑或改分区；手机停在RAM-only loader。修复xl把not-started误报成功及误记.ran的问题，5项主机mock通过。Wi-Fi新补丁硬件验收仍未开始，详见work/wifi-closeout-20261110/short-evidence.md |
| 2026-11-10 | 经明确授权制作独立Wi-Fi只读loader，完成基带存储审查与配套内核加固 | hc无写回调；RMTFS写仅RAM、SYNC不持久化、tqftp WRQ丢弃ACK。补SMEM/GLINK边界；新profile保留全部固件禁写、仅7种基带分区只读句柄、精确参数白名单与单会话一次门控。171策略/100非法op/11 payload、46服务边界ASan/UBSan、16 xl门控/8结果测试及普通/显示版检查通过；配套内核重新链接，源码冻结/稳定镜像哈希复核通过。最终work/wifi-readonly-20261110-r2含img4bb0c698…及内核5c184826…，本地preflight通过；本轮未访问手机，首次硬件执行仍待重新冷启动确认。详见docs/fajita-wifi-readonly-loader.md |
| 2026-11-10 | Wi-Fi r2只读loader首次真机240秒短测返回 | 用户新确认后单次RAM boot/run；日志162854-run.log returned 1441823 0。532/607字符、6分区/0 raw unit；24个保存日志覆盖36样本完整：预设AP未找到导致前8未连接FAIL，随后28个关联/路由/DNS配置PASS，Settings列表和桌面Wi-Fi图标有截图。最高69.1℃、SOC100%；退出仍GPU SMMU恢复告警，POWERSAVE5次EINVAL；未作30min/吞吐/新HTTPS，不计完整验收。session-used=1后未重跑，完整记录work/wifi-readonly-20261110-r2/short-evidence.md |
| 2026-11-10 | 摄像头适配首阶段：双 DT 证据、平台隔离及只读预检 | 新 DT 确认包含旧树缺失的 IMX519 主摄，另有 IMX371/IMX376K；保留副摄供电命名矛盾，不猜测上电。SDM845 在公共入口拒绝 Redwood 硬件路径，专用 cam=1 只读11个CAMCC/18个GPIO，默认关闭，不建camera节点；70项ASan/UBSan实际C测试、驱动/设备/参数检查通过。独立内核编译链接成功（仅既有symbol-set检查失败），两入口符号已核对，SHA256 1c96f274…1df420bb，产物和日志在work/camera-preflight-20261110。稳定内核/.config/root/system哈希不变；未上机、未修改loader、未读ID或出帧，camera保持missing。详见4.13.1和docs/fajita-camera-bringup.md |
| 2026-11-10 | 振动/触觉反馈首版：PMI8998后端、HAL重试与独立r2产物 | 按DT与公开寄存器资料修正旧计划地址；新增默认关闭的设备后端，opt-in fragment默认haptic=1只读，haptic=5才允许限幅/限时包络播放，错误与退出清PLAY/EN。82项ASan/UBSan检查、HAL/配置专项、参数及WSL设备仓回归通过；最终内核/HAL编译链接成功，仅既有symbol-set检查失败。最终内核70秒QEMU启动回归正常返回且拒绝PMI8998访问，无panic；此前360秒同HAL测试见Actuator波形，但CoreHaptics引擎创建-4810，明确未通过。work/haptic-20261110-r2含内核e26686da…、HAL c3b02ad5…、root56311f22…、源码快照/日志/完整哈希；root490条目只改HAL和测试任务，稳定内核/.config/root/system哈希不变。通用配置4项既有失败已隔离复现。未上机、未写分区，haptic仍missing/进行中；振感、校准、快速连击及CoreHaptics端到端待验收。详见4.10及docs/fajita-haptic-bringup.md |
| 2026-11-10 | 音频适配首阶段：路由纠正、平台隔离、GPIO/MBN预检及独立镜像 | 双DT证实TFA9894/QUAT_MI2S扬声器与WCD9340/SLIMbus分路，旧Mi8 ADSP实验30MiB改为26MiB并补头/表/对齐写边界。135项实际C/ASan/UBSan及45项配置/打包/RAM-only检查通过；4项通用配置失败已在前音频隔离视图复现。最终内核编译链接成功（仅既有symbol-set失败），三个音频符号及源码哈希核对通过；QEMU到hello并正确拒绝SDM845预检，hello退出触发预期initproc panic后返回，不计完整Darwin/物理音频验证。work/audio-preflight-20261110含内核95d9642f…d27b69f1、root31a7bae0…b9df915、配置、源码快照与日志；root仅新增固件及禁用自动任务。稳定镜像未覆盖，未上机/写分区/改loader。ADSP启动、APR流、TFA保护/出声、WCD录音均未实现；audio保持missing/进行中。详见4.12与docs/fajita-audio-bringup.md |
| 2026-11-10 | 振动/摄像头/音频三项只读预检联合真机通过 | 用户确认冷启动、电量≥20%、温度<95℃；一次已核验RAM-only boot（837dc5eb…）后确认ram-only=1/result=idle，稳定system上传2365MiB/71s，联合内核d8d9b82c…执行90秒（实际参数372/607字符），logs/230617-run.log returned 1441823 0。haptic=1读10寄存器、APID250/EE0、type0x15/subtype0x09、STATUS/EN/PLAY=0；cam=1读11CAMCC/18GPIO；audio_probe=2验证13段26MiB MBN及7GPIO，三个完成标志齐全。17份日志无panic，最高已记录芯片70.4℃、BQ SOC100%；battguard却读-1%不可动作，退出GPU SMMU restoration FAIL仍存在，不计保护/清理全通过。未驱动马达、未上电相机、未启动ADSP；未写分区、未换稳定镜像、未重跑。work/three-preflight-20261110保留证据/哈希/源码；三项功能仍missing，只有只读预检子阶段通过。 |
| 2026-11-11 | 按用户新指令适配蓝牙、三段滑块、手电／闪光：代码集成与本地验证 | 新增设备后端及三个默认关闭的独立片段；纠正GPIO24为SOUTH，隔离Redwood硬件路径。蓝牙仅GPIO快照/H4-QCA基础，滑块三档只读去抖/绝对事件/用户态通知，手电仅通道0≤100mA/2s软件期限及故障关灯；原生蓝牙、iOS静音策略和高电流闪光未完成。11组主机检查全通过；外设21驱动/默认17驱动内核与用户态库编译链接成功，仅既有kext符号集检查失败。最终QEMU三种门控场景均到hello并返回（预期hello退出panic）；独立产物work/peripherals-20261111，内核c79e60b3…e16210d。冻结源码逐项核对，稳定内核/.config/root/system哈希未变；未上机、未改loader/写分区/提交。三项device状态missing，计划进行中；详见docs/fajita-peripherals-integration.md。 |
| 2026-11-11 | 外设首轮真机只读预检失败；修正MMIO映射释放契约 | 用户确认fastboot，解锁/槽b/4272mV；单次已验证RAM-only boot后确认idle，仅执行一次75秒上限轻量run。logs/204726-run.log返回11878字节，蓝牙GPIO45–48读出后永久映射释放panic；不是完成75秒会话，未到hello/滑块/手电/健康采样。回溯与XNU源码定位普通ml_io_map永久映射不能ml_io_unmap；蓝牙/滑块改用可释放API，补足mock并用旧API变异验证能抓错。修正版内核5841368c…ee669b81e已重编/QEMU三门控通过（仅既有symbol-set失败），独立产物work/peripherals-20261111-r2；首轮证据work/peripherals-phone-20261111。未点灯、未写分区、未改loader、未重跑；稳定镜像哈希不变，修正版需新冷启动确认后实测。 |
| 2026-11-11 | 第二轮外设只读快照推进，滑块16KiB页释放panic；r3修正 | 新确认后单次boot/run r2，logs/210256-run.log返回25641字节但有panic。蓝牙快照/清理与闪光模块只读survey完成；SOC100%、电池28.7℃、芯片样本38.4℃。滑块因继承状态/读取拒绝后清理时PTE未对齐panic，未采到档位/未到hello/未跑满75秒。修正allocation base/span与寄存器view混用，保留引脚保护并增加CTL/IO值诊断；4K/16K各56场景和3项负向测试、r3重编/QEMU门控通过（仅既有symbol-set失败）。独立内核dba9189c…92221172在work/peripherals-20261111-r3；第二轮证据work/peripherals-phone-20261111-r2。未点灯/写分区/当前会话重跑，稳定镜像哈希未变；r3未上机，三项功能仍missing。 |
| 2026-11-11 | 第三轮r3正常75秒返回；确定滑块继承下拉不匹配 | 新确认后单次RAM-only boot/run，logs/212547-run.log返回21038字节，14份日志无panic；到hello并出现75秒定时结束。蓝牙GPIO45–48及闪光10寄存器只读快照完成；滑块拒绝GPIO126 CTL0x0357e000=0x1（mux0/pull1/oe0），DT要求bias-disable；安全停止并成功清理，未采到档位。SOC100%、电池30.8–30.9℃、芯片最高已记录40.4℃；MODULE/CHANNEL=0，STATUS3仍c0未放行。证据work/peripherals-phone-20261111-r3含原始/live日志、哈希、result；稳定内核/.config/root/system未变。未点灯、启射频、写引脚或分区、重跑；会话/受测清理通过，但完整预检及三项功能未完成。 |
| 2026-11-11 | 继续三段滑块：显式去下拉初始化、原值恢复和失败隔离 | 按用户请求新增slider=1 slider_configure=1受控路径；只写三GPIO的CTL pull位，验证输入/IRQ、保留其他位、逐写读回，保存并恢复原值。失败保持pending/映射，CPU停驻后补恢复，未确认则阻止loader交还；默认及原片段仍只读。4K/16K各177主机场景、108停机门控、3项旧错误负向回归通过；独立审查无已确认遗漏，真实MMIO/非协作写者/SMP仍待验。18驱动滑块/17驱动默认内核链接成功（仅既有符号集失败），QEMU四场景到hello并定时返回无panic。work/slider-configure-20261111含内核b7d98bdf…f713295、源码/日志/哈希及未执行的session.env；稳定内核/.config/root/system哈希不变。未访问手机/写分区/改loader/提交；GPIO写入和三档仍未真机验收，系统静音策略未实现。 |
| 2026-11-11 | IMX371 r3 上机前安全检查受阻，未启动手机测试 | 原厂fastboot只读核验sdm845/解锁/槽b/4288mV；SOC/温度getvar不支持，r3摄像头上电前无有效健康样本同步门控，运行期保护不能替代准入，故未boot/run/上电/写分区。内核/loader/root哈希匹配；system差异定位为WSL与Windows既存镜像不同，Windows与此前真机哈希一致，未覆盖稳定产物。证据work/imx371-r3-phone-precheck-20261111；r3仍未上机，camera仍missing，等待本轮健康确认或有效证据。 |
| 2026-11-11 | IMX371 r3第三轮真机：ARM失败、SMMU回滚路径及可见隔离停机 | 用户补齐新冷启动/电量/温度确认后，一次已核验RAM-only boot、一次120秒run；logs/231831-run.log hung 1310720 0/退出2，无RAW。live.5报告phase6/primary=-9/restore=-9，其他清理结果0；最终明确MEDIA QUIESCENCE UNCONFIRMED/camera0x59，不返回loader。按冻结源码推断先前ID校验/配置成功，ARM错误指向SMMU绑定失败后的回滚失败，具体寄存器仍待核，不宣称出帧。31份日志无kernel panic标记，SOC100%、电池31.2–31.5℃、芯片最高已记录41.4℃；实际参数379字符/载荷哈希及稳定产物前后完整性通过。work/imx371-r3-phone-20261111保留证据；已要求物理关机，运行后确认未收到；未重跑、软件重启、改驱动、刷写或提交，camera仍missing。 |
| 2026-11-11 | IMX371 r3后确认物理关机；本地SMMU双故障模型复现 | 用户明确物理关机后仅本地排查。核实Linux v6.14某些固件忽略S2CR FAULT写入的依据；实际r3 C代码在忽略写入和持续TLB-sync超时两种模型下都复现phase6/primary=-9/restore=-9/state0x59，无stream/导出/释放/恢复重试。CAMSS305/provider1457项ASan/UBSan通过；已确认原bind错误被回滚错误覆盖、缺首错读回，故真机具体寄存器尚不能唯一确定。work/imx371-smmu-investigation-20261111含独立WSL输入快照/编译命令/日志/哈希；未改生产驱动、内核、loader或操作手机，camera仍missing，未提交/推送。 |
| 2026-11-11 | 受控滑块首轮基础通过：三态报告、原值恢复与75秒正常返回 | 新确认后单次禁写loader boot/run内核b7d98bdf…f713295，logs/223652-run.log返回21166字节，15份日志无panic/恢复失败/隔离。三GPIO原始CTL均0x1，显式bias-disable写后验证成功；报告silent/vibrate/ring，60秒到期恢复继承pull并读回，75秒返回。后两状态在窗口末尾，不算长停留/反复往返或物理档位标签全面验收。SOC100%、电池27.8–28.1℃、芯片最高已记录37.1℃，稳定内核/.config/root/system哈希未变；无点灯/启射频/分区写入/重跑。work/slider-phone-20261111保存证据，基础测试true，完整系统功能false；slider升级partial但默认关闭，用户态桥和原生静音策略未测/未实现。 |
| 2026-11-12 | IMX371 r4首错诊断实现、独立内核链接与QEMU双路径验证 | bind原错误不再被rollback覆盖；bind/restore各自保留首错操作/寄存器/期望/读回有效性，失败后日志不新增MMIO或锁内打印。380/1457/3154/93/108/49项相关主机回归通过；旧305项r3/r4轨迹160887事件一致。新内核49efc5b5…b337613在work/imx371-capture-20261111-r4，原始make2仅既有symbolset失败、judge0，实际重编链接及输入/符号/格式串核对。QEMU错机型拒绝与默认关闭均到hello/返回且host0，但有预期initproc panic；两载荷内核哈希与导出一致。稳定内核/.config/root/system未变，默认生成选择恢复；未操作手机/改loader/提交推送，r4未上机，camera仍missing。 |
| 2026-11-12 | 准备r4 RAM-only真机轮次，未启动 | work/imx371-r4-phone-20261112保存session.env、输入/工具哈希、本地preflight及runbook。保持r3同参数120秒/20秒延迟/95℃/20%门控，只换r4内核；8项哈希、载荷内核/root一致，8个环境拒绝变体及保存的loader策略115项主机断言通过，估算379/607字符。没有查询USB/boot/run/写分区；待本轮新的冷启动/原厂fastboot/健康与主动相机确认后逐步核实ram-only=1和idle，单次run、失败停止、无自动重试/重启。准备不构成真机授权或硬件验收，camera仍missing。 |
| 2026-11-12 | r4单轮RAM实测取得S2CR9首错，仍无帧且隔离停机 | 新冷启动/健康确认后单次boot/run，logs/003845-run.log hung 1310720 0/退出2。phase6 primary=-5 restore=-9；bind/restore同在Apps SMMU+0xc24(S2CR9)期望20000、有效读回200ff，选context7/槽9–14。本轮首错不是TLB超时，字段差异CBNDX低字节；忽略写入或归一化机制仍待核，不盲目放宽检查。最终明确camera0x59资源隔离/禁止返回；已提示物理关机，运行后确认未收到。31份主/live日志与379字符参数/载荷哈希/前后完整性见work/imx371-r4-phone-20261112/run-01；SOC100%、电池30.5–30.9℃、最高已记录芯片41.4℃，无kernel panic标记不等于安全返回。监视器v1语法失败原件/v2日志保留，非连续监视验收；无重跑/软件重启/刷写/驱动修改/提交，camera仍missing。 |
| 2026-11-12 | SMMU专项：修复恢复journal，真实首写机制仍受阻 | 先完成r4源码/日志及Linux v6.14/v7.1-rc1对照，确认restore重复FAULT20000而非恢复旧200ff；新增S2CR/SMR/CB尝试记录，只恢复本轮尝试资源，真实读回失败/未知quiescence仍隔离。旧/新同模型回归退出1/0，primary均-5，新restore0但非硬件证据。ASan/UBSan 386 CAMSS+1457 provider+25 SMMU通过，AArch64对象编译通过；无新内核链接/QEMU/手机读写。invalid槽/disabled CB所有权、r4后冷启动及安全恢复不明，最终BLOCKED_SAFETY，不移植quirk/改掩码/恢复Camera开发。work/smmu-convergence-20261112保存修改前审计、源码快照、日志/退出码/patch与稳定产物哈希；camera仍missing，两仓既有修改保留，未提交推送。 |
| 2026-11-12 | SMMU最小实验准入复核与离线证据工具 | 补查历史Apps SMMU76槽/45CB、槽9曾供Wi-Fi使用，不能证明Camera专属/当前租约。单槽BYPASS探测无需CB编程，但200ff原值下读回200ff不能区分转换/忽略；独立只读入口仅设计，不加入未授权硬件写路径。新离线清单/判定工具24项测试与Python编译通过，三份历史观察不跨会话合并，所有报告write_authorized=false；旧C/header/test与上轮已测hash一致。work/smmu-admission-20261112保存命令/输出/证据；无手机读写/新内核/QEMU/Camera全链路开发。固件所有权/当前完整快照/异常恢复/新冷启动仍BLOCKED_SAFETY，camera missing、未提交推送。 |
| 2026-11-12 | Nura SSH只读取证，确认当前分组与能力 | 用户给出当前IP后严格复用主机密钥，3次采集同boot_id；OnePlus6T/6.14.0-rc5-sdm845，SOC100%、电池23.4℃、最高温区29℃。当前Linux已有日志报告Apps SMMU76槽/45CB；CAMSS group12、Wi-Fi group10，DT SID配置核对一致。QCOM SMMU已编入、QCOM_DEBUG关闭，disable_bypass不是quirk标志；debugfs普通权限受限，doas认证失败已保存，未绕过。未取得slot9租约/quirk/保留CB，dirty包来源不冒充确切内核源commit。无SMMU MMIO/Camera/写分区/重绑/新内核，work/smmu-nura-readonly-20261112归档；写实验仍BLOCKED_SAFETY、camera missing，未提交推送。 |
| 2026-11-12 | Nura user→su root只读目录采集成功 | 独立控制台认证，已核验主机密钥，日志UID0/OnePlus6T；四个候选SMMU debugfs目录明确不存在，未打开其他未知诊断文件。新boot与前次区分，同轮复核QCOM_DEBUG关闭、76槽/45CB、Camera12/Wi-Fi10；SOC100%，23温区最高41.4℃。root目录权限阻塞解除，但quirk/slot9/CB分配仍未取得，不以root或组号当所有权。work/smmu-nura-root-20261112归档成功/旧失败、源码未变及哈希；无MMIO/Camera/重绑/复位/分区写命令或新内核，BLOCKED_SAFETY、camera missing，未提交推送。 |
| 2026-11-12 | Nura6.14内核源码基线与包层补丁溯源 | APKBUILD固定17a3e6f…，Linux tag6.14-rc5-r2→a4a685e2…，包层仅LG UART补丁，配置/补丁校验及patch check通过。公开APK控制身份与installed记录一致、datahash通过；历史Nura boot内核/DTB与公开包逐字相同、嵌入配置与配方一致。固定commit关键SMMU源码核实RMR日志及QCOM_DEBUG非只读导出属性。完整大归档下载中断/续传不支持，完整SHA512未验；实时build ID采集SSH超时255，dirty diff与可复现构建仍未完成。work/nura-kernel-provenance-20261112保留公开来源、哈希、失败原件与比对；未执行下载脚本/构建部署/访问SMMU，camera missing、写实验BLOCKED_SAFETY，未提交推送。 |
| 2026-11-13 | 补齐Nura当前运行构建身份到公开包的联系 | 一次普通user只读SSH，boot_id前后一致；GNU build ID64dce034…438fba、完整84字节notes在公开包Image唯一匹配，实时配置SHA256与内嵌/配方一致，当前包控制身份/版本/banner一致。7项有界notes解析测试通过；work/nura-runtime-link-20261113保存命令/原始输出/比对结果，旧超时不覆盖。不是内存逐字校验或可复现构建，完整源码归档/dirty diff/签名验签仍待；无root/MMIO/Camera/配置写入/新内核，硬件所有权/恢复仍BLOCKED_SAFETY，camera missing，未提交推送。 |
| 2026-11-13 | 只读Linux SMMU软件状态导出方案设计完成 | 补审固定源码锁及生命周期：stream_map_mutex不覆盖attach、CB位图另有atomic路径；设计A不可变quirk/能力、B完整writer记录和值镜像快照，默认关闭、root只读、无PM/MMIO/任意内存，FD快照不持live设备指针，移除/release有明确约束。覆盖注册/回滚/失败释放、在途计数、多字段一致性、容量/权限/并发测试门槛；本轮仅文档与源码哈希核验，未写驱动补丁/跑测试/编译/访问手机。work/smmu-sw-export-design-20261113保存依据，详见既有Camera专项；方案不构成硬件租约或部署授权，camera missing、BLOCKED_SAFETY，未提交推送。 |
| 2026-11-13 | A级Linux静态软件信息导出实现与组件验证 | 新增固定Linux七文件补丁及主机测试：双门控默认关闭、仅fajita Apps、probe后冻结JSON、root只读/4-open配额/晚释放，不读硬件或动态表。34实际C ASan/UBSan场景、off空桩和JSON/集成检查通过；真实Linux n/y AArch64组件编译、归档和可重定位链接均0，两档仅导出开关差异，非整机内核验收。独立静态复核无确认缺陷，原生对象早期参数/ro_after_init及无MMIO/PM外部调用已查。完整Git源树fsck通过并校正旧Kconfig截断输入，原始失败保留。tools/linux-smmu-sw-state-a.patch与work/smmu-sw-state-a-20261113可复验；未部署手机/读取真实quirk/B级实现/提交推送，camera missing、硬件BLOCKED_SAFETY。 |
| 2026-11-13 | 独立A级诊断Linux内核完整构建及离线验收 | 新release6.14.0-rc5-sdm845-smmu-a-20261113，build IDea3119d2…d1cb5；Image.gz f0c5a615…e637874。首次ld因Clang宽字符优化引入wcslen失败2，复现后仅SMB对象禁该builtin优化，源码/功能不变，完整增量链接和模块staging均0。vmlinux/Image/gzip/DTB/默认关闭flag/内嵌配置/935匹配模块及复制hash通过；work/smmu-diag-kernel-20261113保留原失败、命令和独立产物。非Android boot.img、无定制启动用户态，原Camera驱动配置保留，未验证安全启动/返回；无手机/分区/系统模块操作，camera missing、SMMU BLOCKED_SAFETY，未提交推送。 |
| 2026-11-15 | Camera r5首错修复/采集候选构建，未真机出帧 | TRANS准备后才发布SMR，quiet后先撤销匹配再精确恢复；旧200ff且直接FAULT无变化的本轮TRANS才允许inactive QCOM编码100ff，最终必须200ff，无掩码放宽/活动BYPASS。自然模型旧c24/20000→200ff失败，新bind/restore0；77专项、405 CAMSS、1471 provider/1244故障点通过，模型RAW导出不等于真实帧。独立八驱动cam2采集内核f4fc69df…b79cd62/raw2/judge0，本地包与策略118验证、稳定八项hash不变，证据work/imx371-r4-fix-20261115。以真实RAW为下次验收目标，需新冷启/主动Camera范围授权；未手机操作/提交推送，camera missing。 |
| 2026-11-15 | HakiOS健康首轮真机观测/正常定时返回通过 | 新GPIO范围授权后一次RAM-only boot＋一次健康kernel run，50观测中1次初始未就绪/49 READY，SOC82%、电池26.3–26.4℃、21路TSENS最高35.2℃、来源代次持续更新；定时标记及returned34392/内核段字节核验通过，8live＋terminal未见panic/恢复失败/隔离标记，保留PE/日历/swap告警。实际322字符参数/六驱动/md0/hello、输入及稳定八项hash一致；无system上传/Camera启动/分区写/重复运行。work/hakios-health-phone-live-20261115-r1/run-01；idle格式host误判按固定源核实，未重boot。保护动作/GPIO恢复/关机未验收，Camera与SMMU阻塞不变；会话已用，未提交推送。 |
| 2026-11-15 | 健康轮次原厂fastboot只读检查通过，未启动 | 用户报告新物理冷启/电量≥20%/温度正常；9项输入工具hash匹配，7条只读查询确认预期设备、sdm845/unlocked=yes/secure=yes/512MiB，空版本仍记未知。CRLF及默认编码两次本地解析失败保留，r3利用原始身份响应后继续剩余查询，不重发成功命令。work/hakios-health-phone-live-20261115-r1/metadata-r3为最终结果；未获本轮RAM/GPIO范围明确批准，无boot/stage/run或提交推送，不要求再次冷启/Nura。 |
| 2026-11-15 | Camera关闭的健康观测包准备完成，未上机 | 六可选驱动独立kernel8f127497…21c114f，raw make2/judge0；16KB raw hello且不上传system，本地XNUP02804c69…041fd8。logger15/分析11/collector12全mock/打包8/策略118通过；50秒日志、60秒请求返回、150秒host界限，终态直接取raw不先oem log。冻结工具/单次执行契约/稳定八项hash见work/hakios-health-phone-prep-20261115；现场新确认与物理冷启动尚缺，不能沿用旧批准/上传旧epoch包。无手机命令/提交推送，硬件恢复未验收、Camera仍missing。 |
| 2026-11-15 | HakiOS健康门控实现/回归/真实XNU链接完成 | 新公共快照＋BQ/21路SDM845生产者及Camera四阶段检查，失效/过期/OT/低电/高温拒绝，清理与单次限制保留；修复旧最大值残留及ffffffff假冷值。最终67核心断言/4万并发、BQ16、thermal54命令、Camera1470场景、battguard23通过；真实XNU r2 raw2/judge0/freshness0，kernel cd8d5aca…8502f0f，cam=0仅链接验证。work/hakios-health-gate-20261115留存全部轮次与稳定八项哈希核对；无上机/新硬件验收/提交推送，health READY不解除SMMU归属恢复阻塞。 |
| 2026-11-15 | HakiOS健康能力/准入复核完成，未上机 | 确认自有BQ/TSENS真机读数；实际C模型复现thermal全invalid保留旧30℃，23项battguard回归及2项thermal行为检查通过。DT21路全部覆盖但通用表27项/名称不准；23个Linux温区非HakiOS规范。BQ异步和cam_after不等于健康准入，退出可能隔离不关机；fastboot历史SOC/温度不支持，300秒无物理期限依据但未改门槛。暂停Linux绕行必经定位，下一集中实现为HakiOS健康有效性与同步门控；thermal partial事实/生成文档同步，证据work/hakios-health-admission-20261115，无驱动修改/新镜像/手机操作/提交推送。 |
| 2026-11-15 | 用户接受空版本记未知，v2入口冻结 | 明确用户选择后新增会话绑定例外，仅空version-bootloader可记UNKNOWN_USER_ACCEPTED，其他门槛不变；35项全mock通过，新frozen-tools-v2及真实包session-v2本地准备完成，旧冻结包不改。Git换行警告误判已纠正/原日志保留；仍缺新健康和新冷转场确认，无boot/上传/分区写。 |
| 2026-11-15 | r2只读fastboot实测，空版本与健康超窗阻塞 | 用户再次冷启/在场确认；首检健康年龄297.4秒，未在300秒内完成准入。独立7条metadata命令exit0，serial匹配、sdm845/unlocked=yes/secure=yes、下载容量512MiB，但bootloader版本空；未放宽门槛，无boot/上传/分区写，先保持fastboot待版本未知试验决策，证据fastboot-observations-01与hold-01.json。 |
| 2026-11-15 | Nura重启后r2真实健康重采通过 | 严格SSH身份，exit0，新boot_id，采样UTC16:33:33Z；SOC77%、电池28.7℃、23区最高35.8℃、直接PMIC31.835℃。work/smmu-attended-live-20261115-r2保存原始数据/命令/哈希，旧样本未改；本轮无USB/boot/重启/分区写，仍需新冷转场确认且不放宽300秒窗口。 |
| 2026-11-15 | 单次RAM批准已收到，但健康超窗停机前置 | 用户报告在场/物理冷启原厂fastboot并批准试验；本地检查health-02已1289.1秒，超过300秒，故未执行任何fastboot/boot、未上传内核，启动标记未消耗。工具哈希一致，旧采样时间未改，不放宽窗口；hold-01.json记录事实，需真实重采和重新确认冷转场，无提交推送。 |
| 2026-11-15 | Nura实测健康预检通过，未boot | 用户提供当前IP后固定SSH身份/普通user采集exit0，SOC78%、电池26.8℃、23区最高32.2℃、直接PMIC IIO28.859℃，boot_id一致；本地冻结包/session校验通过。work/smmu-attended-live-20261114-r1保存原始身份/健康/命令，采样UTC11-14T16:01:18Z，只在认可短窗口内有效。尚待在场/物理冷启原厂fastboot/当轮RAM批准，无USB/boot/分区写，camera missing、未提交推送。 |
| 2026-11-14 | 有人值守RAM试验整包准备完成，待真机 | 用户明确接受有人值守/必要时物理恢复；独立整核exit0、真实boot.img及Windows反向校验完成，boot SHA256 8378571c…d497733、build ID1676fcdb…6eb63f8。受控PMIC真ADC/错误latch、23区与电量GPI补齐，297 C断言/21 profile检查/30现场工具mock/6组健康检查通过。原样Image QEMU只验guest-shutdown，不是fajita硬件通过。work/smmu-attended-ready-20261114冻结工具/包/现场清单，下一轮先Nura真实健康，再物理冷启fastboot和当轮RAM唯一试验批准；不假造自动恢复/ABL放置，非只读Linux启动，无本轮手机操作/提交推送，camera missing。 |
| 2026-11-14 | GCC局部门控与PMIC测温约束收敛 | 默认关闭的独立Linux补丁跳过Camera三时钟注册和两处MMSS/GPU写；27实际C sanitizer场景、真实Kconfig n/y及ARM64内建对象通过，非整机。GDSC/RPMh仍缺所有权/恢复；PMIC真测温需ADC写，默认37℃/stage不能作为95℃健康证据，未削弱23区策略。work/smmu-provider-guard-20261114保留首轮Kconfig失败与r2成功、固定源码PMIC调用链；未修改旧完整源树/profile/稳定产物，未上机或提交推送，仍BLOCKED_SAFETY。 |
| 2026-11-14 | 独立RAM诊断组件实现，整包仍受阻 | 诊断DT/config、静态PID1、newc/gzip及离线日志/打包工具已交付；52静态检查、788/45/890实际C测试及5组包装测试通过。生产ARM64 PID1在无磁盘/网络的QEMU中BOARD_ERROR拒绝并虚拟关机exit0。打包exit3；GCC/GDSC/RPMh早期写、PM8998必需健康类型与隔离配置冲突、电量固件模式及真实退出/USB仍阻塞，未降策略/扩改共享驱动或生成手机boot.img。证据work/smmu-ram-safe-20261114，camera missing，无手机操作/提交推送。 |
| 2026-11-14 | RAM启动打包安全审查NO_GO | 离线确认v0/page4096/gzip+DTB/Zstd newc参考格式与SHA1，但不证明真实ABL放置/新包可启动。旧Nura initrd含udev、fsck/扩容/RW挂载/switch_root及无限失败等待；当前内建相机fixed-regulator可在PID1前初始化GPIO117/104等，模块黑名单不足以隔离。UFS、日志、95℃/20%与可靠退出均未闭环；XNU Mach-O/HKUB及RAM-only策略不能直接套Linux。work/smmu-ram-boot-review-20261113保存脱敏解析、源码依据/输入hash/阻塞条件；未打包新boot.img、未改DT/内核、未操作手机或提交推送，camera missing、BLOCKED_SAFETY。 |

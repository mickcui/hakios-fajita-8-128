# OnePlus 6T (`fajita`) HakiOS Porting Workspace

本仓库为 **OnePlus 6T（`fajita`，Qualcomm SDM845）** 移植 **HakiOS（XNU + iOS 16.5 userland）** 的工程工作区，包含移植总计划、专题文档、维护与无损更新脚本，以及协作与硬件安全规范。

> **免责声明**：本仓库不包含任何 Apple 操作系统镜像（IPSW）、设备专有固件或个人数据；内核源码与设备树仓作为独立 Git 仓库维护（见下文目录结构）。

## 当前里程碑状态

- **独立系统与存储**：已在 OnePlus 6T 真机运行独立精简增强版 iOS 16.5（当前 `boot_a = r17j`，`system.apfs = system-enriched-r17g.apfs`），UFS LUN 0 `darwin` 分区 `105 GiB`，其中 `/private/var` 持久化 journaled HFSX 为 `93 GiB`（`99.86 GB`），系统设置可真实显示存储容量。
- **核心硬件与系统体验（真机已验收）**：显示（DPU 60 Hz + Source-Lease）、触控（Goodix/RMI4）、Wi-Fi（WCN3990）、蓝牙、三段式滑块、手电筒、线性马达、音频（ADSP845/TFA9894）、摄像头（IMX371/IMX519）、完整苹方字体（`PingFang.ttc`）、完整高清 Emoji、53 个系统铃声、中文拼音词库（`LinguisticData`）、辅助功能（`AccessibilityBundles`/`ScreenReader`）、相册基础编辑、「文件」App（`bird`）以及移除 23 个冗余 Apple App 均已完成真机验证（详见 [FAJITA-PLAN.md](FAJITA-PLAN.md) 与 [docs/README.md](docs/README.md)）。
- **无损更新链路（N7）**：支持仅更新 `system.apfs` 或 `boot_a` 并通过三道安全护栏（容量边界 + `/private/var` HFSX 卷头写前/写后逐字节比对）保留用户数据，且 `init.c` 支持按 `/Applications` 指纹自动刷新 LaunchServices/桌面缓存。
- **已知待续项（暂搁置）**：锁屏/桌面背景壁纸仍为黑底（`PosterBoard` 选图页为上游 `CALayerHost` 已知限制，`r17j` 静态壁纸注入尚未生效）；Safari 长按图片触发 `SIGSEGV`。

## 目录结构

```text
hackios/
├── README.md             # 项目总览与使用说明（本文件）
├── AGENTS.md             # 工程协作、验证层级与真机安全底线
├── CLAUDE.md             # 工具入口引用（@AGENTS.md）
├── FAJITA-PLAN.md        # 移植总计划、阶段状态、操作手册与进度日志
├── LICENSE               # MIT 许可证与第三方/固件声明
├── SECURITY.md           # 脱敏规范与真机操作安全策略
├── .gitignore            # 严格排除 work/、local/、.venv/、固件与大镜像
├── .gitattributes        # 统一跨 Windows / WSL 的 LF 换行符规范
├── docs/
│   ├── README.md         # 适配记录与专题索引、按日进度记录
│   └── web/              # 静态进度展示页
├── scripts/              # 可复用的维护、无损更新、备份与精简脚本及单测
├── hakios-xnu-kernel/    # [Git Submodule -> mickcui/hakios-xnu-kernel@fajita] HakiOS 主内核与用户态源码
│   └── devices/fajita/   # [Git Submodule -> mickcui/hakios-device-fajita@main] OnePlus 6T 设备专属配置与驱动
├── local/                # [已 gitignore] 本机私有配置（如 wifi-mac）
└── work/                 # [已 gitignore] 本地构建产物、实测证据、DTB 与磁盘镜像
```

## 快速开始

### 1. 准备完整源码（含子模块）

本工作区遵循 HakiOS 上游的三仓分离架构，并通过 Git Submodule 关联主内核 Fork 仓与独立设备仓，可一键递归拉取全部源码并保持双协议边界清晰：

```bash
# 一次性克隆工作区、主内核 Fork（fajita 分支）与独立设备仓（devices/fajita）
git clone --recurse-submodules https://github.com/mickcui/hakios-fajita-8-128.git
```

如果此前已普通克隆过本仓库，可在仓库根目录执行：

```bash
git submodule update --init --recursive
```

> 上游基线仓库为 [oosexgang/hakios-xnu-kernel](https://github.com/oosexgang/hakios-xnu-kernel)。设备仓中不包含预编译的 GPLv2 `u-boot.bin` 与设备树二进制，请按 `devices/fajita/README.md` 说明在本地从 U-Boot `v2026.07` + `u-boot/files/` 构建并从本机提取固件。

### 2. 运行主仓离线检查

在 `hakios-xnu-kernel/` 根目录执行（Windows 可使用 `../.venv/Scripts/python.exe`）：

```bash
python3 tools/drivers-check.py
python3 tools/hakios-device.py check fajita
python3 tools/boot-args.py --check
python3 tools/docs-gen.py --check
```

### 3. 运行工作区维护脚本单测

```bash
python3 scripts/test_update_system_keep_data.py
python3 scripts/test_backup_user_data.py
# WSL / Linux (GCC + ASan/UBSan):
python3 scripts/test_u3_cache_migration.py
```

详细操作手册、参数清单与每轮真机证据见 [FAJITA-PLAN.md](FAJITA-PLAN.md) 与 [docs/README.md](docs/README.md)。

# Workspace Maintenance & Verification Scripts

本目录存放 OnePlus 6T（`fajita`）HakiOS 工作区的可复用运维与测试脚本（均以工作区根目录为相对基准，不含本机个人路径或设备凭据）。

| 脚本 | 用途 |
|---|---|
| `update_system_keep_data.py` | **U1 无损更新工具**：支持 `--boot-only`（仅更新 `boot_a`）与 `--system`（仅写 Stage 3 `system.apfs`），默认 `DRY_RUN`，强制三道安全护栏（容量边界 + `/private/var` HFSX 卷头写前/写后 SHA-256 比对）。 |
| `test_update_system_keep_data.py` | U1 无损更新工具离线单元测试。 |
| `backup_user_data.py` | **U2 用户数据备份/校验/恢复工具**：逻辑备份 `mobile/Media` 与 `containers`（含 SHA-256 清单）及块级 HFSX 卷头快照。 |
| `test_backup_user_data.py` | U2 备份/恢复工具离线单元测试。 |
| `test_u3_cache_migration.py` | **U3 系统缓存迁移（`hakios.cache_migrate.h`）** GCC + ASan/UBSan 单元测试（需 Linux/WSL）。 |
| `build_slim_system.py` | 从基础 `system.apfs` 精确剔除指定 Apple App 并重打包、校验输出 APFS（需 Linux/WSL）。 |
| `build_enriched_system.py` | 从精简 `system.apfs` 与用户本地 iOS 16.5 IPSW 提取并合并中文词库、辅助功能、完整高清 Emoji、本地通知、手柄库、语言检测与相册基础编辑（需 Linux/WSL，通过 `--ipsw` 指定镜像路径）。 |
| `build_wallpaper_system.py` | 从哈希已知的本地 System APFS 生成 `360×780 @3x` 墙纸候选（Linux/WSL）。逐项校验原文件、目录、链接，以及新增的墙纸变体。 |
| `build_wallpaper_boot.py` | 从已安装基线的本地副本构建配对启动候选，复用内核、ramdisk、loader 和 U-Boot。可另生成启用 `wallpaper_freeze=1` 的静态对照。 |
| `check_wallpaper_run.py` | 从单轮保存的日志提取显示尺寸、墙纸类、分配和异常。退出码 `0` 代表所需日志信号齐备，`1` 代表证据不足，`2` 代表发现阻断项。可见输出及持久化须用运行证据单独验收。 |
| [ios26/replay.py](ios26/replay.py) | 在 WSL 的新目录重放 K90 或 Linux 上游补丁，核对基线提交、补丁次序、数量和结果树。 |
| [ios26/verify_ipsw.py](ios26/verify_ipsw.py) | 只读核对 23G90 清单或本地整包，拒绝混用供体、重复成员和不完整文件。 |
| [ios26/verify_cache.py](ios26/verify_cache.py) | 用本仓 APFS 主机工具核对 23G90 SystemOS 卷、arm64e 主缓存、子缓存和符号文件，输出映射统计及映像路径。 |

### iOS 26 输入复核

通过输入复核后，按[内核仓的隔离验证说明](../hakios-xnu-kernel/xnu26/README.md)在全新 WSL 目录运行目标构建、QEMU 和负例测试。该路径不操作手机。

[版本锁定清单](ios26/inputs.json)给出 Apple、K90、Linux 上游的固定提交和 `iPhone18,3 / V57AP` 的构建身份。整包期望值来自 [IPSW.me](https://api.ipsw.me/v4/ipsw/iPhone18,3/23G90)。`manifest_digest` 来自 Apple 的 BuildManifest，`sha256` 是通过整包校验后实测的 ZIP 成员原始字节摘要，`apfs_sha256` 是两个 AEA 成员还原为 APFS 后的摘要。AppOS 成员本身就是 APFS。

两种供体检查都只读、离线、不解包到磁盘。仅有清单时用 `--manifest`。持有整包时用 `--ipsw`，它另验整包长度与 SHA-256、三个唯一成员的长度、CRC32 和 SHA-256。成员缺项或摘要不符时退出失败。

```bash
python3 -I -B scripts/ios26/verify_ipsw.py --manifest "$MANIFEST"
python3 -I -B scripts/ios26/verify_ipsw.py --ipsw "$IPSW"
```

缓存复核需要 WSL 中独立构建的 [apfs-tool](../hakios-xnu-kernel/tools/apfs/build-tool.sh) 和已还原的 SystemOS 原始 APFS 文件。将 `APFS_TOOL` 指向可信的主机工具，`SYSTEMOS` 指向已还原的卷，`RUN` 指向新的本地证据目录。临时目录至少留出单个最大文件所需的空间，本轮约 1 GiB。脚本核对卷哈希后逐个读取主缓存声明的成员，比较 UUID、虚拟地址偏移、映射表、滑移格式和页大小，单独校验符号文件 UUID。字段按 [Apple dyld 头文件](https://github.com/apple-oss-distributions/dyld/blob/main/include/mach-o/dyld_cache_format.h)解释。此检查不验证签名有效性、运行期装载或服务注册。[实测与边界](../FAJITA-PLAN.md#260-供体与用户态静态核对)

```bash
TMPDIR="$RUN" python3 -I -B scripts/ios26/verify_cache.py --apfs-tool "$APFS_TOOL" --systemos "$SYSTEMOS" > "$RUN/cache.json"
```

源码重放需要 WSL、Python 3.12 以上和两份本地 Git 仓库。Apple 仓须含 `xnu-12377.121.6` 标签，参考仓须含所选的固定提交。以下命令分别调用固定版本中的 `xnu26/apply.sh` 和 `kernel/assemble.sh`，只允许从本地路径提取源码。将 `RUN` 指向已创建的独立 Linux 目录，各输出目录必须不存在，目录中会生成参考源码、XNU 工作副本、`replay.log` 和通过时的 `replay.json`。保留两条路线，避免将参考机型的驱动、参数或系统版本设置带入 fajita。

```bash
python3 -I -B scripts/ios26/replay.py k90 --apple "$APPLE_REPO" --reference "$K90_KERNEL_REPO" --out "$RUN/k90"
python3 -I -B scripts/ios26/replay.py linux --apple "$APPLE_REPO" --reference "$LINUX_KERNEL_REPO" --out "$RUN/linux"
```

### 墙纸候选与回退包校验

`SYSTEM_BASE`、`BOOT_BASE` 是冻结输入，`SYSTEM_SHA`、`BOOT_SHA` 是已保存的对应 SHA-256，`RUN` 是独立的证据目录。第一条命令在 Linux/WSL 执行。后续命令可用工作区的 Python 环境执行。[分辨率与真机验收条件](../hakios-xnu-kernel/docs/fajita-wallpaper-native.md)

```bash
python3 -I scripts/build_wallpaper_system.py "$SYSTEM_BASE" "$RUN/system-candidate" --baseline-sha256 "$SYSTEM_SHA"
python3 -I scripts/build_wallpaper_boot.py "$BOOT_BASE" "$RUN/boot-native-offline.img" --baseline-sha256 "$BOOT_SHA"
python3 -I scripts/update_system_keep_data.py --system "$RUN/system-candidate/system.apfs" --boot-only "$RUN/boot-native-offline.img" --evidence-dir "$RUN/u1-native-dry-run"
python3 -I scripts/update_system_keep_data.py --system "$SYSTEM_BASE" --boot-only "$BOOT_BASE" --evidence-dir "$RUN/u1-rollback-dry-run"
python3 -I scripts/check_wallpaper_run.py "$RUN/final-log.txt" --output "$RUN/wallpaper-check.json"
```

原生和静态启动候选沿用安装型 loader。真机诊断需要与候选匹配的 RAM-only 启动和恢复路径，逐轮核对物理冷启动、禁写门控及健康读数。U1 干跑覆盖镜像格式和容量，设备写入和回退依赖单独授权及实际卷头读回。

## 运行测试

```bash
# Windows (.venv) 或 Linux/WSL
python3 scripts/test_update_system_keep_data.py
python3 scripts/test_backup_user_data.py
python3 scripts/test_check_wallpaper_run.py
python3 -I -B scripts/ios26/test_inputs.py

# Linux / WSL (GCC + ASan/UBSan)
python3 scripts/test_u3_cache_migration.py
```

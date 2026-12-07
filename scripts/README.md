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

# Linux / WSL (GCC + ASan/UBSan)
python3 scripts/test_u3_cache_migration.py
```

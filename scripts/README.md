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

## 运行测试

```bash
# Windows (.venv) 或 Linux/WSL
python3 scripts/test_update_system_keep_data.py
python3 scripts/test_backup_user_data.py

# Linux / WSL (GCC + ASan/UBSan)
python3 scripts/test_u3_cache_migration.py
```

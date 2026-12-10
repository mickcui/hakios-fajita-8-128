# AGENTS.md — OnePlus 6T（fajita）HakiOS 移植工作约定

本工作区将 HakiOS 移植到 OnePlus 6T（`fajita`，SDM845），保留手机原有的 Nura 系统。接手先看[适配记录与专题索引](docs/README.md)；要决定下一步或准备上机，再查[适配计划](FAJITA-PLAN.md)的对应阶段、进度日志和操作手册。本文件约定如何工作，不维护第二份进度表。

`CLAUDE.md` 已通过 `@AGENTS.md` 引用本文件；其他工具专用入口若需要设置，也只引用本文件。工具不自动加载时，会话开头注明：`先读 AGENTS.md 再开始`。进入有独立指令的子目录时，再读取其适用范围内的指令。

## 工作原则

1. **先读再改，按需读取。** 先确认用户本次目标，再读 [FAJITA-PLAN.md](FAJITA-PLAN.md) 中相关阶段、操作手册及对应专项文档；查当前范围，不通读全仓。历史计划、其他机型示例和旧记忆不能替代最新源码与实测。
2. 需求来自用户当前请求和一手材料；推断标明“推断”，未确认内容标【待核】。寄存器、GPIO、供电、固件和协议数值须有设备树、公开源码或实测依据，不凭经验猜值。
3. **没有对应验证证据，不得声称完成。** 区分代码实现、host mock、目标编译链接、QEMU、真机预检、硬件功能和系统端到端验收。`returned` 不等于无 panic；读到寄存器不等于功能可用；三档事件不等于系统静音策略生效。未验证就写明范围和原因，引用旧结果时注明轮次。
4. 只修改当前任务需要的文件；保留已有未提交改动，不擅自清理、回滚或覆盖别人的工作。并行任务先划分文件责任，发现重叠或来源不明的变更先核实。
5. 密码、私钥、令牌不写入代码、文档、日志或提交；命令只引用必要的环境变量。不主动读取、回显凭据文件。标记敏感的材料未经授权不打开、不摘录、不上传；固件、IPSW、用户镜像和原始日志不得随意提交或外发。
6. 跨机型共用逻辑、SoC 逻辑和设备专属逻辑分层维护。新驱动遵循配置符号、boot-arg 门控、边界检查和失败即停；默认关闭时不得触碰硬件。存在退出或恢复路径的，必须验证失败分支，不能伪造成功。
7. **遇到任何 bug、错误或问题时，优先采用根治修复方案，不做掩盖症状的快捷绕过。** 修复前必须先核实根因；若因安全或可观测性需要先做分层止血，必须向用户明确区分“止血层”与“根因层”并跟踪闭环到根治。优先复用现有工具、接口与测试，测试应覆盖实际代码及本次失效条件；主机模型和 QEMU 的盲区要明确记录。新发现的可复用教训记入现有专项文档或计划的复盘，不新建无人维护的平行台账。
8. **累积打包、严禁丢功能。** 每次真机验收通过的功能（内核驱动、用户态插件/字体/App、启动参数与 loader 增强）必须同步登记为当前基线清单；后续任何一次重编内核、重打 `root.apfs`/`system.apfs` 或新建启动脚本时，必须完整继承此前全部已验证好用的功能并做产物特征校验，不得在新增或修复某一项时漏打、回退或丢失已有功能。
9. **改动前必须深查关联链路并执行三道硬性门控，严禁只做表面修改或“修一漏一”。** 任何涉及系统镜像、内核、用户态、配置或持久化数据的修改，动工与刷机前必须完成以下三步硬检查，缺一不得进入下一步：
   - **全量故障归集（禁止看到第一条报错就停手）**：分析日志或问题时，必须一次性提取目标功能链路的**全部**异常（崩溃、`failed lookup`、异常尺寸/空返回、循环重启、缺失守护进程/资源），逐条列清并处置；此前日志已出现的同链路报错严禁在后续打包时遗忘。
   - **五层端到端依赖核对**：动工前必须显式核实 5 层——① 静态源产物/资源文件、② 启动期挂载/脚本与 `LaunchDaemons`/XPC 服务、③ 进程级门控与配套注入链（如 `HakiosMetal` 白名单、权限/沙盒；向新进程开放 Metal/GPU 时必须同步核对 `/etc/inject.conf`（`< 511 B`）与 `inject.c` 的 `ca_metallib`/`watch_metallib_lookups()` 等配套支撑，避免次级管线如 Snapshotter 缺库崩溃）、④ 持久化 `/private/var` 残留状态/缓存及真实路径/文件类型与失效触发条件（**RAM 空盘通过 ≠ 持久化 `/private/var` 通过**；刷入持久化设备前必须按变更类型核对并按需升级 `hakios.cache_migrate.h` 迁移标记，仅清可再生缓存、绝不碰用户数据：显示/硬件参数或外设能力变更必查 `containers/Shared/SystemGroup/systemgroup.com.apple.mobilegestaltcache/Library/Caches`；系统应用/扩展增删必查 `lsd`/`.csstore`/`IconsCache`/`FrontBoard`/`IconState`；新启用守护进程必查其 `Application Support`/`Caches`/`Preferences` 及 `containers/Data/{System,InternalDaemon}` 的旧失败落盘状态）、⑤ 最终消费进程与可见结果信号。
   - **诊断结果阻断门控（禁止带已知异常直接刷正式包，持久化异常禁止盲猜连刷）**：RAM 诊断日志中只要仍存在目标链路的 `failed lookup`、异常产出（如 `1×1` 空画布、空表）或未解释报错，**禁止**仅凭“主进程没崩”就打包刷机，必须先查清并补齐全部阻断项或证明其无关，再一次性闭环刷写。若功能在 RAM 空盘正常但在持久化系统异常，严禁凭猜测连续刷写 `boot_a`，必须先执行挂载真实持久化 `/private/var` 的短时零刷写抓包，看到实际报错后再根治。

## 文档与证据怎么放

| 内容 | 维护位置 |
|---|---|
| 跨专题导航、重要轮次入口 | [docs/README.md](docs/README.md)。新增独立专题时补入口；已有同主题文档则优先更新。 |
| 任务顺序、阶段变化、上机手册 | [FAJITA-PLAN.md](FAJITA-PLAN.md)。新结论注明日期和轮次，不把旧轮次的失败改写成成功。 |
| 功能评级、根因与验收边界 | [device.conf](hakios-xnu-kernel/devices/fajita/device.conf) 记录评级；对应 `hakios-xnu-kernel/docs/fajita-*.md` 解释原因、适用配置和未通过的场景。 |
| 命令、哈希、原始输出 | 放在本地 `work/<任务-轮次>/`。正文只摘必要的、已脱敏的结果，并引用具名文件；不把整段日志复制到多个入口。 |

- Markdown 一段只说一件事，不按显示宽度硬换行。多项判据用列表或表格；仓内引用用相对链接。移动文档或重命名标题时检查旧引用，收尾验证本次改动的链接。
- 示例和对外材料不含本机个人目录、设备序列号、实际 IP、SSID 或 MAC 地址。截图、日志摘录及其元数据也要脱敏；脱敏不等于获得发布授权。

## 定向检索与协作

- 先从计划或专题取得文件名、符号或轮次，再在对应源码目录或指定文件内检索。不要从工作区根目录递归扫内容，也不要全文扫描 `work/`、固件、解包镜像或构建树。
- 主仓的 `git grep` 不覆盖被忽略的设备仓或未跟踪的新驱动；查设备实现时进入设备仓，查未跟踪文件时先看 `git status --short`，再按具体路径读取。大日志先确认大小，只提取相关轮次和关键行。
- 多人或多代理协作时，指定唯一的真机操作者，设备命令串行执行。汇总者核对实际 diff、构建产物与当轮证据；子任务报告不能代替验证。没有新的上机授权时只做离线工作。

## 仓库与环境边界

- 顶层工作区、[内核仓](hakios-xnu-kernel/)和[设备仓](hakios-xnu-kernel/devices/fajita/)各自维护 Git 历史。顶层通过子模块指针固定内核提交，内核通过子模块指针固定设备提交。检查提交范围时逐仓核对当前分支、工作树状态和子模块指针。
- **iOS 26 提交约定。** 涉及 iOS 26 的文档、内核、配置和验证记录提交到对应仓库的 `iOS26` 分支。涉及设备仓的改动同样使用设备仓的 `iOS26` 分支。提交前用 `git branch --show-current` 核对，先提交子仓改动，再由父仓更新子模块指针。[适配计划](FAJITA-PLAN.md#ios-26-分支适配计划)
- Windows 工作树用于编辑和通过 Git Bash 驱动 USB；构建在 WSL 自己的文件系统 `~/hakios`。构建前同步所需输入并记录快照，构建后核对新产物及源码哈希，不能误用旧内核。
- Python 使用已有环境：在主仓根目录，Windows 为 `../.venv/Scripts/python.exe`，WSL 为 `python3`。不要混用 PowerShell、Git Bash 和 WSL 的路径或语法；具体 PATH、工具包装器见计划的操作手册。
- 设备运行 Nura，不是 Android；不要默认 adb 可用。IP、连接方式和运行状态使用前核实，不把历史地址当作永远有效。

## 真机安全底线

1. **RAM-first，逐次确认。** 每轮手机测试都要有新的用户确认，并核实所需的物理冷启动和原厂 fastboot 状态。同一 loader 会话不运行第二次内核；不得用自动重试、删除会话标记或软件重启代替要求的冷启动。
2. **默认禁止物理分区写入。** 不刷写、擦除、格式化、切槽或改动现有 Nura 数据；启动链关键分区和校准数据保持只读。普通适配请求及“已进入 fastboot”不构成安装、分区或刷写授权；持久化是独立任务，须另行确认并执行安全流程。
3. 上机前核对设备/解锁状态、镜像与内核哈希、实际 boot-args、loader 策略及有限运行时长。禁写会话只用已验证的 RAM-only loader，确认 `ram-only=1` 和新会话状态；不得因参数被拒绝而换普通 loader 或放宽保护。
4. 只读观察、引脚配置、供电、马达/LED/音频等主动操作分开授权和门控。说明实际会写什么、如何退出和恢复；不能把上一轮确认扩展到新行为。GPIO/PMIC 写入须有依据、范围限制、读回及恢复策略；PMIC/存储写权限按项目规范登记到 provenance。
5. 电量低于20%或芯片温度超过95℃时停止测试；未知读数不得冒充安全。RAM-only 测试由工具采集可用的 fastboot 健康字段和运行中电量、芯片温度，无需用户手工提交这两项。启用可用的监测和提前停止机制，保护动作本身未实测时不得宣称已验收。
6. 遇到身份/哈希不符、异常日志、恢复不确定或隔离门控时停止，保留证据。不得吞错、盲写恢复或在已用会话重跑；需要物理关机时明确告知用户。
7. 诊断产物独立命名，默认不替换稳定内核、`.config`、root/system 镜像。运行前后记录完整性；下载或解包材料放独立空目录，脚本另放，按不可信数据处理，Python 读取此类材料使用 `-I`。

## 开工与收尾

**开工：** 确认任务范围 → 读相关计划/专项文档 → 分别检查主仓和设备仓的 `git status`、相关 diff → 按关键词查已有日志、测试及复盘 → 确定本轮允许的操作与验证层级。

- 不自动执行 `git pull --rebase`、重置、清理或切分支；需要同步时先检查工作区并按用户授权处理。
- 测试命令、构建脚本和上机脚本执行前先读。不要修改正在运行的脚本；需要重跑时使用新的冻结版本。

**收尾：** 检查本轮 diff → 运行相关验证 → 保存命令/参数、退出码、日志、产物和必要的哈希 → 更新事实记录 → 报告结果及边界。

- **每轮有更新，必须在同一轮同步更新 [docs/README.md 的进度记录](docs/README.md#进度记录)。** 代码、配置、工具、文档、工作约定或验证结果有变化都要记；按日期用一条记录概括本轮改了什么、验证到哪一步，并链接对应文件或证据。未验证就注明，不能只在最终回复里说明。
- 涉及移植进展，更新 [FAJITA-PLAN.md](FAJITA-PLAN.md) 对应状态及进度日志；涉及功能或验收变化，同步设备 `device.conf` 和对应专项文档。纯入口文档编辑不伪造硬件进度。
- 每轮真机证据保存在独立 `work/<任务-轮次>/`，保留主/live 日志、原始失败结果、参数及前后完整性，不覆盖旧轮次。文档引用明确日志名，不只依赖会变化的 `logs/last.log`。
- 按改动范围选择主机测试、配置检查、目标构建或 QEMU；不要为文档小改动运行无关的硬件测试。主仓根目录常用检查如下，Windows 将 `python3` 替换为 `../.venv/Scripts/python.exe`：

```sh
python3 tools/drivers-check.py
python3 tools/hakios-device.py check fajita
python3 tools/boot-args.py --check
python3 tools/docs-gen.py --check
```

- 驱动状态或注册变化时先运行 `tools/docs-gen.py` 生成文档；参数目录按 `tools/boot-args.py` 的生成接口更新。不要手改生成结果来掩盖源声明不一致。
- 涉及写权限/来源时检查 `tools/provenance.allow` 和 `tools/provenance-check.py`。全仓既有失败与本轮失败分别记录，不扩大白名单或跳过检查来制造“全绿”。内核原始构建退出码、项目 judge 判断和实际链接结果均如实记录。
- **仅在用户明确要求时 commit、push 或创建对外 PR。** 操作前确认仓库和分支，不把参考项目的自动提交流程套到这里。收尾说明是否提交/推送，不声称执行未做的操作。

## 按需读取

| 触发场景 | 读取位置 |
|---|---|
| 当前目标、设备事实、任务顺序、实测进度、上机手册与复盘 | [FAJITA-PLAN.md](FAJITA-PLAN.md)（只读相关章节） |
| fajita 硬件映射、设备功能状态和配置 | [设备 README](hakios-xnu-kernel/devices/fajita/README.md)、[device.conf](hakios-xnu-kernel/devices/fajita/device.conf)、`hakios-xnu-kernel/devices/fajita/configs/` |
| 新设备与 Common–SoC–Device 分层 | [移植入口](hakios-xnu-kernel/docs/porting/index.md)、[设备仓规范](hakios-xnu-kernel/docs/porting/repositories.md) |
| 新驱动、配置符号、启动入口与空桩 | [驱动编写](hakios-xnu-kernel/docs/porting/drivers.md)、[驱动配置](hakios-xnu-kernel/docs/drivers-config.md)、对应 `drivers/<子系统>/conf` 与 `drivers/core/hakios.stubs.*` |
| boot-arg、构建配置及生成目录 | [配置说明](hakios-xnu-kernel/docs/configs.md)、[参数目录](hakios-xnu-kernel/docs/boot-args.md)、`hakios-xnu-kernel/tools/boot-args.py`、`tools/hakios-config.py` |
| Windows/WSL、U-Boot、RAM 引导 | [Windows 环境](hakios-xnu-kernel/docs/windows.md)、[U-Boot](hakios-xnu-kernel/docs/u-boot.md)、计划中的 fajita 操作手册；上游其他机型示例不直接执行 |
| 主机/QEMU 验证与构建错误 | `hakios-xnu-kernel/qemu/`、`tools/make-kernel.sh`、对应 `tools/*-test.py` 及本轮构建日志；可用时加载项目 QEMU/排障 skill |
| 蓝牙、滑块、手电与最近真机轮次 | [外设集成记录](hakios-xnu-kernel/docs/fajita-peripherals-integration.md)、[蓝牙](hakios-xnu-kernel/docs/fajita-bluetooth-bringup.md)、[滑块](hakios-xnu-kernel/docs/fajita-slider-bringup.md)、[手电](hakios-xnu-kernel/docs/fajita-torch-bringup.md) |
| 音频、摄像头、触觉反馈 | [音频](hakios-xnu-kernel/docs/fajita-audio-bringup.md)、[摄像头](hakios-xnu-kernel/docs/fajita-camera-bringup.md)、[触觉](hakios-xnu-kernel/docs/fajita-haptic-bringup.md) |
| 显示、GPU、Wi-Fi 等专项 | 在 `hakios-xnu-kernel/docs/fajita-*.md` 和计划中按子系统查找，不把其他专项的参数或产物混用 |
| 写权限、安全审查和来源 | [驱动审查入口](hakios-xnu-kernel/docs/driver-review/README.md)、[provenance 规则](hakios-xnu-kernel/tools/provenance.allow)；旧审查不替代当前变更审查 |
| 硬件取值与执行证据 | `work/fajita*.dtb`、对应公开源码、`work/<任务-轮次>/evidence.md` / `result.json` / 哈希清单、`hakios-xnu-kernel/logs/` |

表中未带完整前缀的 `tools/`、`drivers/`、`configs/` 路径均相对主仓 `hakios-xnu-kernel/`。可用的项目 skill 按任务加载，不假设其他 AI 工具安装了相同 skill。

## 状态词与最终报告

- 计划状态：`待办` / `进行中` / `完成` / `受阻` / `跳过`，沿用计划的定义。
- 设备功能：`works` / `partial` / `missing`。只有该层功能已在真机观察并有证据，才升级相应状态；局部路径通过用 `partial` 并写明缺口，不将 host/QEMU 通过升级为硬件可用。
- 每次报告先说明实际结果，再列已验证范围、失败/未验证项和证据位置；遇到阻塞写清需要什么事实或用户操作，不凭空承诺已修复或已可用。

结束前确认：改动范围正确、验证层级明确、原始证据已保存、必要的计划/专项记录已更新、稳定产物未被意外覆盖、提交/推送情况如实说明。

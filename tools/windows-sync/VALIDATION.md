# 实际验证记录

日期：2026-11-05（Asia/Shanghai）。本轮仅开发 Windows 同步工具，没有连接 H20、运行真实 GPU 同步或 CNN 实验。

起点：`8ae09e60c9aee7884bc70f2d7fda194a57e11f9d`，分支 `chore/add-gpu-sync-tool`。原脚本先按字节备份于 reference/，与该提交的 Git blob 完全一致。

## 已执行

| 检查 | 实际结果 |
|---|---|
| Python 3.12.14 / Linux / PowerShell 7.4.19 | 39 项全部通过，9.085 秒 |
| PowerShell 测试入口 `tests/run-tests.ps1` | 实际启动并运行上述完整测试集，exit 0 |
| PowerShell 7 wrapper | 解析、带空格/中文参数、只读 Status、错误退出码传播均通过 |
| Ubuntu 22.04 / Python 3.10.12 / Git 2.34.1 | 收集 39 项，36 项通过，3 项 PowerShell 测试因无安装而明确 skip；7.003 秒 |
| Git diff whitespace | `git diff --check` 通过 |
| 原脚本备份 | SHA256 `9a20d99d8d87972a3d33939a0e70be2d65add2d06d488bdef5d8e026d9c88c99` |
| 五份 CUDA/CMake 基线 | 工作区字节与起点提交完全相同，哈希见结构化记录 |
| 实际 Git 快照本地打包 | 27 文件、83185 bytes；包含精确 TSV 清单，不含 tools/；ZIP 全部 payload/CRC/文件哈希通过 |

原始输出见 `tests/records/linux-pwsh7.txt`、`ubuntu-python310.txt`。结构化源码检查见 `tests/records/source-verification.json`。

PowerShell 7 来自微软 Debian 软件包 7.4.19；下载包 SHA256 已核对。首次启动因云端 HOME 下缓存目录只读而失败；随后只为该进程指定可写 XDG 缓存/配置目录，未修改 HOME，并成功完成实际测试。它是 Linux PowerShell 测试，不是 Windows 实测。

Ubuntu 测试使用只读挂载的工具源码和临时容器，Python 版本与 H20 提供的 3.10.12 一致。该次测试验证的生产实现为 `c457dfd`；其后仅完善测试隔离、PowerShell 测试入口及文档，没有改变生产协议。

## 测试边界

- 合成 Git 仓库、ZIP、JSON 和日志 fixture，不使用 MNIST 或模型。
- SSH/SCP 替身是真实启动的 Python 子进程，没有调用真实 ssh/scp。Git fetch 在 fixture runner 中被拦截，其余 Git 操作仅作用于临时本地仓库，禁止 clone/push/pull；fixture 还隔离用户级 Git 配置，避免运行个人过滤器或 hooks。
- 模拟远端将 POSIX 名字映射进一个临时假 GPU 目录，执行实际 remote.py 协议和 ZIP 逻辑。真实 Linux 路径/符号链接测试另行直接执行；Windows 上这些测试明确 skip。
- 并发测试实际启动两个 helper 子进程争抢同一操作目录，验证只有一个成功；相同 ID 重跑验证不覆盖旧内容。
- 超时测试在假 SCP 写完后阻塞，再实际终止本工具创建的进程组；只有独立验证完整后才允许带警告完成。
- 断线、manifest 截断、同长度错误内容、源在下载期间变化、SSH 独立验证失败、错误 request ID、远端完成后断线均不会被误报为本地成功。
- 原始项目 sentinel 在每个集成 fixture 后逐字节保持不变。
- 真实仓库打包检查没有执行 Prepare 的网络更新或 Push；直接从固定 Git commit 读取 blob 到临时本地目录。起点与 `c457dfd` 用新版打包器得到相同的源码 ZIP，证明本分支的工具修改未进入 GPU 源码。**不是声称这个新 ZIP 与旧的 78112-byte Windows ZIP 相同**；新版有意补齐被旧规则排除的 TSV。

## 尚未验证

1. Windows PowerShell 5.1、Windows PowerShell 7 和真实 Windows OpenSSH 的联调；云端 Linux 的结果不能替代它们。
2. Windows NTFS 目录联接/特殊盘符、现有 HOME 被其它软件改写时的实际机器环境；已有逻辑测试与带空格/中文参数测试，但仍需本地验收。
3. 实际 H20 上的新版 helper、跳板 SSH/SCP、manifest 传输和解压。按用户要求本轮不执行。
4. 原始 SCP 在传完后返回 1 的底层原因。已修复独立验证和失败状态，不宣称修复服务端原因。
5. H20 CUDA 正确性、准确率、性能。本次没有修改其源码，也没有生成新的 GPU 结论。

Windows 本地验收步骤和明确不会访问 H20 的测试命令见 README.md。不要把未安装 PowerShell 时跳过的 wrapper 测试计作通过；不要把残留 running 或 failed 状态当成完成。

## 2026-11-06：测试代码 UTF-8 / GBK 兼容性修复

Windows 11 / Python 3.11.2 / GBK 的用户反馈定位到 `test_sync.py` 隐式默认编码读取 manifest。生产 `exclusive_json()` 已明确写 UTF-8，本轮不修改 `gpu-sync.ps1`、`sync.py`、`remote.py` 或传输协议。

- `test_sync.py` 的全部文本文件读取显式指定 `encoding='utf-8'`，包括 manifest、STATUS、事件和 helper 源码。
- 审核其余测试：fake_transport 的文本文件读写原已指定 UTF-8；test_remote、test_wrapper 的 bytes 编解码也补齐显式 UTF-8。bytes 编解码原本默认 UTF-8，不是本次 GBK 根因。
- 保留 `tests/中文.txt` 的生成及非 ASCII 路径断言，未使用 ASCII 转义替换测试或修改 manifest 格式。
- 新增 `tests/run_gbk_tests.py`：仅在测试进程中将未指定编码的文本文件 I/O 默认改为 GBK，运行原完整测试集。显式 UTF-8 不变，子进程保持原环境；不修改 HOME、系统 locale、终端代码页或生产程序。

本轮实际检查：

| 环境/检查 | 结果 |
|---|---|
| 修复前，Python 3.12.14 / Linux，GBK 默认文件 I/O 模拟 | 原第125行重现 UnicodeDecodeError；目标1项测试的0/1/255三个子案例均失败，符合用户反馈 |
| 修复后，Python 3.11.17 / Linux / PowerShell 7.4.19，正常完整测试 | 39/39 通过，10.905秒 |
| 修复后，同一 Python 3.11.17，GBK 默认文件 I/O 模拟完整测试 | 39/39 通过，10.994秒 |
| 测试目录文本 I/O 审核 | Path.read_text/write_text 和文件 open 均显式 UTF-8；二进制读写不受默认文本编码影响 |
| 生产实现及 CUDA 源码 diff | 无变化 |

测试输出（失败复现日志仅去除行末空白，堆栈与结果未改）：`tests/records/utf8-fix-before-gbk.txt`（预期失败复现）、`utf8-fix-python311.txt`、`utf8-fix-gbk-python311.txt`。

**这不是 Windows 本机实测，也不是 Windows Python 3.11.2 的通过记录。** GBK 模拟覆盖本次默认文本文件解码问题，不模拟 Windows 文件系统、OpenSSH、控制台或子进程默认编码。Windows 本地仍需在原 GBK 环境执行，不必设置 PYTHONUTF8 或更改系统编码：

```powershell
git switch chore/add-gpu-sync-tool
git pull --ff-only
py -3.11 -B -m unittest discover -s tools/windows-sync/tests -v
py -3.11 -B tools/windows-sync/tests/run_gbk_tests.py
```

上述命令仅运行合成 fixture，不连接 H20。未安装 PowerShell 或 Windows 上不适用的 Linux 路径测试会明确 skip，不应计作通过。

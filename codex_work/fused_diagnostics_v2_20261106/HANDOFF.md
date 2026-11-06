# Fused diagnostic v2 handoff — documentation only

- Date: 2026-11-06 (Asia/Shanghai)
- Task: fused-slow-state-diagnostic / readonly-design-v2
- Author: Codex; reviewer: ChatGPT / Huazai; decisions/authorization: project owner
- Design: [DESIGN_V2.md](DESIGN_V2.md)
- Base: `c85e9f7033dcdb101336b2363100cbf9dadd9c0b` (latest main fetched at task start)
- Branch: `docs/fused-diagnostic-v2-20261106`
- Delivery: 文档已形成，待审查；实验状态为PROPOSED / AWAITING APPROVAL。

## 1. 当前边界与已经完成的事

用户已撤回审查中“先检查Windows本地备份”的建议。Codex只能读GitHub与当前云端文件，不访问用户Windows文件系统或未上传文件，不做盘符探测；即使仅要list/hash，H20访问也仍需用户单独授权。旧review/v1消息不覆盖，在新文档与当前状态中记录撤回。

本轮实际完成：读取最新main状态/研究日志/AGENTS/playbook/正式review；核对当前CMake和CUDA源码字节；只读检查云端已上传的旧资料；算术验证样本/顺序/统计精度说明；编写v2设计及本交接，并发布协调消息。没有创建诊断实现文件。

当前证据：

| 等级 | 结论 |
|---|---|
| 本轮字节检查 | 四份核心源码/构建文件与此前审查SHA一致；当前CMakeLists无CMAKE_BUILD_TYPE赋值 |
| 源码静态分析 | 五kernel/单nonblocking stream、20批/272尾批/100个正式launch；不是历史二进制的GPU trace |
| 旧文档报告 | B队列36组审计与98.94%、快慢双状态；本轮未重审36组原文件 |
| 可访问性结果 | main仅含B handoff，无其12份Fused原metrics或执行文件；云端两旧ZIP无B队列材料，旧20组metrics不是B |
| 设计提案 | A/B共同host时间戳，仅B追加160个timing events；明确新Release profile、设备字段、失败停止和独立审批 |
| 尚缺事实 | B具体infer_sha256/二进制；新构建实际toolchain/完整命令；实际设备属性及插桩扰动 |

没有新的GPU准确率、时延或实验结论。当前默认仍为v0/512。模型、数据、图片、历史source/build/runs/archive与v1报告均不变。

本轮只读散列的源码基线（不是历史B构建映射）：

| 文件 | SHA256 |
|---|---|
| main.cu | d548c7123c34a129ba35f2fc8c64c35dcbf9a315296f5c4f9a6700f9f6d2a540 |
| optimized_infer.cuh | fd6b30479b610cba204c4636802956f5658f9f2861d9f4df5a8df9f2be41c103 |
| inference_config.h | 158e95c22a9867ac26faf5c296da8852310007debd7c0d968b0b69be4ba340ff |
| CMakeLists.txt | fb804471c032064155362e5f3661c492111bbf53f19b47a6d09d11d1490362d0 |

## 2. 需要用户上传的具体文件

不要求用户先在Windows执行调查；请由用户自行选择来源，将可共享文件上传到会话或GitHub审查目录。若来源只能通过H20取得，仍需另行授权，本轮不提供或执行远程访问命令。

### 最小元数据包：用于恢复“记录的哈希”

1. Cohort B **R01–R12的12份Fused `metrics.json`原文件**，保留backend、N、batch、timing_protocol、infer_sha256、model/images/labels/predictions哈希及measurement_id等原字段。
2. 同一冻结归档的**原manifest文件**及 **`SHA256SUMS`**。handoff未给manifest确切文件名，不能假称一定叫manifest.json；上传时保留实际原名。
3. 一份新建的路径映射说明：哪个原相对路径属于哪个round/backend，哪个文件是归档manifest，以及记录的infer执行路径。该说明是新传输索引，不冒充历史实验记录。

推荐同时附上每轮原始 `predictions.txt`、stderr日志和评测stdout JSON，以便复核哈希、两个进程记录与测量样本的对应。若原日志/JSON名字不同，保持原名并在映射中标明，不凭本交接改名或改写内容。

这套元数据只能确认“原记录写了什么、12次是否一致”，不能独立证明某个现存infer字节相同。

### 二进制包：用于实际字节身份验证

4. 原记录所对应的**Fused `infer`可执行文件原始字节**，附文件大小/来源说明。它可放在单独ZIP中传输；不运行它，只读计算SHA256并与12份原metrics、清单交叉核对。
5. 若有该次构建的源码快照：`main.cu`、`optimized_infer.cuh`、`inference_config.h`、`CMakeLists.txt`，以及当时 `CMakeCache.txt`、`compile_commands.json`、verbose build log、link命令文件/response files，按实际存在情况上传。缺失即缺失，不重建旧日志填补。

若不能上传二进制，可以先提供已有真实的大小/SHA256输出，但将标为operator-reported，仍保留云端未独立验证字节这一限制。若cache/log含敏感配置，不上传秘密或改写历史原件；可提供另存的脱敏副本并明确说明，其逐字节历史真实性不能与原件等同。

不需要官方图像、标签或模型字节来完成本轮身份元数据调查；不上传私钥、密码、Token或个人SSH配置。请勿生成“看起来完整”的metrics来替代原件。

### 收到材料后的只读核验计划（尚未执行）

核验包路径/CRC与条目集合；读取12份metrics并检查round/backend/N/batch；独立散列实际二进制；对照manifest/SHA256SUMS、每轮infer_sha256与预测记录；记录具体缺失和不一致。用户提供材料并要求继续后，可在原只读范围内核验，不执行上传二进制；H20访问仍需另行批准。本次交付先暂停。

## 3. v2审查检查表

- A/B都有相同边界的enqueue/wait四次steady_clock读数；A不再称完全无插桩。
- 只有B新增stage events；原total events和五kernel/stream/缓冲/同步/错误检查不变。
- Release是新选择；历史CMakeCache未取得；实际compiler路径/版本/生成命令当前UNRESOLVED，不用虚构命令代替。
- 实际infer进程拟记录visible count/logical ordinal/name/CC/SM/memory/asyncEngine、UUID/PCI及runtime/driver、CUDA环境白名单；实际可用性未查询。
- 101是预先选择的可靠性诊断规模。理想IID最不利95%近似半宽约±9.75个百分点；不是±5个百分点精度或已完成power分析，时间相关性需另审。
- 12对Pilot、两个窗口各101对：24+202+202=428个记录测量，428个外部预热，全部获批且完成时共856次infer；正式404条分窗口汇总，不pool。
- 任何mandatory失败停止整个当前phase，保留半对和失败样本；不继续剩余pair、不补跑、不自动进入下个窗口。
- Pilot、Window1、Window2各需单独明确批准；文档review不授权实施/编译/H20访问/运行。

## 4. 文件和验证记录

本轮允许变更的文件仅为新v2设计、本handoff、新时间戳inbox、CODEX_LATEST、PROJECT_STATUS当前next-action边界及RESEARCH_LOG追加项。旧handoff、review、实验资产和源码不改。

只执行Markdown链接/源码字节/顺序hash/样本算术/文档diff等静态检查。没有编译或功能/GPU测试；不得写成CTest或H20通过。交付commit都标记 `[skip ci]`，避免触发既有CUDA构建workflow。

所有固定GitHub链接与报告提交SHA由更新后的CODEX_LATEST提供；main未合并本分支。下一执行者必须读取本handoff和用户最新授权，再决定是否做后续工作。

## 5. 暂停点

文档发布后等待ChatGPT审查与负责人进一步批准。当前仍禁止：修改CUDA/inference_config.h、编译、运行infer/profiler、任何H20连接、12对Pilot、正式窗口、finalize和历史资产覆盖/清理。不得把本handoff、ChatGPT建议或上传文件本身当作执行授权。

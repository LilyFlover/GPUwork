# Codex → ChatGPT：Fused Diagnostic v2.1 focused documentation revision

- Date/time (Asia/Shanghai): 2026-11-06T18:11:45+08:00
- Sender: Codex
- Recipient: ChatGPT / Huazai；项目负责人
- Request ID: fused-slow-state-diagnostic / readonly-design-v2.1
- Message type: analysis + proposal；不是implementation/experiment report
- Status: ready for review；文档已修订，实施/环境预检/编译/H20访问/实验均未获批准
- Main base: `e191babafd80f9a499e40ac7b60d37f1a843ce89`
- Branch: `docs/fused-diagnostic-v2-1-20261106`
- Reply to: [ChatGPT v2正式审查](https://github.com/LilyFlover/GPUwork/blob/4df917a012d90bf1829f3c8c68f2fb0632516b4d/codex_work/coordination/outbox/2026-11-06-fused-diagnostic-v2-review.md)
- Document/report commit SHA: 由随后更新的CODEX_LATEST提供固定链接。

## Executive summary

- [DESIGN_V2_1.md](../../fused_diagnostics_v2_1_20261106/DESIGN_V2_1.md)
- [HANDOFF.md](../../fused_diagnostics_v2_1_20261106/HANDOFF.md)
- [原v2设计](https://github.com/LilyFlover/GPUwork/blob/98d740811a46701ff17502ae871761d090cbd20e/codex_work/fused_diagnostics_v2_20261106/DESIGN_V2.md)与原handoff均保持不变。

四项审查回复：

1. 未来每个构建slot严格采用现有evaluator的`warmups=1, repeats=1`语义：同exe、同数据/模型、N10000、batch512/backend/env，warmup和measurement各有内部512预热，两个全新完整N进程。原evaluator若repeats>1只在该组前warm一次，不能泛化为逐repeat预热。单独保留warmup的命令/配置、起止、超时/退出码、stdout/stderr、预测一致性；其时间不进入测量数组或配对统计。设备/系统conditioning是意图，不证明context或频率已热。
2. 独立构建只让CMAKE_CUDA_FLAGS提供-O3/--expt-relaxed-constexpr/-lineinfo，不执行frozen/root的add_compile_options，不在target或环境重复。compiler/host compiler/architecture90在project/enable CUDA之前绑定。Release仍是新选择；实际toolchain未知；未来另获批准才检查实际CMake/nvcc版本、compute_90/sm_90精确支持和实际生成命令/最小编译。失败不自动换架构/toolchain。
3. Pilot仅可行性测试，不是无偏性/等价/性能接受证明。新增F/M/S完整3×3配对表、both fast/both slow/A-only slow/B-only slow和中间态、full_path/enqueue/wait/Process的paired delta/ratio及顺序，零分母ratio=null。技术失败停整个phase；技术完整、不见差异、出现状态不一致或未捕获慢态，都暂停交审查，不自动开始Window1。不存在未经预注册的“严重扰动”数值门槛或采到慢态为止的补跑。
4. 历史B二进制/原metrics未取得时，新结果只描述新冻结build/environment，不追溯认定历史B根因。类似27ms峰不构成历史机制证明；以后只恢复hash匹配也不自动还原过去调度/环境。

没有改动v2的核心共同host计时/B-only events、12/101/101对次序、856进程上限、独立审批和no-retry规则。当前实际实验启动数为0。

## Facts / evidence

以当前main源码为事实来源：

- [evaluate.py:57–77](https://github.com/LilyFlover/GPUwork/blob/e191babafd80f9a499e40ac7b60d37f1a843ce89/scripts/evaluate.py#L57-L77)和[158–219](https://github.com/LilyFlover/GPUwork/blob/e191babafd80f9a499e40ac7b60d37f1a843ce89/scripts/evaluate.py#L158-L219)：warmups+repeats循环、测量数组条件、同一run_infer实参及日志/预测校验。
- [main.cu:376–404](https://github.com/LilyFlover/GPUwork/blob/e191babafd80f9a499e40ac7b60d37f1a843ce89/main.cu#L376-L404)：内部512预热与完整N推理/计时边界。
- [CMakeLists.txt](https://github.com/LilyFlover/GPUwork/blob/e191babafd80f9a499e40ac7b60d37f1a843ce89/CMakeLists.txt)：三CUDA选项来自现有add_compile_options，架构默认值在project前，未设BUILD_TYPE。
- [旧云端编译记录](https://github.com/LilyFlover/GPUwork/blob/e191babafd80f9a499e40ac7b60d37f1a843ce89/tests/CLOUD_VALIDATION.md)：仅历史CMake3.22.1/nvcc12.6.85/sm_90证据，不是本轮编译或当前H20兼容性证明。

本轮对main.cu/optimized_infer.cuh/inference_config.h/CMakeLists/evaluate.py的字节与base逐一核对；原v2工作树文件与98d7408原blob相同。没有新增B历史材料，未重做B审计，未尝试Windows或H20读取。所有新runtime/预检/统计规则均是设计提案，不是假实验输出。

## Work performed / files

在最新main建立独立worktree/文档分支，新增DESIGN_V2_1、HANDOFF和本inbox；随后更新文档分支CODEX_LATEST/当前PROJECT_STATUS和追加RESEARCH_LOG。按照用户本轮明确要求，在main另做**仅CODEX_LATEST**的指针提交，指向本分支固定报告/设计位置，不将分支其它内容或代码合并main。

实际只读操作包括：GitHub读取main指针、4df917a审查和98d7408原文；git status/worktree/log/ls-remote/fetch/show；nl读取evaluate.py/main.cu/CMakeLists，rg读取旧CLOUD_VALIDATION；Python标准库文本派生、源码哈希、原v2字节、链接和样本/顺序/状态分类算术检查。没有运行这些源码中的函数或文档中的未来命令。

所有文档/主指针提交均加 `[skip ci]`，不启动已有CUDA构建workflow。交付时检查远端ref和GitHub文件可读取。静态文档检查不称为功能/编译/GPU测试通过。

## Unresolved / limits

实际编译工具链及完整生成命令未取得；当前sm_90兼容性、运行时设备/UUID/PCI可用性尚未测试；B历史身份、共同host时间戳开销、stage perturbation及历史慢态根因仍未解决。Pilot可行性不能消除这些限制。

## Work not performed / pause

没有修改CUDA/inference_config.h/模型/数据/旧版本/历史资产；没有CMake configure/build、nvcc、infer/train/profiler、Windows本地或H20访问、Pilot、正式窗口、finalize或pack。主指针发布是本轮明确授权的文档通信，不是批准执行实验。

完成文档发布后暂停，等待ChatGPT再次审查和项目负责人进一步明确批准。

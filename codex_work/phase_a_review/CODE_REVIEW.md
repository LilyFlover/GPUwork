# CODE_REVIEW — GPU-HW1 Phase A，只读审查

日期：2026-11-05（Asia/Shanghai）。范围：任务书 PART 15 要求的 Phase A；没有修改 CUDA、配置、模型、数据、历史图片或实验记录，没有启动新的 H20 实验。

## 1. 是否成功读取整个项目

**没有。** 任务书全文已读取，但 `gpu-hw1_codex_handoff_20261105.zip` 下载工具返回 `file exceeds the executor transfer limit of 32 MiB`，未能取得归档字节。因此不能声称已完成 ZIP CRC 检查、解压、完整文件树检查、历史结果复算或快照完整性验证。下载失败不代表 ZIP 损坏，也不代表 ZIP 中缺文件。

替代审查依据是当前可读的 GPUwork 仓库，提交 `730a881`。其中两份核心源码 SHA256 **与任务书给出的值逐字一致**：

| 文件 | 本轮实际读取并计算的 SHA256 | 与任务书比较 |
|---|---|---|
| main.cu | d548c7123c34a129ba35f2fc8c64c35dcbf9a315296f5c4f9a6700f9f6d2a540 | 一致 |
| optimized_infer.cuh | fd6b30479b610cba204c4636802956f5658f9f2861d9f4df5a8df9f2be41c103 | 一致 |
| inference_config.h | 158e95c22a9867ac26faf5c296da8852310007debd7c0d968b0b69be4ba340ff | 任务书未给此文件哈希 |
| CMakeLists.txt | fb804471c032064155362e5f3661c492111bbf53f19b47a6d09d11d1490362d0 | 任务书未给此文件哈希 |

这使核心 CUDA 静态分析有可核对的依据，但不能用它替代对整个 ZIP 的检查。其他脚本、文档、模型和实验文件是否与交接包一致，仍待小包到达后核验。

## 2. 哪些文件可读、哪些尚不可读

当前仓库可读文件树如下；**不是交接 ZIP 的文件树**：

```text
CMakeLists.txt                 main.cu
optimized_infer.cuh            inference_config.h
evaluation.json                requirements.txt
README.md                     REPORT.md
COURSE_REQUIREMENTS.md        FINAL_VALIDATION.md
.github/workflows/check.yml   .gitignore
scripts/
  evaluate.py                 finalize.py
  prepare_mnist.py            preserve_v0.py
  pack.py                     smoke.py
tests/
  cuda_checks.h               test_tools.py
  test_finalization.py        CLOUD_VALIDATION.md
  FINAL_CLOUD_VALIDATION.md
v0/main.cu
```

下列内容在当前可访问仓库未提供，包内状态未知：

- model/model.bin；data/test_images.f32、test_labels.i32、manifest.json。
- runs/full/metrics.json。
- runs/optimization-20261104-235954-1793807994653813974 的 CSV、JSON 与各子实验。
- runs/reliability-fused-b1024-101-20261105-125333/metrics.json。
- runs/final-confirm-fused-b1024-*。
- snapshots/pre_optimization 以及其中 SHA256SUMS、实际快照副本。
- build-final/infer 原二进制，result.png、result_final.png，完整 baselines 内容。

任务书中的二进制哈希 `c07d3edb78373b735446581e310fa2d816bcec4de24ff7b8116329550eb9f337` 尚未验证。重编译所得二进制可能因工具链、路径等不同而改变；它不能代替所记录原二进制的身份核验。

## 3. CNN 网络、模型与数据

从可读源码确认：FP32，输入 float32 NCHW、每张 1×28×28、范围 [0,1]，内部标准化 `(x-.1307f)/.3081f`。

| 层 | 单张输出 |
|---|---|
| valid Conv 1→8，5×5，ReLU | 8×24×24 |
| MaxPool 2×2、stride 2 | 8×12×12 |
| valid Conv 8→16，5×5，ReLU | 16×8×8 |
| MaxPool 2×2、stride 2 | 16×4×4 |
| FC 256→64，ReLU | 64 |
| FC 64→10，argmax | 1 个类别 |

共 20522 个参数。model.bin 约定为 20-byte 格式头和 82088-byte 权重，合计 82108 bytes；包含版本、参数数目及 FNV 校验。这里只确认格式代码，没有读到交接模型或验证其 SHA256。

完整测试输入是 31,360,000 bytes，标签是 40,000 bytes；预测 int32 D2H 为 40,000 bytes。程序 infer 的参数不含标签路径，按输入顺序输出 N 个整数；Python 评测器独立读取标签。未发现预计算预测查表或调用被禁止网络库。

prepare_mnist.py 校验官方 gzip MD5/IDX 后转换为 float32；evaluate.py 比较二进制 SHA256 与 manifest、检查 N=10000 和原始来源 MD5 字段。实际交接数据及 manifest 尚未读取，故不能把来源验证标志当成本轮已核验事实。

## 4. fused 后端的实际执行过程

确认 main.cu 根据 CNN_BACKEND、CNN_INFER_BATCH 覆盖默认配置。当前头文件仍为 v0/512，直接执行 infer 并不等于 fused/1024。

fused 每批依次调用：

1. fused_conv_pool<1,28,8,1,true>：归一化、Conv1、ReLU、Pool1。
2. fused_conv_pool<8,12,16,4,false>：Conv2、ReLU、Pool2。
3. tiled_dense<256,64,true>。
4. tiled_dense<64,10,false>。
5. inference_argmax。

对于 N=10000、batch=1024，是 9 个完整批次和一个 784 尾批，共 50 次 kernel launch、10 次 H2D、10 次 D2H。InferenceNet、pinned 输入/输出、stream 和 events 都在正式时间区间之前创建；正式批次循环内没有 cudaMalloc。

输入预先复制到 pinned memory，输出写入不重叠的 pinned 结果区间。一个 nonblocking stream 保证同一设备 buffer 的 H2D→kernel→D2H→下一批 H2D 顺序正确；最后的 event synchronize 保证输出已完成。这里的 Async 不等于多 stream 流水线：各批和传输/计算仍按同一 stream 顺序执行。

## 5. 当前计时口径

main.cu 将 begin/end event 记录在工作 stream 上，begin 在正式批次循环之前，end 在最后一次 D2H 之后；等待 end，再取 elapsed time。计入完整 N 的 H2D、前向、argmax、D2H，**还可能计入 CPU 逐次提交时 GPU 等待下一条命令的空隙**。因此不是各 kernel 执行时间之和。

排除进程启动、CUDA 初始化、读文件、加载权重、分配、普通 host→pinned staging、预热、打印。Python Process Time 包围整个 infer 子进程，包含这些开销。

内部预热固定 min(512,N) 张，batch=1024 时只预热半个正式批次；五个 kernel 符号已被调用，但不能据此证明完整批次的运行状态、频率、缓存或调度完全稳定。预热量是独立实验因素，不能同时与算子融合一起修改。

evaluate.py 每轮创建新 infer 进程，101 次不等于同一 CUDA context 内 101 次 steady-state replay。该区别必须保留；将来 Graph 的构建/实例化若放在 GPU 计时外，仍需计入并报告 Process Time。

## 6. 历史结果及双峰分布

以下仅为**任务书提供的结果，尚未从原始文件复算**：

| 实验 | 报告结果 |
|---|---|
| fused/1024 五次确认 | 1.60601604、1.59654403、27.6409283、1.59695995、1.60313594 ms；中位 1.60313594 ms |
| fused/1024 的 101 次 | 9894/10000、98.94%；min 1.577、median 1.613、mean 9.509、P90 26.753、P95 27.777、max 32.810 ms |
| 分组 | 70 次≤2 ms，31 次>5 ms；后者约占 30.7% |
| 快/慢组 Process 中位 | 1602.05 / 1618.92 ms |
| 预测哈希 | 24a4787563c3b9898ee813f135702a688b61216eb67d7960a4bdc92e15363688 |

约三成慢运行应作为第二运行模式研究，不能删除后只报告最快 70 次。两组进程中位数的差不等于逐样本 CPU 开销差，不能用两组中位数相减就定位原因。

可能原因和证据缺口：

| 假设 | 为什么需要检查 | 不能据现有信息断言的部分 |
|---|---|---|
| CPU 抢占/提交停顿 | 事件已开始而后续 kernel/end event 仍由 CPU 逐次提交 | 需要 CPU enqueue 时间与各次 GPU 时间配对 |
| GPU 共享、虚拟化或调度停顿 | 约 25 ms 的另一峰值得做时间序列和运行环境关联检查 | 不能只凭双峰或 GPU 名称认定时间片机制 |
| 频率/功耗/运行状态差异 | 新进程和固定 512 预热可能触及不同状态 | 未取得相关状态记录，不能归因温度/时钟 |
| 传输、驱动或 stream 队列停顿 | H2D、kernel、D2H 共用一个总区间 | 缺阶段 events，无法确定慢在复制、计算还是间隙 |

任务书写可见显存约 8806 MiB，不能据此认定是完整物理 GPU，也不能认定已启用 MIG/vGPU。应记录 device properties 的实际可见显存、SM 数、asyncEngineCount 等；不申请管理员权限、不绕过限制。

## 7. Dense + Argmax Fusion 是否值得优先尝试

值得作为第一个低改动、易验证的独立实验，但不保证它是最大收益来源。

- 每批从 5 次 launch 变为 4 次，全测试从 50 次变为 40 次。
- 去掉 logits 的正常路径全局写/读，N=10000 约省 0.8 MB 逻辑访存。
- 当前最后一层的 16 列 tile 只有 10 类有效，37.5% 输出列无效；仍执行共享内存装载、四轮 tile 和同步。
- launch 数减少 20% 不等于总时间减少 20%；H2D 的 31.36 MB 和前面各层仍保留。
- 首版应保持每类 64 项的 FP32 累加顺序及低类别优先的 tie-break，避免为了融合改变数值语义。

详细设计见 OPTIMIZATION_PLAN.md。按任务书只提交设计，尚不实现。

## 8. CUDA Graph 是否可能获得更大收益

可能，尤其当提交空隙显著时。整体图可包含 10 个批次的 H2D/全部 kernel/D2H，用固定 pinned 指针和设备 buffer 正确表示最后 784 张，降低 CPU API 提交数量。若慢峰源于外部 GPU 调度，则 Graph 也可能无助于 P95。

Graph capture、instantiate、初次 replay、正式 replay 必须区分；不能在计时外预计算预测，不能漏掉尾批或数据传输。先设计并校验依赖，再比较同一时间定义；本轮未捕获或执行 Graph。

## 9. 双缓冲/多 stream 是否值得尝试

值得作为后续独立实验。能否收益取决于复制引擎、实际带宽、kernel 占用和共享调度；多 stream 也可能增加竞争。

正确总计时需要一个控制 stream 的 start，两个工作 stream 等待 start，各自按 slot 顺序处理批次并记录 done，控制 stream 等待两路 done 后记录 end。只在其中一条工作 stream 上计时会漏算另一条，不能接受。

## 10. 其他值得研究的问题

- InferenceNet 即使只执行 fused，仍分配 x/c1/c2。batch=1024 时这些未用张量约占 25.06 MiB。分配在 GPU 计时外，优化主要可能改善内存占用和 Process Time，不能直接声称加快当前 GPU 区间。
- warmup=512 与正式 batch=1024 不是同一完整形状；应单独做 warmup=512/1024 的对照。
- evaluate.py 保留完整 batch_ms/process_ms，但未自动生成 mean/P90/P95、慢模式比例和每次 CPU enqueue 时间。交接中的可靠性脚本/额外统计是否已补齐，尚待读包。
- finalize.py 用较少重复和至少 1% 中位改善选择配置，不适合作为当前双峰条件下的研究决策标准。需要 101 次、尾部指标及多轮时间窗口复核。
- 本地 finalize.py 仅 `except Exception` 回滚配置，不覆盖 KeyboardInterrupt。不能声称 Ctrl+C 在任何阶段都必然回滚。按任务书描述本次中断发生于搜索阶段，可能尚未写配置，但必须核对真实文件/时间戳/日志。
- result_final.png 已存在时 finalize.py 会拒绝重新运行。持续研究应使用独立实验驱动，不覆盖已提交结果、不重新调用提交选择流程。
- 默认 v0/512 与最佳候选 fused/1024 分离，研究必须显式记录执行后端和 batch，不能凭命令名称猜测配置。
- 不能直接将旧 V0 82.769 ms 与新环境 1.613 ms 视为同条件的精确加速比；需要当轮参考二进制/数据/硬件/协议一致的 A/B。

## 11. 如何保证原版与模型不被破坏

本轮只新增审查文档；对原有 24 个跟踪文件记录了哈希，结束时逐项复核。核心源码未修改。没有模型/数据就不能声称已经备份了这些缺失字节。

收到可读交接包后，先 CRC、路径安全和完整树检查，再只读提取到独立快照目录，计算模型/数据/源码/二进制哈希。逐个验证 snapshots 的实际文件，不因 SHA256SUMS 存在或 cp -n 成功退出就认定快照一致。不要改根目录配置、图片或原 runs。

后续拟在 codex_work/phase1_dense_argmax、phase2_cuda_graph、phase3_double_buffer 中分别开发；使用各自 build 和 runs，保留 fused 参考二进制。模型/数据只读引用，前后哈希一致；研究不调用 train。

## 12. 第一个实验与当前交接缺口

建议第一个代码实验是只替换 FC2+argmax 的独立候选，固定 fused/1024、warmup=512、FP32、完整 10000 张和原计时范围；先预测一致性，再参考/候选交错执行各 101 次，比较完整分布。不要同时改变 warmup、stream、Graph 或卷积。

现在尚不能完成 ZIP 层面的 Phase A。请补传≤32 MiB 的审查包：核心源码/脚本/文档、model.bin、data/manifest.json、完整 runs 中 JSON/CSV/预测/日志、snapshots 源码与 SHA256SUMS、完整原文件树。可先排除 data/*.f32、build*/ 中二进制和其他大编译产物；原二进制若需要身份核验，可单独上传。若仍超限，请分为源码模型包和实验记录包。不要因打包而修改或删除 H20 原文件。

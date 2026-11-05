# CODE_REVIEW — GPU-HW1 Phase A，只读审查

日期：2026-11-05（Asia/Shanghai）。范围：任务书 PART 15 要求的 Phase A；没有修改 CUDA、配置、模型、数据、历史图片或实验记录，没有启动新的 H20 实验。

## 1. 是否成功读取整个项目

**已成功读取本次提供的两份精简交接包，并完成交接范围内的 Phase A。** 不是重新运行 H20：本轮执行的是 ZIP 完整性、静态源码、模型格式、预测准确率与历史统计的离线审查。没有读到有意未打包的全量图像和二进制，不能据此声称做了新的网络推理。

| 包 | 文件数 | 压缩 bytes | 解压 bytes | CRC / 路径 / 重复条目 / 符号链接 |
|---|---:|---:|---:|---|
| gpu-hw1_handoff_01_source_model.zip | 56 | 361137 | 785591 | 均通过，无危险路径或链接 |
| gpu-hw1_handoff_02_experiments.zip | 80 | 169213 | 533799 | 均通过，无危险路径或链接 |

包 SHA256：

- source_model：06f6998ec494cb19ba9c6d0c7ffca4ca52bbb7a7fc95e7b8871091a8cf40e310
- experiments：bae215f23530236952b0bfef87fe6497e087544ac811b75130f855c6ed7c1818

完整的 136 文件路径、大小和逐文件 SHA256 见 HANDOFF_FILES.tsv；结构化核验与复算结果见 HANDOFF_AUDIT.json。第一轮大 ZIP 的 32 MiB 限制已经由这两个小包解决，不再需要补传原大包。

交接源码 main.cu、optimized_infer.cuh、inference_config.h、CMakeLists.txt，以及 evaluate/finalize/pack 脚本均与当前仓库对应文件逐字节一致。核心哈希为：

| 文件 | 实际 SHA256 |
|---|---|
| main.cu | d548c7123c34a129ba35f2fc8c64c35dcbf9a315296f5c4f9a6700f9f6d2a540 |
| optimized_infer.cuh | fd6b30479b610cba204c4636802956f5658f9f2861d9f4df5a8df9f2be41c103 |
| inference_config.h | 158e95c22a9867ac26faf5c296da8852310007debd7c0d968b0b69be4ba340ff |
| CMakeLists.txt | fb804471c032064155362e5f3661c492111bbf53f19b47a6d09d11d1490362d0 |

## 2. 文件覆盖和有意省略

未发现审查所需文件的意外遗漏。两包按根目录 gpu-hw1 分组，第一包提供源码/文档/测试/脚本、模型/训练记录、标签/manifest、原图/最终图、V0 备份和源码快照；第二包提供历史实验和 profiler 失败日志。

```text
source_model ZIP (56 files)
  gpu-hw1/{main.cu, optimized_infer.cuh, inference_config.h, CMakeLists.txt}
  gpu-hw1/{README.md, REPORT.md, FINAL_VALIDATION.md, COURSE_REQUIREMENTS.md}
  gpu-hw1/{evaluation.json, requirements.txt, result.png, result_final.png}
  gpu-hw1/{scripts/, tests/, v0/}
  gpu-hw1/model/{model.bin, training.csv, training_config.json}
  gpu-hw1/data/{train_labels.i32, test_labels.i32, manifest.json}
  gpu-hw1/baselines/v0/{backup.json, source/, artifacts/}
  gpu-hw1/snapshots/pre_optimization/{4 source files, SHA256SUMS}
experiments ZIP (80 files)
  gpu-hw1/runs/full/
  gpu-hw1/runs/optimization-20261104-235954-1793807994653813974/
  gpu-hw1/runs/final-confirm-fused-b1024-20261105-002746/
  gpu-hw1/runs/reliability-fused-b1024-31-20261105-003954/
  gpu-hw1/runs/reliability-fused-b1024-101-20261105-125333/
  gpu-hw1/runs/profiling/{nvprof-*, nsys-*, ncu-*}/
```

完整展开的文件清单见 HANDOFF_FILES.tsv，不以这个摘要冒充完整目录树。

有意未提供的内容及验证边界：

- test_images.f32/train_images.f32：无需为只读审查重新上传，但不能重新散列图像字节或执行完整网络推理。
- build/build-final 原二进制：保留其记录哈希，无法在本包重新散列实际可执行文件。所有关键新实验均记录 c07d3edb78373b735446581e310fa2d816bcec4de24ff7b8116329550eb9f337。
- V0 备份里的重复 model.bin 和旧 build/infer：备份清单 22 项，包内 20 项逐一匹配；根 model.bin 与缺省备份模型的预期哈希相同，旧二进制有意省略。不能把“精简包中没有重复备份文件”说成 H20 上备份丢失。
- fused-b2048 完成结果、自动最终 acceptance.json：本轮搜索已中断，未提供完成结果，与任务书状态一致，不能补造“通过”记录。

这些边界不阻碍 Phase A 完成，也不等于审查已经替代了 Phase C 的真实功能/性能测试。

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

共 20522 个参数。model.bin 约定为 20-byte 格式头和 82088-byte 权重，合计 82108 bytes；包含版本、参数数目及 FNV 校验。本轮已读取模型，确认上述格式、版本 1、20522 个有限 FP32 权重及 FNV 校验全部一致。模型 SHA256：91d6e6b88f1c7140bcfe97ca86316d9b4920e73361b82d6712227b6ce7d22fd9。

完整测试输入是 31,360,000 bytes，标签是 40,000 bytes；预测 int32 D2H 为 40,000 bytes。程序 infer 的参数不含标签路径，按输入顺序输出 N 个整数；Python 评测器独立读取标签。未发现预计算预测查表或调用被禁止网络库。

prepare_mnist.py 校验官方 gzip MD5/IDX 后转换为 float32；evaluate.py 比较二进制 SHA256 与 manifest、检查 N=10000 和原始来源 MD5 字段。本轮已读取 manifest 和 train/test 标签：分别为 60000/10000 个 int32，类别均在 0…9，SHA256 与 manifest 一致。测试标签 SHA256 为 52aa149c856ca033d02e1d2e5cc61033b4c56ed4a56f0edc328206a178c42126；图像在 manifest 中记录为 bc9f8f501f39b3ca61f899a2f402edf2024bde012b73223431b6bd735e47a165，并与各实验记录一致。图像字节未打包，因此这里只验证记录一致性，不声称本轮重新校验了图像文件。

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

## 6. 历史结果及双峰分布（已从原始文件复算）

本轮对 20 组 metrics.json 与各自 predictions.txt 逐组核验：全部恰好 10000 个 0…9 类别，使用包内真实标签重算均为 9894/10000、98.94%，混淆矩阵也逐项一致。20 份预测文件字节哈希全部相同：

24a4787563c3b9898ee813f135702a688b61216eb67d7960a4bdc92e15363688

模型/标签哈希与实际文件一致，图像哈希与 manifest 一致；所有指标中的 measurement_id 校验通过。模型和预测在不同实验之间未发现差异。归档保存的是每组最终预测文件，evaluate.py 在运行时逐次比较预测；没有 101 份独立逐轮预测文件，因此离线逐项重算针对实际保留的 20 份文件，不夸大为重新读过 101 份预测。

### 搜索记录

experiments.csv/JSON 中 15 个完成案例均有对应完整指标，前后数值一致，均记录预测与参考一致。每例只有 3 次测量，表内为 GPU 区间中位 ms：

| 后端 | batch256 | batch512 | batch1024 | batch2048 |
|---|---:|---:|---:|---:|
| v0 | 100.176735 | 82.509407 | 81.811615 | 81.124573 |
| lean | 65.806236 | 71.747582 | 64.540863 | 33.355202 |
| specialized | 55.186943 | 30.107489 | 28.415457 | 28.864639 |
| fused | 28.118879 | 27.719135 | 26.408735 | 未完成 |

被冻结的当轮 v0-reference/512 中位 82.573471 ms。历史 CTest 日志为 1/1 通过，5.40 秒；这是审阅归档中的 H20 日志，不是本轮云端重新运行 CTest。

同一记录二进制 c07d... 的 fused/1024，搜索 3 次中位为 26.408735 ms，之后 5 次确认为 1.603136 ms，101 次为 1.613440 ms。搜索中的小样本中位值明显受慢模式抽样影响，不能据此断言 batch=1024 已是所有配置的稳定全局最优。

### 五次确认与图片

原始时间为 1.60601604、1.59654403、27.6409283、1.59695995、1.60313594 ms，中位 1.60313594 ms，Process 中位 4383.469499 ms。日志有 1 次外部预热加 5 次测量，时间与数组逐项一致。

result_final.png 为 1000×260、16986 bytes，只含 Test Accuracy: 98.94% / Test Time: 1.603 ms。文件 SHA256 和 PNG measurement_id 均与这组五次确认的 metrics 一致。**该图来自五次确认，不能当成 101 次可靠性实验的配图。** 原图 result.png 则与 V0 备份哈希一致；两张图本轮都未更改。

### 101 次可靠性实验

统计全部原始样本，不剔除慢运行。分位数采用 nearest-rank（ceil(n*p)-1），N=101 时本表 P90/P95 也与常见线性分位数结果一致。

| 指标 | 本轮离线复算 |
|---|---:|
| 测量次数 | 101 |
| Min | 1.57654405 ms |
| Median | 1.61344004 ms |
| Mean | 9.5085731705 ms |
| P90 | 26.7526722 ms |
| P95 | 27.7770882 ms |
| Max | 32.8097916 ms |
| ≤2 ms | 70 次 |
| >5 ms / >20 ms | 均为 31 次 |
| 25…30 ms | 29 次 |
| >30 ms | 2 次 |
| Process Median | 1606.322992011 ms |
| Process Mean | 1612.129103689 ms |

日志中 104 条有效 JSON = 3 次外部预热 + 101 次测量。去除预热后，101 个 GPU 时间与 metrics 数组逐项相同；samples/backend/batch 均一致，evaluate.stdout.json 与 metrics.json 完全相同。日志的空行不计为额外实验。

快组 70 次：GPU 中位 1.604592025 ms，Process 中位 1602.052296977 ms、均值 1607.243040995 ms。慢组 31 次：GPU 中位 26.6065273 ms，Process 中位 1618.922421010 ms、均值 1623.162148481 ms。GPU/Process 时间的 Pearson r≈0.2632，只表明存在一定配对关联，不能定位根因。

31/101≈30.7% 的慢模式仍存在。两组进程中位数的差不等于逐样本 CPU 开销差；不能据此排除 CPU 提交停顿，也不能把第二峰删除后宣传“稳定 1.6 ms”。

| 待检验假设 | 当前证据与边界 |
|---|---|
| CPU 抢占/提交停顿 | 当前 event 包含主机 enqueue 间隙；没有逐次 CPU enqueue 计时，仍未证实 |
| GPU 共享/虚拟化/调度 | 慢峰集中在约 26…33 ms，值得关联时间序列；无实际调度证据，不能认定时间片机制 |
| 频率/功耗/预热状态 | 当前新进程 + 512 张预热；没有对应状态记录，不能认定温度或时钟是原因 |
| 复制/driver/stream 停顿 | 总区间合计 H2D、kernel、D2H；缺分段 event，无法定位慢在何处 |

任务书报告约 8806 MiB 可见显存，但这些 metrics 没有完整 device properties；不能据此认定完整物理卡或某种虚拟化模式。保持只读查询，不申请或绕过管理员权限。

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
- evaluate.py 保留完整 batch_ms/process_ms，但未自动生成 mean/P90/P95、慢模式比例和每次 CPU enqueue 时间。交接包未增加独立统计脚本，但现有原始时间数组足够离线复算这些指标；本轮已完成。
- finalize.py 用较少重复和至少 1% 中位改善选择配置，不适合作为当前双峰条件下的研究决策标准。需要 101 次、尾部指标及多轮时间窗口复核。
- 本地 finalize.py 仅 `except Exception` 回滚配置，不覆盖 KeyboardInterrupt。不能声称 Ctrl+C 在任何阶段都必然回滚。本轮读到的配置仍是 v0/512，搜索记录停在 fused/1024 完成后，未提供最终 acceptance；没有证据表明该次中断已进入改配置阶段，但代码中的中断回滚风险仍成立。
- result_final.png 已存在时 finalize.py 会拒绝重新运行。持续研究应使用独立实验驱动，不覆盖已提交结果、不重新调用提交选择流程。
- 默认 v0/512 与最佳候选 fused/1024 分离，研究必须显式记录执行后端和 batch，不能凭命令名称猜测配置。
- 旧 V0 82.769 ms 使用记录驱动 580.82.07，后续实验为 610.57.04，不能把它和新环境 1.613 ms 视为严格同条件的精确加速比；已有当轮 v0-reference 可作历史参照，下一轮仍需当轮 A/B。
- 根 README/REPORT 仍保留“候选待测”等历史描述，与本次已提供的 H20 实验进展不同步；应在研究报告中明确时间和证据来源，不在本轮覆盖已提交成果。
- 归档 profiler 日志确认 nvprof 架构不支持、nsys 在 /bin/true 上也出现 archive/input stream error、ncu 出现 ERR_NVGPUCTRPERM。源码没有明显全局 CUDA API 调用，不能仅凭 ncu 的初始化警告认定 CNN 发生了静态初始化错误。

## 11. 原版、快照和模型保护核验

本轮提取到 work/handoff-20261105 的两个独立目录，没有覆盖仓库根目录或学校原文件。原 CUDA/配置/脚本保持不变，交接模型和图片只读读取。

snapshots/pre_optimization 的 main.cu、optimized_infer.cuh、inference_config.h、CMakeLists.txt **四份实际副本**均与包内根目录逐字节相同。main/optimized 的哈希也与 SHA256SUMS 一致，因此没有发现任务书担心的 cp -n 留下旧源码副本的问题。

SHA256SUMS 只列了 main、optimized 和 build-final/infer；没有覆盖全部四份源码，且二进制不在精简包。额外两份源码的一致性由本轮直接计算哈希核验，不将其说成已在原清单覆盖。原二进制身份仍是记录哈希，未读到实际字节。

V0 backup.json 记录 22 项、complete=true。精简包提供的 20 项全部匹配清单；省略的重复备份模型由根模型同哈希交叉核对，省略的旧二进制无法直接核验。V0 备份下 runs/full 的四份记录与第二包根 runs/full 一致，原图也一致。没有发现现有成果被替换的证据，但精简包不能证明学校服务器上未打包文件的存在状态。

后续仅在 codex_work/phase1_dense_argmax 等独立目录开发，使用独立 build/runs；不改默认 v0/512，不动模型、数据、两张图和原实验目录。原物理目录的只读快照与文件哈希应持续保留。

## 12. 第一个实验和下一步

Phase A 在本次精简交接范围内已完成，无需再上传原大 ZIP；有意排除的原图像/可执行文件不影响本轮只读审查。后续 H20 功能/性能实验仍必须使用学校保留的原模型和全量图像。

建议第一代码实验：只融合 FC2+argmax，保持 fused/1024、warmup=512、FP32、完整 10000 张及原计时区间；先逐项预测一致，再参考/候选交错各 101 次，保留完整分布。不要同时改 warmup、stream、Graph 或卷积。

OPTIMIZATION_PLAN.md 给出具体实现设计与风险。任务书 Phase B 明确要求“先提交实现设计，等待用户确认”，所以本轮仍未实现 kernel，也没有宣称任何新性能提升。

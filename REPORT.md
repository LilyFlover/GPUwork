# 实验报告：从零 CUDA CNN 识别 MNIST

## 2026-11-06：Phase 1 三方交错实验（batch=512）

本节记录独立的 triad-interleaved 实验队列，数据归档于学校服务器：

/gemini/code/gpu-hw1-sync/archive/phase1-20261106/

本队列包含 12 轮 × 3 个后端（v0、specialized、fused），共36次正式测量；每次完整处理官方 MNIST 测试集 N=10000，batch=512。它与 codex_work/phase_a_review 中 fused/batch=1024 的101次可靠性实验是不同队列，不能混合样本或统计量。

### 归档与一致性审计

归档创建记录：TRIAD FILES=144、V0 FILES=22、ARCHIVED FILES=167、READ_ONLY=True、MANIFEST=OK。后续清单审计核对了167个 manifest 条目、168条 SHA256SUMS 记录和169个实际文件（含 manifest 与 SHA256SUMS），全部通过。

36/36组记录成功解析，审计 ERROR=0、WARNING=15。模型、图像、标签、预测文件的记录哈希各自只有一个唯一值；每个后端12轮的 infer_sha256 各自一致；metrics.json 与 stdout.json 一致。三种后端预测一致，记录准确率为9894/10000（98.94%）。

警告来自历史元数据缺失：V0 的12份 metrics 中 gpu 字段为空，24条 V0 stderr 计时记录没有 device_name 和 warmup_samples；V0 timing_protocol 仍记录 inner_warmup_samples=512，但旧版 stderr 没有独立输出该字段。36份记录的 gpu_driver_query 全为空。Specialized/Fused 的日志和 metrics 明确记录 NVIDIA H20。审计时 nvidia-smi 可执行文件存在，但两条查询均返回退出码0且 stdout/stderr 为空。因此不能用其他后端的设备记录填补 V0 的空字段，也不能据此断言当前没有 GPU。

### GPU 路径性能

单位为 ms；每个后端 n=12。

| 后端 | Mean | Median | Q1 | Q3 | IQR | Min | Max | SD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| V0 | 90.3295 | 83.2768 | 82.5956 | 95.0901 | 12.4945 | 82.4065 | 114.6429 | 12.1515 |
| Specialized | 35.3692 | 29.1059 | 28.8001 | 36.7244 | 7.9243 | 28.5580 | 54.7156 | 11.2541 |
| Fused | 12.7401 | 2.1071 | 1.9711 | 26.8757 | 24.9046 | 1.9489 | 29.4185 | 13.2883 |

Process wall-time median 分别为 V0 1818.2339 ms、Specialized 1611.6342 ms、Fused 1609.1238 ms。GPU 路径时间不是纯 kernel 时间，也不是整个进程时间；Fused 的 GPU 路径优势不能直接等同为端到端程序加速。

### 配对加速比

按相同轮次配对：

| 比较 | 配对比值中位数 | 配对比值几何平均 |
|---|---:|---:|
| V0 / Specialized | 2.8787× | 2.6359× |
| Specialized / Fused | 14.2359× | 5.6790× |
| V0 / Fused | 42.1477× | 14.9694× |

总体中位数之比 V0/Fused 约39.52×，它与“配对比值中位数”42.1477×及“配对比值几何平均”14.9694×是不同统计量，报告时必须明确标注。

### Fused 双状态

按正式测量值分类：7/12次低于5 ms，平均2.0049 ms；5/12次高于20 ms，平均27.7694 ms；没有观测落在5–20 ms。快慢两组均值相差约13.85倍。

检查外部预热进程和正式测量进程的两条 stderr 记录后，发现慢状态不总是只出现在正式测量进程：有的轮次预热快而测量慢，有的两次都慢，也有预热慢而测量快。因此不能简单归因于“首次 CUDA 初始化”。目前没有分段 H2D/kernel/D2H 计时或逐次 CPU enqueue 时间，根因尚未确定。

### 当前决定

- 保持 inference_config.h 默认 v0/512。
- 不运行 finalize.py，不根据12次样本选择最终配置。
- 不修改 CUDA 源码、模型、数据、图片或原始归档。
- 下一步在独立目录中记录 CPU enqueue、H2D、各 kernel 阶段、D2H 和 CUDA device properties；保留所有慢样本。
- 完整表格、12轮配对数据、警告解释和下一步约束见 [Phase 1 Handoff](codex_work/phase1_triads_20261106/PHASE1_HANDOFF.md)。

## 2026-11-04：V0 已有成绩与本轮候选状态

用户提供的真实 H20 V0 结果为：官方测试 10000 张，9894 正确、98.94%；完整 H2D+Forward+D2H 中位 82.769 ms；进程中位 1804.615 ms。该结果来自用户提供的截图/说明，云端没有原 model/model.bin、result.png、完整 metrics.json，不能声称已在云端复制了缺失文件或复测了该成绩。

已用 Git 标签 v0-before-infer-optimization-20261104 保留原提交，并保留原始 v0/main.cu，可独立构建 infer_v0。新增 preserve_v0.py 用于在学校 H20 先备份真实模型/原图/原始 JSON。当前默认仍为 v0/512；lean、specialized、fused 均为待 H20 实测的候选，未更改网络、权重、数据或重新训练原模型。最终流程和每项改动见 FINAL_VALIDATION.md。

已核对用户提供的课程统一接口：没有定义 Test Time 起止点。最终展示采用明确记录的完整 10000 张 CUDA events H2D+Forward+argmax+D2H 中位时间；teacher_specified=false。Process Time 继续保留但不放到最终图片。图片仅两行，输出 result_final.png；打包映射到根目录 result.png，原图不变。

本轮候选加速比、最终准确率、是否达到 20 ms 均未在 H20 复测，不填写推测值。 本轮云端实际验证：CUDA 12.6.85 / GCC 11.4 / sm_90 下四个目标全部编译成功；13 项 CPU 工具测试通过（6.785 秒）。CTest 已实际启动，因无可用 CUDA 驱动在初始化时退出 8，未进入 GPU 数值检查。缺少真实 V0/最终指标时，finalize.py 和 pack.py 均已实测拒绝执行，未生成最终图片/提交包，默认配置未改变。原始日志见 tests/FINAL_CLOUD_VALIDATION.md。以下保留首轮实现与历史云端检查记录，历史的“未验证”不否定用户后来提供的 V0 成绩；正式提交包还会在 report 开头写入 finalize.py 实际生成的最终结果。

## 仓库检查与约束

2026-10-28 检查 LilyFlover/GPUwork：原仓库只有 README.md 与 .gitignore，无课程完整说明、代码或 AGENTS.md。实现依据用户给定的 train/infer 接口与禁止库要求。输入范围、训练预算、模型交付位置、平台计时口径和截图形式仍需对照课程完整说明。

## 方法

网络：1×28×28 → Conv(8,5) + ReLU → MaxPool(2) → Conv(16,5) + ReLU → MaxPool(2) → FC(64) + ReLU → FC(10)。共 20522 个 FP32 参数，valid 卷积，无 padding，池化 stride=2。输入为 [0,1]，内部使用固定 MNIST 标准化 (x−.1307)/.3081。

所有网络前向、反向及 Adam 更新由自写 CUDA kernel 完成，只依赖 CUDA Runtime。卷积反向计算输入梯度和参数梯度；首层输入无可训练前驱，省略无用的原始图像梯度。池化保留 argmax；ReLU 使用激活输出判定导数。softmax 先减最大值，交叉熵使用 log-sum-exp；梯度按当前实际 batch 大小平均，尾批也正确归一化。无标签查表、预计算测试预测或推理缓存。

He 初始化，随机种子 42，训练集每轮洗牌；Adam β1=.9、β2=.999、ε=1e−8。默认 batch=128、20 epochs、lr=.001；第11/16轮分别降到 .0005/.00025。只使用训练集训练；不根据测试集选择 checkpoint。每轮保存最终权重并记录 training.csv。模型有版本与校验和，加载验证长度、有限性、架构与校验和。

## 验证设计

1. CPU 参考逐层对照 CUDA 前向。
2. 每个参数组使用中心有限差分验证反向；避免只检查某一层。
3. 极端 logits 检查交叉熵有限性。
4. 小随机批次真实 Adam 训练，检查 loss 明显下降。
5. 保存再加载，比较 logits；单样本和批次计算对照。
6. 真实 MNIST 训练集 64 张接口 smoke，检查 loss、尾批、stdout 及异常输入。
7. 官方 gzip MD5 验证后转换数据；官方测试集完整 10000 张，重复真实执行 infer，核验标签范围和一致性，计算准确率/混淆矩阵。
8. 打包采用白名单，检查模型哈希、结果证据、体积、CRC 和符号链接。

Python 单元测试中的 IDX 为明确标注的合成夹具，仅验证格式转换，不用于声称准确率。

## 实际完成状态

CUDA CNN、train/infer、CPU/GPU 数值测试、数据准备、准确率评测、结果图渲染、提交打包和 Windows/SCP/H20 文档均已实现。GitHub Actions 配置使用 CUDA 12.6.3 开发镜像编译 sm_90 并执行 CPU 工具测试。CI 的真实运行结论应以对应提交的 Actions 日志为准。

首次开发时云执行环境尚未启动，代码通过 GitHub 连接写入仓库，先使用 GitHub Actions 验证。随后云工作区已可用，并完成下述本地命令检查；仍无可用 NVIDIA GPU 或 H20 连接。

[真实 CI 运行 40569376986](https://github.com/LilyFlover/GPUwork/actions/runs/40569376986) 针对代码提交 08c74fb01ee498acafda18d2005614535ac70601：Ubuntu 22.04.5、GCC 11.4.0、nvcc 12.6.85、CMake 3.22.1 下 sm_90 的 train/infer/cuda_tests 全部编译链接成功；Python 语法检查通过；6 项 CPU 工具测试全部通过（2.737 秒）；源码传输 ZIP 成功生成，27530 bytes、13 个文件，并通过体积、白名单、符号链接和 CRC 检查。以上是编译/工具测试结果，不是 GPU 运行或 MNIST 准确率证据。

### Codex 云端实际检查（2026-10-28）

同步到提交 3debdf1 后，在云工作区实际执行：

原始命令输出保存在 [tests/CLOUD_VALIDATION.md](tests/CLOUD_VALIDATION.md)。

| 检查 | 真实结果 |
|---|---|
| Python 3.12.14 语法检查 | scripts、tests 全部通过 |
| Python 工具单元测试 | 6/6 通过，4.152 秒；IDX 使用合成格式夹具 |
| 源码打包 | 通过；加入真实云端日志后共 14 个文件，排除数据和编译产物 |
| 缺少真实评测时最终打包 | 按预期拒绝，未生成提交 ZIP |
| Ubuntu 22.04 / GCC 11.4 / nvcc 12.6.85 / CMake 3.22.1 | sm_90 的 train、infer、cuda_tests 全部编译链接成功 |
| 动态链接依赖检查 | train、infer 未链接 cuDNN、cuBLAS、cuFFT |
| 实际启动 CTest | 退出码 8；唯一 CUDA 测试在设备初始化失败，未进入数值检查 |
| 实际启动 infer | 退出码 1，stdout 为 0 bytes；设备初始化失败，未进入模型加载或前向 |

CPU 检查命令：

```bash
python3 -m compileall -q scripts tests
python3 -m unittest discover -s tests -p 'test_*.py' -v
python3 scripts/pack.py --source-only --output output/gpu-hw1-source.zip
```

云宿主没有 nvcc、nvidia-smi 或 /dev/nvidia*。完整 CUDA 开发镜像曾耗尽磁盘，已清理；宿主的新 glibc 也不适合直接使用 CUDA 12.6。因此最终使用小型 Ubuntu 22.04 容器和 NVIDIA 官方精简工具包（nvcc、cudart、CCCL，均校验 SHA256）完成编译；工具及容器文件不加入提交包，未修改项目源码来绕过环境兼容性问题。

CTest 与 infer 的真实错误均为：

```text
error: cudaGetDeviceCount(&count): CUDA driver version is insufficient for CUDA runtime version
```

上述失败不能记为 GPU 测试通过。尚未完成 GPU 数值检查、MNIST 全量训练或 H20 计时；**没有准确率 ≥96% 的实测结论**。不提供 result.png 或虚构权重；最终提交包必须等待真实评测。

## 当前 H20 实测与最终验收状态（截至 2026-11-06）

| 项目 | 当前证据与状态 |
|---|---|
| 官方测试准确率 | 已有实测记录：9894/10000，98.94% |
| batch-512 三方交错实验 | 36次正式测量，12次/后端；归档完整性审计0 errors |
| GPU路径中位数 | V0 83.2768 ms；Specialized 29.1059 ms；Fused 2.1071 ms |
| Fused 稳定性 | 7/12 <5 ms，5/12 >20 ms；根因未明 |
| Process Time 中位数 | V0 1818.2339 ms；Specialized 1611.6342 ms；Fused 1609.1238 ms |
| H20 设备元数据 | Specialized/Fused 显式记录 NVIDIA H20；V0 自身设备字段缺失；历史 driver query 为空 |
| 当前默认配置 | v0/512，未改变 |
| scripts/finalize.py 最终验收 | 本次 triad 队列未执行；不能据此宣布最终配置已验收 |
| 提交包与最终结果图 | 不由本次 triad 审计生成或更新 |

另有独立的 batch-1024 / 101次 Fused 可靠性审查，详见 codex_work/phase_a_review/CODE_REVIEW.md。该队列与本节 batch-512 数据不可合并。

## 计时、风险及优化方向

CUDA events 测量全部 N 张的 H2D、网络前向、argmax、D2H，包括主机调度间隙；不包含文件读取、模型加载、预热与 stdout。另提供包含上述开销的子进程墙钟时间。平台采用哪一口径需核实。禁止把分块耗时当成全量耗时。

初版采用直接卷积和串行内积，不能声称已优化 H20。性能改进前先确认真实准确率门槛和数值正确性，再做 tiled/shared-memory 内核、算子融合、CUDA Graph 和 pinned staging；自写 Tensor Core/混合精度应在最后尝试并重新核验准确率。

CUDA 12.6 的编译兼容性已由 CI 验证；尚未验证的主要风险为 GPU 梯度正确性、全量训练收敛与 96% 门槛、H20 运行时/内存/吞吐。不能由架构选择推导出已达到目标。

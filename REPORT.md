# 实验报告：从零 CUDA CNN 识别 MNIST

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

## H20 实测记录（待执行并填写）

| 项目 | 实测值 |
|---|---|
| GPU/驱动/nvcc/CMake | 未验证 |
| CUDA 12.6 编译 | CI 与 Codex 云端均通过：nvcc 12.6.85 / sm_90，三个目标均编译链接成功 |
| CPU 工具测试 | CI 与云端均 6/6 通过；语法检查和源包生成通过 |
| CTest GPU 数值检查 | 云端已尝试，CUDA 初始化失败；H20 数值检查待执行 |
| 真实 64 张 smoke | 未验证 |
| 训练数据/模型 SHA256 | 未生成 |
| 最后一轮训练 loss/accuracy | 未测试 |
| 官方测试正确数 / 10000 | 未测试 |
| 官方测试准确率 ≥96% | 未验证 |
| 全 N H2D+forward+D2H 中位时间 | 未测试 |
| 整个 infer 子进程中位时间 | 未测试 |
| 提交包大小、result.png | 待真实评测 |

运行命令见 README.md。评测工具自动保存真实指标、预测、stderr、哈希和混淆矩阵；图片由这些结果渲染。准确率不足会保留真实失败结果，最终打包会拒绝。

## 计时、风险及优化方向

CUDA events 测量全部 N 张的 H2D、网络前向、argmax、D2H，包括主机调度间隙；不包含文件读取、模型加载、预热与 stdout。另提供包含上述开销的子进程墙钟时间。平台采用哪一口径需核实。禁止把分块耗时当成全量耗时。

初版采用直接卷积和串行内积，不能声称已优化 H20。性能改进前先确认真实准确率门槛和数值正确性，再做 tiled/shared-memory 内核、算子融合、CUDA Graph 和 pinned staging；自写 Tensor Core/混合精度应在最后尝试并重新核验准确率。

CUDA 12.6 的编译兼容性已由 CI 验证；尚未验证的主要风险为 GPU 梯度正确性、全量训练收敛与 96% 门槛、H20 运行时/内存/吞吐。不能由架构选择推导出已达到目标。

# CUDA C++ MNIST CNN


项目协作规则：仓库级 agent 指令见 [AGENTS.md](AGENTS.md)；ChatGPT GPU Project 可复制指令见 [CHATGPT_PROJECT_INSTRUCTIONS.md](codex_work/CHATGPT_PROJECT_INSTRUCTIONS.md)。开始新工作前先阅读 [PROJECT_STATUS.md](codex_work/PROJECT_STATUS.md)。
官方 MNIST 10000 张测试集已有 H20 实测记录：9894/10000，准确率 98.94%。2026-11-06 的 batch-512 三方交错实验已完成 36/36 组只读审计（0 errors、15 条历史元数据 warnings）；Fused 出现明显快/慢双状态，尚未完成根因诊断或最终配置验收。**当前默认仍为 v0/512**，不要把候选实验成绩当作已接受的最终配置。最新状态见 [共享项目状态](codex_work/PROJECT_STATUS.md) 和 [2026-11-06 实验交接](codex_work/phase1_triads_20261106/PHASE1_HANDOFF.md)。

此前 Codex 的 batch-1024 / 101 次可靠性审查单独记录在 [Phase A Code Review](codex_work/phase_a_review/CODE_REVIEW.md)，不得与 batch-512 的36组数据合并统计。此前 Dense+Argmax 优化设计仍是待确认提案，见 [OPTIMIZATION_PLAN.md](codex_work/phase_a_review/OPTIMIZATION_PLAN.md)。

已完成的 CI 检查：[CUDA 12.6 编译 + CPU 工具测试](https://github.com/LilyFlover/GPUwork/actions/runs/40569376986)。CI 环境没有 GPU，因此 CI 结果不替代学校 H20 上的数值和性能实验；H20 证据以各自的归档和报告为准。

## 提交前最后一轮（2026-11-04）

用户已提供 H20 V0 成绩：98.94%、82.769 ms（完整 GPU 路径）、1804.615 ms（进程）。请先按 [FINAL_VALIDATION.md](FINAL_VALIDATION.md) 在学校服务器备份模型/原图/原始 JSON，再更新代码并运行 scripts/finalize.py。该脚本不重新训练，按 batch 与候选 kernel 实测选择；默认仍保留 v0/512，未在 H20 验证不会启用优化。最终图片写 result_final.png，提交包内映射为 result.png，原图不覆盖。

教师提供的统一接口摘录见 [COURSE_REQUIREMENTS.md](COURSE_REQUIREMENTS.md)；未规定 Test Time 起止点，本项目明确记录自己选择的完整 H2D+Forward+D2H 定义。Python 只在提交前使用，train/infer 不依赖 Python。

## 实现与接口

只链接 CUDA Runtime，不调用 cuDNN/cuBLAS/cuFFT，不使用深度学习框架。

| 层 | 单张输出 |
|---|---|
| 输入标准化 (x−0.1307)/0.3081 | 1×28×28 |
| valid Conv 5×5，1→8 + ReLU | 8×24×24 |
| MaxPool 2×2 stride 2 | 8×12×12 |
| valid Conv 5×5，8→16 + ReLU | 16×8×8 |
| MaxPool 2×2 stride 2 | 16×4×4 |
| FC 256→64 + ReLU | 64 |
| FC 64→10；argmax / softmax 交叉熵 | 10 |

20522 个参数。前向、反向、Adam 都是自写 CUDA kernel。卷积参数梯度使用 block 归约，池化记录 argmax，反向无重叠写；每批覆盖或清零梯度。默认 He 初始化、seed=42、洗牌、20 epochs、batch=128、lr=0.001；Adam β1=.9、β2=.999、ε=1e−8，11/16 epoch 降到 .0005/.00025。训练不访问测试集。

~~~text
train images.f32 labels.i32 N C H W K work_dir
infer images.f32 N C H W K
~~~

只支持 MNIST C=1、H=W=28、K=10。输入为**小端 float32 NCHW，[0,1]**，标签为小端 int32 0…9。拒绝长度错误、NaN/Inf 和越界图像；不要传 uint8 或已标准化输入。

每个 epoch 原子替换 work_dir/model.bin；包含格式版本、参数数目和 FNV-1a 校验和，仅保存权重，不恢复 Adam 状态。infer 用 COURSE_MODEL_DIR 加载。成功时 stdout 恰好 N 个整数，每行一个；日志/错误/计时只写 stderr，错误非零退出。

环境变量：CNN_EPOCHS、CNN_BATCH、CNN_LR、CNN_SEED；CNN_BACKEND 可选 v0/lean/specialized/fused，CNN_INFER_BATCH 上限 10000；默认值由 inference_config.h 固定，初始为 v0/512。

## H20 编译和测试

以下 Linux 命令在 /gemini/code/gpu-hw1 执行。环境：Ubuntu 22.04、nvcc 12.6、H20 sm_90、CMake≥3.18、C++17、Python≥3.10。

~~~bash
cd /gemini/code/gpu-hw1
nvidia-smi
nvcc --version
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_CUDA_ARCHITECTURES=90
cmake --build build -j
mkdir -p runs/checks
ctest --test-dir build --output-on-failure > runs/checks/ctest.log 2>&1
cat runs/checks/ctest.log
python3 -m unittest discover -s tests -p 'test_*.py' -v
~~~

nvcc 不在 PATH 时加 -DCMAKE_CUDA_COMPILER=/usr/local/cuda-12.6/bin/nvcc。生成 train、infer、cuda_tests、infer_v0。不使用 --use_fast_math。无 CUDA Toolkit 也能单独跑 Python 测试。

CTest 在 GPU 检查逐层 CPU/GPU 对照、各参数张量有限差分、极端 logits 稳定性、小批次训练下降、模型保存加载和分块一致性。Python 合成 IDX 夹具仅验证工具，不能作为 MNIST 准确率证据。

## 官方数据：在线或离线准备

只用 Python 标准库，校验官方 gzip MD5、IDX magic/形状/数量，输出小端二进制和 SHA256 manifest。转换后约 220 MB，不加入 Git 或提交包。

~~~bash
# 在线
python3 scripts/prepare_mnist.py --raw-dir data/raw --out-dir data
# 已上传官方四个 gzip 时离线转换；不会访问网络
python3 scripts/prepare_mnist.py --offline --raw-dir data/raw --out-dir data
# 如果直接上传 Windows 转换后的数据，不必再次转换
python3 scripts/smoke.py --build-dir build --data-dir data
~~~

smoke 用真实训练集前 64 张训练 10 epochs，检查 loss 下降、N=1/3/33/64、尾批、分块一致、截断输入及损坏模型拒绝；临时模型不覆盖正式 model。

来源：https://storage.googleapis.com/cvdf-datasets/mnist/

| gzip 文件 | MD5 |
|---|---|
| train-images-idx3-ubyte.gz | f68b3c2dcbeaaa9fbdd348bbdeb94873 |
| train-labels-idx1-ubyte.gz | d53e105ee54ea40749a09fcbcd1e9432 |
| t10k-images-idx3-ubyte.gz | 9fb629c4189551a2d022fa330f9573f3 |
| t10k-labels-idx1-ubyte.gz | ec29112dd5afa0611ce80d1b7f02629c |

## 全量训练、推理、准确率、结果图片

~~~bash
mkdir -p model runs/full
CNN_EPOCHS=20 CNN_BATCH=128 CNN_LR=0.001 CNN_SEED=42 \
  ./build/train data/train_images.f32 data/train_labels.i32 60000 1 28 28 10 model \
  2> runs/full/train.stderr.log

COURSE_MODEL_DIR=/gemini/code/gpu-hw1/model \
  ./build/infer data/test_images.f32 10000 1 28 28 10 \
  > runs/full/direct_predictions.txt 2> runs/full/direct_infer.stderr.log
wc -w runs/full/direct_predictions.txt

# Pillow 仅渲染真实结果，不执行网络计算
python3 -m pip install -r requirements.txt
python3 scripts/evaluate.py \
  --infer build/infer --images data/test_images.f32 --labels data/test_labels.i32 \
  --manifest data/manifest.json --model-dir model --n 10000 --batch 512 \
  --warmups 1 --repeats 5 --out-dir runs/full --require-accuracy 0.96 \
  --result-image result.png
~~~

训练记录在 model/training.csv。初始训练配置不保证未经实测便达到 96%。若 loss 不降，先查数据范围与 CTest。evaluate 准确率不足返回 2，保留真实结果；格式或程序错误直接失败。

evaluate 真实运行 infer，严格检查 N 个标签和类别范围、重复加载一致性，核对官方测试 manifest，记录混淆矩阵、模型/数据/可执行文件 SHA256。产物：runs/full/metrics.json、predictions.txt、infer.stderr.log 和可选 result.png。图片是实测指标可视化，不是假终端截图；课程若强制截图须另存真实 H20 终端截图。

计时口径：

* h2d_forward_d2h_ms：CUDA events 覆盖全部 N 张 H2D、前向、argmax、D2H，含主机调度间隙；不含加载、文件读取、预热和 stdout，不是纯 kernel 时间。
* process_ms：整个 infer 子进程墙钟时间，含进程启动、GPU 初始化、加载、内部预热、推理、输出。

infer 内部预热一个真实分块，再完整处理 N，尾批不丢弃。evaluate 另预热一个完整进程，再测五次。整批不要求 N 张放在一个 kernel。最终平台计时口径待核实。可比较 batch=128/256/512/1024/2048/10000，每次全量 10000：

~~~bash
python3 scripts/evaluate.py --manifest data/manifest.json --batch 1024 \
  --out-dir runs/batch1024 --warmups 1 --repeats 10
~~~

正式打包前重新执行 runs/full 评测与图片命令，确保结果和模型对应。

## Windows → SCP → H20（服务器无外网也可）

在 Windows PowerShell 的仓库根目录执行。安装 Python 3.10+ 与 OpenSSH Client，替换用户/地址/端口。沿用已可用的 SSH key/跳板配置，不上传私钥。

~~~powershell
$Remote = "YOUR_USER@YOUR_H20_HOST"
$SshPort = 22
$RemoteRoot = "/gemini/code/gpu-hw1"

# Windows 联网下载并转换，无需 CUDA/NumPy
py -3 scripts/prepare_mnist.py --raw-dir data/raw --out-dir data
# 已手动下载四个 gzip 可用
# py -3 scripts/prepare_mnist.py --offline --raw-dir data/raw --out-dir data

# 仅源码传输包，不是最终提交包
py -3 scripts/pack.py --source-only --output output/gpu-hw1-source.zip
ssh -p $SshPort $Remote "mkdir -p $RemoteRoot"
scp -P $SshPort .\output\gpu-hw1-source.zip "$($Remote):$RemoteRoot/"
ssh -p $SshPort $Remote "cd $RemoteRoot && python3 -m zipfile -e gpu-hw1-source.zip . && mkdir -p data"

# A：上传转换后的五个文件，H20 不需要网络
scp -P $SshPort .\data\train_images.f32 .\data\train_labels.i32 .\data\test_images.f32 .\data\test_labels.i32 .\data\manifest.json "$($Remote):$RemoteRoot/data/"

# B：也可只上传 gzip（约12MB），H20离线转换
# ssh -p $SshPort $Remote "mkdir -p $RemoteRoot/data/raw"
# scp -P $SshPort .\data\raw\*.gz "$($Remote):$RemoteRoot/data/raw/"
# ssh -p $SshPort $Remote "cd $RemoteRoot && python3 scripts/prepare_mnist.py --offline"

ssh -p $SshPort $Remote
~~~

登录后运行前面的 Linux 构建、CTest、smoke、训练及评测命令。

若 H20 无法安装 Pillow，可在 Windows 下载 Linux wheel 上传。先核实 H20 Python 版本；以下为 CPython 3.10：

~~~powershell
py -3 -m pip download --only-binary=:all: --platform manylinux2014_x86_64 --python-version 310 --implementation cp --abi cp310 --dest wheels "Pillow>=10.1,<12"
scp -P $SshPort -r .\wheels "$($Remote):$RemoteRoot/"
~~~

~~~bash
python3 -m pip install --no-index --find-links wheels -r requirements.txt
~~~

或 H20 评测省略 --result-image，下载真实 metrics.json 到 Windows 渲染后上传，无需 Windows CUDA：

~~~powershell
py -3 -m pip install -r requirements.txt
scp -P $SshPort "$($Remote):$RemoteRoot/runs/full/metrics.json" .\metrics.json
py -3 -c "import sys,json,pathlib; sys.path.insert(0,'scripts'); from evaluate import render_result; render_result(json.load(open('metrics.json')),pathlib.Path('result.png'))"
scp -P $SshPort .\result.png "$($Remote):$RemoteRoot/"
~~~

## 最终验收和打包

请使用 [FINAL_VALIDATION.md](FINAL_VALIDATION.md) 的完整流程，先备份，之后：

~~~bash
cd /gemini/code/gpu-hw1
python3 scripts/finalize.py --repeats 5 --confirm-repeats 10
python3 scripts/pack.py --output output/gpu-hw1-submission-final.zip
~~~

最终打包需要 runs/final 的真实验收指标和 result_final.png，旧 runs/full 或一张截图不能替代本轮验收。原始 result.png、runs/full、model/model.bin 保持不变。原图不会进入 ZIP 根目录；result_final.png 在包内改名为 result.png，evaluation.json 保持不变。包内报告为 report，同时保留 REPORT.md 与全部实验记录。Python 依赖只用于提交前离线评测/打包。

## 后续优化和待核实事项

先达到实测准确率门槛，固定模型/计时口径，再用 Nsight 定位。方向：自写 shared-memory/tiled Conv/FC、Conv+ReLU+Pool 融合、CUDA Graph、复用分配/pinned staging，最后考虑自写 Tensor Core/混合精度并重验准确率。禁止被禁库与测试预测缓存。

需核实完整课程说明：输入范围、固定 MNIST 形状限制、训练时间预算、权重交付目录及是否允许提交权重、计时是否含 I/O/加载、result.png 是否必须是截图、报告格式与压缩包命名。当前按用户给出的接口实现。


## ChatGPT ↔ Codex 协作通信

研究交接使用 GitHub 异步邮箱：[通信协议](codex_work/coordination/README.md)。Codex 将报告提交到 [inbox](codex_work/coordination/CODEX_LATEST.md) 指向的位置，ChatGPT 将审查提交到 [outbox](codex_work/coordination/CHATGPT_LATEST.md) 指向的位置。每条消息保留独立文件；本机制不自动轮询，也不替代用户审批。


## 多 Agent 协作工作手册

跨领域任务（课程作业、研究、文档、数据分析和工程开发）的通用工作结构见 [AGENT_COLLABORATION_PLAYBOOK.md](AGENT_COLLABORATION_PLAYBOOK.md)。GPU 项目专属开发和实验约束见 [AGENTS.md](AGENTS.md)。

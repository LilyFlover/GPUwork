# GPUwork — From-Scratch CUDA C++ MNIST CNN & GPU Architecture Coursework

《GPU 架构与编程》课程作业与学习归档仓库，包含两部分内容：

1. **CUDA C++ MNIST CNN（从零手写实现）**：仅链接 **CUDA Runtime**（不调用 cuDNN / cuBLAS / cuFFT，不使用任何深度学习框架），实现完整的训练、推理、数值/梯度测试及 NVIDIA H20 性能评测流水线。
2. **课程复习知识库与多 Agent 协作归档**（`codex_work/`）：《GPU 架构与编程》期末复习离线知识库（`codex_work/course_exam_2026/`）与项目工程协作记录。

---

## 实测结果速览（NVIDIA H20，N = 10000）

以下数据来自 [REPORT.md](REPORT.md) 记录的 Phase 1 三方交错审计队列（官方 MNIST 测试集 `N = 10000`、`batch = 512`、每个后端 `n = 12` 轮正式测量，已通过 167 条清单与 SHA-256 一致性校验）：

- **测试集准确率**：`v0`、`specialized`、`fused` 三种后端预测结果完全一致，均为 **98.94%**（9894 / 10000）。
- **性能对比（单位：ms）**：

| 后端 | GPU 路径中位耗时 (`h2d_forward_d2h_ms`) | 进程墙钟中位耗时 (`process_ms`) | 说明 |
|---|---:|---:|---|
| `v0`（默认） | 83.28 ms | 1818.23 ms | 基线实现，性能稳定 |
| `specialized` | 29.11 ms | 1611.63 ms | 特化推理后端 |
| `fused` | 2.11 ms | 1609.12 ms | 存在快/慢双状态波动（Q3 = 26.88 ms），根因尚未定论 |

> **说明**：由于 `fused` 的双状态波动尚未完成根因诊断，当前仓库默认推理配置仍保持 **`v0 / batch = 512`**（见 `inference_config.h`）。GitHub Actions CI（[.github/workflows/check.yml](.github/workflows/check.yml)）在无 GPU 环境下验证 CUDA 12.6 编译与 CPU 工具单元测试；H20 数值与性能证据以 [REPORT.md](REPORT.md) 及相关归档为准。

---

## 模型结构与实现细节

- **总参数量**：20,522 个参数；前向传播、反向传播与 Adam 优化器全部为自写 CUDA kernel。
- **网络结构**：

| 层 | 单张输出形状 |
|---|---|
| 输入标准化 `(x - 0.1307) / 0.3081` | `1 × 28 × 28` |
| Valid Conv `5×5`，`1 → 8` + ReLU | `8 × 24 × 24` |
| MaxPool `2×2`（stride 2） | `8 × 12 × 12` |
| Valid Conv `5×5`，`8 → 16` + ReLU | `16 × 8 × 8` |
| MaxPool `2×2`（stride 2） | `16 × 4 × 4` |
| FC `256 → 64` + ReLU | `64` |
| FC `64 → 10`；argmax / softmax 交叉熵 | `10` |

- **训练与持久化**：默认采用 He 初始化、`seed = 42`、每轮洗牌、20 epochs、`batch = 128`、初始学习率 `0.001`（Adam `β1 = 0.9, β2 = 0.999, ε = 1e-8`，第 11 / 16 epoch 分别衰减至 `0.0005` / `0.00025`）。每个 epoch 原子替换 `work_dir/model.bin`（含格式版本、参数量与 FNV-1a 校验和）。

---

## 命令行接口与环境变量

- **训练**：`./build/train images.f32 labels.i32 N C H W K work_dir`
- **推理**：`./build/infer images.f32 N C H W K`（通过环境变量 `COURSE_MODEL_DIR` 指定模型目录）
- **输入 / 输出规范**：仅支持 MNIST（`C = 1, H = W = 28, K = 10`）；输入须为小端 `float32` 连续 NCHW `[0, 1]`，标签为小端 `int32`（`0..9`），拒绝 NaN/Inf、越界值或错误长度。推理成功时 `stdout` 输出恰好 `N` 行类别整数，日志与计时输出至 `stderr`。

| 环境变量 | 用途 | 默认值 |
|---|---|---|
| `COURSE_MODEL_DIR` | `infer` 加载 `model.bin` 的目录 | — |
| `CNN_EPOCHS` / `CNN_BATCH` / `CNN_LR` / `CNN_SEED` | 覆盖训练超参 | `20` / `128` / `0.001` / `42` |
| `CNN_BACKEND` | 推理后端选择（`v0` / `lean` / `specialized` / `fused`） | `v0`（由 `inference_config.h` 固定） |
| `CNN_INFER_BATCH` | 推理批大小（上限 `10000`） | `512` |

---

## 快速开始

### 1. 环境要求与编译

- Linux（已验证 Ubuntu 22.04）、CUDA Toolkit 12.6+、CMake ≥ 3.18、C++17、Python ≥ 3.10（`train`/`infer` 运行本身不依赖 Python，Python 仅用于数据准备、离线评测、渲染与打包）。

```bash
# 按本机 GPU 架构调整 CMAKE_CUDA_ARCHITECTURES（H20 为 90；若 nvcc 不在 PATH 可追加 -DCMAKE_CUDA_COMPILER）
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_CUDA_ARCHITECTURES=90
cmake --build build -j
```

### 2. 运行单元测试

```bash
# GPU 数值对照、有限差分梯度、稳定性与模型读写测试（需 CUDA GPU）
ctest --test-dir build --output-on-failure

# Python 工具脚本单元测试（无 GPU 也可运行）
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

### 3. 准备数据、训练与评测

```bash
# 下载并校验官方 MNIST 数据集（已手动下载 gzip 时可加 --offline）
python3 scripts/prepare_mnist.py --raw-dir data/raw --out-dir data

# 训练与直接推理
CNN_EPOCHS=20 CNN_BATCH=128 CNN_LR=0.001 CNN_SEED=42 \
  ./build/train data/train_images.f32 data/train_labels.i32 60000 1 28 28 10 model

COURSE_MODEL_DIR=./model \
  ./build/infer data/test_images.f32 10000 1 28 28 10 > predictions.txt

# 评测与打包（需安装 requirements.txt 中的 Pillow 用于渲染结果图）
python3 -m pip install -r requirements.txt
python3 scripts/evaluate.py \
  --infer build/infer --images data/test_images.f32 --labels data/test_labels.i32 \
  --manifest data/manifest.json --model-dir model --n 10000 --batch 512 \
  --warmups 1 --repeats 5 --out-dir runs/full --require-accuracy 0.96 \
  --result-image result.png

# 最终验收与打包
python3 scripts/finalize.py --repeats 5 --confirm-repeats 10
python3 scripts/pack.py --output output/gpu-hw1-submission-final.zip
```

> **计时口径说明**：`h2d_forward_d2h_ms` 为 CUDA events 测得的完整 `N` 张图片 H2D + 前向 + argmax + D2H 耗时（不含权重加载与文件 I/O）；`process_ms` 为 `infer` 子进程完整墙钟时间。课程统一接口定义见 [COURSE_REQUIREMENTS.md](COURSE_REQUIREMENTS.md)，最终验收流程见 [FINAL_VALIDATION.md](FINAL_VALIDATION.md)。

---

## 目录结构

| 路径 | 说明 |
|---|---|
| `main.cu` / `optimized_infer.cuh` / `inference_config.h` | 当前主实现、优化推理后端与默认配置 |
| `v0/main.cu` | 基线实现参考版本 |
| `CMakeLists.txt` | CMake 构建配置（生成 `train`、`infer`、`cuda_tests`、`infer_v0`） |
| `scripts/` | 数据准备（`prepare_mnist.py`）、评测（`evaluate.py`）、验收（`finalize.py`）、打包（`pack.py`）、冒烟（`smoke.py`）等工具脚本 |
| `tests/` | CUDA 检查头文件（`cuda_checks.h`）、云端验证文档与 Python 工具测试 |
| `REPORT.md` / `COURSE_REQUIREMENTS.md` / `FINAL_VALIDATION.md` | 实验报告、课程统一接口摘录与最终验收说明 |
| `evaluation.json` / `requirements.txt` | 评测元配置与离线制图依赖 |
| `codex_work/course_exam_2026/` | 《GPU 架构与编程》课程复习离线知识库与笔记（独立工作流，不影响 CUDA 代码） |
| `codex_work/PROJECT_STATUS.md` | 共享项目状态与实验交接总览 |
| `AGENTS.md` / `AGENT_COLLABORATION_PLAYBOOK.md` | 仓库级工程约束与多 Agent 协作手册 |

---

## 协作文档与归档声明

- 多 Agent 异步协作记录与规则见 [AGENTS.md](AGENTS.md)、[AGENT_COLLABORATION_PLAYBOOK.md](AGENT_COLLABORATION_PLAYBOOK.md)、[codex_work/PROJECT_STATUS.md](codex_work/PROJECT_STATUS.md) 与 [codex_work/coordination/README.md](codex_work/coordination/README.md)。
- **课程归档声明**：本仓库仅包含作者自写 CUDA/Python 代码、实测日志及个人整理的复习笔记与资料索引，不包含任何受版权保护的原始课程讲义 PDF、个人服务器地址或认证凭据。
# 最后一轮 H20 验证与安全提交

V0 用户报告：10000 张、9894 正确、98.94%，H2D+Forward+D2H 中位 82.769 ms，Process 中位 1804.615 ms。这些是已有成绩，不是本轮新测量。云仓库缺少真实 model/model.bin、result.png、runs/full/metrics.json，且没有 GPU/H20 连接；本轮新准确率和速度必须在学校 H20 生成。

## 1. 先备份，再更新代码

V0 源码完整保留为 Git 标签 v0-before-infer-optimization-20261104；v0/main.cu 是原始源码，CMake 可生成独立 infer_v0。原始模型/图片必须在实际存放它们的 H20 上备份，不能用云端的缺失记录替代。

**先只传输备份脚本，不要先覆盖旧目录。** Windows PowerShell（替换 SSH 信息）：

```powershell
$Remote = "YOUR_USER@YOUR_H20_HOST"
$SshPort = 22
scp -P $SshPort .\scripts\preserve_v0.py "$($Remote):/tmp/gpu-hw1-preserve-v0.py"
ssh -p $SshPort $Remote "python3 /tmp/gpu-hw1-preserve-v0.py --root /gemini/code/gpu-hw1"
```

严格备份要求 model/model.bin、result.png、runs/full/metrics.json 实际存在。备份保存在 baselines/v0，包含源码、模型、原始图片、完整原始评测目录，以及可用的旧 build/infer。生成 backup.json 哈希清单；已有备份不覆盖，损坏或原始模型变化会拒绝。若真实原始指标位于其他目录，先核实该目录，再将真实文件复制到约定路径；不要手工编造 metrics。

备份完成后才更新源码。可在 H20 用 git pull；无外网时，在 Windows 生成并上传源码包：

```powershell
py -3 scripts/pack.py --source-only --output output/gpu-hw1-source-final.zip
scp -P $SshPort .\output\gpu-hw1-source-final.zip "$($Remote):/gemini/code/gpu-hw1/"
ssh -p $SshPort $Remote "cd /gemini/code/gpu-hw1 && python3 -m zipfile -e gpu-hw1-source-final.zip ."
```

源码传输包不包含模型、数据或原始图片，更新不会覆盖这些文件。

## 2. 一条命令执行最后验收（不重新训练）

在 H20：

```bash
cd /gemini/code/gpu-hw1
nvidia-smi
nvcc --version
python3 -m pip install -r requirements.txt
python3 scripts/finalize.py --repeats 5 --confirm-repeats 10
```

Pillow 仅用于图片，若服务器离线，按照 README 下载 Linux wheel 后离线安装。CUDA 程序不依赖它。此工作流不调用 train，也不改训练权重；CTest 的小随机张量训练检查只在临时目录使用临时模型。

工作流依次进行：

1. 验证 V0 备份，记录原模型/原图/原始 JSON 哈希。
2. CMake 构建 train、infer、infer_v0、cuda_tests，并运行 CTest。失败立即停止。
3. 在 H20 完整评测被冻结的 infer_v0、batch=512。
4. 按 v0 → lean → specialized → fused，扫描 256/512/1024/2048。每次都真实推理完整 10000 张，保存独立指标、预测、stderr。
5. **只按时间排序**，不按测试准确率排名，不调模型/权重；候选的全部预测必须与 V0 相同且准确率≥96%。失败或预测变化的候选被拒绝。
6. 用新的一组 V0 与候选确认测量核实收益；至少快 1% 才采用，否则保留 v0/512。1% 是防微小抖动的最低门槛，仍保留全部重复时间供审阅。
7. 把已验证配置写入 inference_config.h，重新构建并再次 CTest；清除环境覆盖后评测编译时默认配置。该文件会进入提交包，教师重新构建后仍使用同一配置。
8. 最终再无收益则重建回 v0/512 并复测。验收前检查模型、原图、原始 JSON 未改变。
9. 全部通过后才生成 result_final.png 与 runs/final。未通过时不生成有效最终图；保留全部失败日志，并恢复之前的默认配置。

如任一前置条件缺失或非 H20，程序会拒绝完成最终验收，不会伪造结果。每轮实验保存在独立 runs/optimization-*；原始 runs/full 不覆盖。已有 result_final.png 或 runs/final 时拒绝覆盖，请先另存该轮成果再开始新一轮。

## 3. 候选实现与时间定义

| 后端 | 改动 | 本轮 H20 收益 |
|---|---|---|
| v0 | 保留原网络 kernel；同样使用固定 512 张内部预热 | 待测 |
| lean | 只分配前向权重/激活，不构造 Adam/反向状态；pinned staging、同一 stream 异步 H2D/D2H、整批末同步；推理不写池化 argmax | 待测 |
| specialized | 在 lean 基础上使用编译期固定卷积尺寸、循环展开、16×16 shared-memory FC | 待测 |
| fused | shared-memory 输入/滤波器复用，Conv+ReLU+Pool 融合；首层同时做原标准化；继续使用 tiled FC | 待测 |

所有候选仍为 FP32，权重格式和计算的 CNN 完全相同，不用 cuDNN/cuBLAS/cuFFT，不读取测试标签。默认配置保持 v0/512，云端不会仅凭编译就启用未验证优化。

GPU 测试补充 N=1/3/17/129，包含零图、全一图、随机图和非整 tile，逐层对比池化结果、logits、预测；同时保留原有 CPU 参考、梯度、保存加载和小随机训练检查。

**最终 Test Time 定义**：CUDA events 从全部 N 的第一笔 H2D 前到最后一笔 D2H 后，包含所有前向/argmax kernel 和主机调度间隙；每次重复均完整处理 10000 张。它排除文件读取、CUDA 初始化、模型加载、分配、CPU→pinned staging、预热和 stdout。不是纯 kernel 时间，也不是进程墙钟。新路径统一预热 min(N,512) 张，与 batch 无关；冻结 V0/512 原版也预热 512 张。

metrics.json 完整记录 test_time、teacher_specified=false、重复时间数组、Process Time、GPU、配置、完整哈希、混淆矩阵和预测。Process Time 含上述所有开销，保留供审阅，不放到最终图中。

## 4. 最终图片与打包

```bash
cat runs/final/acceptance.json
cat runs/final/metrics.json
python3 scripts/pack.py --output output/gpu-hw1-submission-final.zip
python3 -m zipfile -l output/gpu-hw1-submission-final.zip
```

result_final.png 为 1000×260 PNG，画面严格只有两行：

```text
Test Accuracy: xxx%
Test Time: xxx ms
```

图片仅从成功的完整官方测试生成；以 measurement_id、PNG 元数据和图片 SHA256 绑定指标。打包前验证图片尺寸/4MB限制、模型/源码/配置/预测/图片哈希，以及 CTest/输出一致性验收记录。

**磁盘上的 result.png 不变。** 打包时把 result_final.png 映射为 ZIP 根目录 result.png；evaluation.json 保持教师固定内容。ZIP 根目录有 CMakeLists.txt、main.cu、必要头文件、report（包含真实最终结果）、REPORT.md、result.png。模型、最终完整 JSON、预测及每轮实验记录随包保留；不含数据集、build、Dockerfile、符号链接或基线目录，满足体积限制。

学校 H20 上最终文件位置：result_final.png、runs/final/metrics.json、runs/final/acceptance.json、output/gpu-hw1-submission-final.zip。是否达到 20 ms 以 acceptance.json 的 under_20_ms 和实际 Test Time 为准；未实测不作承诺。

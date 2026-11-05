# Phase 1 Dense+Argmax：独立候选，尚未在 H20 测速

核心设计见 DESIGN.md；实际本轮验证状态见 VALIDATION.md。原项目已提交，本目录是后续研究，不是新的最终提交包。

默认研究条件：同一模型/官方 10000 张、fused、batch1024、内部 warmup512、FP32。参考 5 kernels/batch，候选 4 kernels/batch；不改 Graph、stream 或其它层。根目录仍是原默认 v0/512，不会被本目录的 CMake 或脚本更改。

## 1. 只传本目录到 H20

Windows/云端项目根目录：

```bash
python3 codex_work/phase1_dense_argmax/export.py
```

生成 codex_work/phase1_dense_argmax/output/phase1-dense-argmax-source.zip（若已有文件，换新输出名）。不含模型、数据、编译目录、原结果。包内只有本独立目录；包含冻结参考、源码、SOURCE_SHA256SUMS、FILE_MAP.json 和可添加应用的 changes.patch。不要覆盖根目录源码或旧 build-final。

Windows PowerShell：

```powershell
$Remote = "YOUR_USER@YOUR_H20_HOST"
$SshPort = 22
$Bundle = ".\codex_work\phase1_dense_argmax\output\phase1-dense-argmax-source.zip"
scp -P $SshPort $Bundle "$($Remote):/tmp/phase1-dense-argmax-source.zip"
ssh -p $SshPort $Remote "cd /gemini/code/gpu-hw1 && python3 -m zipfile -e /tmp/phase1-dense-argmax-source.zip ."
```

也可 Git 获取本目录，但不需要重新解压整个项目。原模型和测试集继续使用学校目录，不重新下载或转换。Windows 自动 CRLF 转换若使冻结文件哈希改变，export 会拒绝；使用 GitHub 原 ZIP 或保持原换行的 checkout，不修改 pins 来掩盖差异。

## 2. H20 独立编译和 CTest

```bash
cd /gemini/code/gpu-hw1
ROOT="$PWD"
EXP="$ROOT/codex_work/phase1_dense_argmax"
cmake -S "$EXP" -B "$EXP/build" -DCMAKE_BUILD_TYPE=Release -DCMAKE_CUDA_ARCHITECTURES=90
cmake --build "$EXP/build" -j2
ctest --test-dir "$EXP/build" --output-on-failure
"$EXP/build/phase1_cuda_tests" "$ROOT/model"
```

生成 infer_reference、infer_dense_argmax、phase1_cuda_tests、baseline_cuda_tests。编译含 ptxas -v，真实寄存器/shared/spill 信息在构建日志中；没有根据它推测实际 occupancy。

可选内存检查，不使用 Performance Counter，不重复调用已知不可用的 Nsight 工具：

```bash
if command -v compute-sanitizer >/dev/null; then
  compute-sanitizer --tool memcheck "$EXP/build/phase1_cuda_tests" "$ROOT/model"
  compute-sanitizer --tool racecheck "$EXP/build/phase1_cuda_tests" "$ROOT/model"
fi
```

若 sanitizer 因环境限制失败，保留真实错误，不以“已通过”替代。

## 3. 完整 10000 张正确性检查

```bash
python3 "$EXP/run_experiment.py" verify --root "$ROOT"
```

驱动会先校验 SOURCE_BASELINE 中模型、测试图像、标签、manifest 和原根源码哈希，再独立构建/CTest、传入真实模型测试，并分别真实运行参考与候选。验证每次输出恰好10000类、9894正确和预测哈希相同。若原 build-final/infer 仍存在，会按原 c07d... 身份核对后执行一次，只读使用，不重建覆盖；原二进制有意未带到新环境时，可使用冻结源码参考而不假称已执行原二进制。

每次校验写入本目录 runs/ 下的独立时间戳目录。新程序 stdout 保持 N 个整数，日志写 stderr。直接调用示例：

```bash
COURSE_MODEL_DIR="$ROOT/model" CNN_BACKEND=fused CNN_INFER_BATCH=1024 \
  "$EXP/build/infer_dense_argmax" "$ROOT/data/test_images.f32" 10000 1 28 28 10 \
  > /tmp/phase1-predictions.txt 2> /tmp/phase1-infer.stderr.log
```

## 4. 101 次 A/B 可靠性实验

```bash
python3 "$EXP/run_experiment.py" benchmark --root "$ROOT" --repeats 101 --warmups 3
```

benchmark 模式也会重新完成正确性检查，不依赖过期的 verify 标记。参考与候选各101个新进程，AB/BA交错，GPU/Process 时间全部保留，异常或失败不会静默删除。启动总耗时可能数分钟：1.6ms 是 GPU 区间，不是整个 infer 进程。驱动逐次打印进度。

若只想做小规模 smoke，可把 repeats 设为5，但结果明确为 screening，不能当101次可靠性结论。

每轮输出包含：

- protocol.json：N、计时定义、预热、环境开关白名单、源码/输入哈希。
- 每次调用的 stdout.txt（实际预测）、stderr.log、process.json。
- records.jsonl：包括正确性、预热、正式测量及失败记录。
- summary.json：完成时的全部原始时间数组、均值/分位数/慢模式数量/Process时间和参考对照。
- STATUS.json：running/complete/failed/interrupted；未完成轮次没有性能结论。

summary 的 promising 只表示值得复测，不会合并、改默认后端或更新 result_final.png。请把整个本轮 runs 子目录重新打包回传，不能只拿最快样本。

## 5. CPU 检查与路径对应

```bash
python3 -m unittest discover -s codex_work/phase1_dense_argmax -p 'test_phase1.py' -v
```

上述 tests 使用明确标记的合成统计夹具和一个真实无 GPU 的 Python 子进程，不能视为 CUDA 功能或性能证据。

FILE_MAP.json 中路径均是 codex_work/phase1_dense_argmax/…；ZIP 解压到项目根目录即可。changes.patch 是新增本独立目录的 additive patch，也可在尚无该目录的项目根目录 git apply --check / git apply 使用；不要对已经解压同目录的工作区重复套补丁。

学校应保持不变的模型 SHA256：91d6e6b88f1c7140bcfe97ca86316d9b4920e73361b82d6712227b6ce7d22fd9；预期预测 SHA256：24a4787563c3b9898ee813f135702a688b61216eb67d7960a4bdc92e15363688。它们仅用于独立验证，网络仍实际执行，不从哈希/标签生成预测。

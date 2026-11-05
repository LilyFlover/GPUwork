# Phase 1：独立 Dense + Argmax Fusion

用户于 2026-11-05 确认 Phase A 设计后实现。仅这个目录新增实现，根目录源码/默认配置/模型/数据/结果图均不修改。本阶段不包含 Graph、双缓冲、warmup/batch 搜索或模型训练。

## 固定对照

- source 来自交接包已核验的 main.cu、optimized_infer.cuh、inference_config.h 和原 CUDA 测试头，原样放在 baseline/。SOURCE_BASELINE.json 固定字节哈希。
- infer_reference 和 infer_dense_argmax 使用同一个新入口、分配、pinned staging、单 nonblocking stream、预热和计时循环，仅默认 variant 不同；两者都固定 fused 前缀。
- 两个 variant 共用同一段 host/GPU 前缀：冻结的两层 fused_conv_pool 和同一 tiled_dense<256,64,true>。reference 保留原 FC2/argmax，candidate 仅换成融合 head。测试额外直接调用冻结 InferenceNet.forward(...,"fused",...)，核验独立 reference 与原版完全一致。
- 仍分配旧 logits buffer，不同时合并“减少分配”实验；candidate 正式路径不读写 logits。
- 每次正式调用完整 N=10000，batch=1024，9×1024+784；内部预热固定 512 张。每次重复新建 infer 进程，保持与原可靠性协议可比较。
- CNN_BACKEND 非 fused 会拒绝；实验驱动清除 PHASE1_VARIANT 外部覆盖并核对实际 stderr 元数据。父进程只核验输出，绝不替网络生成预测。

## kernel

256 threads/CTA，16 lanes/sample，一 warp 两个样本；lane0..9 按 bias、k=0..63 原顺序累加该类别 FP32 dot。lane10..15 是 -inf/INT_MAX。10×64 权重协作装入 shared[10][65]，padding 防止按类别读同一 k 时 stride=64 的 bank 冲突。

所有线程参与一次 shared barrier 和 width=16 的四轮 shuffle，包括尾 CTA 无效样本，避免提前 return 导致未定义的同步行为。归约比较(value, class)，并列取较小 class；lane0 仅在有效 sample 下写预测。STORE_LOGITS=true 只供测试，正常模板不写全局 logits。

本阶段针对已冻结的有限 FP32 模型和 [0,1] MNIST 输入。未添加 fast-math、FP16、跨 k 并行求和或其它改变 FP32 加法结合顺序的操作。测试覆盖精确并列和相邻 float 近似并列。

全量从 50 次 kernel launch 降为 40 次；H2D/D2H 仍分别 10 次，逻辑上省去全量约 0.8 MB logits 读写。不能把 launch 数减少 20% 当成时延减少 20%，也不能预设能降低 26 ms 慢峰。H20 收益和 occupancy 均须实际验证。

## 正确性与保护

1. 冻结原 CTest 与独立新测试并列执行。原随机训练测试只用临时模型，不训练或写入 model/model.bin。
2. 新 head 测试：N=1/2/3/15/16/17/31/32/129/784/1024/1031，随机、全并列、类3/9并列、相邻float、最大类别9，检查 logits、预测、保护区和不存 logits 的正式模板。
3. 新整网对照 N=1/3/17/129/784/1024，并用 273 张 / batch128 检查异步复用与尾批。可另传只读的真实 model 运行。
4. H20 驱动对所有 10000 张输出严格校验：类别数/范围、9894 正确、预测 SHA256 与交接一致。每次 benchmark 调用都实际计算，任何错误立即失败并留日志，不删除或跳过慢样本。
5. 驱动前后核对模型、数据、manifest、原源码/默认配置、原结果图，以及既有 runs/snapshots/baselines 文件哈希。不会修改原参数或合并候选。

## 统计协议

固定 A=reference、B=dense_argmax。每对次序交替 AB/BA，各 101 次正式测量，之前各 3 次外部新进程预热，内部均为512。先正确性再计入性能。可选验证原 c07d... 二进制；若存在但哈希不符则停止，请人工核实，不重建覆盖它。

每次保存原 stdout、stderr、Process Time 和解析记录，records.jsonl 按真实顺序追加。summary 报告全样本 min/median/mean/P90/P95/max、≤2/>5/>20 ms 计数、Process median/mean 和每对差值。分位数是 nearest rank。未满101次只给 screening 标记；中位改善但尾部、均值或最大值恶化不会给整体成功结论；即便有希望也需第二时间窗口复测，automatic_merge 始终为 false。

GPU 时间仍为同一 stream 上全部 H2D→Forward/Argmax→D2H 的 begin/end event，包含提交间隙。分配、staging、I/O、启动、加载、预热、stdout 不在 GPU 时间内，仍在 Process Time 内。父进程验证/写日志不计入子进程 Process Time。不加分段 event 或 CPU enqueue 计时，以免混入第二个实验因素。

Ctrl+C/SIGTERM/超时会终止本驱动新建的子进程组、保存已有原始输出并标记 incomplete；没有 summary 成绩或自动采用行为，不存在根配置回滚需求。

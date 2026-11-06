# Fused Diagnostic Runtime v2.1 — implementation awaiting review

**本轮仅交付源码。没有执行 configure、编译器预检、构建、Python 导入/语法检查、测试、infer、H20 访问或实验。以下所有命令均为未来单独审批后的操作说明，不是执行记录。** 不运行根目录 finalize.py / pack.py，不修改默认 v0/512，不以诊断替代最终评测。

控制规范：[v2.1 DESIGN](https://github.com/LilyFlover/GPUwork/blob/0b042d12af74dad338d1a577e0d46908f0db4c1a/codex_work/fused_diagnostics_v2_1_20261106/DESIGN_V2_1.md)，[派工书](https://github.com/LilyFlover/GPUwork/blob/4f0cd951a8e8782556ad29790c61843a1d6b6a1e/codex_work/coordination/outbox/2026-11-06-fused-diagnostic-runtime-implementation.md)。基线为 `94a604bd387207f9659aa915770a234b0def6510`。

## 实现结构

| 文件 | 用途 |
|---|---|
| frozen/ | 四份基线逐字节副本、SHA256；不编辑，CMake 副本不执行 |
| infer_diagnostic.cu | 两目标共用入口、原分配/预热/输出流程、计时和设备元数据 |
| diagnostic_forward.cuh | 原五个 host kernel launch，附阶段事件钩子；无新 device kernel |
| CMakeLists.txt | 独立、新的 Release/sm_90 构建配置 |
| protocol.py | 固定顺序、源码/文件哈希、环境及构建证据检查 |
| capture_build_manifest.py | 未来读取已构建目录及预检证据，生成新 manifest；不调用编译器或 infer |
| run_diagnostic.py | 单阶段、fresh process、无重试、保留半对、配对统计 |
| *.schema.json | 分别对应真实输出的顶层 schema；见下文映射，stdlib 驱动仍执行 fail-closed 语义检查 |
| *.example.json | 工具链、构建、批准模板；未取得字段为 null，不能直接运行 |
| tests/test_driver.py | 合成 CPU mock 测试源码，本轮未执行 |

运行时 TU 使用宏把 frozen/main.cu 原 main 重命名后包含它，复用原 kernels、读取模型、图像检查、内存类及网络布局。重命名入口不调用。frozen 文件同时是实际源码依赖；其训练代码在 TU 中但诊断不会调用训练。没有复制模型、数据、历史记录到本目录。

A=`infer_host_timed`（GPU_STAGE_EVENTS=0）；B=`infer_stage_timed`（=1）。两者 APP_INFER=1，同一个 TU，同一 FP32 kernel 算术和五次启动。backend 固定 fused、batch512、N10000、19×512+272；一条 nonblocking stream、pinned 输入/输出。每个进程先内部512张 H2D+5 kernel 预热，无 D2H，随后原 stream synchronize。没有 Graph、多流、融合优化、fast-math 或第三方库。

B 在内部预热之前创建160个 cudaEventDefault 事件；正式每批8边界，140 intervals。A 编译掉所有阶段事件 API。总事件仍在预热同步后用 cudaEventCreate 创建；末端 event synchronize 后再读 total/stage elapsed。新增 RAII 对诊断事件部分构造失败及销毁做错误检查；原分配类析构保持原样。异常时 stderr 输出不带 argv/环境/路径的错误类别，非零退出；驱动保留原始日志。

## 计时和身份

- `full_path_ms`：原总 CUDA events 包围完整10000张 H2D→每批五 kernels→D2H，包括 B 插桩。`h2d_forward_d2h_ms` 是相等别名，不校正/相减。
- `enqueue_ms`：总 begin record 返回后 t0，全部提交和 end record 返回后 t1，取 t1−t0。
- `completion_wait_ms`：end event synchronize 紧前 w0/紧后 w1。两版同样四次 steady_clock。
- `process_ms`：父进程 perf_counter 在 Popen 紧前至 communicate 返回；包含启动、初始化、加载、内部预热、推理、输出和退出。输出校验/日志持久化在此区间之外。超时/中断条目另包含终止/回收时间，不能作为有效测量。
- `timeline_residual_ms`：total−140 intervals 之和，保留符号；不是 CPU 时间。enqueue 也不是纯 CPU 使用时间，stage interval 不是纯 kernel 执行时间。

实际 infer 在所有 elapsed 读取后查询当前 logical ordinal、可见设备数、该设备 properties、CUDA runtime/API driver 版本。UUID 从当前 properties.uuid 取得（全零则 unavailable）；PCI 单独 query。均记录 value/status/return_code，未知不补填。API driver 版本不是 NVIDIA package release；后者 null/not_queried。不调用 nvidia-smi、NVML、Driver API 库或设置设备调度 flags。

CUDA 环境仅记录 allowlist 的 unset/set_empty/set。cache/MPS 路径只记录状态，不记内容。非标准值拒绝且不回显；不转储整个环境。驱动继承环境，只设 COURSE_MODEL_DIR、CNN_BACKEND=fused、CNN_INFER_BATCH=512；不静默清除变量。CUDA_LAUNCH_BLOCKING=1 在子进程前拒绝。整阶段设备/runtime/环境必须一致；UUID/PCI 缺失政策须事先显式批准。

Python 最低版本为 **3.9**。驱动在导入项目 helper、解析参数、preflight 和创建 run 目录前检查版本，低版本 fail closed；本轮没有运行该检查或任何 Python 项目代码。capture 同样要求操作员预先选择 Python >=3.9，不能把模板/源码交付当作解释器兼容性验证。

## 未来构建门（当前禁止执行）

先代码审查，再取得工具链预检/configure/build 的单独批准。只用新暂存源码目录，不覆盖 `/gemini/code/gpu-hw1`。工具链路径和版本目前均未知。确认官方支持的 host compiler；CMake ≥3.22.1、NVIDIA nvcc 12.6.x、compute_90 与 sm_90 全部可用，任何不符停止，不擅自换架构或 toolkit。

以下 shell 环境变量必须由负责人填成实际已批准路径/新 ID；不是当前已知设备配置：

```bash
# FUTURE ONLY: cd 到新解压的独立源码目录，绝不覆盖原项目
: "${NVCC_PATH:?approved absolute nvcc path required}"
: "${HOST_CXX_PATH:?approved absolute supported host compiler path required}"
: "${BUILD_ID:?new unique build id required}"
DIAG="$PWD/diagnostics/fused_slow_state_v2_1"
BUILD="$DIAG/build-$BUILD_ID"
# 强制门：目录或悬空 symlink 已存在均停止，不允许继续或复用 cache。
if test -e "$BUILD" || test -L "$BUILD"; then
  echo 'STOP: fresh build directory required' >&2
  exit 1
fi
# 预检版本、host 官方支持性和 arch listings，保留原始 stdout/stderr 和哈希。
# 这些也是执行操作，仅单独批准后运行。
cmake --version
"$NVCC_PATH" --version
"$HOST_CXX_PATH" --version
"$NVCC_PATH" --list-gpu-arch
"$NVCC_PATH" --list-gpu-code
# 强制再次检查，紧邻 configure；CMake 会自行创建目录，不能提前 mkdir。
if test -e "$BUILD" || test -L "$BUILD"; then
  echo 'STOP: build directory appeared before configure' >&2
  exit 1
fi
cmake -S "$DIAG" -B "$BUILD" -G 'Unix Makefiles' \
  -DCMAKE_BUILD_TYPE=Release -DCMAKE_CUDA_ARCHITECTURES=90 \
  -DCMAKE_CUDA_COMPILER="$NVCC_PATH" \
  -DCMAKE_CXX_COMPILER="$HOST_CXX_PATH" \
  -DCMAKE_CUDA_HOST_COMPILER="$HOST_CXX_PATH"
cmake --build "$BUILD" --verbose -j2
```

CMake 本身会运行编译器检测：当前不能运行。三个 CUDA flags 唯一来源是本目录 CMAKE_CUDA_FLAGS；Release 仅 -DNDEBUG；CXX Release 为 -O3 -DNDEBUG。没有 root add_compile_options、target flags、手工 -std/-gencode。显式固定17/标准必需/extensions OFF、Static cudart、separable/device resolve/IPO OFF。非空 CXXFLAGS/CUDAFLAGS/CPPFLAGS/LDFLAGS、NVCC_PREPEND/APPEND_FLAGS、launcher、toolchain 注入被拒绝，不能静默删掉再试。仅允许本目录下 build-<id>。未来重构建必须新目录、新证据，不复用历史 cache。

保留 CMakeCache、compile_commands、两份 link.txt、CMake 生成的 CUDA/CXX Compiler.cmake、architecture-evidence、完整 build stdout/stderr。人工审查命令没有非预期语义重复；capture 进一步比较 A/B 归一化命令、独立宏、选项计数、架构和 compiler metadata。不得把这些检查写成已经通过。

上述非存在门是调用者在任何未来 CMake 操作前必须执行的前置条件，不是 CMakeLists 已能识别旧 cache 的声明。独占新的 build ID，禁止多个操作员并行使用同一路径；检查与 configure 之间仍有操作系统竞态，不能声称消除并发风险。目录一旦出现（包括失败 configure），后续尝试必须使用另一个新 ID，不能删除旧证据或复用 CMakeCache.txt。

## 未来 manifest 准备（当前禁止执行）

从 toolchain.example.json 另存真实 `toolchain-approved.json`，保留模板不动。status 必须是 `approved_for_future_build`；填实际 cmake_version/cuda_version/host_version/host_compiler_id、host 支持性审查 reference、两个编译器 descriptor（resolved absolute path/size/SHA256）、至少三份预检 evidence descriptor。必须来自真实命令输出，不能猜填。CMake 检测版本也会与声明比对。

文件 descriptor 格式是 `{"path": <resolved absolute path>, "size": <actual bytes>, "sha256": <actual SHA256>}`。路径及哈希由实际文件获得；不要放凭证/个人敏感配置。JSON 全为 UTF-8。capture 不执行编译/推理；但本轮也不运行它。

```bash
# FUTURE ONLY；所有变量都须事先填为真实、已批准文件
python3 "$DIAG/capture_build_manifest.py" \
  --implementation-commit "$IMPLEMENTATION_COMMIT" --source-review-reference "$SOURCE_REVIEW_REFERENCE" \
  --build-dir "$BUILD" --toolchain-attestation "$TOOLCHAIN_JSON" \
  --images "$TEST_IMAGES" --labels "$TEST_LABELS" --model-dir "$MODEL_DIR" \
  --official-manifest "$OFFICIAL_MANIFEST" --output "$DIAG/build-manifest-$BUILD_ID.json"
```

BUILD manifest 另记录实际已审查实现的40位Git commit和审查reference（由负责人从真实Git记录明确提供，capture不调用Git/外部工具自动推测），固定源码集合/大小/hash、base、toolchain、实际 build/cache/commands、两二进制 SHA256、模型/图像/标签/官方 manifest descriptor、fused/512/10000/内部512、环境。capture 状态为 captured_awaiting_independent_review，不自动批准运行；device null，直到真实 infer 自报。official manifest 必须来自现有 prepare_mnist.py，包含四份官方 raw MD5、test shape、转换文件 SHA256；不读取测试标签到 CUDA 子进程，不训练、不变模型。

### 两类 review reference 有意不同

- `source_review_reference`：构建 manifest 所列 `implementation_commit` 的源码审查记录；说明何版源码经审查，不证明实际构建命令/二进制已通过验证，也不授予 configure/build/phase 权限。
- phase approval 的 `review_reference`：此阶段运行前，对该 **build_manifest_sha256** 绑定的真实构建证据、A/B 二进制及本阶段条件的审查记录/明确批准链；Owner 仍须真实明确批准该阶段。不得把旧源码审查链接单独复用为运行批准。
- 两者不要求字符串相等：审查对象和时间不同。phase approval 通过 build manifest SHA 绑定源码版本和构建证据；`prior_phase_review_reference` 另外指向先前阶段审查，不能替代本阶段批准。当前程序检查引用存在与哈希绑定，不能自动认证审批者身份或链接内容，执行者必须人工核实。

## 未来阶段审批和运行（当前禁止执行）

复制 approval.example.json 到独立审批文件。负责人填写 status=`owner_approved`、phase、唯一 run_id、审查 reference、build manifest SHA256、该 phase CSV SHA256、与 build manifest 相同 approved_environment、实际预先批准 expected_device 约束（name=NVIDIA H20、cc_major=9、cc_minor=0，取得 UUID/PCI 后可增约束）、optional_identity_policy。

optional policy 为 require_available，或 allow_unavailable_with_explicit_review 并附独立缺失审查 reference。`pilot_relative_difference_threshold` 必须预先指定正比例，仅用于 paired full_path 相对差的描述标记，**不是性能接受/插桩无偏阈值**；所有原始差值均保留。Window1 的 prior_phase=pilot；Window2 的 prior_phase=window1；需各自 prior_summary descriptor、prior_phase_review_reference 和本阶段单独批准。审批文件是可审查声明，不是数字签名或自动证明负责人授权；运行者仍需核实当前真实批准。

```bash
# FUTURE ONLY：一次只运行一个显式 phase。不能串接后续窗口。
python3 "$DIAG/run_diagnostic.py" --phase pilot \
  --a "$BUILD/infer_host_timed" --b "$BUILD/infer_stage_timed" \
  --build-manifest "$BUILD_MANIFEST" --approval-file "$PHASE_APPROVAL" \
  --images "$TEST_IMAGES" --labels "$TEST_LABELS" --model-dir "$MODEL_DIR" \
  --official-manifest "$OFFICIAL_MANIFEST" --run-dir "$DIAG/runs/$RUN_ID"
```

Window1/2 仅在各自独立审批后，改显式 phase/approval/run-id 再单独调用，不提供自动链式命令。每个 AB 配对为 A全N外部预热→A测量→B全N外部预热→B测量，BA 相反。每次 fresh process 同一构建/环境且都有内部512预热；B外部预热也开 stage。warmups=1 严格对应现有 evaluate.py 的一次完整N推理进程语义。没有额外 infer preflight。

| phase | pairs | AB/BA | warmups | measurements | 总进程数 | CSV SHA256 |
|---|---:|---:|---:|---:|---:|---|
| pilot | 12 | 6/6 | 24 | 24 | 48 | 83870828e02291378bae1d5f204347cc21c9d741070ab8e0ff8de905b5608316 |
| window1 | 101 | 51/50 | 202 | 202 | 404 | c035c5df0e165b27c6a29b042171a8668f7158135e4b7ba8af9bfb2ee7ef9840 |
| window2 | 101 | 50/51 | 202 | 202 | 404 | bf38066c6ef6af71474ef30a4479d74ee85394bea2787b41af618d7ffc8fd149 |

protocol.py 保存完整 literal CSV，ASCII且尾一个LF；不从 seed 重新洗牌。101对是固定预注册描述性窗口，减少偶然样本依赖；不是正式 power analysis 或对稀有慢态的检出保证。第二窗口须独立审批。

每进程180秒 timeout；新 process session，终止只触及自己的 process group（TERM、5秒后KILL），采集部分输出。不操作其他进程/GPU。不因 >20ms 停止。任意 mandatory 校验/CUDA错误/nonzero/超时/中断/错误预测或日志失败立即停止整个阶段，后续 ledger 保持 not_started。无重试、补样本、静默resume、已有目录覆盖。

校验每个 warmup/measurement 的10000个预测、0…9、9894正确、phase内逐项等价的规范int32预测hash及原stdout hash。读取标签只为父进程校验。warmup→measurement 间只在内存校验，无文件hash/日志写入/sleep；两进程结束后持久化原日志，失败立即落盘。记录实际 gap，不声称父进程校验没有扰动。

完整性检查时点（一个 slot 是同一目标的全N外部预热+测量，不是一个进程）：

1. phase preflight：检查资产/官方 manifest、所有 source、两二进制、toolchain attestation、生成 build 证据，以及批准/build manifest 的哈希；读取并校验标签用于随后内存预测验证。
2. 每对开始：核对已有 raw logs，再调用一次 `verify_stable()`。这是已落盘检查点之后、启动本对之前的身份门。
3. 每个 slot：两个进程之间仅内存输出/身份校验；slot 结束先以 exclusive 文件写原 stdout/stderr 并逐文件核对哈希，再调用一次 `verify_stable()`；失败即停整个 phase。随后写 ledger 快照和 history。
4. 第二个 slot 之后不再追加重复的 pair-end `verify_stable()`；其 post-slot 检查即覆盖 pair-end 身份检查。下一对仍有独立 pair-start 检查，以覆盖上次 snapshot/history 写入期间的变化。最终 slot 后仅再核对 raw logs，然后进入最终 checkpoint/summary，不另加完整身份扫描。
5. 因此第一目标测量与第二目标预热之间有 raw-log I/O/hash、post-slot 全身份检查、ledger/history 写入；不是无工作、连续或零间隙的 A/B pair。ledger 的 start/end monotonic 时间与 summary 的 `sequence_gaps_ms` 保留实际间隙（仅完整有效 pair 汇总；半对时间仍在 ledger）。这些开销在子进程 Process Time 外，可能影响下一目标状态；AB/BA 不能消除该 carryover。

## 输出和停止边界

只在将来新建 runs/<unique-run-id>/，当前目录中没有实际 run/build。

- order.csv、run_manifest.json、build_manifest.json、approval.json：固定计划及引用。
- ledger.json：完整48或404条，包含 not_started/started/completed/valid/failed，角色/顺序/时间/rc/timeout/验证结果/原始runtime记录；ledger_history.jsonl 保留检查点。
- pNNN-A/B-external_warmup/measurement.stdout/.stderr：每进程真实原始输出；warmup不混入正式数组。
- summary.json：仅全阶段完成后；status=completed_awaiting_review。Pilot另标feasibility_complete，**不是无偏/低开销/等价证明**。
- failure.json、partial_summary.json：失败/中断；保留已有效 measurement 和半对，完整paired统计仅含四进程全valid的pair，明确分母/未启动数。

统计按 phase/build 分开，保留所有有效慢态。各metric n/mean/median/sample SD/Q1/Q3/IQR/P90/P95/min/max；nearest-rank分位数。F<5/M=5…20/S>20，完整3×3表、both-fast/both-slow/A-only-slow/B-only-slow、中间态、paired B−A/B÷A及实际顺序/gap。A=0 ratio=null/zero_denominator，不补epsilon。未取得历史 Cohort B binary，本实现将来结果只能说明新构建，不能追认历史慢态根因。

操作系统 SIGKILL/断电或磁盘写入失败无法保证尚在内存的成对buffer成功落盘；不因此声称完整。ledger检查点和目录仍保留，缺失证据必须视为失败，不自动恢复/补跑。SIGINT/SIGTERM/timeout 走保存及停止路径；生产行为仍待批准后测试。

### 检查点与失败持久化边界（FDR-01）

`save_snapshot()` 为每次尝试通过 `mkstemp` exclusive 预留一个不同的 `ledger.json.next-<unique>` 文件，写完、flush、文件 fsync 后才同目录 `os.replace` 原子替换 canonical ledger。replace 前失败不改旧 ledger；孤立临时文件保留原字节，不覆盖、不删除，也不自动解析后当作成功 checkpoint。成功 checkpoint 替换 canonical 是有意行为，历史另以 JSONL 追加保留。

当前**不执行 directory fsync**：保证边界是已完成的文件 fsync 和同文件系统原子 rename 的正常进程语义，不是目录项断电持久性承诺。SIGKILL/power loss、磁盘满、文件系统错误、重复中断及初始化文件写失败都可能留下不完整证据；JSONL 也可能有截断尾行，不能补造或自动恢复。最外层捕获到错误后停止，无补跑。

phase finalizer 分别尝试最终 canonical ledger snapshot、history append、summary/partial_summary、failure.json；一个失败不阻止其余独立写入。snapshot 或 history 任一失败使 completed 为 false；成功摘要写失败则尝试独立 partial_summary，不覆盖失败留下的文件。failure.json 记录脱敏错误类型、各持久化失败项及摘要是否写出；partial summary 的 `persistence` 记录它写入前的错误。

**FDR-04：history 失败对当前 run 是终止状态。** 每个 run 仅创建一个 `HistoryJournal` 对象；任何 history 编码/open/write/short-write/flush/fsync/close 或中断异常都会将该对象的 failed latch 置为 true 并传播，主循环停止。之后包括 finalizer 在内的任何 history checkpoint 请求均在 reopen 前抛 `HistoryPersistenceError`，绝不向不确定尾部拼接新的 JSON 对象，也不截断、修复、删除或重写原 history 字节。即使失败文件以换行结束也不推定安全，不重置 latch，不在当前 run 创建新对象绕过它；新 run 也不能 resume 旧目录。

在尚未锁存失败时，每次追加还必须先通过 `require_complete_history_tail()`：用二进制只读方式打开已有 history；不存在或空文件允许首次追加，非空文件必须以字节 `\n` 结尾。否则在任何 append-mode open/write 之前抛 `HistoryPersistenceError`，保留所有原字节，并由现有异常路径锁存 history 失败。读/seek/close 的其他错误也传播并锁存。仅检查末字节，不解析 JSON、不保证此前各行语义正确，也不能用换行绕过已经置位的失败 latch。

因此 finalizer 遇到已有残缺尾部或先前 partial append 时，不再追加新的 JSON 对象；canonical ledger snapshot、partial summary 和 failure.json 仍按现有独立路径尝试，snapshot/history 状态分别报告，最终保持 failed_incomplete/非零。新增测试源码核对只读尾检查拒绝 append、残缺字节保持原样、签名不推进、独立 snapshot/失败记录，以及 missing/empty/LF 完整记录的正常追加边界；没有执行测试、Python、schema 验证或实验。

history 的签名缓存仅在完整 append/flush/fsync/close 成功后推进；失败后保持原缓存，但**不再重试 history append**。finalizer 仍独立尝试 canonical snapshot，因此 history 失败不等于 snapshot 失败。summary 的 `persistence.ledger_checkpoint` 仅描述 canonical snapshot，`persistence.history_append` 单独描述 history；failure.json 的 `persistence` 同样分别报告。`written/failed` 是本次最终尝试的结果，history latch 拒绝后续写请求也报告 failed；不是完整历史/断电持久性承诺。history 错误类别为 `ledger_history`，最终拒绝写入的错误类型为 `HistoryPersistenceError`，阶段原始错误类型另保留在 failure.json 中。

当存储错误连 failure/partial summary 都无法保存时，仅能报告 stderr 不完整并以非零退出；不能宣称已有成功 partial summary。finalizer 捕获常规异常/KeyboardInterrupt，并在收尾期间忽略后续 SIGINT/SIGTERM，不能保证 SIGKILL 或 OS/存储故障可恢复。此实现和故障测试源码均尚未执行验证。

### JSON 输出与 schema 映射（FDR-03）

| 实际输出 | 顶层 schema / 读取方式 |
|---|---|
| run_manifest.json | run.schema.json（完整 header，含 phase/count/hash 关联） |
| ledger.json | ledger.schema.json → run.schema.json 的 ledger/entry/runtime/device/environment 定义 |
| 每份成功 .stderr JSON（包括 external warmup），及 ledger.runtime | runtime.schema.json；失败 stderr 可能不是 JSON，不冒充成功 runtime |
| ledger_history.jsonl | 每个完整行用 history.schema.json；截断尾行是损坏/未完成证据 |
| summary.json / partial_summary.json | summary.schema.json（含统计、配对、持久化状态）；文件名与状态的关系仍须调用者检查 |
| failure.json | failure.schema.json |
| build_manifest.json | manifest.schema.json（复制自通过手工 fail-closed 检查的 captured manifest） |
| approval.json | approval.schema.json（resolved phase approval，不是 Owner 身份认证） |
| order.csv / *.stdout / 孤立 checkpoint temp | 非顶层 JSON 产物；按固定 CSV 哈希、原字节/预测规则保存。孤立 temp 不能假定完整/可通过 ledger schema |

schema 使用本地相对 `$ref`；移除妨碍文件相对解析的 URN `$id`，未来 validator 必须从 schema 文件 URI 加载其同目录依赖、显式启用 date-time format 断言，并拒绝 NaN/Infinity。当前没有解析或验证 schema。run.schema.json 也是共享 `$defs`，但 sibling schema 是实际 ledger/runtime/history 的独立顶层入口，不再靠读者猜测如何套用未连接的 defs。

schema 约束必需字段、类型、固定身份、A/B stage-count/nullability、设备/allowlist 环境、时间/哈希格式、合法 ledger 状态及已启动/完成/有效状态的字段。跨字段数值相等、runtime variant 与 ledger 身份一致、stage 顺序和总和、phase 的 schedule/ledger 顺序与哈希、真实文件字节、Owner 批准等仍由原手工校验/审查负责；没有删掉这些 fail-closed 检查。schema 不自动证明物理设备、性能或授权真实。

## 待批准的验证计划

1. 花宰审查源码和等价性包；确认所有控制边界及工具链实际路径。
2. 单独批准 CPU mock 测试/语法检查后，可执行 `python3 -B -m unittest discover -s diagnostics/fused_slow_state_v2_1/tests -p 'test_*.py' -v`。当前未执行；测试只覆盖合成边界/mock，不证明GPU行为或完整故障矩阵。
3. 独立工具链预检/configure/build 审批；审查真实命令和文件 hash，再批准数值/runtime验证或固定Pilot（不隐含额外推理）。
4. Pilot无条件暂停审查，再分别批准Window1、Window2。若任何阶段发现差异，重新提案/新run，不能在当前数据中改方案。

H20访问、编译、CPU测试、Pilot及窗口都不由本README自动授权。

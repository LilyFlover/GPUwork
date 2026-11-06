# Fused slow-state diagnostic v2.1 — focused documentation clarification

- Date: 2026-11-06 (Asia/Shanghai)
- Status: PROPOSED / AWAITING REVIEW；文档修订已完成，实施与实验均未获批准。
- Branch: `docs/fused-diagnostic-v2-1-20261106`
- Main base: `e191babafd80f9a499e40ac7b60d37f1a843ce89`
- Formal v2 review: [4df917a](https://github.com/LilyFlover/GPUwork/blob/4df917a012d90bf1829f3c8c68f2fb0632516b4d/codex_work/coordination/outbox/2026-11-06-fused-diagnostic-v2-review.md)
- Prior v2 (preserved): [DESIGN_V2.md](https://github.com/LilyFlover/GPUwork/blob/98d740811a46701ff17502ae871761d090cbd20e/codex_work/fused_diagnostics_v2_20261106/DESIGN_V2.md)
- Prior v1: [immutable report](https://github.com/LilyFlover/GPUwork/blob/a36498c5d5fbebaf3fbd9de7da72a39fb4c73f9e/codex_work/coordination/inbox/20261106-1635-fused-diagnostic-investigation.md)
- Handoff / upload checklist: [HANDOFF.md](HANDOFF.md)


本版本仅澄清v2审查提出的四项：外部预热语义、CUDA flags唯一来源与sm_90准入、Pilot可行性/配对状态决策、历史因果推断边界。v2原文保留在固定提交；共同host计时、B-only stage events、12/101/101对顺序、856次计划上限及现有禁止项均不变。

## 1. 本轮授权与环境边界

用户本轮只授权文档修订、GitHub及云端可访问文件的只读检查、文档提交与push。Codex不能读取用户Windows本地文件系统，不探测盘符、不挂载Windows路径、不检查未上传的归档。“先检查Windows本地备份”的旧建议已由用户明确撤回；旧审查及历史消息保持不变，当前执行边界以本节为准。

本轮没有访问H20；任何H20连接、目录列表、只读哈希或归档读取也需要用户单独授权。本轮不修改CUDA源码、模型、数据、inference_config.h或历史资产，不编译、不运行infer/train/profiler，不启动pilot/正式窗口，不运行finalize.py。未来实施文件和构建产物均尚未创建。

## 2. 证据分类与已知缺口

| 分类 | 本轮依据与边界 |
|---|---|
| VERIFIED_BYTES | 对最新main的CMakeLists.txt、main.cu、optimized_infer.cuh、inference_config.h计算SHA256；与v1审查源码一致；CMakeLists没有设置CMAKE_BUILD_TYPE |
| STATIC_ANALYSIS | 当前Fused源码为5个kernel、单nonblocking stream；N10000/batch512对应19×512+272，正式100次kernel launch、20次H2D和20次D2H；没有GPU执行证明 |
| REPORTED_HISTORY | Cohort B handoff报告36/36有效、0错误、15元数据警告、98.94%及Fused快慢两态；本轮未重做该队列审计 |
| PROPOSED | 共同主机计时、B-only stage events、新Release构建配置、设备字段、pilot/窗口顺序及停止政策 |
| UNRESOLVED | 历史B具体infer_sha256、实际二进制、12份原metrics、完整历史构建设置、新构建实际工具链路径/版本及实际设备属性 |

继承v2的可访问性调查：当时只检查了main跟踪文件、云端已上传的两份旧ZIP及既有解压目录。两ZIP为56/80条目，旧runs有20份metrics，不含这次B队列原始记录。本轮复核最新main文件树及该证据边界，没有重新审计旧ZIP/20份metrics，也未新收到B材料；main的B目录仍仅提供handoff总结。**未恢复B完整哈希，也未验证历史二进制字节。** 这不意味着文件在用户电脑或H20上不存在。旧A的c07d…不作为B身份。

若用户上传历史可执行文件和对应原始指标，可在云端只读散列并比对。若仅提供某处文件的哈希输出，只能标为operator-reported，不能写成云端独立读取二进制验证。所需具体文件见HANDOFF §2；不需上传MNIST数据集或模型来完成本轮文档审查。

Cohort A（fused/1024、101次）和B（batch512、三后端各12次）继续分开。新A/B是以下构建标签，不代表这两个历史队列。

## 3. 新构建定义：共同主机计时，B-only GPU stage events

| 构建 | steady_clock enqueue/wait | 原完整GPU events | GPU stage events |
|---|---|---|---|
| A | 有，四次now读数及边界与B相同 | 有，保持原位置和stream | 无，count=0，stage_times=null/not_instrumented |
| B | 有，与A同一源码、同一边界 | 有，与A相同 | 有，20批×8边界=160个新增event对象/记录 |

A的名称为“共同主机计时、无GPU分段event的对照”，不得称完全无插桩或与历史二进制逐字节相同。B−A用于估计新增stage events在该协议下的增量影响；不测量或证明共同主机时间戳本身零开销。若要量化主机计时开销，另提三臂方案、独立样本数和授权；不把第三臂塞进本计划856次infer。

未来仅在独立新目录冻结源码并新增共用入口/host hooks、CMake及驱动；根CUDA及配置不改。A/B共用相同加载、分配、host staging、512张内部warmup、同一stream与kernel顺序、原错误检查、输出和设备元数据路径。唯一构建诊断差异为`GPU_STAGE_EVENTS=0/1`；共同主机计时不受该开关控制。

供后续审批的拟议文件清单（本轮均未创建）：独立runtime目录中的`frozen/main.cu`、`frozen/optimized_infer.cuh`、`frozen/inference_config.h`及原CMake副本；新`infer_diagnostic.cu`共用入口、`diagnostic_forward.cuh`共用五launch边界、独立`CMakeLists.txt`和`run_diagnostic.py`。两个拟议目标为`infer_host_timed`（A）与`infer_stage_timed`（B）。本目录仅存Markdown设计，不作为已实现runtime。

抽取host封装若改变控制流、分配、inlining、同步或错误检查，须提供逐行diff和equivalence audit，未审查通过不得进入pilot。device kernel定义、浮点精度、launch参数和推理语义不变，不使用Dense+Argmax候选、Graph、多stream、FP16或fast-math。

### 3.1 当前源码的实际launch边界（静态事实）

证据：[main.cu:371–404](https://github.com/LilyFlover/GPUwork/blob/e191babafd80f9a499e40ac7b60d37f1a843ce89/main.cu#L371-L404)、[optimized_infer.cuh:94–138](https://github.com/LilyFlover/GPUwork/blob/e191babafd80f9a499e40ac7b60d37f1a843ce89/optimized_infer.cuh#L94-L138)。

每批在同一stream依次：

1. H2D：pinned输入→raw。
2. fused_conv_pool<1,28,8,1,true>：标准化+Conv1+ReLU+Pool1；grid(8,b)，block128。
3. fused_conv_pool<8,12,16,4,false>：Conv2+ReLU+Pool2；grid(4,b)，block64。
4. tiled_dense<256,64,true>：FC1+ReLU；grid(4,ceil(b/16))，block(16,16)。
5. tiled_dense<64,10,false>：FC2；grid(1,ceil(b/16))，block(16,16)。
6. inference_argmax：grid ceil(b/256)，block256。
7. D2H：pred→该批对应pinned输出区间。

卷积内部融合的normalize/ReLU/pool没有独立launch，不虚构单独阶段。stream以cudaStreamNonBlocking创建，同一缓冲按FIFO复用，没有双缓冲或批间copy/compute流水。LAUNCH是cudaGetLastError，不是阶段同步。正式GPU区间没有cudaMalloc。

20批正式区间外另有512张内部warmup（1个H2D+5kernel，无D2H），随后原cudaStreamSynchronize。上述源码拓扑未映射到历史B二进制；不称其为已观察到的B runtime trace。

## 4. 精确计时、event flags与同步政策

A/B均采用同一顺序：

- 原total_begin的cudaEventRecord返回后，首批任何stage/H2D提交前，取`t0=steady_clock::now()`。
- 提交全部20批；B额外提交stage events，A没有stage API。
- 记录原total_end事件；该API返回后取`t1=steady_clock::now()`。
- 最终cudaEventSynchronize(total_end)调用紧前取`w0`，返回后取`w1`。
- 同步已完成后读取total和B的stage elapsed，之后记录设备元数据、输出stderr/stdout。

| 通道 | 定义与限制 |
|---|---|
| enqueue_ms（两版均有） | t1−t0；包括20批的CPU提交、原错误检查与end-event提交；B还包括stage提交；不含begin-record API和最终等待，是wall duration，不是线程纯CPU使用时间 |
| completion_wait_ms（两版均有） | w1−w0；仅最终end等待的主机wall duration，不当作剩余纯GPU计算时间 |
| full_path_ms（两版均有） | 原total_begin到total_end的cudaEventElapsedTime，覆盖所有10000张H2D+5kernel/batch+D2H，B的新增event也在区间内；不扣减“校正开销” |
| process_ms | 父进程perf_counter围住infer子进程的启动、运行、输出、退出与捕获；父进程校验/持久化日志在区间之外 |

不将上述四个量直接相加，也不将total−stage之和标成CPU时间。这个residual可含边界/批间空隙、设备调度、插桩和分辨率影响；保留原值和解释。cudaMemcpyAsync等也可能在host端等待driver/资源，enqueue增长不能直接诊断OS抢占。stage event同样不是纯kernel执行时间；CPU/GPU时钟无校准时不做绝对时间对齐。

B的8个边界为H2D前、H2D后、K1后、K2后、K3后、K4后、K5后、D2H后，共7个interval/batch、140个正式stage interval。新增160个events在warmup之前用`cudaEventCreateWithFlags(..., cudaEventDefault)`创建，启用timing，不用cudaEventDisableTiming或cudaEventBlockingSync。原两个total events仍用现有cudaEventCreate，在原warmup同步之后创建。所有record使用同一工作stream；A不创建/记录这160个stage events。

每次create/record/elapsed/synchronize返回值都检查；保留原每kernel LAUNCH检查。只有最后total_end同步后才查询elapsed，不新增stage同步、轮询或每批日志；不调用cudaDeviceReset或更改device scheduling flags。新增event创建/销毁的Process开销也如实保留。共同host四次时钟读数的开销在A/B均存在，不能由此声称与历史无主机计时二进制等价。

## 5. 构建配置：事实、新选择和待取得实参分开

### 5.1 已验证的CMake事实

[CMakeLists.txt](https://github.com/LilyFlover/GPUwork/blob/e191babafd80f9a499e40ac7b60d37f1a843ce89/CMakeLists.txt) 设置C++/CUDA17，未覆盖时架构默认90，添加CUDA选项`-O3 --expt-relaxed-constexpr -lineinfo`。它**没有设置CMAKE_BUILD_TYPE**，不能证明历史B或任何旧build目录是Release。历史CMakeCache、实际compiler flags和二进制映射未取得。

### 5.2 拟议的新显式profile（尚未配置/编译）

下列是新诊断构建的设计选择，两版一致；不是历史事实或本轮实际工具输出。**采用全局CMAKE_CUDA_FLAGS作为三个CUDA选项的唯一来源**，未来独立CMake不复制、不include、不add_subdirectory执行根CMake的add_compile_options块，也不在target_compile_options/源文件属性/工具链文件/环境再次添加它们。frozen/CMakeLists副本仅作证据，不参与配置。根CMake保持不变。

选项单一归属（未来生成的每条实际nvcc编译命令还须核验）：

| 预期参数 | 唯一显式来源 | 禁止的重复来源 |
|---|---|---|
| CUDA -O3 | CMAKE_CUDA_FLAGS | CUDA_FLAGS_RELEASE、根add_compile_options、target options、NVCC_APPEND/PREPEND_FLAGS |
| CUDA --expt-relaxed-constexpr | CMAKE_CUDA_FLAGS | 根/target compile-options或任何其它flags层 |
| CUDA -lineinfo | CMAKE_CUDA_FLAGS | 根/target compile-options或任何其它flags层 |
| CUDA -DNDEBUG | CMAKE_CUDA_FLAGS_RELEASE | global CUDA flags或target definitions |
| 独立CXX编译的-O3/-DNDEBUG | CMAKE_CXX_FLAGS_RELEASE | 其它CXX flags层；不手工再透传给nvcc |
| 语言标准17的生成参数 | CMAKE_CUDA_STANDARD/CMAKE_CXX_STANDARD及REQUIRED/EXTENSIONS属性 | 手工-std、--std或其它层重复 |
| compute_90/sm_90代码生成 | CMAKE_CUDA_ARCHITECTURES=90 | 手工-arch/-gencode、native/all、根默认回退 |
| APP_INFER=1、GPU_STAGE_EVENTS=0/1 | 独立目标的compile_definitions各一次 | global flags、头文件再次#define；两版只差stage开关 |

比较实际命令的语义参数计数，而非仅匹配拼写（例如-O3与--optimize=3不能叠加）。架构90可能由CMake生成多个real/virtual条目，这是一个架构配置来源，不机械要求仅一个gencode token。保留完整原始compile/link命令，不靠事后删重日志掩盖重复；发现非预期重复就停止构建验收/后续运行，修订配置并重新审批。


| 项 | 拟定值 / 必须冻结的实参 |
|---|---|
| CMAKE_GENERATOR | Unix Makefiles（单配置） |
| CMAKE_BUILD_TYPE | Release（明确新选择） |
| CMAKE_CXX_STANDARD / CMAKE_CUDA_STANDARD | 17 / 17；两项STANDARD_REQUIRED=ON、EXTENSIONS=OFF |
| CMAKE_CUDA_ARCHITECTURES | 90，A/B相同real/virtual code生成，不静默换成90-real |
| CMAKE_CXX_FLAGS | 空字符串 |
| CMAKE_CXX_FLAGS_RELEASE | -O3 -DNDEBUG |
| CMAKE_CUDA_FLAGS | -O3 --expt-relaxed-constexpr -lineinfo |
| CMAKE_CUDA_FLAGS_RELEASE | -DNDEBUG；优化级别在共同CUDA_FLAGS中已明确，不靠隐式Release默认值 |
| CMAKE_EXE_LINKER_FLAGS / _RELEASE | 均空字符串；隐式系统/运行库参数须保存实际link命令 |
| CMAKE_CUDA_RUNTIME_LIBRARY | Static（新选择），仅CUDA Runtime及其系统依赖，不引入被禁数值库 |
| CMAKE_CUDA_SEPARABLE_COMPILATION / CMAKE_CUDA_RESOLVE_DEVICE_SYMBOLS | OFF / OFF |
| CMAKE_INTERPROCEDURAL_OPTIMIZATION | OFF；不加LTO/fast-math/混合精度 |
| CMAKE_CXX_COMPILER / CMAKE_CUDA_HOST_COMPILER | 同一个待批准的g++绝对路径；当前UNRESOLVED |
| CMAKE_CUDA_COMPILER | 待批准的nvcc绝对路径及完整toolkit版本；当前UNRESOLVED，不把driver的CUDA能力当nvcc版本 |
| CMAKE_MAKE_PROGRAM / CMake程序 | 待批准的make/CMake绝对路径、版本；当前UNRESOLVED |
| compiler launchers / toolchain file | 不使用未批准的ccache/sccache/外部toolchain文件；其参数明确为空 |
| verbosity / compilation database | CMAKE_VERBOSE_MAKEFILE=ON、CMAKE_EXPORT_COMPILE_COMMANDS=ON |
| 目标宏 | 两者共同APP_INFER=1；只允许GPU_STAGE_EVENTS=0(A)/1(B)这一诊断差异 |

本轮不能生成真实完整编译/链接命令：CMake configure会探测/编译compiler，本轮禁止；nvcc、make、linker均未运行。`nvcc/g++/CMake/make`实际路径、版本、文件哈希及隐式参数均标为待取得。**编译工具链身份未冻结前，不宣称profile已可复现或与历史匹配，不进入实施/编译。**

未来获批时要归档：源码commit/tree与逐文件哈希；上述全部cache值；nvcc/host compiler/CMake/make/实际linker的绝对路径、版本和SHA256；toolkit headers/runtime的来源；原始verbose构建日志、compile_commands.json及实际link命令/response files；A/B可执行文件SHA256。只保存与构建有关的cache白名单，不导出含个人信息/凭据的完整环境。

对`CUDACXX`、`CUDAHOSTCXX`、`CXXFLAGS`、`LDFLAGS`、`NVCC_PREPEND_FLAGS`、`NVCC_APPEND_FLAGS`等潜在覆盖先核对批准值；存在未批准额外flags则停下审查，不默默清环境或接受。比较原始A/B命令时只允许诊断宏和目标输出文件路径差异；原始命令不被规范化覆盖。任何其它不同须解释并重新批准。历史cache若日后上传，仅补证据；不自动替换本profile或混入同一窗口。

### 5.3 设定时机与sm_90兼容性门（本轮未执行）

所有compiler绑定与架构值在**第一次CMake配置的命令行cache或经批准toolchain中，早于project()/enable_language(CUDA)**固定：CMAKE_CUDA_COMPILER为nvcc绝对路径；CMAKE_CUDA_HOST_COMPILER与CMAKE_CXX_COMPILER为同一个批准g++路径；CMAKE_CUDA_ARCHITECTURES明确90。generator、build type及表中flags同属同一冻结profile。未来独立CMake在启用CUDA前检查这些值已提供，不在project之后换compiler/host compiler或架构，也不依赖旧cache或默认探测悄悄补齐。

只使用新的独立build目录，不更改旧cache、重用旧build、删除历史build或用FORCE盖过旧工具链。CMake configure包含compiler探测，不能称为无编译的只读操作，本轮不执行它。

未来若用户单独批准环境/toolchain预检及相应编译，依次验收：

1. 拟议项目准入基线为CMake≥3.22.1、NVIDIA nvcc CUDA12.6.x及其官方支持的host compiler；具体路径、补丁版、hash仍待批准冻结。它是本项目新构建的充分性选择，不宣称sm_90的理论最低版本。仓库[旧云端记录](https://github.com/LilyFlover/GPUwork/blob/e191babafd80f9a499e40ac7b60d37f1a843ce89/tests/CLOUD_VALIDATION.md)保存过CMake3.22.1/nvcc12.6.85的sm_90编译证据，不能替代当前工具链检查或H20测试。
2. 读取实际cmake/nvcc版本与compiler identity；nvcc的`--list-gpu-arch`必须包含精确compute_90，`--list-gpu-code`必须包含精确sm_90，不把sm_90a等当作sm_90。编译器须确认为NVIDIA；host版本符合该toolkit支持范围。版本号或列表缺失/失败都暂停，不猜测支持。
3. 另获构建批准后，以冻结compiler/host/90值在全新目录做CMake CUDA语言识别和最小编译/链接检查。确认实际CMake/nvcc组合能生成90，实际compile命令只含批准的sm_90/compute_90目标、单一来源参数，link成功且A/B配置一致。这只验证工具链，不运行生成的GPU程序，不能称H20运行通过。
4. CMake不识别、compiler拒绝sm_90、host不兼容或生成了其它架构时，停止，不自动切换86/89/90a/90-real/native、不降级toolkit或换clang，不自动重试不同profile。需重新提出配置、由ChatGPT审查及负责人批准。

这些预检命令、CMake探测和最小编译均未在本轮执行；任何未来非infer验证进程另列清单/批准，不隐含计入856个infer启动，也不额外增加infer样本。

## 6. 实际infer进程的设备身份与CUDA环境（全为未来字段）

本轮没有查询任何GPU。不能声称下列值已存在或已验证。A/B采用相同采集路径，CPU环境白名单在warmup前检查；设备属性放在total_end同步/elapsed之后、stderr输出前采集，避免额外的计时前runtime调用改变测量状态。

| 字段 | 拟用来源 | 当前/失败处理 |
|---|---|---|
| logical_device_ordinal / visible_device_count | cudaGetDevice / cudaGetDeviceCount | 当前UNQUERIED；未来失败为mandatory metadata failure |
| device_name、CC、SM count、totalGlobalMem、asyncEngineCount | cudaGetDeviceProperties(actual ordinal) | 当前UNQUERIED；不用固定ordinal0或其它后端补值；必需 |
| concurrentKernels、unifiedAddressing、computeMode等可用静态属性 | 同一device prop、实际toolkit支持的字段 | 当前UNQUERIED；字段不可用用null+status |
| 进程可见设备UUID | cudaDeviceGetUuid，按实际支持API记录版本 | 不支持则null+unavailable+返回码，不推测物理卡/MIG类型或独占资源 |
| PCI bus ID | cudaDeviceGetPCIBusId | 不支持则null+unavailable+返回码，不借其它进程值 |
| CUDA runtime / driver version | cudaRuntimeGetVersion / cudaDriverGetVersion | 当前UNQUERIED；必需；与nvcc编译版本分开 |
| toolkit / compiler identity | 经批准的构建manifest，非device name推断 | 当前UNRESOLVED |
| cuda_event_flags / stage count / common_host_timestamps | 构建设计和实际记录 | A: total2/stage0；B: total2/stage160；host计时两版均true |

CUDA_VISIBLE_DEVICES记录unset/set-empty/set状态与允许格式的值（ordinal列表、GPU/MIG UUID）；逻辑ordinal是进程内重映射后的编号，不能据此硬填物理index。也记录CUDA_DEVICE_ORDER、CUDA_MODULE_LOADING、CUDA_LAUNCH_BLOCKING、CUDA_FORCE_PTX_JIT、CUDA_DISABLE_PTX_JIT、CUDA_CACHE_DISABLE等批准的枚举/布尔值及unset状态。对非标准值脱敏、标为unavailable并报告，不导出整个环境。缓存/MPS目录等路径只记set/unset，不记录个人路径、密钥或无关变量；MPS变量存在不证明MPS服务实际活跃。

CUDA_LAUNCH_BLOCKING=1、A/B条件不同或身份冲突时按§8停止整个当前phase，不自行取消该变量。环境变量和值不由驱动器暗中调优。相同UUID/PCI/属性也不证明相同调度配额、独占状态或外部负载；静态属性不提供动态利用率、频率或功耗证据。nvidia-smi空输出仅记empty，不推断无GPU，不申请counter权限或安装profiler。

可选UUID/PCI等不支持要保留真实状态/错误码。Pilot允许在预先声明的可选字段缺失政策下收集，但不能自动宣称设备身份可比较；正式窗口如无法确定设备身份，必须先由用户批准明确的较弱标识方案或停止。Mandatory CUDA/计时/推理错误不能伪装成“可选元数据缺失”。

## 7. 样本数量、101对的依据和阶段审批

### 7.1 明确数量与顺序

AB是一对：A外部预热→A记录测量→B外部预热→B记录测量；BA反之。每个项为新infer进程，均处理N10000并执行自己的512张内部warmup。外部预热不共享下一进程的CUDA context，不能解释成直接预热了后者context。

| Phase | 对数 | 每构建记录数 | 两构建记录数 | 外部预热数 | infer进程启动上限 |
|---|---:|---:|---:|---:|---:|
| 12对Pilot | 12 | 12 | 24 | 24 | 48 |
| 正式Window 1 | 101 | 101 | 202 | 202 | 404 |
| 正式Window 2（独立确认） | 101 | 101 | 202 | 202 | 404 |
| 全部均另获批准且全部完成时 | 214 | 214 | 428 | 428 | 856 |

只有两个正式窗口的404个记录值属于正式测量；两个窗口分别汇总，不能合并为一个队列。pilot24和外部预热428都不混入正式统计。没有隐藏的额外正确性infer、起始warmup、历史二进制H或三臂实验；校验使用这些进程的实际输出。未来若需要其它可执行测试，须另列其类别/数量与授权，不混入infer计数。

Pilot为6AB/6BA。每正式窗口先25个四对block，每block2AB/2BA预先洗牌，然后窗口1尾对AB、窗口2尾对BA。窗口1总51AB/50BA，窗口2为50AB/51BA；总正式101AB/101BA。完整列表与hash见附录，沿用v1冻结顺序，不按观测结果重排。

### 7.1a 外部预热：严格固定warmups=1、repeats=1

证据是当前[evaluate.py:57–77](https://github.com/LilyFlover/GPUwork/blob/e191babafd80f9a499e40ac7b60d37f1a843ce89/scripts/evaluate.py#L57-L77)及[evaluate_run:158–219](https://github.com/LilyFlover/GPUwork/blob/e191babafd80f9a499e40ac7b60d37f1a843ce89/scripts/evaluate.py#L158-L219)。现有代码先循环warmups+repeats次，只把i≥warmups的时间加入测量数组；**warmups=1对一次evaluate_run调用只多启动一个进程。repeats>1时并非每个repeat前各有一次预热。**

本设计每个构建slot明确等价于一次`evaluate_run(warmups=1, repeats=1)`：A_w→A_m或者B_w→B_m，两个全新进程，用同一构建的同一exe/SHA、相同images/model/N=10000/C=1/H=W=28/K=10、backend=fused、batch=512，以及相同批准的运行环境快照。每个进程都正常初始化、加载、执行自己的512张内部预热并同步，再完整推理10000张、D2H、输出恰好10000个类别。外部预热不是仅运行512张；不允许将101次测量合为repeats=101而只外部预热一次。

B外部预热使用同一个stage-enabled二进制与相同GPU_STAGE_EVENTS语义，正常完整N路径也记录160个stage events；不为“warmup角色”关闭诊断。角色ID由父进程账本标记，不为子进程额外改变环境。A/B之间仅有设计允许的stage开关差异，各自warmup与其measurement环境/命令完全相同。

外部预热的意图是保持与既有协议一致的设备/系统调节条件，可能涉及跨进程保留的频率、温度、缓存等状态；不保证这些状态实际保留。两个进程不共享CUDA context，不能称前一个进程预热了后一个进程的context；真正context内预热是每进程自己的512张。

未来每次warmup和measurement分别保留：phase/pair/slot/order/role、exe SHA、完整批准的infer命令及配置/数据哈希引用、UTC和monotonic开始结束、Process wall duration、退出码/超时/中断、原stdout/stderr、预测数量/范围/哈希和与对应测量的一致性。只记录批准的环境白名单与路径映射，不输出秘密或完整个人环境。

现有evaluator已保留合并stderr、核对warmup/measurement预测一致，但predictions.txt仅保存最终预测；逐进程stdout/账本是本设计新增的留存能力，不冒充现有文件已包含它。正常slot内先在内存保留两次输出并做原有检查，slot结束后持久化，避免在warmup与measurement之间新增昂贵日志I/O、散列全数据、额外探测或sleep；异常/中断路径立即保存已有输出，实际进程间隔也记录。

warmup GPU/host/Process/stage时间全部留在role=external_warmup记录，**不进入正式batch_ms/process_ms、正式统计、Pilot记录测量的12对或任何A/B配对差值**。各slot只有_m用于该phase的测量统计；Pilot本身仍独立于正式窗口。warmup失败/预测不一致/参数错误同样停止整个当前phase，不继续该slot或补跑。因此428个外部预热是428次完整N额外infer，日志保留但全部排除正式统计。

### 7.2 为什么是每构建每窗口101次

101是沿用此前可靠性研究的**预先选择的诊断规模约定**，不是证明统计功效充足的数字。它适合初步刻画已观察到的较常见慢态，不能证明稀有尾事件已被充分采样。

在单个构建、单个窗口的101个慢态Bernoulli指标独立同分布的理想假设下，p最不利为0.5时，95%正态近似半宽为`1.96*sqrt(0.25/101)=0.09751`（约±9.75个百分点）；Wilson在p_hat=0.5时半宽约0.09571。故只能把约±10个百分点作为粗略精度说明。若要约±5个百分点，同样近似需385次/构建/窗口，不能将101说成满足它。

A/B配对相关、按时间的GPU共享/调度状态可能破坏IID；block平衡不能消除这种相关性。保留时间序列并检查状态聚集，Wilson等区间最多在假设成立时解释，不能作无条件覆盖保证。未指定最小检测效应，没有完成正式power analysis；不声称能检出某个小幅差异。P95在n101是nearest-rank第96个顺序统计量，不保证高精度尾部估计；两个窗口不能为缩窄区间而静默pool。

报告每版/每窗的n、mean、median、SD、Q1/Q3/IQR、P90/P95、min/max、<5ms/>20ms状态频率；5–20ms及恰好边界单独保留。分位数统一nearest-rank，速度比/paired delta/geometric mean分别命名。任何慢样本都保留，20ms不是提前停止阈值。

### 7.3 三道执行门，不自动串跑

1. v2文档审查通过不等于获准实现/编译/H20访问；实施、构建验证及任何H20访问都仍需用户明确批准。
2. 12对Pilot需要专门执行批准；结束后无论结果如何都停下，交付完整日志/预测/扰动分析。技术通过不证明插桩无偏。
3. Window 1只能在Pilot证据经ChatGPT审查后由用户另行批准；Window 2只能在Window 1完成、独立审查后由用户再次明确批准，不能由同一driver自动继续。

Window 2的意图是另一个时间窗口的确认，不保证抽样统计独立。需相同源码、构建profile、二进制、数据/模型、batch/warmup与可比较设备身份，且保留新的时间/环境记录；条件改变则按新条件重提方案，不能把它包装成同条件确认。若Window 1失败/未完成/插桩明显改变状态分布，Window 2不自动开始。

## 8. 失败停止范围、保留现场与无自动补跑

**默认停止范围是整个当前phase（Pilot、Window 1或Window 2），不是仅跳过当前进程或当前pair。**

- 参数/源或数据哈希不匹配、mandatory metadata失败、设备身份/环境冲突、CUDA错误、非零退出、丢失/损坏日志、输出数量/范围/预测哈希/准确率异常、无法取得有效timing，均标记当前phase failed/incomplete并停止。
- 若是外部warmup失败，其对应测量和本pair其余进程均不启动；若是A记录或B记录失败，保留已完成的半对，不启动其余进程/后续pair/下个phase。
- 拟设每个infer最长180秒作为挂死保护（新运行参数，待审批）；超时/用户中断只终止本driver自己创建的活动进程组，不杀其它GPU任务、不reset设备、不清理文件。无法捕获的强制终止留下running也不能视为成功。
- 有效的>20ms慢态不是失败，不停止。超时进程是censored/failed记录，不写0ms、不删掉、不算作“未发生”。
- stage极短可因事件分辨率为0；非有限值、CUDA API错误、缺边界或错batch才属于失效；timeline residual保留，不裁剪为0或用于“修正”。
- 可选UUID/PCI不支持按§6保留availability，不能覆盖mandatory错误；若缺少必要身份保证，则停止并请求用户决定后续方案。
- 记录planned/started/completed/valid/failed/not_started，分别计数warmup与recorded。原stdout/stderr、返回码、超时、中断点、pair/order/phase ID与哈希都保留。所有有效但不完整配对的样本仍列出，paired统计只用完整pair并公开分母；不把失败填成数值，不隐藏已观察的慢样本。
- 不自动重试、补跑、替换坏slot、重排顺序或复用旧目录。用户若要恢复，需另行批准新run ID和明确的剩余计划；原phase维持失败/未完成，不通过补齐后伪装成无失败的完整实验。

### Pilot：仅可行性验证与逐阶段决策

Pilot明确是**feasibility-only**：只检验构建/runtime/正确性/时间字段及日志是否可取得，暴露明显差异；它不是插桩无偏、等价、低开销或历史根因的证明，不以12对样本作性能接受。不存在“均值接近所以自动放行”的规则。

每次实际推理完整10000张，输出恰好10000个0…9标签，A/B及对应warmup预测逐项/哈希一致，核对项目已有9894正确/98.94%且≥96%；模型/图像/标签/源码/二进制哈希稳定。实际backend=fused、batch512、内部warmup512；20批/272尾批齐全，B有140个stage interval，A/B都有有效enqueue/wait/total/Process。

按记录测量的full_path预先分类：F<5ms；S>20ms；M为5≤t≤20ms，包括恰好边界。每个完整pair必须进入下面3×3表的一格（行A、列B），所有计数为待实验的符号，不是本轮观测：

| A（行）/B（列） | F | M | S |
|---|---|---|---|
| F | n_FF：两者快 | n_FM | n_FS |
| M | n_MF | n_MM | n_MS |
| S | n_SF | n_SM | n_SS：两者慢 |

另显式报告：两者快=n_FF，两者慢=n_SS，A-only slow=n_SF+n_SM，B-only slow=n_FS+n_MS，以及剩余M相关格。后两项不是必然的因果转换；不同进程/不同时间也可能自然切换。表之和应为完整pair数，未完成pair另列，不能丢掉中间态凑成一个不完整2×2表。

每pair保留时间顺序/实际起止/间隔，以及full_path、enqueue、wait、Process的B−A和B/A。分母A为0时ratio=null并附zero_denominator，不加epsilon、不写无限值或伪造1；原值与delta仍保留。缺失/失败pair不补数。展示各phase的state表、paired分布/轨迹与完整原日志，不从总event减stage和来算CPU，也不把B−A解释成固定event执行成本。

| 观察/技术状态 | 当前phase状态与后续动作 |
|---|---|
| 任意mandatory失败、超时、数据/预测/身份冲突或日志缺失 | 按§8停止整个phase，标failed/incomplete，保留半对；不启动余下进程、不补跑 |
| 12对完整且技术检查通过 | 仅标feasibility_complete；冻结输出，**无条件暂停**交审查，不标无偏/等价/候选通过 |
| 有A-only/B-only slow、F/M/S不一致或明显paired时长差 | 明确标observed_discrepancy，报告所有格与差值；这不自动证明插桩导致，也不自动放行或补样本；仍暂停 |
| 12对未观察到明显差异 | 只能写no_obvious_discrepancy_observed_in_pilot，不能据此证明无偏、相同分布或低开销；仍暂停 |
| Pilot中没有捕捉到慢态 | 记录现象未被该pilot覆盖，不能定位慢态贡献；不继续抽到出现慢态，不改变数量；仍暂停 |

ChatGPT基于证据审查可建议保留当前方案、改成较粗event/另提三臂设计或暂缓。任何改版均新方案、新run和新Pilot审批，不在原数据中静默切换。只有负责人明确批准当前冻结方案的Window1后才可执行；Window2仍须Window1独立审查后再次批准。没有任何Pilot分支自动启动正式窗口。

## 9. 下一步与尚未解决事项

本轮文档交付后暂停。待ChatGPT审查本v2.1并由用户选择下一步，当前没有任何实施/编译/访问H20/运行授权。

**历史推断硬边界：只要Cohort B原始metrics及其infer二进制/构建映射未取得，未来A/B结果只适用于本次新冻结源码、profile、二进制及记录环境。** 不能将新构建的相似约27ms慢峰追溯认定为历史B的CPU/复制/kernel/调度根因，不称逐字节复现、不能覆盖B指标或图片。即使日后恢复匹配历史二进制，身份验证也不自动补齐当时的设备/调度/阶段计时；历史因果归属仍需另行证据和审查。


尚缺：历史B具体binary/metrics证据；新实际工具链路径/版本及完整生成命令；真实设备UUID/PCI/环境/属性的可用性；共同host时间戳开销本身；stage插桩是否扰动态分布；慢态根因。所有这些均不得由本轮静态分析填成已验证事实。

## 附录：完整预注册顺序

顺序沿用v1，不新增进程。各CSV行末一个LF，SHA256按ASCII CSV含LF计算。完整列表优先于不同Python版本重新洗牌；seed仅记录生成过程。

### Pilot

- seed: None; pairs: 12; AB: 6; BA: 6
- order_csv_sha256: `83870828e02291378bae1d5f204347cc21c9d741070ab8e0ff8de905b5608316`

```text
AB,BA,BA,AB,BA,AB,AB,BA,AB,BA,AB,BA
```

### Window 1

- seed: 2026110601; pairs: 101; AB: 51; BA: 50
- order_csv_sha256: `c035c5df0e165b27c6a29b042171a8668f7158135e4b7ba8af9bfb2ee7ef9840`

```text
BA,AB,AB,BA,BA,AB,BA,AB,BA,BA,AB,AB,BA,AB,AB,BA,AB,BA,BA,AB,BA,AB,BA,AB,AB,BA,AB,BA,AB,AB,BA,BA,AB,BA,AB,BA,BA,AB,BA,AB,BA,BA,AB,AB,AB,AB,BA,BA,AB,BA,BA,AB,BA,AB,AB,BA,BA,AB,AB,BA,BA,BA,AB,AB,AB,BA,BA,AB,BA,BA,AB,AB,BA,AB,BA,AB,AB,BA,BA,AB,AB,BA,BA,AB,BA,BA,AB,AB,AB,BA,AB,BA,BA,BA,AB,AB,AB,AB,BA,BA,AB
```

### Window 2

- seed: 2026110602; pairs: 101; AB: 50; BA: 51
- order_csv_sha256: `bf38066c6ef6af71474ef30a4479d74ee85394bea2787b41af618d7ffc8fd149`

```text
BA,BA,AB,AB,BA,AB,AB,BA,BA,AB,BA,AB,AB,BA,BA,AB,BA,BA,AB,AB,AB,BA,AB,BA,BA,AB,AB,BA,AB,AB,BA,BA,BA,BA,AB,AB,AB,AB,BA,BA,BA,AB,AB,BA,BA,AB,AB,BA,AB,BA,BA,AB,AB,BA,BA,AB,BA,AB,BA,AB,AB,BA,BA,AB,AB,BA,AB,BA,BA,AB,AB,BA,AB,BA,BA,AB,AB,BA,AB,BA,BA,AB,AB,BA,BA,BA,AB,AB,BA,AB,BA,AB,BA,AB,AB,BA,BA,BA,AB,AB,BA
```

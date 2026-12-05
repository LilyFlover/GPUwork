# OpenCL、OpenACC、OpenMP、MPI 与 Multi-GPU 编程模型

- 版本：v0.1
- 日期：2026-12-05（Asia/Shanghai）
- 类型：课程知识笔记（周07.pdf 第六课课堂讲义）
- 考试相关性：高（课程讲义明确覆盖四种并行模型、Multi-GPU 和 MPI+CUDA；目前没有教师直接指出这些具体 API 题必考）
- 课堂来源：周07.pdf（155 页）：
  - OpenCL：pp.4–33。
  - OpenACC：pp.35–57。
  - OpenMP：pp.60–70。
  - Multi-GPU CUDA / OpenMP / Cooperative Groups：pp.72–100。
  - MPI：pp.103–130、147。
  - MPI + CUDA / Stencil / halo exchange：pp.131–146。
- 重要边界：本文按课堂 PPT 的模型和 API 示例整理，不把某个版本的 OpenCL/OpenACC/OpenMP/MPI 细节扩展为未讲授的现代标准内容。尤其 Multi-GPU 章节中的 OpenMP 是用主机线程管理多个 CUDA GPU，不等同于 OpenMP target offload。

## 1. 四种并行编程模型先分清楚

| 模型 | 并行基本单位 | 内存模型 | 主要通信/同步 | 程序员主要表达 |
|---|---|---|---|---|
| OpenCL | Work-item / Work-group | Global / Constant / Local / Private | Work-group 内 barrier/fence；不同 Work-group 不能在 Kernel 内同步 | 显式 Kernel + NDRange |
| OpenACC | Gang / Worker（课件重点） | 由编译器管理数据移动与设备映射 | 课件指出当前模型不向程序员暴露线程间同步 | 编译器指令 / pragma |
| OpenMP | Thread / Team | 单机共享内存 | barrier / critical / single | 在串行代码上添加 directives |
| MPI | Process / Rank | 分布式进程本地内存 | Send/Recv、Barrier、Broadcast、Reduce、Gather、Scatter | 显式消息传递 |

与 CUDA 对照：
- CUDA：Grid / Block / Thread。
- OpenCL：NDRange / Work-group / Work-item。
- OpenACC：课件用 Gang / Worker 对照 Block / Thread。
- OpenMP：共享内存线程并行，不是 CUDA Grid/Block 的直接替代。
- MPI：分布式进程并行，进程间通过消息交换数据。

## 2. OpenCL：跨设备的数据并行模型

课堂来源：周07.pdf pp.4–33。

### 2.1 设计目标与执行模型

- OpenCL 由 Apple 发起、由 Khronos Group 维护，是面向 CPU、GPU、DSP、FPGA 等设备的跨平台并行 API。
- OpenCL host code 与 device kernel 分工：Host C 代码执行串行或适度并行工作；Device SPMD Kernel 执行高度并行部分。
- 一个 Kernel 在一组 Work-items 上执行；所有 Work-items 运行同一份 Kernel 代码，通过自己的 ID 计算地址和控制分支。

### 2.2 NDRange、Work-group、Work-item

课件与 CUDA 的概念映射（p.7）：

| OpenCL | CUDA 对照 |
|---|---|
| NDRange（index space） | Grid |
| Work-item | Thread |
| Work-group | Block |
| Kernel | Kernel |

索引函数（pp.8–11）：
- get_global_id(0)：Work-item 在 x 维的全局 ID，对应 CUDA 的 blockIdx.x*blockDim.x+threadIdx.x。
- get_local_id(0)：Work-item 在当前 Work-group 内的局部 ID，对应 threadIdx.x。
- get_global_size(0)：NDRange 在 x 维的总大小，对应 gridDim.x*blockDim.x。
- get_local_size(0)：Work-group 在 x 维的大小，对应 blockDim.x。

### 2.3 Work-group 是协作边界

周07.pdf pp.10、13：

- 同一 Work-group 内的 Work-items 可通过 Shared/Local Memory 和 barrier synchronization 协作。
- 同一 Work-group 可使用 barriers 或 memory fences。
- 不同 Work-groups 在同一个 Kernel 执行期间不能彼此同步；课件指出它们只能在 Kernel 结束后通过下一次 Kernel 执行形成全局阶段边界。

这与 CUDA Block 内同步、跨 Block 不能依赖普通 __syncthreads 的边界相似。

### 2.4 OpenCL 设备内存类型

周07.pdf p.17：

| OpenCL Memory | 课件描述 | CUDA 对照 |
|---|---|---|
| Global | 所有 Work-items 可读写，容量大、速度较慢，部分设备可缓存 | Global Memory |
| Constant | Host 动态分配，Device 只读 | Constant Memory |
| Local | Work-group 内共享读写 | Shared Memory |
| Private | 单 Work-item 私有读写 | Registers / Local Memory |

注意：OpenCL 的 Local Memory 对应 CUDA Shared Memory；不是 CUDA 的 Local Memory（寄存器溢出空间）。名称相似但含义不同。

### 2.5 Host API 流程

课堂来源：周07.pdf pp.18–32。

1. Platform/Device：枚举目标设备。
2. Context：包含一个或多个 Device；Memory Objects 关联 Context，而不是只绑定一个 Device。
3. Command Queue：每个 Device 需要自己的 Work Queue；内存拷贝和命令提交关联到具体队列。
4. Program/Kernel：从源代码创建 Program、Build，再创建 Kernel。
5. Buffer：通过 clCreateBuffer 创建设备内存对象。
6. Kernel 参数：通过 clSetKernelArg 设置参数。
7. Launch：通过 clEnqueueNDRangeKernel 提交 NDRange。
8. Event/Wait：可使用 Event 和 clWaitForEvents 等待命令完成。
9. Readback/Release：通过 clEnqueueReadBuffer 取回结果，释放 Memory Objects。

课件示例 API 名称按其原文保留；具体版本兼容性不在本笔记范围内。

## 3. OpenACC：用指令描述并行意图

课堂来源：周07.pdf pp.35–57。

### 3.1 基本定位

- OpenACC 提供 compiler directives（pragmas）、library routines 和 environment variables。
- 可用于 Fortran、C、C++ 的数据并行程序，目标设备包括 GPU 和 CPU。
- 程序员可以先写串行程序，再逐步添加 OpenACC directives。
- Kernel 生成、数据分配和数据传输等细节主要交给 OpenACC Compiler。

向量加法的课件模式：

~~~cpp
#pragma acc parallel loop copyin(input1[0:inputLength], input2[0:inputLength]) copyout(output[0:inputLength])
for (int i = 0; i < inputLength; ++i) {
    output[i] = input1[i] + input2[i];
}
~~~

### 3.2 Parallel / Loop / Gang / Worker

- parallel construct：声明一个并行区域，可指定 num_gangs 和 num_workers。
- loop construct：把循环迭代分配给并行层级。
- 课件用 Gang 对照 CUDA Block，用 Worker 对照 CUDA Thread。
- loop gang：把循环迭代分配给 Gangs。
- loop worker：在 Gang 内进一步分配给 Workers。
- num_gangs(1024)、num_workers(32) 等是课件例子，不是所有设备的固定配置。

### 3.3 Parallel Construct 与 Kernels Construct

周07.pdf pp.48–57：

- parallel：程序员明确指出某区域/循环可并行，编译器据此生成并行执行；相对更 prescriptive。
- kernels：程序员标记一个代码区域，编译器分析其中可并行的循环并决定如何生成一个或多个 Kernels；更 descriptive，编译器有更大自由度。
- 课件指出 OpenACC 的某些 pragma 是提示，编译器可能无法完全按提示实现；性能很依赖编译器质量。
- 课件 p.45 说明其讲授的 OpenACC Device Model 当前不向程序员暴露线程间同步。

不要把 OpenACC pragma 当成“逐线程 CUDA Kernel 代码”；它把更多映射决策交给编译器。

## 4. OpenMP：单机共享内存线程并行

课堂来源：周07.pdf pp.60–70。

### 4.1 基本定位

- OpenMP 是基于 Multithreading 和 Shared Memory 的并行编程模型。
- 通过在串行代码中添加 directives，由支持 OpenMP 的编译器生成并行代码。
- 课件强调其跨系统可移植性，但把它定位为单台计算机内使用多个处理器/核心的模型。

### 4.2 常见 Directive

~~~cpp
#pragma omp parallel
{
    foo();   // parallel region 中的代码由 team 中各线程执行
}

#pragma omp parallel for
for (int i = 0; i < n; ++i) {
    c[i] = a[i] + b[i];
}
~~~

变量数据范围（p.64）：
- shared：区域中所有线程可访问同一变量。
- private：每个线程拥有自己的变量副本，不自动初始化。
- firstprivate：类似 private，但用进入并行区域前的值初始化。
- lastprivate：课件列出的数据共享属性之一；p.64 只列出名称，没有进一步解释其语义，因此本笔记不扩展其细节。

同步（pp.65–66）：
- 并行区域默认在结束处等待；nowait 可改变相应等待行为。
- omp barrier 是 Team 内同步点；课件将其与 CUDA __syncthreads 作类比，但作用范围是当前 OpenMP Team，而不是 CUDA Block。
- critical：同一时刻只允许一个线程执行关联代码块。
- single：Team 中只有一个线程执行关联代码块。

### 4.3 编译与运行时 API

周07.pdf pp.67–70：
- omp_set_num_threads：设置后续并行区域期望使用的线程数。
- omp_get_num_threads：查询当前并行区域的线程数；课件还列出查询线程 ID 的 API。
- GCC/Clang 示例使用 -fopenmp。
- NVCC 示例通过 -Xcompiler -fopenmp 把 OpenMP 编译选项传给 Host Compiler。
- 课件指出未启用 OpenMP 编译选项时，编译器通常会忽略这些 pragmas。

## 5. Multi-GPU：OpenMP 主机线程管理多个 CUDA GPU

课堂来源：周07.pdf pp.72–100。

**这部分不是 OpenMP target offload。**课件展示的是多个 CPU Host Threads 通过 CUDA Runtime 分别选择 GPU、创建 Stream、分配内存并发射 Kernel。

### 5.1 Device 选择是 Host-thread 局部状态

- cudaSetDevice(dev)：设置当前 Host Thread 后续 CUDA 设备操作使用的 GPU。
- p.72 明确说明：在一个 Host Thread 中设置 Device，不会替另一个 Host Thread 设置 Device，也不会影响此前已经提交的异步调用。
- cudaGetDevice：查询当前 Host Thread 的活动设备。
- cudaGetDeviceCount：查询系统中 CUDA-capable devices 数量。
- cudaMalloc/cudaHostAlloc 等分配操作需要先选择对应 Device；Unified Memory 有课件列出的例外条件。

### 5.2 GPU 间数据传输

周07.pdf pp.79–88 列出三种方式：

1. 显式 Peer Transfer：cudaMemcpyPeerAsync，明确指定源/目标指针和设备 ID，异步执行。
2. 通过 Unified Addressing 的 cudaMemcpy：课件示例使用 cudaMemcpyDefault。
3. Implicit Peer Access：由 Driver 处理，不需要显式复制。

课件提醒：并非每个系统都支持所有方式。

相关 API：
- cudaDeviceCanAccessPeer：检查设备 B 是否能访问设备 A；方向需分别确认。
- cudaDeviceEnablePeerAccess：在当前活动设备上启用对 Peer Device 的访问。
- cudaDeviceDisablePeerAccess：关闭 Peer Access。

### 5.3 Batch Processing 与 Cooperative Patterns

周07.pdf pp.89–95：

- Batch Processing：多个 GPU 执行彼此独立的任务或同一任务的不同数据块，通常容易扩展。
- Cooperative Pattern：不同 GPU 上的任务需要交换数据或同步，不能简单地把任务数量均分就结束。
- 课件建议流程：先并行执行、再 Profiling、分析并移除瓶颈。
- OpenMP + CUDA 示例：获取 Device Count，创建每个设备的 Stream，使用 omp parallel for 为不同 Device 设置 cudaSetDevice 并启动 Kernel。
- 不同 Stream 的同步示例通过 cudaStreamSynchronize，再使用 omp barrier 汇合 Host Threads。

### 5.4 Multi-GPU Cooperative Groups

周07.pdf pp.96–100 的课件约束：

- Cooperative Groups 是 CUDA C++ 的高层同步抽象，覆盖 Thread、Block、Grid 和 Device 粒度。
- 课件列出的 Multi-GPU cooperative sync 要求：设备 Compute Capability 相同且不低于 6；所有设备执行同一个 Kernel。
- 需要 cooperative_groups.h、独立编译/链接并使用 -rdc=true；课件还要求关闭 MPS，并检查 CU_DEVICE_ATTRIBUTE_COOPERATIVE_MULTI_DEVICE_LAUNCH。
- 通过 cudaLaunchCooperativeKernelMultiDevice 启动；Kernel 内使用 multi_grid_group / multi_grid.sync() 做 Multi-Device 同步。

这些是该课件对应 Cooperative Multi-Device Launch 的条件，不是所有 Multi-GPU 程序都必须使用 Cooperative Groups。

## 6. MPI：分布式内存与消息传递

课堂来源：周07.pdf pp.103–130、147。

### 6.1 Process / Rank / Communicator

- MPI 面向 Cluster 中多个 Processes。
- 每个 Process 计算输出的一部分；进程间通过消息通信，并可显式同步。
- 课件对比：Process Parallelism 使用本地内存并需要显式通信，可扩展到多台计算机；Thread Parallelism 使用共享内存，课件以 OpenMP 为例并限定在单台计算机。
- MPI_COMM_WORLD：课件示例中包含所有已分配进程的 Communicator。
- MPI_Init：初始化 MPI。
- MPI_Comm_rank：查询当前进程在 Communicator 中的 Rank。
- MPI_Comm_size：查询 Communicator 中的进程数。

### 6.2 Point-to-Point Communication

周07.pdf pp.107–110：

- MPI_Send：指定发送缓冲区、元素数、数据类型、目标 Rank、Tag 和 Communicator。
- MPI_Recv：指定接收缓冲区、最大元素数、数据类型、源 Rank、Tag、Communicator 和 Status。
- Tag 用于区分消息类型/用途；Communicator 定义消息所在进程组。

### 6.3 Barrier 与 Collective Communication

周07.pdf pp.115–116、147：

- MPI_Barrier：调用进程等待，直到 Communicator 中所有成员都进入同一 Barrier。
- p.147 列出 Collective Communication：Barrier、Broadcast、Reduce、Gather、Scatter。
- MPI_Barrier 是进程组同步，不是 CUDA Block 内的 __syncthreads，也不是 OpenMP Team barrier。

### 6.4 Vector Addition：Server / Compute Processes

周07.pdf pp.105–117：

1. Server Process 初始化输入向量并确定 Compute Processes。
2. Server 将不同数据分块通过 MPI_Send 分发。
3. Compute Processes 用 MPI_Recv 接收各自数据并计算局部 Vector Addition。
4. 进程在 MPI_Barrier 等待计算阶段完成。
5. Compute Processes 将局部结果 MPI_Send 回 Server。
6. Server 使用 MPI_Recv 收集各进程结果。

这是课件的 Master/Worker 分布式数据并行示例。

### 6.5 Stencil：Domain Decomposition 与 Halo/Ghost

周07.pdf pp.119–130、132–146：

- 3D Stencil 将 Volume 沿 Z 轴拆成多个 Tiles/子域。
- Stencil 计算存在邻域依赖；每个子域需要相邻子域的 Ghost/Halo 数据。
- Server Process 将包含边界重叠数据的子域发送给 Compute Processes。
- Compute Process 在 Host 侧接收 MPI 数据，再通过 cudaMemcpy 把数据送到 Device。
- 计算完成后收集结果并去除 Halo 区域。

### 6.6 MPI + CUDA 的通信路径与计算重叠

周07.pdf pp.131–145：

- p.133 概念图给出 MPI Process 与 Device 之间的数据交换。
- 后续详细 Stencil 示例（pp.136–145）使用 Host Buffers、MPI_Sendrecv、CUDA Streams 和 cudaMemcpyAsync。
- 进程先计算需要交换的边界区域，再计算内部区域；将边界数据从 Device 拷回 Host，使用 MPI_Sendrecv 与左右邻居交换 Halo，再把接收的 Halo 拷回 Device。
- p.144 的示例使用两个方向的 MPI_Sendrecv，分别交换左/右边界。
- p.145 再汇总不含 Halo 的有效输出。

**证据边界：**课件的详细示例是显式 Host staging（D2H → MPI → H2D），不能据此声称使用了 GPU-aware MPI 或 MPI 直接访问 CUDA Device Pointer。p.133 的概念图不替代后续详细代码的具体缓冲区语义。

## 7. 四种模型与 Multi-GPU 的常见混淆

1. OpenCL Work-item 不是 OpenMP Thread；前者属于 Device NDRange，后者属于 Host/共享内存 Team。
2. OpenCL Work-group 类似 CUDA Block；同组可同步，不同组不能在同一 Kernel 中同步。
3. OpenACC 的 Gang/Worker 是编译器抽象，不等同于程序员直接控制 CUDA Block/Thread 的全部语义。
4. OpenMP 的共享内存模型和 MPI 的分布式进程模型不同；前者共享地址空间，后者显式发送/接收消息。
5. Multi-GPU + OpenMP：OpenMP Host Threads 分别选择和管理 CUDA Devices；不是 MPI。
6. MPI + CUDA：MPI Processes 分布在节点上，每个进程管理 GPU；课件示例通过 Host Buffer 和 MPI 消息交换 Halo。
7. Cooperative Multi-Device Launch 是 CUDA Cooperative Groups 的特殊同步机制，不是普通 CUDA Kernel launch 的默认行为。
8. OpenMP barrier、MPI_Barrier、OpenCL Work-group barrier、CUDA __syncthreads 的同步参与者范围不同，不能互换。

## 8. GENERATED 自测题（非教师原题）

1. 写出 OpenCL NDRange、Work-group、Work-item 与 CUDA Grid、Block、Thread 的映射。
2. 为什么 OpenCL 不允许不同 Work-groups 在同一 Kernel 执行期间直接同步？
3. OpenACC 的 parallel construct 与 kernels construct 在“谁决定并行化细节”上有什么区别？
4. OpenMP parallel 与 parallel for 的作用分别是什么？shared/private/firstprivate 有什么区别？
5. OpenMP 的 Host Threads 管理多个 CUDA GPU 时，为什么每个线程都需要正确调用 cudaSetDevice？
6. 区分 Batch Multi-GPU 与 Cooperative Multi-GPU。
7. MPI_COMM_WORLD、Rank、Size、Send、Recv、Barrier 分别表达什么？
8. 3D Stencil 分区后为什么需要 Halo/Ghost 数据？
9. 课件中的 MPI+CUDA 示例为什么需要 D2H、MPI 交换和 H2D？
10. OpenCL Work-group barrier、OpenMP barrier、MPI_Barrier 和 CUDA __syncthreads 的参与者范围有何不同？

## 9. 来源

- [周07.pdf](Project Sources: 周07.pdf)，PDF pp.4–33：OpenCL。
- [周07.pdf](Project Sources: 周07.pdf)，PDF pp.35–57：OpenACC。
- [周07.pdf](Project Sources: 周07.pdf)，PDF pp.60–70：OpenMP。
- [周07.pdf](Project Sources: 周07.pdf)，PDF pp.72–100：Multi-GPU CUDA / OpenMP / Cooperative Groups。
- [周07.pdf](Project Sources: 周07.pdf)，PDF pp.103–130、147：MPI。
- [周07.pdf](Project Sources: 周07.pdf)，PDF pp.131–146：MPI + CUDA / Stencil Halo Exchange。

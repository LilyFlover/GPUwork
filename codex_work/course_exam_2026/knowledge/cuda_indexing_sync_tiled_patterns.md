# CUDA 线程索引、同步与 Tiled Parallel Patterns

- 版本：v0.1
- 日期：2026-12-05（Asia/Shanghai）
- 类型：课程知识笔记（NVIDIA GPU Teaching Kit 课堂 PPT + NutShellGPU 教师编程模型规格）
- 考试相关性：高（CUDA 编程与同步属于课程第 7–9 周范围；课堂多处给出索引、矩阵乘法、卷积和边界处理代码；尚无教师直接声明这些具体代码题必考）
- 课堂来源：04周.pdf pp.24–28、48–52、82–86、107、114–116、120–133；周05.pdf pp.4–14、44–64、68–73、79–88。
- 教师架构来源：NutShellGPU_spec/01_编程模型与ABI.md §§1–3、7；NutShellGPU_spec/04_存储系统微结构.md §§2、13。
- 重要边界：课程 PPT 的 32-thread Warp 和 Gitee NutShellGPU 的固定 32-lane Warp 是教学模型条件。CUDA 编程接口的抽象与具体 GPU 的执行细节要分开；NutShellGPU 的 3D 线性化公式和同步指令语义是该教师模型规格。

## 1. CUDA 执行模型：Host、Kernel、Grid、Block、Thread

### 1.1 Host/Device

04周.pdf pp.24–27 的基本流程：

1. Host（CPU）执行串行代码，分配和初始化数据。
2. Host 启动 Device Kernel。
3. 一个 Kernel 由 Grid 中大量线程执行；线程执行同一份程序代码，但通过索引选择各自的数据和控制路径。
4. Grid 完成后 Host 继续执行并取回结果。

课程把它描述为 heterogeneous host + device、device 侧 SPMD kernel。

### 1.2 Grid / Block / Thread

- Grid：一次 Kernel launch 的线程集合。
- Block（NutShellGPU 称 CTA）：可协作的线程组。
- Thread：执行 Kernel 代码的标量线程。
- Warp：硬件调度/执行单位；课堂示例使用 32-thread Warp，但 PPT 同时提醒 Warp 大小属于实现细节，未来代际可能变化。

04周.pdf p.27 说明同一个 Block 内线程可通过 Shared Memory、atomic operations 和 barrier synchronization 协作；不同 Block 不进行这种直接的 Block 内协作。跨 Block 的通信与同步边界见第 5 节。

## 2. 线程索引与地址计算

### 2.1 一维 Grid / Block

04周.pdf p.26 的全局线程索引：

~~~cpp
int i = blockIdx.x * blockDim.x + threadIdx.x;
~~~

含义：
- blockIdx.x：当前 Block 在 Grid 的 x 坐标；
- blockDim.x：每个 Block 的 x 方向线程数；
- threadIdx.x：线程在当前 Block 的 x 坐标。

向量加法示例：

~~~cpp
if (i < n) {
    C[i] = A[i] + B[i];
}
~~~

若每个 Block 256 threads，Grid 大小可写为：

~~~cpp
dim3 grid((n - 1) / 256 + 1, 1, 1);
dim3 block(256, 1, 1);
~~~

ceil-divide 的目的，是让 Grid 覆盖全部元素；尾部超出 n 的线程必须通过边界条件保护。

### 2.2 二维 Grid / Block

04周.pdf pp.48–52：

~~~cpp
int Row = blockIdx.y * blockDim.y + threadIdx.y;
int Col = blockIdx.x * blockDim.x + threadIdx.x;

if (Row < height && Col < width) {
    out[Row * width + Col] = 2.0f * in[Row * width + Col];
}
~~~

- x 维对应列 Col。
- y 维对应行 Row。
- C/C++ 二维数组是 Row-major，最后一维（Col）连续。
- 若图像宽高为 n、m，课堂示例使用 16×16 Block：

~~~cpp
dim3 block(16, 16, 1);
dim3 grid((n - 1) / 16 + 1, (m - 1) / 16 + 1, 1);
~~~

### 2.3 Pitch 与实际行跨度

周05.pdf pp.68–71：

- 为使每行从 DRAM burst 边界开始，二维矩阵可能在每行末尾填充 padding。
- width 是有效列数，pitch 是相邻两行起始地址的元素跨度，二者可能不同。
- 地址应按 Row * Pitch + Col 计算，而不是无条件使用 Row * width + Col。
- 课程实验的 wbImage_t 为简化处理，规定 pitch = width * channels，没有额外 padding；不能把实验简化条件泛化到所有图像分配器。

### 2.4 多维线程线性化与 Warp Lane

课堂来源：周05.pdf pp.5–6。

- 多维 Thread Block 先按 Row-major 线性化：x 维最快，其次 y，最后 z。
- 线性化后再切分 Warp；同一 Warp 内线程号连续递增，Warp 0 从 Thread 0 开始。
- PPT 明确提醒：不要依赖 Warp 内部或 Warp 之间的执行顺序；线程之间有依赖时需要同步。
- PPT 还提醒 Warp 大小可能随硬件代际变化。

NutShellGPU 01 册 §2 给出该教学模型的精确公式。设 blockDim=(Dx,Dy,Dz)、gridDim=(Gx,Gy,Gz)：

~~~text
linear_tid = tx + Dx*(ty + Dy*tz)
linear_cta = bx + Gx*(by + Gy*bz)
B           = Dx*Dy*Dz
global_tid  = linear_cta*B + linear_tid

warp_id_in_cta = linear_tid / 32
lane            = linear_tid % 32
~~~

NutShellGPU 的 Warp 固定为 32 lanes，成员静态形成、生命周期内不变；不满 32 的尾 Warp 中不存在的 Lane 永久 inactive。这些是 NutShellGPU 模型约束，不应与 CUDA API 对所有未来 GPU 的实现保证混为一谈。

## 3. 变量与存储空间的可见范围

04周.pdf pp.82–86：

| 变量/存储 | 可见范围 | 生命周期（课堂表述） |
|---|---|---|
| Automatic / Register | 单 Thread | Thread |
| Shared | 同一个 Block | Block |
| Global | Grid / Host 可访问 | Application |
| Constant | Grid 只读 | Application |

Shared Memory：
- 由 Kernel 源码显式声明；
- 一个 SM 内有 Shared Memory；
- Block 内线程可共享；
- 生命周期随 Block；
- 属于 scratchpad，使用 load/store 指令访问。

不要把 Shared Memory 当成全 Grid 共享内存，也不要把 Register 当成 Block 共享变量。

## 4. Tiled Matrix Multiplication：共享数据复用

课堂来源：04周.pdf pp.88–118，重点 pp.107、109–116。

### 4.1 为什么 Tiling

朴素矩阵乘法中，多个输出元素会反复读取相同的输入矩阵元素。Tiling 将当前计算所需的输入子块从 Global Memory 加载到 Shared Memory，让 Block 内多个线程复用这些数据，减少重复 Global Memory 访问。

### 4.2 课堂 Kernel 的核心步骤

每个 Thread 负责一个输出元素 P[Row,Col]：

~~~cpp
int bx = blockIdx.x, by = blockIdx.y;
int tx = threadIdx.x, ty = threadIdx.y;
int Row = by * blockDim.y + ty;
int Col = bx * blockDim.x + tx;

__shared__ float ds_M[TILE_WIDTH][TILE_WIDTH];
__shared__ float ds_N[TILE_WIDTH][TILE_WIDTH];

float Pvalue = 0.0f;

for (int p = 0; p < Width / TILE_WIDTH; ++p) {
    // Collaborative load into shared memory
    ds_M[ty][tx] = M[Row * Width + p*TILE_WIDTH + tx];
    ds_N[ty][tx] = N[(p*TILE_WIDTH + ty) * Width + Col];

    __syncthreads();

    for (int i = 0; i < TILE_WIDTH; ++i) {
        Pvalue += ds_M[ty][i] * ds_N[i][tx];
    }

    __syncthreads();
}

P[Row * Width + Col] = Pvalue;
~~~

两个屏障分别保护：
1. Shared Tile 完成加载后，才开始使用；
2. 本轮计算全部完成后，才允许下一轮覆盖 Shared Tile。

该代码是课堂给出的方形矩阵、尺寸能整除 TILE_WIDTH 时的基本模式；任意尺寸的边界处理见第 6 节。

## 5. 同步、原子与内存栅栏

### 5.1 __syncthreads() / BAR.SYNC

04周.pdf p.107：

- __syncthreads() 同步同一 Block 内的线程。
- Block 中所有线程都必须到达屏障，任何线程才能继续。
- 常用于 Tiled Algorithm：确保输入 Tile 已加载，以及确保 Tile 已被全部消费。

NutShellGPU 01 册 §7.1 的 BAR.SYNC：
- CTA 内有效 Lane/Thread 到达后等待；
- 当该 CTA 的全部有效线程到达时，等待者一起释放；
- Barrier 必须由 CTA 所有线程无条件到达；若放在分歧分支中，导致部分线程不抵达，则属于未定义行为（该模型默认可能死锁）。

**因此不要把 __syncthreads() 放进只有部分线程会进入的条件分支。**输出边界判断可以控制计算/Store，但不能让部分线程跳过 Block barrier。

### 5.2 Atomic 与 MEMBAR

课堂 04周.pdf p.27 提到 Block 内协作可使用 atomic operations；更完整语义来自 NutShellGPU 01 册 §7：

- ATOM 支持 Global 与 Shared 地址空间；Global 在 ROP/L2 路径串行化，Shared 在 NSM 内串行化。
- 同一地址的多个 Atomic 逐个串行；顺序未定义，但每个 Atomic 操作不可分割。
- CAS 返回旧值；RED 变体只做归约、不返回旧值。

MEMBAR 是内存顺序约束，不是线程会合屏障：

| 指令 | NutShellGPU 规格中的顺序范围 |
|---|---|
| MEMBAR.CTA | 本线程此前 Shared/Global 访问对本 CTA 线程先于后续访问可见 |
| MEMBAR.GL | 本线程此前 Global 访问对全设备其他线程先于后续访问可见 |
| MEMBAR.SYS | 在 GL 基础上增加 Host 可见顺序 |

规格明确：栅栏只约束顺序，不等待其他线程；没有获取端配合时不构成同步，获取端需要 Atomic 或 BAR.SYNC。

### 5.3 跨 CTA 边界

NutShellGPU 01 册 §2.2：

- 同 CTA：通过 Shared Memory + BAR.SYNC 协作。
- 跨 CTA：通过 Global Memory 通信；同步依赖 Atomic 和 MEMBAR。
- NutShellGPU 基线不提供 Grid-level barrier；不能假设不同 CTA 同时驻留或锁步执行。
- L1D 不保证跨 NSM 一致性；跨 CTA 可写共享数据必须遵循规格的 Global/L2、Atomic 与 Fence 规则。

## 6. 任意尺寸与 Tile Boundary Conditions

课堂来源：04周.pdf pp.120–133。

### 6.1 三种条件必须分开

对 Tiled Matrix Multiplication，分别判断：
1. M Tile load 是否越界；
2. N Tile load 是否越界；
3. 输出 P[Row,Col] 是否有效。

这三个条件不同，不能用同一个 if (Row < Width && Col < Width) 代替所有判断。

### 6.2 越界输入填 0

04周.pdf pp.126–130：

- 要加载的输入元素在有效范围内：正常读取。
- 超出有效范围：不读越界地址，而是把对应 Shared Tile 元素写成 0。
- 0 不会对后续乘加的有效输出产生贡献。

例如：

~~~cpp
if (Row < Width && p*TILE_WIDTH + tx < Width)
    ds_M[ty][tx] = M[Row*Width + p*TILE_WIDTH + tx];
else
    ds_M[ty][tx] = 0.0f;

if (p*TILE_WIDTH + ty < Width && Col < Width)
    ds_N[ty][tx] = N[(p*TILE_WIDTH + ty)*Width + Col];
else
    ds_N[ty][tx] = 0.0f;

__syncthreads();
~~~

线程即使不负责有效输出元素，也可能需要参与加载其他线程计算所需的 Tile 数据；不能简单让所有无效输出线程提前 return。

### 6.3 输出计算与 Store

只有 Row < Width && Col < Width 的线程计算/写回有效输出；但所有 CTA 线程仍须按一致控制流参与 Tile 加载和必要的屏障。

**来源核查：**04周.pdf p.131 的文本提取在 __syncthreads() 之前显示了关闭输出有效性 if 代码块的右花括号，随后屏障仍位于外层 tile 循环内。因此，按当前提取出的代码顺序，屏障是在输出条件之外执行的，与 p.107“同一 Block 所有线程必须到达屏障”的规则一致。当前没有证据表明教师在 p.131 将屏障放进了条件分支。答题和编程仍应遵守 p.107 的全 Block barrier 规则。

## 7. Parallel Pattern：Stencil / Convolution

课堂来源：周05.pdf pp.43–64、68–73、79–88。

### 7.1 Convolution 定义

- 输出元素是若干相邻输入元素与 Mask 权重的加权和。
- Mask 定义滤波模式；课堂示例使用奇数宽度 Mask。
- 1D Convolution 常见于音频；2D Convolution 用于图像处理。
- 课堂把 Image Blur 作为特殊的卷积/Stencil 示例。

### 7.2 Boundary / Ghost Elements

周05.pdf pp.48–50、52–54：

- 输出靠近数组边缘时，Mask 可能覆盖输入范围之外的 Ghost Elements。
- 课堂列举不同边界策略，如 0、复制边界值。
- p.49–50 的 1D 基本 Kernel 采用“越界输入视为 0”的策略。
- p.53 的 2D Kernel 对 curRow、curCol 做范围检查，只累加有效像素。

边界策略由题目/算法定义；不要默认所有卷积都采用 zero padding。

### 7.3 Tiled Convolution 与 Halo

周05.pdf pp.56–64：

- 相邻输出元素会重复使用重叠的输入元素。
- 若一个 Block 计算 O_TILE_WIDTH 个输出，Mask 宽度为 MASK_WIDTH，所需输入 Tile 宽度为：

~~~text
INPUT_TILE_WIDTH = O_TILE_WIDTH + MASK_WIDTH - 1
~~~

- 可以选择 Block 大小等于输出 Tile：所有线程计算输出，但部分线程可能需要多加载一个输入元素。
- 也可以选择 Block 大小等于输入 Tile：每线程加载一个输入，但部分线程不负责输出计算。
- 越界输入元素写 0 到 Shared Memory。
- p.64 示例：O_TILE_WIDTH=1020、MASK_WIDTH=5、BLOCK_WIDTH=O_TILE_WIDTH+4。

### 7.4 2D 图像 Pitch 与 Constant Mask

周05.pdf pp.68–73：

- 二维图像行可以带 padding，pitch 可能大于 width。
- 课堂实验为了简化设置 pitch = width * channels。
- Convolution Mask 被 Warp 中线程重复读取且不修改；课堂说明可使用 Constant Memory 缓存和 Warp 同址广播。
- p.73 示例使用 const float __restrict__ *M 说明 Mask 参数可被编译器视为适合常量缓存的只读数据。

### 7.5 数据复用与访存减少估算

周05.pdf pp.79–88：

1D Tiled Convolution：
- 每个输入 Tile 加载 O_TILE_WIDTH + MASK_WIDTH - 1 个元素。
- 替代原本 O_TILE_WIDTH * MASK_WIDTH 次 Global Memory 访问。
- 课堂给出的估算比例：

~~~text
reduction ratio =
  (O_TILE_WIDTH * MASK_WIDTH)
  / (O_TILE_WIDTH + MASK_WIDTH - 1)
~~~

该公式忽略边缘 Tile 的 Ghost Elements。p.79 示例：输出 Tile 8、Mask 5，需要加载 12 个输入元素；原本 8×5=40 次 Global 访问，估算比例 40/12≈3.3。

2D Tiled Convolution：
- 输入 Tile 每维为 O_TILE_WIDTH + MASK_WIDTH - 1。
- 课堂给出的估算比例：

~~~text
reduction ratio =
  (O_TILE_WIDTH^2 * MASK_WIDTH^2)
  / (O_TILE_WIDTH + MASK_WIDTH - 1)^2
~~~

这些是课堂的 Global Memory 访问数量估算，不是对真实运行时间的直接预测；实际性能还受 Shared Memory、Bank Conflict、占用率、边界处理和计算吞吐影响。

## 8. 常见易错点

1. 1D 和 2D 索引不能把 x/y、row/col 混用；C/C++ Row-major 中 Col 连续。
2. 使用 Pitch 时地址是 Row*Pitch+Col，不是总是 Row*width+Col。
3. 线程索引和 Warp 的线性化顺序不等于 Warp 执行先后顺序。
4. __syncthreads() 是 Block/CTA 级屏障，不是 Grid 级屏障。
5. Barrier 必须被 CTA 所有线程无条件到达；不能让部分线程 return 或跳过。
6. MEMBAR 约束内存顺序，不会等待其他线程抵达。
7. Atomic 提供单个操作的原子性，不自动替代所有数据结构所需的同步/顺序。
8. Tile load 越界、输出越界和计算有效性是不同判断；无效 Tile 元素通常应按题目边界策略填充值（课堂矩阵乘法示例填 0）。
9. Tiling 的目的在于数据复用，Coalescing 的目的是减少内存事务；二者相关但不是同一个优化。
10. 课堂中的 Tile 大小、32-thread Warp 和 NutShellGPU 的固定模型参数要按题目给定条件使用。

## 9. GENERATED 自测题（非教师原题）

1. 给定 blockDim=(16,16)、gridDim=(ceil(W/16),ceil(H/16))，写出线程的 Row、Col，并判断越界条件。
2. 对 blockDim=(Dx,Dy,Dz)，写出 NutShellGPU 的 linear_tid，并求某线程的 Warp ID 和 Lane ID。
3. 为什么 __syncthreads() 不应放在只有部分线程进入的 if 中？
4. 区分 BAR.SYNC、MEMBAR.GL 和 ATOM.ADD 各自提供的保证。
5. 若 O_TILE_WIDTH=32、MASK_WIDTH=5，1D Convolution 每个输入 Tile 需要加载多少元素？按课堂估算公式，Global Memory 访问减少比例是多少？
6. 一个二维矩阵每行有 padding，为什么必须用 pitch 而不是 width 计算行首地址？
7. 对一个边界 CTA，为什么输出无效的线程仍可能需要参与 Shared Tile 加载？

## 10. 来源

### 课堂来源

- 04周.pdf pp.24–28：Host/Device、Grid/Block/Thread、1D global thread index、Block 内合作。
- 04周.pdf pp.48–52：多维 Grid、二维图像、Row-major、PictureKernel 和 16×16 launch。
- 04周.pdf pp.82–86：CUDA memory spaces、scope/lifetime、Shared Memory。
- 04周.pdf p.107：__syncthreads() 的 Block 屏障规则。
- 04周.pdf pp.114–116：Tiled Matrix Multiplication Kernel。
- 04周.pdf pp.120–133：任意尺寸矩阵、Tile 边界条件和矩形矩阵扩展。
- 周05.pdf pp.4–6：多维 Block 线性化和 Warp 线程划分。
- 周05.pdf pp.44–54：1D/2D Convolution、Ghost Elements 与边界处理。
- 周05.pdf pp.56–64：1D Tiled Convolution 与输入/输出 Tile。
- 周05.pdf pp.68–73：Pitch、图像矩阵和 Constant Mask。
- 周05.pdf pp.79–88：Tiled Convolution 数据复用估算。

### 教师 Gitee 架构规格

- [NutShellGPU 01 册：编程模型与 ABI](https://gitee.com/gpuap/nutshellgpu/blob/master/NutShellGPU_spec/01_编程模型与ABI.md)。
- [NutShellGPU 04 册：存储系统微结构](https://gitee.com/gpuap/nutshellgpu/blob/master/NutShellGPU_spec/04_存储系统微结构.md)。

# CANN / Ascend C 编程模型复习笔记

- 版本：v0.1
- 日期：2026-12-05（Asia/Shanghai）
- 类型：大纲范围 + 华为官方文档补充
- 课堂来源状态：02周-2026秋.pdf p.6 将第11–12周列为国产 GPU 编程（华为 CANN 等）；p.16 给出 Ascend C 参考入口。目前尚未取得第11–12周教师讲义。
- 证据边界：本笔记内容来自华为官方 Ascend C 文档，属于课程范围内的外部补充，不代表教师已讲授所有 API，也不代表期末一定考具体接口名称。

## 1. CANN 与 Ascend C 的位置

- CANN 是面向昇腾计算设备的软件栈。
- Ascend C 是用于开发昇腾 AI 处理器算子的编程语言/API 体系。
- 复习时先区分软件栈与算子编程模型：CANN 是整体软件平台，Ascend C 是其中用于算子开发的重要编程接口。
- 本课程目前可确认的范围是“国产 GPU 编程（华为 CANN 等）”；具体昇腾芯片型号、CANN 版本与教师指定 API 尚未取得。

## 2. Host / Device 分工

华为官方 Ascend C 算子开发指南将算子实现拆成两个部分：

### Host 侧 Tiling

- 根据输入/输出 shape、数据类型和设备资源等信息，计算数据如何分块。
- 计算每个 Tile 的大小、需要搬运的次数/循环次数等参数。
- 将这些参数组织为 Tiling 结构体并传递给 Device Kernel。
- Tiling 主要是标量配置计算，放在 Host 侧执行。

### Device 侧 Kernel

- 读取并解析 Host 传入的 Tiling 结构体。
- 根据 Tile 参数控制输入数据搬入 Local Memory 的流程。
- 执行计算、数据搬运、内存管理和同步。
- 将结果写回目标输出。

核心理解：Host 决定“如何切分和配置”，Device Kernel 按配置完成数据搬运与并行计算。这里的 Tiling 是对有限片上存储的分块管理，不是把全部输入一次性放入片上存储。

## 3. 基础 API 与高阶 API

华为官方 Ascend C 指南中的编程模型示意区分基础 API 和高阶 API：

| 阶段 | 基础 API 示例 | 作用 |
|---|---|---|
| CopyIn | DataCopy / 格式转换 | 将输入数据搬入片上 |
| Split | LoadData / 格式转换 | 对数据做分块/布局处理 |
| Compute | Mmad 等 | 执行矩阵/向量计算 |
| Aggregate | DataCopy 等 | 聚合/整理中间结果 |
| CopyOut | DataCopy / 格式转换 | 将结果搬出 |

高阶 API 对常用算法逻辑做封装，例如 Matmul 相关接口。使用高阶 API 可以减少重复开发，但理解底层数据流仍需要掌握 CopyIn、Compute、CopyOut 等阶段。

## 4. 与 CUDA / Triton / Tile 编程的概念比较

| 维度 | CUDA SIMT | Triton / Tile DSL | Ascend C（官方文档概念） |
|---|---|---|---|
| 核心组织 | Thread / Warp / Block | Program / Tile | Host Tiling + Device Kernel |
| 数据分块 | 程序员显式组织线程与数据块 | 以 Tile 描述计算和数据访问 | Host 根据 shape/资源计算 Tiling 参数 |
| 片上数据流 | Global ↔ Shared / Register | Tile load/store 与编译器映射 | Global/Device 数据搬运至 Local Memory，再计算和搬出 |
| 计算表达 | Thread-level 指令/操作 | Tile 运算、GEMM、Reduction 等 | Vector / Matrix / Fusion 等算子范式 |
| 目标平台 | NVIDIA GPU | 依赖具体后端 | 昇腾 AI 处理器 |

注意：这些是概念层面对照，不代表 CUDA、Triton、TileLang 和 Ascend C 的 API、内存一致性或同步语义可以互换。

## 5. 考试应掌握的最小闭环

1. 解释为什么需要 Tiling：片上存储容量有限，不能一次容纳整个输入/输出。
2. 说明 Host Tiling 的输入、输出和职责：根据 shape/资源决定 Tile 参数，输出 Tiling 结构体。
3. 说明 Device Kernel 的职责：解析 Tiling 参数，循环搬运 Tile、执行计算、写回结果。
4. 说出基础算子阶段：CopyIn → Split/Load → Compute → Aggregate → CopyOut。
5. 区分高阶 API 与基础 API：高阶接口封装常见算法逻辑，基础接口暴露数据搬运/计算步骤。

## 6. 易错点

- 不要把 CANN 和 Ascend C 当作同一个概念：CANN 是软件栈，Ascend C 是算子开发编程体系。
- 不要把 Host Tiling 当作 Device Kernel 本身；它主要负责计算分块配置。
- 不要把 Tile 大小视为固定常数；通常需要根据 shape 和资源条件决定。
- 不要将 Ascend C 的 Local Memory 与 CUDA Shared Memory 的具体 API/硬件语义直接等同。
- 具体 API、硬件单元名称和同步机制以教师讲义与对应 CANN 版本官方文档为准。

## 7. 来源

- 课程大纲：02周-2026秋.pdf pp.6、16。
- 华为官方 Ascend C 编程指南（CANN Community Edition 8.2 RC1 alpha002，文档版本 01，2025-07-21）：https://www.hiascend.com/doc_center/source/zh/CANNCommunityEdition/82RC1alpha002/opdevg/Ascendcopdevg/CANN%E7%A4%BE%E5%8C%BA%E7%89%88%208.2.RC1.alpha002%20Ascend%20C%E7%AE%97%E5%AD%90%E5%BC%80%E5%8F%91%E6%8C%87%E5%8D%97%2001.pdf
- 华为官方 Ascend C 自定义算子开发指南（CANN 商用版 8.0.0，文档版本 01，2025-05-29）：https://www.hiascend.com/doc_center/source/zh/canncommercial/800/developmentguide/opdevg/Ascendcopdevg/CANN%E5%95%86%E7%94%A8%E7%89%88%208.0.0%20Ascend%20C%E8%87%AA%E5%AE%9A%E4%B9%89%E7%AE%97%E5%AD%90%E5%BC%80%E5%8F%91%E6%8C%87%E5%8D%97%2001.pdf
- 访问日期：2026-12-05。

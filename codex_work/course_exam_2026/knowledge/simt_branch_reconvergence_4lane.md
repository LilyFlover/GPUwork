# 4-lane SIMT 分支分歧与再收敛：规格推演笔记

- 版本：v0.2
- 日期：2026-12-05（Asia/Shanghai）
- 类型：GENERATED 学习笔记（依据教师公开规格/代码整理，不是教师原题或官方题解）
- 考试关联：高
- 直接考试提示：NutShellGPUbackend / GuidanceHW2Basic.md §4.1 明确写明“SIMT 宽度 4，与期末考试 4-lane 手算题同构”。
- 主要架构来源：NutShellGPU / NutShellGPU_spec/03_NSM_SIMT核心微结构.md §§4.1–4.7。
- 对照来源：NutShellGPU_hw/rtl/simt_stack.sv；NutShellGPU_sim/func/func_sim.cpp；NutShellGPU_sim/tests/t_diverge.cpp；NutShellGPU_sim/timing/cycle_sim.cpp；NutShellGPUbackend/NutShellGPU/PROGRAMMING_GUIDE.md。
- 重要边界：本笔记先按 03 册规格的状态机作概念推演；规格与当前 RTL/C++ 代码之间存在需要继续核实的细节，见第 8 节。不得把本文符号化快照说成已运行通过的测试结果。

## 1. 先读懂 4-lane mask

本例只有 Lane 0–3。按常见二进制写法，mask 从左到右显示 bit3、bit2、bit1、bit0；最低位是 Lane 0。

| mask | 活动 Lane | 数量 |
|---|---|---:|
| `1111` | L3、L2、L1、L0 | 4 |
| `1110` | L3、L2、L1 | 3 |
| `0001` | L0 | 1 |
| `1000` | L3 | 1 |
| `0110` | L2、L1 | 2 |

因此：

- `1110` 与 `0001` 不重叠，按位 OR 得到 `1111`。
- `1000` 与 `0110` 不重叠，按位 OR 得到 `1110`。
- 内层分支只发生在外层 B 路径的 3 个 Lane 中，不包含外层暂存的 L0。

不要把字符串 `1110` 误读成 Lane 0、1、2 活动；Lane 0 对应最右边的 bit。

## 2. 栈项和三层执行掩码

03 册 §4.1 定义每个 StackEntry：

~~~text
{ rpc, nextpc, mask, dflag }
~~~

- rpc：再收敛 PC，由 SSY 设置；栈底项使用 EXIT sentinel。
- nextpc：该路径下一条要执行的指令 PC。
- mask：该路径的活动 Lane。
- dflag：是否为被分歧 BRA 改写过的父项；父项置 true，普通子路径项为 false。

取指/执行看当前栈顶 TOS；TOS 的 nextpc 决定 PC，TOS 的 mask 决定当前路径的活动 Lane。

PROGRAMMING_GUIDE.md 与 FuncSim 注释给出的执行掩码关系为：

~~~text
exec_mask = tos.mask & guard_mask & lane_valid
~~~

三者不能混为一谈：

1. lane_valid：Warp 中真实存在且尚未退出的 Lane。
2. tos.mask：当前 SIMT 路径允许活动的 Lane。
3. guard_mask：当前指令谓词保护允许执行的 Lane。

本例假设 4 个 Lane 都有效，故初始 lane_valid=1111。

## 3. SSY 与 BRA 规则

### 3.1 SSY

03 册 §4.2：

~~~text
push { rpc=target, nextpc=PC+8, mask=TOS.mask, dflag=false }
~~~

SSY 在分歧区前设置再收敛点。外层分支需要一个外层 join（本例记为 G）；B 路径内的嵌套分支需要一个内层 join（本例记为 E）。

### 3.2 BRA 的 taken/fall

令当前父项活动掩码为 m，逐 Lane 守卫掩码为 g：

~~~text
taken = m & g
fall  = m & ~g
~~~

- taken == m：所有活动 Lane 都跳转，不发生分歧，不压两个子项。
- taken == 0：所有活动 Lane 都不跳转，不发生分歧，不压两个子项。
- 两者都非零：发生分歧。

分歧时：

1. 父项的 nextpc=join、dflag=true，父项 mask 保持不变。
2. 先压 fall-through 子项，再压 taken 子项。
3. 如果新 TOS 的 popcount 小于下一项，就交换两项，让活动 Lane 更多的路径先执行。
4. 两条路径执行到 join 后，按 R1/R2 规则出栈。

**关键：分支压栈顺序不等于最终执行顺序。**本例两层分歧的路径数量不相等，所以都由 popcount 规则决定，不需要猜哪条路径是 taken。

## 4. 教师给出的 4-lane 路径骨架

03 册 §4.7 明确给出的教材例程为：

~~~text
A / 1111
  -> 外层分支：B / 1110 与 F / 0001
  -> B 内层分支：C / 1000 与 D / 0110
  -> E 内层会合
  -> G 全部会合
~~~

该段是教师规格给出的测试路径骨架。规格没有在此处给出 A/B/C/D/E/F/G 的完整数值 PC、每条路径的具体指令序列，也没有说明外层/内层哪一支在语法上标为 taken。因此本文不伪造这些信息，统一使用符号 PC。

## 5. 按规格规则推演路径与栈帧

以下用 [bottom ... top] 表示栈从栈底到栈顶。每个符号后面写出已知字段；未由路径骨架给出的具体 PC 不补数字。

### Step 0：Warp 初始化

~~~text
S0 = { rpc=EXIT, nextpc=A, mask=1111, dflag=false }
stack = [ S0 ]
~~~

4 个 Lane 全部有效，尚未发生分歧。

### Step 1：外层 SSY(G)

在外层 BRA 前设置外层再收敛点 G：

~~~text
stack = [
  S0,
  O0 = { rpc=G, nextpc=A, mask=1111, dflag=false }
]
~~~

O0 是外层分支对应的 SSY 项。A 是外层分支指令所在位置（符号表示，不指定数值 PC）。

### Step 2：A 处分歧，得到 B/1110 与 F/0001

当前 m=1111，两条子路径 mask 分别是 1110 和 0001。

~~~text
popcount(1110) = 3
popcount(0001) = 1
~~~

规格要求 Lane 数更多的路径先执行，所以 B 在 TOS，F 暂存在其下。分歧父项 O 被改写为 nextpc=G、dflag=true：

~~~text
stack = [
  S0,
  O = { rpc=G, nextpc=G, mask=1111, dflag=true },
  F = { rpc=G, nextpc=F, mask=0001, dflag=false },
  B = { rpc=G, nextpc=B, mask=1110, dflag=false }  <- TOS
]
~~~

当前执行路径是 B，活动 Lane 为 L1、L2、L3。L0 在 F 路径中等待。

### Step 3：B 路径内部设置 SSY(E)

B 路径内部还有一层分歧，因此在内层 BRA 前设置 E 为内层 join。该 SSY 项继承当前 mask 1110：

~~~text
I0 = { rpc=E, nextpc=inner_branch, mask=1110, dflag=false }
~~~

此时逻辑上的栈层次为：

~~~text
[ S0, O, F, B, I0 ]
~~~

**实现核查提醒：**03 册 §4.2 说明 SSY 压入新项并令新 TOS.nextpc=PC+8，但没有在该段明确写出旧 TOS 保存的 nextpc 如何推进。当前 C++ OP_SSY 与 RTL op_ssy 代码也没有显式更新下层帧的 nextpc。本文不替代码补写这个状态；精确嵌套栈快照需先解决第 8.3 节所列问题。

### Step 4：内层 BRA 分歧，得到 C/1000 与 D/0110

内层当前活动 mask 为 1110：

~~~text
1000 | 0110 = 1110
popcount(0110) = 2
popcount(1000) = 1
~~~

因此 D 路径先执行，C 路径暂存。内层父项 I0 被改写为 nextpc=E、dflag=true：

~~~text
stack = [
  S0,
  O,
  F,
  B,
  I = { rpc=E, nextpc=E, mask=1110, dflag=true },
  C = { rpc=E, nextpc=C, mask=1000, dflag=false },
  D = { rpc=E, nextpc=D, mask=0110, dflag=false }  <- TOS
]
~~~

此时：

- D 路径活动 Lane：L1、L2。
- C 路径活动 Lane：L3。
- L0 仍在外层 F 路径中等待。

### Step 5：D 路径到达 E，应用 R1

D 的子路径到达 join E，满足：

~~~text
newpc == tos.rpc == E
~~~

D 是普通子路径项（dflag=false），按 R1 弹出 D。C 成为 TOS，继续执行：

~~~text
stack = [ S0, O, F, B, I, C ]
TOS.mask = 1000
~~~

### Step 6：C 路径到达 E，应用 R1

C 到达 E，同样满足 R1，弹出 C：

~~~text
stack = [ S0, O, F, B, I ]
I = { rpc=E, nextpc=E, mask=1110, dflag=true }
~~~

此时 TOS 的 nextpc 已等于自己的 rpc，但它是分歧父项，不应在同一轮直接被当作子路径弹出。按 03 册 §4.4 的特殊规则，先让该父项在 E 执行 join 点指令。

**E 处的活动 mask 是 1110，而不是 1111。**E 只合并 B 路径内部的 L1、L2、L3；外层 F 路径的 L0 仍未执行。

### Step 7：E 处父项执行 join 指令，应用 R2

当分歧父项在 E 执行完 join 点指令，满足：

~~~text
dflag == true
pc == rpc == E
~~~

按 R2 弹出内层父项 I。概念上回到外层 B 子路径，mask 仍是 1110；B 路径继续执行其余指令，直至外层 join G。

### Step 8：B 路径到达 G，应用外层 R1

B 子路径到达 G：

~~~text
newpc == tos.rpc == G
~~~

按 R1 弹出 B，露出外层 F 子路径：

~~~text
TOS = F = { rpc=G, nextpc=F, mask=0001, dflag=false }
~~~

现在才轮到 L0 执行 F 路径。

### Step 9：F 路径到达 G，应用外层 R1

F 到达 G，按 R1 弹出 F，露出外层分歧父项 O：

~~~text
O = { rpc=G, nextpc=G, mask=1111, dflag=true }
~~~

此时父项 mask 是完整的 1111，但仍需按 R2 执行 G 处的 join 指令。

### Step 10：G 处父项执行 join 指令，应用 R2

外层父项在 G 执行完 join 点指令：

~~~text
dflag == true
pc == rpc == G
~~~

按 R2 弹出外层父项 O，最终恢复到栈底项的全 Warp 后续执行状态。若 G 后续指令是 EXIT，才在该 EXIT 指令中回收 Lane；G 是 join 点本身，不应未经题面说明就直接等同于 EXIT。

## 6. 最终执行顺序与两个汇合点

按规格给出的路径 mask 和 popcount 重排规则，路径的概念执行次序为：

~~~text
B 的主体
  -> D (0110)
  -> C (1000)
  -> E（内层父项在 mask=1110 下执行 join 指令）
  -> B 路径剩余部分
  -> F (0001)
  -> G（外层父项在 mask=1111 下执行 join 指令）
~~~

两个 join 的范围不同：

| join | 合并范围 | 活动 mask |
|---|---|---|
| E | 只合并 B 路径内部的 C、D | 1110 |
| G | 合并外层 B、F 两条路径 | 1111 |

最重要的结论：**内层先收敛，外层后收敛；E 不是全 Warp 汇合，G 才是全 Warp 汇合。**

## 7. R1 / R2 考试答题模板

- **R1：子路径抵达 join。**子路径指令执行后，若 newpc == tos.rpc，弹出该子路径项；join 指令由暴露出的父项执行。
- **R2：分歧父项执行 join 指令。**若 dflag=true 且刚执行指令的 pc == tos.rpc，该指令执行完后弹出父项。
- 若 R1/R2 弹出后，新 TOS 的 nextpc == rpc，本轮不继续弹；它还没有执行 join 点指令，需等其执行后再用 R2 处理。
- 栈底 EXIT sentinel 不弹出。

考试时建议按以下顺序写：

1. 先写当前父项 mask m 和逐 Lane 谓词 g。
2. 计算 taken=m&g、fall=m&~g。
3. 判断是否真正分歧；若分歧，先标出父项 rpc/nextpc/dflag。
4. 列出两个子项的 rpc/nextpc/mask/dflag。
5. 计算两个 mask 的 popcount，确定 TOS 和执行顺序。
6. 每条路径到 join 时区分 R1；父项执行 join 指令后区分 R2。
7. 嵌套题从内层 join 开始，再处理外层 join。

## 8. 来源交叉核对与未决实现问题

### 8.1 教师规格与 C++ FuncSim

- 03 册 §§4.1–4.7 给出 StackEntry、SSY、BRA 分歧、路径重排、R1/R2、EXIT 和 A/B/F/C/D/E/G 四 Lane 路径骨架。
- NutShellGPU_sim/func/func_sim.cpp 的 pop_reconverge 明确实现 R1（newpc==tos.rpc && !tos.dflag）和 R2（tos.dflag && pc==tos.rpc），并有“新 TOS nextpc==rpc 时暂不弹”的处理。
- execute_inst 的 OP_BRA 分支会先压 fall、再压 taken；若 taken popcount 更少则交换，和 03 册 §4.3 的多数路径优先规则一致。
- 这是静态源码审阅结果，不代表本笔记中的 A/B/F/C/D/E/G 符号化序列已在该模拟器运行验证。

### 8.2 当前 RTL 的 R2 差异

来源：NutShellGPU_hw/rtl/simt_stack.sv 的 op_advance 分支。

- 03 册 §4.4 规定 R1 与 R2。
- 当前 RTL 的 op_advance 实现只检查 advance_newpc == stack[tos].rpc 且 tos != 0 后弹栈；该条件对应 R1，没有显式检查 dflag 和“刚执行指令 PC == rpc”的 R2 条件。
- RTL 注释称 R2 由父项下一次 advance 处理，但当前分支代码没有显式实现该判断。
- 因此该文件当前的 op_advance 不能作为 03 册 R2 状态机的等价实现证据。需要单独核查 RTL 的设计意图、集成方式和测试覆盖；不在本任务中修改 RTL。

### 8.3 嵌套 SSY 的下层 PC 保存问题（待核查，不宣称已证实为运行时 Bug）

- 03 册 §4.2 规定 SSY 压入 {rpc=target,nextpc=PC+8,mask=TOS.mask,dflag=false}，但该段没有明确说明被压在下面的旧 TOS 如何保存/推进其 nextpc。
- 当前 C++ execute_inst 的 OP_SSY 和 RTL op_ssy 都能看到新帧以 PC+8 初始化，但没有看到对下层旧帧 nextpc 的显式更新。
- 在嵌套情形中，内层父项 R2 弹出后会重新暴露外层路径帧；它应从内层 SSY 之后的正确位置继续。旧帧 PC 如何保证正确，是精确重建嵌套快照前必须回答的问题。
- 这是基于当前源码的静态疑点，尚未运行项目、尚未证明实际执行会失败；不得自行修改源码或把推测写成已确认缺陷。

### 8.4 当前嵌套测试的证明力边界

来源：NutShellGPU_sim/tests/t_diverge.cpp 的 test_nested_divergence。

- 该测试使用 32-thread Warp：外层按奇偶 Lane 分支，偶数 Lane 内再按 bit1 分支。
- 注释说明“内层重汇聚先于外层重汇聚”。
- 但实际断言仅在 sim.sync() 返回 ERR_OK 时检查 max_stack_depth >= 3；若返回错误，则 CHECK(err != ERR_OK) 也被计为通过。
- 因此它可以说明测试尝试覆盖嵌套分歧和深层栈，但**不能单独证明嵌套程序成功执行、最终结果正确或 R1/R2 全轨迹正确**。
- test_basic_divergence 对单层分歧的 SSY/BRA 栈深、mask 和父项状态有更具体的断言，但它不是本例的双层嵌套四 Lane 测试。

### 8.5 PC 与教材页码边界

- 03 册 §4.7 只给出 A/B/C/D/E/F/G 与 mask 的路径骨架，没有给出本例所有指令的数值 PC 和 taken/fall 标签。
- PROGRAMMING_GUIDE.md 引用教材第 3 章 §3.1.1 p.23、§3.1.2 p.26、§3.1.3 p.31、§3.1.4 p.32、§3.3 p.35；这些是教材页码，不是课程 PPT 页码。
- NutShellGPU 的 32-lane 架构、具体实现参数与本题的 4-lane 手算缩例必须分开。HW2 的 SIMT Stack Depth=8 是作业参数，不是期末题已知参数。

## 9. 自测（GENERATED，不是教师原题）

1. 若外层分支两条路径的 mask 改为 1011 和 0100，popcount 规则会让哪条路径先成为 TOS？请写出父项 dflag 与两个子项的 rpc。
2. 在本例中，为什么 E 处的 mask 不是 1111？若把 E 当作全 Warp 汇合点，会漏掉哪条路径？
3. 说明 R1 与 R2 的触发条件各是什么，并解释为什么子路径不能直接执行 join 点指令。
4. 代码核查题：对比 03 册 §4.4、FuncSim pop_reconverge 与 RTL op_advance，列出 R2 语义是否一致以及仍需验证的事项。

## 10. 来源链接

- [HW2 指导 §4.1：期末 4-lane 手算提示](https://gitee.com/gpuap/NutShellGPUbackend/blob/main/GuidanceHW2Basic.md)
- [NutShellGPU 03 册：SIMT 栈与分歧控制流](https://gitee.com/gpuap/nutshellgpu/blob/master/NutShellGPU_spec/03_NSM_SIMT核心微结构.md)
- [RTL simt_stack.sv](https://gitee.com/gpuap/nutshellgpu/blob/master/NutShellGPU_hw/rtl/simt_stack.sv)
- [C++ FuncSim 实现](https://gitee.com/gpuap/nutshellgpu/blob/master/NutShellGPU_sim/func/func_sim.cpp)
- [t_diverge.cpp 测试](https://gitee.com/gpuap/nutshellgpu/blob/master/NutShellGPU_sim/tests/t_diverge.cpp)
- [PROGRAMMING_GUIDE.md](https://gitee.com/gpuap/NutShellGPUbackend/blob/main/NutShellGPU/PROGRAMMING_GUIDE.md)


### 8.6 CycleSim 与 FuncSim 的关系

来源：NutShellGPU_sim/timing/cycle_sim.cpp。

- CycleSim 注释说明它复用 FuncSim 维护架构状态，并在其上叠加流水线/缓存/记分牌等时序状态。
- writeback_tick 到达提交时调用 func.execute_inst(w, inst, exec_mask)，因此控制流和 SIMT Stack 的功能语义仍由 FuncSim 执行。
- 这意味着 CycleSim 不是另一套独立的 SIMT Stack 参考实现；若 FuncSim 的嵌套 SSY/PC 恢复存在问题，CycleSim 会沿用同一功能语义，不能把两者结果当作独立交叉验证。

### 8.7 t_diverge.cpp 中可具体追踪的嵌套 SSY PC 疑点

来源：NutShellGPU_sim/tests/t_diverge.cpp 的 test_nested_divergence，以及 func_sim.cpp 的 OP_SSY、OP_BRA、pop_reconverge。

测试程序给出的关键 PC：

- 外层 SSY Louter：0x18，join 为 0x78。
- 外层 @P0 BRA Lodd：0x20，P0 为奇数 Lane；taken 目标 0x68，fall-through 从 0x28 开始。
- 奇数路径从 0x68 执行到 0x70，再 BRA 0x78。
- 偶数路径从 0x28 进入内层逻辑；内层 SSY Linner 在 0x40，join 为 0x60；内层 BRA 在 0x48。
- 内层 join 处 0x60 执行 BRA Louter（目标 0x78）。

按 FuncSim OP_BRA 的规则，外层 taken/fall 两组各 16 Lane，popcount 相等，taken 路径保持 TOS，因此奇数路径先执行；随后偶数路径进入内层 SSY。

静态代码追踪发现：

1. 偶数路径的活动帧在 PC=0x40 执行 OP_SSY。
2. OP_SSY 将新帧初始化为 nextpc=0x48 并压栈；未显式把下层偶数路径帧推进到内层区域结束后的继续位置。
3. 内层分歧完成后，内层父帧在 PC=0x60 执行 BRA 0x78；FuncSim 的 R2 条件会弹出内层父帧。
4. pop_reconverge 对中间层新 TOS 不更新 nextpc；当前下层偶数路径帧的 nextpc 仍可能是 0x40。
5. 若无其他未观察到的更新机制，下一次取指会再次执行 0x40 的 SSY，而不是从 0x78 继续。这是一个具体、可复核的静态疑点。

**证据边界：**以上是根据当前公开源码逐语句推演的静态结果，没有运行仓库测试，不能写成已经观察到的死循环、栈溢出或测试失败。现有 test_nested_divergence 在 sync 返回错误时也会把错误检测计为通过，因而无法排除该疑点。需要独立代码审查或在获授权的环境中增加严格断言后才能定论。


# 4-lane SIMT 分支分歧与再收敛：规格推演笔记

- 版本：v0.3
- 日期：2026-12-05（Asia/Shanghai）
- 类型：GENERATED 学习笔记（依据教师公开规格和课堂讲义整理，不是教师原题或官方题解）
- 考试关联：高
- 直接考试提示：NutShellGPUbackend / GuidanceHW2Basic.md §4.1 明确写明“SIMT 宽度 4，与期末考试 4-lane 手算题同构”。
- 主要架构来源：NutShellGPU / NutShellGPU_spec/03_NSM_SIMT核心微结构.md §§4.1–4.7。
- 考试依据：NutShellGPUbackend / GuidanceHW2Basic.md §4.1 的 4-lane 期末手算提示；NutShellGPU 03 册 §§4.1–4.7。
- 重要边界：本笔记只整理考试用概念模型与手算方法，按教师公开规格规则进行符号化推演；不审查或评价教师 RTL/模拟器实现。HW2 的 SIMT Stack Depth=8 是作业参数，不是期末题已知参数。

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

本题按教师规格的抽象路径骨架推演；题面没有给出具体数值 PC，因此不补写未给出的指令地址。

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

## 8. 考试复习边界与来源说明

- 本笔记按教师公开规格 §§4.1–4.7 与课堂 PPT 的概念规则整理，供 4-lane 分支路径、活动掩码、popcount 顺序、内外层 join、R1/R2 手算复习。
- 03 册 §4.7 只给出 A/B/F/C/D/E/G 与 mask 的路径骨架，没有给出本例所有指令的数值 PC 和完整指令序列；题目未给出的信息不自行补造。
- 课堂 03周.pdf 的 T1–T4 示例、9-10周.pdf 的 PTX 示例、NutShellGPU 03 册 §4.7 的 A/B/F/C/D/E/G 路径是不同来源的示例，不可混为同一题。
- NutShellGPU 的 32-lane 架构和 HW2 的 SIMT Stack Depth=8 是教学模型/作业参数；期末 4-lane 题应以题面明确给出的 Lane 数、mask、PC 和规则为准。
- 本笔记不评价教师 RTL/FuncSim/CycleSim 的实现正确性；代码实现审查不属于本题库的考试复习任务。

## 9. 自测（GENERATED，不是教师原题）

1. 若外层分支两条路径的 mask 改为 1011 和 0100，popcount 规则会让哪条路径先成为 TOS？请写出父项 dflag 与两个子项的 rpc。
2. 在本例中，为什么 E 处的 mask 不是 1111？若把 E 当作全 Warp 汇合点，会漏掉哪条路径？
3. 说明 R1 与 R2 的触发条件各是什么，并解释为什么子路径不能直接执行 join 点指令。
4. 若内层 join E 与外层 join G 的 mask 相同，能否仅凭 mask 判断它们是同一个汇合点？说明还需要哪些控制流信息。

## 10. 来源链接

- [HW2 指导 §4.1：期末 4-lane 手算提示](https://gitee.com/gpuap/NutShellGPUbackend/blob/main/GuidanceHW2Basic.md)
- [NutShellGPU 03 册：SIMT 栈与分歧控制流](https://gitee.com/gpuap/nutshellgpu/blob/master/NutShellGPU_spec/03_NSM_SIMT核心微结构.md)
- 课堂页码：03周.pdf pp.46–48；9-10周.pdf pp.20–25；周05.pdf pp.4–10。

本文的 A/B/F/C/D/E/G 路径骨架来自教师公开规格；题目未给出的 PC、指令序列和 taken/fall 标签不自行补造。


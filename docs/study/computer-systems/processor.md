# Lec 4 The Processor(处理器)

## 处理器基础与逻辑设计

要解决两个问题：CPU 如何执行指令，以及 CPU 内部的硬件如何在时钟控制下协同工作

### CPU Performance

$$
\boxed{T_{\rm CPU}=IC\times CPI\times T_{\rm cycle}}
$$

| 参数 | 含义 | 主要决定因素 |
| --- | --- | --- |
| IC | Instruction Count，指令数量 | ISA、编译器 |
| CPI | Cycles Per Instruction，平均每条指令的时钟周期数 | CPU 硬件 |
| Cycle Time | 时钟周期 | CPU 硬件 |

本章主要通过改进 CPU 的硬件设计，提高处理器性能，研究两种处理器：

- Single-Cycle Processor：单周期处理器。
- Pipelined Processor：流水线处理器。

为了简化硬件设计，PPT 选取了以下 RISC-V 指令作为研究对象：

| 指令类型 | 指令 |
| --- | --- |
| **Memory Reference（访存）** | `ld、sd` |
| **Arithmetic/Logical（算术逻辑）** | `add、sub、and、or` |
| **Control Transfer（控制转移）** | `beq` |

### Instruction Execution

指令执行的基本过程👇

![alt text](image.png)

- `ld x1,8(x2)`读取 x2 → 计算地址 x2+8 → 读取内存 → 写入 x1
- `beq x1,x2,labei`比较 x1、x2 → 根据结果选择下一条指令地址

### Multiplexer 与 Control

#### Multiplexer(MUX, 多路选择器)

CPU 中经常出现一个部件存在多个可能输入的情况。

例如，ALU 的第二个操作数可能来自：

- 寄存器：`add x1,x2,x3`
- 立即数：`ld x1,8(x2)`

不能直接将两根输出导线连接在一起，因此需要使用 MUX 进行选择。在 ALU 的第二操作数，寄存器写回数据，下一条指令的PC等情况都需要用到它

#### Control Unit(控制器)

控制器负责对指令进行译码，产生相应的控制信号，从而控制数据通路的行为。

| 控制信号 | 功能 |
| --- | --- |
| RegWrite | 是否写入寄存器 |
| MemRead | 是否读取数据存储器 |
| MemWrite | 是否写入数据存储器 |
| ALU operation | ALU 执行哪种运算 |
| Branch | 是否为分支指令 |

### Logic Design Basics

CPU 中的信息以二进制形式编码：

- Low Voltage（低电平）表示 0。
- High Voltage（高电平）表示 1。
- 一根导线传输一位二进制信息。
- 多位数据通过多根导线构成的 Bus（总线）传输。

部件之间既可以通过总线连接，也可以分散连接

DataPath 由操作部件和存储部件通过总线方式或分散方式连接而成，进行数据存储，处理和传送，“负责干活”，而 Control Unit 决定怎么干活

#### 组合逻辑与时序逻辑

| 对比 | Combinational Logic | Sequential Logic |
| --- | --- | --- |
| 功能 | 处理数据 | 保存状态等 |
| 输出 | 取决于当前输入 | 可以依赖之前保存的状态 |
| 存储能力 | 无 | 有 |
| 典型部件 | ALU、MUX、Adder | Register |

### Sequential Elements

寄存器具有三个基本端口：

| 端口 | 含义 |
| --- | --- |
| D | 输入数据 |
| Q | 输出数据，即保存的数据 |
| Clk | 时钟信号 |

PPT 采用的是 Edge-triggered（边沿触发） 的设计，更具体地说是上升沿触发。上升沿指的是 $Clk:0\rightarrow1$

寄存器在上升沿采样输入 D，然后经过一定的传播延迟更新 Q。

在两次上升沿之间，输入 D 即使发生变化，寄存器已经保存的内容也不会因此立即改变。

我们同样有 Register with Write Control（带写控制的寄存器）在 `Write = 1`的时候才允许更新寄存器。这也是后面`RegWrite` `PCWrite`等控制信号能够发挥作用的基础

### Clocking Methodology

CPU在一个时钟周期内：

- 第一个时钟上升沿到来，寄存器 1 开始输出新的数据。
- 数据经过组合逻辑进行计算。
- 计算结果到达寄存器 2，并在下一个上升沿到来前稳定。
- 下一个时钟上升沿到来，寄存器 2 保存计算结果。

![](image-1.png)

**时钟周期必须足够长，保证所有相关计算能够在两个时钟边沿之间正确完成**

组合逻辑显然也可以连接回同一个状态部件

#### 四种时序参数

1. **Setup Time（建立时间）**

   时钟上升沿到来之前，输入数据 D 必须保持稳定的最短时间。

   不能在上升沿到来的一瞬间才将数据送到寄存器。

2. **Hold Time（保持时间）**

   时钟上升沿到来之后，输入数据 D 仍需要保持稳定的最短时间。

   因此，数据必须在上升沿前后的一小段时间内保持稳定。

3. **Latch Propagation Time（锁存传播时间）**

   从时钟上升沿到来，到寄存器输出 Q 变为有效值所需要的时间。也就是常说的 Clock-to-Q Delay。

   寄存器的输出不是瞬间更新的。

4. **Clock Skew（时钟偏斜）**

   由于时钟信号传播路径不同，同一个时钟边沿可能在不同时间到达不同的寄存器。

$$
\boxed{
\begin{aligned}
T_{\rm cycle}={}&T_{\rm latch\ prop}\\
&+T_{\rm longest\ delay}\\
&+T_{\rm setup}\\
&+T_{\rm skew}
\end{aligned}}
$$

即时钟周期 = 锁存传播时间 + 最长组合逻辑路径延迟 + 建立时间 + 时钟偏斜裕量、

## 单周期数据通路与控制器

![](image-2.png)

### Instruction Fetch

Datapath 由 CPU 中处理数据和地址的部件构成，包括 Registers、ALU、MUX、Memory、Adder 等。课程中采用逐步构建的方式，先实现不同类型指令的数据通路，再将其组合成完整的数据通路。同时所有指令都需要经过取指操作。

### 不同指令的 Datapath

#### R-Format Instructions

以 `add x5, x6, x7` 为例，执行过程为由 x6 和 x7 相加得到 x5，需要 Register File(寄存器组) 和 ALU 两个硬件部件

![](image-3.png)

这里采用的是 RV64，因此寄存器的数据宽度为 64 bit。

寄存器组可以同时读取两个寄存器，并在写控制和时钟边沿满足条件时写入一个寄存器。

ALU 接收两个操作数，根据 4 bit 的 ALU operation 控制信号执行运算，产生 ALU Result 和 Zero 信号。

R 型指令不需要访问 Data Memory。

#### Load/Store Instructions

访存指令的核心是计算内存地址，以下面的两条指令为例，它们都需要计算 Effective Address（有效地址）：$Address=R[rs1]+\operatorname{SignExt}(imm)$，但后续行为不同。

```asm
ld x5, 16(x6)
sd x5, 16(x6)
```

![](image-4.png)

#### Data Memory（数据存储器）

| 端口 | 功能 |
| --- | --- |
| Address | ALU 计算出的内存地址 |
| Write data | 要写入内存的数据 |
| Read data | 从内存读取的数据 |
| MemRead | 是否读取内存 |
| MemWrite | 是否写入内存 |

#### Branch Instructions

以 `beq` 为例，CPU 需要完成两件事：判断是否跳转和计算跳转目标地址，这两件事可以并行完成。

![](image-5.png)

其中判断跳转条件由 ALU 完成，它通过减法判断两个寄存器的值是否相等。

计算分支目标地址公式如下，需要注意分支指令所编码的位移以 HalfWord 为单位，需要乘以 2 再转化成字节地址偏移量。注意题干里面给的是不是字节偏移量。

$$
\boxed{Target=PC+(\operatorname{SignExt}(imm)\ll1)}
$$

## 完整的单周期数据通路

Single-Cycle Processor（单周期处理器）：每条指令在一个时钟周期内完成执行。

有两个硬件设计要求：

- 同一个数据通路部件在同一时刻只能承担一种操作，因此这里需要独立的 Instruction Memory 和 Data Memory。
- 不同指令需要选择不同的数据来源，因此使用 MUX。

例如 ld 在一个周期内既要取指，又要读取数据。如果只有一个单端口存储器，就会产生资源冲突。

### 三个重要的 MUX

| 控制信号 | 0 时选择 | 1 时选择 |
| --- | --- | --- |
| ALUSrc | Read data 2 | 符号扩展后的立即数 |
| MemtoReg | ALU Result | Memory Read Data |
| PCSrc | PC+4 | Branch Target |

![](image-6.png)

![](image-7.png)

![](image-8.png)

![](image-9.png)

![](image-10.png)

### ALU Control

CPU 这么怎么知道 ALU 应该执行加法、减法还是逻辑运算？

| 4-bit ALU Control | Function |
| --- | --- |
| 0000 | AND |
| 0001 | OR |
| 0010 | ADD |
| 0110 | SUBTRACT |

Main Control 根据 opcode 生成 2 bit ALUOp，ALU Control 再根据 ALUOp 和 funct 字段生成最终的 4 bit ALU 控制码。分级控制可以减少主控制单元的规模，降低控制单元的延迟。

| ALUOp | 指令类型 | 含义 |
| --- | --- | --- |
| 00 | ld、sd | 直接执行 ADD |
| 01 | beq | 直接执行 SUB |
| 10 | R-type | 根据 funct 字段确定add,sub,and,or |

![](image-11.png)

| 指令 | ALUOp | funct7 | funct3 | ALU Control |
| --- | --- | --- | --- | --- |
| ld | 00 | XXXXXXX | XXX | 0010 |
| sd | 00 | XXXXXXX | XXX | 0010 |
| beq | 01 | XXXXXXX | XXX | 0110 |
| add | 10 | 0000000 | 000 | 0010 |
| sub | 10 | 0100000 | 000 | 0110 |
| and | 10 | 0000000 | 111 | 0000 |
| or | 10 | 0000000 | 110 | 0001 |

### Main Control Unit

| 控制信号 | Signal = 0 | Signal = 1 |
| --- | --- | --- |
| RegWrite | 不写寄存器 | 写寄存器 |
| ALUSrc | 第二操作数来自寄存器 | 第二操作数来自立即数 |
| PCSrc | 下一条 PC 为 PC+4 | 下一条 PC 为分支目标 |
| MemRead | 不读取内存 | 读取内存 |
| MemWrite | 不写入内存 | 写入内存 |
| MemtoReg | ALU 结果用于写回 | 内存数据用于写回 |

![](image-12.png)

#### ALU 相关的开关（负责算术逻辑运算）

**ALUSrc（ALU 的第二个输入源）：**

| 取值 | 说明 |
| --- | --- |
| `0` | 第二个输入来自寄存器（用于 R-type 和 beq，两个数都在寄存器里）。 |
| `1` | 第二个输入来自立即数（指令里带的常数，比如 ld 和 sd 需要计算内存地址：基址寄存器 + 偏移量）。 |

**ALUOp1 和 ALUOp0（ALU 操作码）：**

这两个组合起来告诉 ALU 做什么运算。

| 取值 | 说明 |
| --- | --- |
| `00` | ld/sd，ALU 做加法（计算内存地址）。 |
| `01` | beq，ALU 做减法（比较两个数是否相等，减完如果是 0 就相等）。 |
| `10（即 ALUOp1=1, ALUOp0=0）` | R-type，ALU 会根据指令本身的 func 字段决定（比如做加法）。 |

#### 寄存器相关的开关（RegWrite）

**RegWrite（写寄存器）：**

| 取值 | 说明 |
| --- | --- |
| `1` | 允许写入寄存器（R-type 要把结果写回去；ld 要把读到的内存数据写回去）。 |
| `0` | 不写（sd 不需要把数据写进寄存器；beq 只是比较，也不需要写）。 |

#### 内存相关的开关（MemRead, MemWrite, MemtoReg）

MemRead（读内存）：只有 ld 指令需要从内存拿数据，所以只有 ld 是 1。

MemWrite（写内存）：只有 sd 指令需要把数据存入内存，所以只有 sd 是 1。

**MemtoReg（写回寄存器的数据来源）：**

| 取值 | 说明 |
| --- | --- |
| `0` | 来自 ALU 的计算结果（R-type 是这样的）。 |
| `1` | 来自内存读出的数据（ld 是这样的）。 |
| `X` | 对于 sd 和 beq，因为它们根本不需要写寄存器（RegWrite 已经是 0 了），所以数据来自哪里都无所谓，这就是 “无关项 X” 的由来。 |

#### 跳转相关的开关（Branch）

Branch（是否分支）：只有 beq 指令需要判断并跳转，所以它是 1。

### Examples

#### R-Type Instruction `sub x5, x6, x7`

假设 x6 = 30，x7 = 12。

| 执行步骤 | 结果 |
| --- | --- |
| 取指 | Instruction = sub |
| 读取寄存器 | 30、12 |
| ALUSrc | 0，选择寄存器 |
| ALUOp | 10 |
| ALU Control | 0110，执行减法 |
| ALU Result | 18 |
| MemtoReg | 0，选择 ALU 结果 |
| RegWrite | 1，将 18 写入 x5 |
| PCSrc | 0，PC+4 |

#### Load Instruction `ld x5, 16(x6)`

假设 x6 = 1000，Memory[1016] = 99。

| 执行步骤 | 结果 |
| --- | --- |
| 取指 | Instruction = ld |
| 读取寄存器 | x6 = 1000 |
| ImmGen | 16 |
| ALUSrc | 1，选择立即数 |
| ALUOp | 00 |
| ALU Control | 0010，执行加法 |
| ALU Result | 1016 |
| MemRead | 1，读取 Memory[1016] |
| MemtoReg | 1，选择内存数据 |
| RegWrite | 1，将 99 写入 x5 |
| PCSrc | 0，PC+4 |

#### Branch-on-Equal Instruction（P32）

假设当前 PC = 100，x6 = 20，x7 = 20，编码中的半字位移为 10。

| 执行步骤 | 结果 |
| --- | --- |
| 读取寄存器 | 20、20 |
| ALUSrc | 0 |
| ALUOp | 01 |
| ALU Control | 0110 |
| ALU Result | 0 |
| Zero | 1 |
| Branch Target | 100+10×2=120 |
| Branch | 1 |
| PCSrc | 1 |
| RegWrite | 0 |
| PC | 更新为 120 |

如果两个寄存器不相等，PCSrc 就会变为 0，PC 更新为 104。

### Performance Issues

所有指令的时钟周期必须由执行时间最长的指令决定。

这个最长延迟路径称为 Critical Path（关键路径）。

在 PPT 的单周期处理器中，关键路径为 Load 指令的数据通路，因为它经历了Instruction Fetch, Register Read, ALU Operation, Memory Access, Register Write 这五个步骤，虽然别的指令没有这么长，但是单周期处理器也必须让它占用这些时间。下一节引入Pipelining解决这一问题。

## 流水线原理，数据通路与控制

### RISC-V 五级流水线

![](image-13.png)

| 阶段 | 英文全称 | 主要功能 |
| --- | --- | --- |
| IF | Instruction Fetch | 从指令存储器取指 |
| ID | Instruction Decode | 指令译码、读寄存器 |
| EX | Execute | ALU 运算、地址计算 |
| MEM | Memory Access | 访问数据存储器 |
| WB | Write Back | 将结果写回寄存器 |

RISC-V 的指令格式比较规则，因此可以在 ID 阶段同时进行指令译码和寄存器读取。即使某条指令不需要某个阶段的实际操作，在本章的经典五级流水线模型中，它仍然要经过该阶段的时钟位置。例如 `add` 不需要访问数据存储器，但仍然经过 MEM 阶段。

#### Pipeline Performance

单周期处理器的时钟周期由最长指令路径决定，而流水线处理器的时钟周期由最慢的流水线阶段决定（忽略流水线寄存器的额外时序开销）

对于 $k$ 级流水线，执行 $n$ 条指令，在无冒险、无阻塞且每周期发射一条指令的理想情况下：

$$
\boxed{Cycles=n+k-1}
$$

经典五级流水线：

$$
\boxed{Cycles=n+4}
$$

因为第一条指令需要 5 个周期完成，之后每个周期完成一条新指令。

$$
T_{\rm total}=(n+k-1)T_{\rm cycle}
$$

如果存在额外阻塞：

$$
Cycles=n+k-1+StallCycles
$$

#### Examples

假设执行 $n$ 条指令(采用800ps, 200,100,200,200,100ps这一组数据)：

$$
T_{\rm single}=800n
$$

$$
T_{\rm pipeline}=200(n+4)
$$

$$
\boxed{Speedup=\frac{4n}{n+4}}
$$

#### Latency 与 Throughput

| 指标 | Latency（延迟） | Throughput（吞吐量） |
| --- | --- | --- |
| 含义 | 完成单条指令所需时间 | 单位时间完成的指令数 |
| 单周期模型 | 800 ps | 每 800 ps 完成一条 |
| 流水线模型 | 1000 ps | 稳定后每 200 ps 完成一条 |

### Pipeline Hazards

| 类型 | 中文 | 产生原因 | 典型解决方法 |
| --- | --- | --- | --- |
| Structural Hazard | 结构冒险 | 多条指令竞争同一硬件资源 | 增加硬件资源 |
| Data Hazard | 数据冒险 | 后续指令依赖前面指令的结果 | Forwarding、Stall |
| Control Hazard | 控制冒险 | 下一条指令地址尚未确定 | Stall、Branch Prediction |

#### Structural Hazard

假设 CPU 只有一个单端口 Memory，同时存储指令和数据。

当第一条 Load 指令进入 MEM 阶段时，第四条指令恰好需要进行 IF。

如果 Memory 同时只能处理一个访问请求，就会产生结构冒险，导致 IF 暂停并产生 Bubble（气泡）。

解决方法是使用独立的 Instruction Memory 和 Data Memory，或者独立的 Instruction Cache 和 Data Cache。

#### Data Hazard

考虑 PPT 中的两条指令：

```asm
add x19, x0, x1
sub x2, x19, x3
```

第二条指令需要第一条指令生成的 x19。

但第一条指令直到 WB 阶段才正式写回寄存器，而第二条指令在 ID 阶段就需要读取 x19。这就产生了数据冒险。在没有转发机制、采用同周期先写后读寄存器组的情况下，第二条指令需要等待第一条指令的数据可用才能继续执行。

![](image-14.png)

#### Forwarding / Bypassing / Load-Use Data Hazard

对于 `add`，其结果在 EX 阶段结束时就已经计算出来了，只是还没有正式写回寄存器。

我们可以直接将这个计算结果传递给后面指令的 ALU。这就是**Forwarding（转发）**，在结果刚刚计算完成时就直接使用，而不是等待它写回寄存器。而在 Load-Use 情况下，需要插入额外的一个 Stall

![](image-15.png)

![](image-16.png)

#### Code Scheduling

除了硬件解决方案，还可以通过编译器重新排列指令来避免阻塞。

![](image-17.png)

#### Control Hazard

如果 `beq` 尚未判断分支是否成立，CPU 就不能确定下一条应该取出的指令。这就是 Control Hazard。有三种处理思路（Static 与 Dynamic Branch Prediction）

1. **提前判断分支**

   将分支目标地址计算及寄存器比较尽可能提前，例如增加硬件，在 ID 阶段完成分支判断。

2. **Stall on Branch（等待分支）**

   遇到分支指令时暂停取指，直到确定分支结果。这种方式简单，但会浪费流水线周期。

3. **Branch Prediction（分支预测）**

   提前预测分支结果，按照预测的方向继续取指。如果预测错误，则丢弃错误路径的指令，重新取指。

### Pipelined Datapath

![](image-18.png)

假设第一条指令在 ID 阶段读取了两个操作数，准备在下一个周期进入 EX。与此同时，第二条指令也即将进入 ID，读取新的操作数。如果没有专门的存储部件保存第一条指令的数据，就可能发生数据覆盖。因此，需要在相邻流水线阶段之间增加 Pipeline Registers（流水线寄存器）。它们与 RISC-V 的 x0～x31 不同，不属于程序员直接操作的通用寄存器，而是 CPU 内部用于保存阶段间信息的硬件部件，在时钟边沿更新。

流水线中不仅要传递数据，还必须传递该数据对应的指令信息！

### Pipelined Control

假设某个周期：

- WB 阶段是一条 ld，需要 RegWrite = 1。
- MEM 阶段是一条 sd，需要 MemWrite = 1。
- ID 阶段是一条 beq，主控制器正在生成 beq 对应的控制信号。

如果 WB 直接使用当前主控制器产生的 RegWrite，得到的就是 beq 的 RegWrite = 0。

这会导致前面的 Load 指令无法正常写回。

因此不能用当前 ID 阶段的控制信号直接控制其他阶段。所以**每条指令的控制信号必须随着该指令在流水线中向后传递**

| 阶段 | 控制信号 | 位数 |
| --- | --- | --- |
| IF | 无需设置本表中的主控制信号 | 0 |
| ID | 无需设置本表中的主控制信号 | 0 |
| EX | ALUOp、ALUSrc | 3 |
| MEM | Branch、MemRead、MemWrite | 3 |
| WB | MemtoReg、RegWrite | 2 |

![](image-19.png)

## 数据冒险与解决机制

CPU 怎么知道哪两条指令存在依赖？怎么知道应该从哪里转发数据？什么时候必须暂停流水线？暂停流水线时，具体哪些硬件部件停止工作？本节就是从硬件实现的角度回答这些问题。

### Dependencies and Forwarding

```asm
sub x2, x1, x3       # I1
and x12, x2, x5      # I2
or  x13, x6, x2      # I3
add x14, x2, x2      # I4
sd  x15, 100(x2)     # I5
```

第一条指令产生新的 x2，后面四条指令都需要使用这个 x2。这种依赖称为 RAW（Read After Write，写后读），即后续指令需要读取前面指令产生的结果。

显然，这五条指令可以通过合理的 Forwarding 和寄存器组的时序设计做到 0 Stall

### Detecting the Need to Forward

#### Detecting Data Hazard

之前我们知道流水线寄存器需要保存 rd。为了判断数据依赖，现在还需要传递源寄存器的编号 rs1、rs2。

| 字段 | 含义 |
| --- | --- |
| `ID/EX.RegisterRs1` | 当前 EX 阶段指令的第一个源寄存器编号 |
| `ID/EX.RegisterRs2` | 当前 EX 阶段指令的第二个源寄存器编号 |
| `EX/MEM.RegisterRd` | 当前 MEM 阶段指令的目标寄存器编号 |
| `MEM/WB.RegisterRd` | 当前 WB 阶段指令的目标寄存器编号 |

注意，这里保存的是 Register Number（寄存器编号），不是寄存器中的数据。

#### 转发条件

| 类型 | 匹配条件 | 转发来源 |
| --- | --- | --- |
| 1a | `EX/MEM.Rd = ID/EX.Rs1` | EX/MEM → ALU A |
| 1b | `EX/MEM.Rd = ID/EX.Rs2` | EX/MEM → ALU B |
| 2a | `MEM/WB.Rd = ID/EX.Rs1` | MEM/WB → ALU A |
| 2b | `MEM/WB.Rd = ID/EX.Rs2` | MEM/WB → ALU B |

除此之外，还需确认`RegWrite = 1`和`Rd ≠ 0`，因为 RISC-V 的 x0 永远等于 0

#### Forwarding Unit

转发电路的硬件实现如下，在 ALU 两个输入端前分别增加了一个三路 MUX，并增加了 Forwarding Unit（转发单元）。

![](image-20.png)

Forwarding Unit 根据寄存器编号及 RegWrite 等信号，生成控制信号
ForwardA 和 ForwardB。它们的控制信号表如下

| MUX 控制码 | 数据来源 | 含义 |
| --- | --- | --- |
| `00` | `ID/EX` | 使用原本从寄存器组读取的数据 |
| `10` | `EX/MEM` | 使用较近的 ALU 运算结果 |
| `01` | `MEM/WB` | 使用内存读取结果或较早的 ALU 结果 |

#### Double Data Hazard

当转发条件同时成立时，EX Hazard 的优先级高于 MEM Hazard，这是因为在计算中必须使用最新的结果。用数学逻辑表示：

$$
ForwardA=
\begin{cases}
10,&EXHazard_A\\
01,&MEMHazard_A\land\neg EXHazard_A\\
00,&\text{otherwise}
\end{cases}
$$

### Load-Use Hazard Detection

```asm
ld  x2, 20(x1)
and x4, x2, x5
or  x8, x2, x6
add x9, x4, x2
sub x1, x6, x7
```

第一条 `ld` 与第二条 `and` 存在紧邻的 Load-Use Hazard。与普通 ALU 指令相比，Load 指令的数据产生时间不同，因此，不能直接将 ld 的 EX/MEM.ALUResult 作为加载结果转发，否则转发过去的将是地址，而不是数据。

#### Load-Use 检测条件

$$
\boxed{
\begin{aligned}
ID/EX.MemRead\land (&ID/EX.Rd=IF/ID.Rs1
\lor ID/EX.Rd=IF/ID.Rs2)
\end{aligned}
}
$$

这三个条件表达的是，上一条指令是 Load 且下一条指令需要读取它即将写入的寄存器；因此必须插入一个 Stall。

### How to Stall the Pipeline

当 Hazard Detection Unit 检测到存在 Load-Use Hazard 的时候，需要执行三个操作：

1. 冻结PC `PCWrite = 0`
2. 冻结 IF/ID 流水线寄存器
3. 将写入 ID/EX 的控制信号全部置零(使下一周期 EX 阶段执行一个 Bubble，即无效操作)

![](image-21.png)

![](image-22.png)

### Stalls and Performance

Stall 会降低性能，但它是保证程序正确执行所必需的。

根据前面学过的公式：

$$
Cycles=n+4+StallCycles
$$

$$
CPI=\frac{n+4+StallCycles}{n}
$$

如果忽略流水线填充和排空的开销，长期平均 CPI 可以近似表示为：

$$
\boxed{CPI\approx1+\frac{StallCycles}{IC}}
$$

编译器可以根据具体的流水线结构重新安排指令，减少不必要的 Stall。

## 控制冒险与分支预测

### Branch Hazards

我们在之前已经学习过完整流水线数据通路，即IF, ID, EX, MEM, WB。在原始流水线设计中，直到 MEM 阶段才能最终确定是否跳转。假设采用`Predict Not Taken(最终不跳转)`，但分支最终成立，则需要`flush`掉三条已经进入流水线的错误指令（注意这里branch采用半字唯一表示方式）

```asm
40: beq x1, x0, 16
44: and x12, x2, x5
48: or  x13, x6, x2
52: add x14, x2, x2
...
72: ld  x4, 100(x7)
```

`flush`: 清除已经进入流水线，但不应该执行的指令。它采用的方法是将错误指令的控制信号置零。

### Reducing Branch Delay

#### 提前判断分支

一个很显然的思路是提前判断进入哪条分支。我们将分支判断提前到 ID 阶段，为此需要完成两个操作：

- Computing the branch target address(计算分支目标地址)
- Evaluating the branch decision(判断分支是否成立)

需要新增两个硬件来负责做这两件事：Target Address Adder 和 Register Comparator.

其中，Register Comparator 对两个操作数的对应位进行 XOR，再将所有结果进行 OR，如果结果为 0，就证明所有对应位都相等。这种比较电路使 beq 不再需要等待 EX 阶段的 ALU。分支提前后的性能如下：

![](image-24.png)

#### Example: Branch Taken

```asm
36: sub x10, x4, x8
40: beq x1, x3, 16
44: and x12, x2, x5
48: or  x13, x2, x6
52: add x14, x4, x2
56: sub x15, x6, x7
...
72: ld  x4, 50(x7)
```

假设分支成立，则结果如下

![](image-25.png)

### Data Hazards for Branches

#### New Data Hazards

普通 ALU 指令操作数是在 EX 阶段使用的，beq 提前到 ID 阶段比较，就意味着它必须提前一个周期获得正确的操作数。因此，需要增加：

- 向 ID 阶段比较器进行转发的线路。
- 针对分支指令的 Forwarding Logic。
- 针对分支指令的 Hazard Detection Logic。

原来的 Forwarding Unit 只负责 EX 阶段的操作数选择，不能直接满足这个需求。

#### Different Cases

**1. ALU -> 相邻 Branch**

```asm
add x5, x6, x7
beq x5, x0, target
```

![](image-26.png)

第3周期中，add 正在 EX 阶段计算，而 beq 已经在 ID 阶段需要使用 x5。但是 x5 要到第3周期结束时才计算完成。因此需要暂停一个周期，让 beq 在第4周期获得结果。

$$
\boxed{Stall=1}
$$

**2. Load -> 相邻 Branch**

```asm
ld    x5, 0(x6)
beq   x5, x0, target
```

![](image-27.png)

ld 直到第4周期的 MEM 阶段结束才获得实际数据。因此 beq 必须等待到第5周期才能在 ID 阶段使用 x5。

$$
\boxed{Stall=2}
$$

#### Examples

```asm
ld  x5, addr
add x8, x9, x10
beq x5, x8, target
```

虽然 beq 同时存在两种需要等待的数据依赖，但是它们可以同时等待，所以总共需要 1 个 Stall 就可以了。

| 相邻指令依赖 | 使用数据的阶段 | Stall |
| --- | --- | --- |
| ALU → ALU | EX | 0 |
| Load → ALU | EX | 1 |
| ALU → Branch | ID | 1 |
| Load → Branch | ID | 2 |

### Branch Prediction

对于更深的流水线以及 Superscalar（超标量）处理器，一次分支预测错误可能浪费大量周期，并清除多条已经取入的指令。

因此，现代处理器不能每遇到分支就停下来等待结果，而需要提前预测。

#### Delayed Branch

Delayed Branch 的基本思想是由编译器将分支前面的一条无关指令调整到分支指令之后的 Delay Slot（延迟槽）中执行。
在采用延迟分支的 ISA 中，延迟槽中的指令无论分支是否成立都需要执行,
这样可以将原本浪费的周期用于执行有效指令。

#### Dynamic Branch Prediction

动态预测通过硬件记录分支指令过去的执行结果，预测它未来的行为。
PPT 引入了 Branch Prediction Buffer 和 Branch History Table（BHT，分支历史表）

| 内容 | 功能 |
| --- | --- |
| Index | 根据分支指令地址索引 |
| Entry | 保存分支预测状态 |
| Taken（T） | 预测发生跳转 |
| Not Taken（N） | 预测不发生跳转 |

### 1/2-Bit Predictor

#### 1-bit

使用一个二进制位记录上一次分支执行的结果。0 对应 Predict Not Taken，1 反之。它的规则是下一次分支预测结果等于上一次实际分支结果。

它有一定的缺陷，例如在嵌套循环中，1-bit Predictor 往往会对每轮内层循环产生两次预测错误。在上述稳定重复模式下，每10次预测会错2次，Accuracy = 80%，所以我们需要更稳定的操作器。

#### 2-bit

1-bit Predictor 的问题在于，它只要预测错误一次就会改变预测方向。

因此使用两个 bit 表示预测方向以及置信程度。

| 二进制状态 | 名称 | 预测结果 |
| --- | --- | --- |
| `00` | Strongly Not Taken（SNT） | N |
| `01` | Weakly Not Taken（WNT） | N |
| `10` | Weakly Taken（WT） | T |
| `11` | Strongly Taken（ST） | T |

![](image-28.png)

面对嵌套循环问题时，显然在同上的稳定重复模式中，10 次只会出现预测错误 1 次。

### Branch Target Buffer(BTB)

BTB 是一个缓存分支目标地址的硬件结构。在 IF 阶段，根据当前 PC 查询 BTB。如果命中，且预测分支为 Taken，就可以立即获得预测的目标地址。

![](image-29.png)

### CPI and Branch Taken

假设：

$$
CPI_{\rm ideal}=1
$$

分支指令比例为 $f_b$，预测错误率为 $p_m$，每次预测错误的损失为 $P$ 个周期。

忽略流水线填充、排空及其他冒险：

$$
\boxed{CPI=1+f_b\times p_m\times P}
$$

例如：

- 20% 的指令是分支指令。
- 分支预测准确率为90%。
- 每次预测错误损失3个周期。

则：

$$
CPI=1+0.2\times0.1\times3
=\boxed{1.06}
$$

## 异常与中断

解决控制冒险时，程序的执行顺序因为分支指令而发生改变。但有时候，即使没有分支指令，CPU 也必须突然改变程序的执行流程，
例如遇到非法指令、硬件异常或外部设备发来的中断请求。

本节研究 CPU 如何正确处理这些事件。

### Exceptions and Interrupts

Exception 和 Interrupt 都属于需要改变正常程序控制流的事件。

| 对比 | Exception | Interrupt |
| --- | --- | --- |
| 中文 | 异常 | 中断 |
| 来源 | CPU 内部 | 外部 I/O 控制器 |
| 时间关系 | 通常与当前指令有关 | 通常与当前指令无关 |
| 例子 | 非法指令、溢出、系统调用 | 键盘、外部设备请求 |
| 特点 | 通常是同步的 | 通常是异步的 |

解决异常的基本思想如下👇

![](image-30.png)

### handling Exceptions

#### SEPC, SCAUSE

发生异常后，CPU 必须知道在哪里发生异常 & 发生了什么异常？因此 RISC-V 引入了两个特殊寄存器。

| 寄存器 | 英文全称 | 保存内容 |
| --- | --- | --- |
| SEPC | Supervisor Exception Program Counter | 异常或被中断指令的地址 |
| SCAUSE | Supervisor Exception Cause Register | 异常或中断的原因 |

SEPC 保存的是 PC，而不是指令本身。SCAUSE 在 RV64 中为 64 bit，PPT 指出其中很多位未被使用。

P102 给出的原因编码示例：

| Exception Cause | PPT 示例编码 |
| --- | --- |
| Undefined Opcode | 2 |
| Hardware Malfunction | 12 |

#### Handler

保存必要信息之后，CPU 跳转至异常处理程序。Handler 就能够根据 SEPC 确定异常发生的位置，根据 SCAUSE 确定异常类型。

除了使用统一的 Handler 入口地址，还可以根据异常或中断的类型直接进入不同的处理程序。这种机制称为 Vectored Interrupts（向量中断）。按照 PPT 介绍的通用机制：

$$
HandlerAddress=VectorBase+VectorOffset
$$

其中 VectorBase 表示向量表基地址，VectorOffset 表示根据事件原因确定的偏移量。

最终，异常处理程序首先读取异常原因，再确定需要采取的操作。如果异常可以恢复，则采取纠正措施，再根据 SEPC 返回原程序。如果异常无法恢复，则终止程序，并利用 SEPC、SCAUSE 等信息报告错误。

### Exceptions in a Pipeline

在流水线处理器中，可能同时有五条指令正在执行。如果其中一条发生异常，其他指令应该怎么办？

假设`add x1, x2, x1`在 EX 阶段发生硬件异常。

CPU 必须完成以下操作：

1. 防止发生异常的 add 错误修改 x1。
2. 允许该指令之前的指令正常完成。
3. Flush 发生异常的指令及其之后的指令。
4. 保存 SEPC 和 SCAUSE。
5. 将 PC 更新为 Handler 的入口地址。

这需要我们加入一些硬件：

| 新增或扩展部件 | 作用 |
| --- | --- |
| IF.Flush | 清除错误的取指结果 |
| ID.Flush | 使 ID 阶段指令失效 |
| EX.Flush | 阻止 EX 阶段异常指令产生有效的后续操作 |
| SEPC | 保存异常指令地址 |
| SCAUSE | 保存异常原因 |
| PC MUX 新输入 | 选择 Handler 入口地址 |
| Control MUX | 将相关控制信号清零 |

![](image-31.png)

### Multiple Exceptions

由于流水线同时执行多条指令，可能在同一个时钟周期内检测到多个异常。这时我们需要 Deal with the exception from the earliest instruction. 这里的 earliest 是指程序顺序最早的指令，而不是最先被硬件检测到异常的指令。

### Precise Exceptions

**Precise Exceptions**：精确异常。是指发生异常时，处理器能够提供与程序顺序一致的可见状态。对于本节讨论的可重启异常，需要保证异常指令之前的指令完成，异常指令及后续指令没有产生不应有的可见状态修改，并且能够准确确定异常位置。

现代 CPU 更难实现精确异常，有以下的两个原因

- Multiple Issue（多发射）：每个周期可以发射多条指令。
- Out-of-Order Completion（乱序完成）：后面的指令可能比前面的指令更早完成。

**Imprecise Exceptions**：不强制要求精确异常。处理的基本思想是，CPU 直接停止流水线，保存当前状态和异常原因，然后让 Handler 自己判断哪些指令发生异常、哪些指令需要完成、哪些指令需要清除，甚至可能需要软件手动完成部分指令的操作。

## 指令级并行与现代处理器

### Instruction-Level Parallelism

Instruction-Level Parallelism（指令级并行）指的是在一个指令流中并行执行多条指令，之前学过的 Pipelining 就是一种 ILP 技术。

进一步提高 ILP 的方法还有 Deeper Pipeline 和 Multiple Issue

![](image-32.png)

**IPC（Instructions Per Cycle）**：平均每个时钟周期完成的指令数量。

$$
\boxed{IPC=\frac{IC}{Cycles}}
$$

$$
\boxed{CPI=\frac1{IPC}}
$$

**Examples**：一个 4 GHz、4-way Multiple-Issue 处理器。

$$
IPC_{\rm peak}=4
$$

$$
CPI_{\rm peak}=\frac14=0.25
$$

$$
Performance=4\times4\times10^9
$$

$$
=\boxed{16\ BIPS}
$$

**BIPS**：Billion Instructions Per Second，每秒十亿条指令。

#### 两种多发射机制

| 对比 | Static Multiple Issue | Dynamic Multiple Issue |
| --- | --- | --- |
| 中文 | 静态多发射 | 动态多发射 |
| 调度者 | Compiler | CPU |
| 调度时间 | 编译时 | 运行时 |
| 指令组织 | 编译器提前分配 Issue Slots | CPU 动态选择指令 |
| 冒险处理 | 编译器检测并规避 | 硬件动态处理 |
| 硬件复杂度 | 相对较低 | 相对较高 |

### Speculation

**Speculation（推测执行）**：在尚未确定某项操作是否应该执行时，提前作出预测并开始执行，之后再验证预测是否正确。静态多发射和动态多发射都可以采用推测技术，下面是两个例子：

**Branch Speculation（分支推测）**： 我们上一节学习的分支预测就是典型的推测执行。沿预测路径执行，预测错误则回滚。

**Load Speculation（加载推测）**： 提前执行 Load，如果发现相关内存位置被此前的 Store 修改，导致读取结果不正确，则进行回滚或重新执行。这是因为提前执行 load 包含了一个不存在影响正确结果的内存依赖的推测。

如果是 Compiler Speculation，即编译器重排指令，那么执行 Fix-up Instructions 纠正。如果是 Hardware Speculation，即硬件向前查看并提前执行，那么暂存结果，预测错误时清除缓冲区。

如果被提前执行的指令产生异常：

| 推测方式 | 异常处理 |
| --- | --- |
| Static Speculation | ISA 可以提供延迟异常报告的支持 |
| Dynamic Speculation | 暂存异常信息，等待确认该指令确实应该执行 |

### Static Multiple Issue

静态多发射中，编译器将能够在同一个周期发射的指令组织成一个 Issue Packet（发射包）。一个发射包指定多个并行操作，可以将其看作一条很长的指令。这就是 VLIW（Very Long Instruction Word，超长指令字）的基本思想。编译器根据处理器拥有的执行资源来安排每个发射包。

假设一种静态双发射的 RISC-V 模型（RISC-V with Static Dual Issue），每个发射包包含两个 Issue Slots (ALU/Branch + Load/Store, 64 bits in total)。为了实现每周期两条指令，硬件需要支持每周期取两条指令、最多读取四个寄存器操作数、写回两个结果，并提供独立的算术运算与访存地址计算路径。之所以需要两个 ALU，是因为算术指令和访存指令可能同时进入 EX 阶段。

![](image-33.png)

![](image-34.png)

**Hazards in Dual Issue**：单发射流水线中可以通过 Forwarding 消除的相邻 ALU 依赖，在双发射的同一个包内却不能直接解决。Load-Use Hazard 依然需要一个发射周期的间隔，但由于每个周期存在两个发射位置，一个等待周期可能浪费两个指令槽。因此双发射需要更加积极的指令排程（Aggressive Scheduling）。

### Scheduling Static Multiple Issue

#### Scheduling Example

```asm
Loop:
    ld   x31, 0(x20)
    add  x31, x31, x21
    sd   x31, 0(x20)
    addi x20, x20, -8
    blt  x22, x20, Loop
```

ld → add → sd 是真正的数据依赖，顺序不能改变。addi 更新指针，blt 需要使用更新后的指针。但是，我们可以提前执行 addi，只要保证后续 Store 仍然访问原来的地址即可，标准排程如下👇

| Cycle | ALU / Branch | Load / Store |
| --- | --- | --- |
| 1 | `nop` | `ld x31,0(x20)` |
| 2 | `addi x20,x20,-8` | `nop` |
| 3 | `add x31,x31,x21` | `nop` |
| 4 | `blt x22,x20,Loop` | `sd x31,8(x20)` |

#### Loop Unrolling

我们还可以通过 Loop Unrolling（循环展开）减少 nop ，它可以将循环体复制多次，使每轮循环处理更多数据，从而暴露更多独立指令。但是，如果每次循环展开仍然使用同一个寄存器 x31，就会产生新的寄存器依赖问题。这是 Name Dependence(名字依赖) ，解决方法是使用不同的寄存器：

```asm
sd x31, 0(x20)
ld x30, -8(x20)
```

| Cycle | ALU / Branch | Load / Store |
| --- | --- | --- |
| 1 | `addi x20,x20,-32` | `ld x28,0(x20)` |
| 2 | `nop` | `ld x29,24(x20)` |
| 3 | `add x28,x28,x21` | `ld x30,16(x20)` |
| 4 | `add x29,x29,x21` | `ld x31,8(x20)` |
| 5 | `add x30,x30,x21` | `sd x28,32(x20)` |
| 6 | `add x31,x31,x21` | `sd x29,24(x20)` |
| 7 | `nop` | `sd x30,16(x20)` |
| 8 | `blt x22,x20,Loop` | `sd x31,8(x20)` |

| 类型 | 英文 | 含义 | 重命名能否消除 |
| --- | --- | --- | --- |
| RAW | Read After Write | 读取之前产生的结果 | 不能 |
| WAR | Write After Read | 后续指令覆盖前面需要读取的寄存器 | 能 |
| WAW | Write After Write | 两条指令写入同名寄存器 | 能 |

### Dynamic Pipeline Scheduling

动态多发射处理器，也称为 Superscalar Processor，与静态多发射不同，它是由 CPU 自己决定每个周期发射0条、1条、2条或更多指令，并在运行时处理结构冒险与数据冒险。编译器不需要提前生成固定的发射包，程序语义的正确性由 CPU 保证。

动态流水线调度(Dynamic Pipeline Scheduling)允许处理器通过 Out-of-Order Execution（乱序执行） 减少等待，下面的例子模拟 l2 依赖 l1，l4 依赖 l3，但它们彼此之间独立的情况。

![](image-35.png)

但这里存在一个问题：如果后面的指令先完成，之前的指令后来发生异常怎么办？解决原则如下 `Out-of-Order Execution, In-Order Commit` -- 乱序执行，顺序提交，也就是允许后面的指令提前计算，但不能随意提前修改程序可见状态。

![](image-36.png)

**Reservation Station（RS，保留站）**作用是保存已经发射但尚未准备好执行的指令及其操作数，如果某个操作数尚未产生，就等待对应的执行单元提供结果。一旦所需操作数全部准备好，并且执行单元可用，就可以开始执行，不必等待之前的其他无关指令。

**Functional Unit（FU，功能单元）**是 CPU 中实际进行运算的硬件。Integer Units、Floating-Point Units、Load/Store Units 等都是执行单元。

**Reorder Buffer（ROB，重排序缓冲区）**暂存尚未正式提交的指令及其结果，并保持原程序的指令顺序。

### Register Renaming

P124 的循环展开中，寄存器重命名由编译器完成。而现代乱序处理器可以通过硬件动态实现 Register Renaming。比如利用 Reservation Stations 和 Reorder Buffer 实现等效寄存器重命名。当指令进入 Reservation Station 时，有两种情况。

| 操作数状态 | 处理方式 |
| --- | --- |
| 已经在 Register File 或 ROB 中准备好 | 直接将数据复制到 RS |
| 尚未准备好 | 保存依赖信息，等待 Functional Unit 提供结果 |

如果旧操作数已经被复制到 RS 中，那么后面就可以覆盖原寄存器，而不影响这条指令的执行。如果结果还未产生，执行单元以后可以直接将结果发送给等待它的保留站，甚至不需要先更新寄存器组。

动态调度处理器可以利用两类推测进一步提高性能。Branch Speculation，预测分支方向，继续发射预测路径上的指令。Load Speculation，包括Predict Effective Address，Predict Loaded Value，Load Before Store，Store-to-Load Forwarding

### Why Dynamic Scheduling

为什么不能完全依赖编译器？

| 原因 | 解释 |
| --- | --- |
| Unpredictable Stalls | 编译时难以预测 Cache Miss 等运行时事件 |
| Dynamic Branch Outcome | 分支结果通常只有运行时才能确定 |
| Different Implementations | 相同 ISA 的不同 CPU 可能具有不同延迟和冒险特征 |

例如，同一条 Load 指令有时命中 Cache，很快得到结果；有时发生 Cache Miss，需要等待更长时间。编译器无法准确知道每一次运行时的访问延迟，而动态调度可以根据实际情况，选择当前已经准备好的独立指令执行。

多发射确实能够提高性能，但实际效果通常低于理论峰值，这是因为

- True Data Dependence：真正的数据依赖限制并行度。
- Pointer Aliasing：指针别名问题使内存依赖难以判断。
- Limited Instruction Window：处理器能够同时观察和调度的指令数量有限。
- Memory Delay and Bandwidth：内存访问延迟和带宽不足，导致流水线难以保持满载。
- Speculation：正确的推测能够提高性能，错误推测则产生恢复开销。
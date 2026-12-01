---
description: 高级数据结构与算法分析第 11 讲，涵盖近似比、PTAS、FPTAS 和经典近似算法。
---

# Lec 11 近似算法（Approximation）

[跳到需要掌握](#review)

## 近似算法基本理论

### Approximation Ratio

设 $C$ 是算法所得解的目标函数值，$C^*$ 是最优目标函数值。

课件中的定义：

$$
\boxed{\max\left(\frac{C}{C^*},\frac{C^*}{C}\right)
\leq\rho(n)}
$$

对于正的目标函数值，分成两种情况：

|  | 最小化问题 | 最大化问题 |
| --- | --- | --- |
| 例子 | TSP、Bin Packing | Knapsack、Max-Cut |
| 近似比 | $C/C^*$ | $C^*/C$ |
| 2-approx 的含义 | $C\leq2C^*$ | $C\geq C^*/2$ |

!!! note "一些结论！"

    - 近似比一定大于等于 1。
    - 近似比越接近 1，质量保证越好。
    - 近似比是对所有输入的质量保证，而不是每一次运行的实际比值。
    - 贪心算法不一定具有可证明的近似保证。

### Approximation Scheme（近似方案）

Approximation Scheme 允许我们自己指定精度参数 $\varepsilon>0$，实现：

$$
\boxed{\rho=1+\varepsilon}
$$

| $\varepsilon$ | 近似比 |
| --- | --- |
| 0.5 | 1.5 |
| 0.1 | 1.1 |
| 0.01 | 1.01 |
| 0.001 | 1.001 |

精度可以任意提高，但还需要考虑时间复杂度。

### PTAS 与 FPTAS

| 近似方案 | 时间复杂度 |
| --- | --- |
| PTAS | 固定 $\varepsilon$ 后，时间复杂度关于 $n$ 是多项式级 |
| FPTAS | 时间复杂度关于 $n$ 和 $1/\varepsilon$ 都是多项式级 |

判断是否为 FPTAS 时，可以令 $x=1/\varepsilon$，然后观察时间复杂度是否关于 $n$ 和 $x$ 为多项式。

![PTAS 与 FPTAS 的时间复杂度对照](images/ptas-fptas.png)

| 时间复杂度 | PTAS | FPTAS |
| --- | --- | --- |
| $\Theta(n^2/\varepsilon)$ | ✓ | ✓ |
| $\Theta(n^3/\varepsilon^5)$ | ✓ | ✓ |
| $\Theta(n^{1/\varepsilon})$ | ✓ | ✗ |
| $\Theta(n^2 2^{1/\varepsilon})$ | ✓ | ✗ |
| $\Theta(2^n/\varepsilon)$ | ✗ | ✗ |

## Knapsack (背包问题) { #knapsack }

### 动态规划

我们可能有如下的动态规划:

$$
W_{i,p}=
\text{从前 }i\text{ 个物品中选取子集，恰好达到价值 }p
\text{ 所需的最小重量}
$$

初始时 $W_{0,0}=0$，其余不可达状态（包括负价值）记为 $+\infty$。状态转移为：

$$
W_{i,p}=\min\{W_{i-1,p},\ W_{i-1,p-p_i}+w_i\}
$$

由于最大可能的总价值不超过 $np_{\max}$，所以 DP 表的大小为：

$$
n\times np_{\max}
$$

时间复杂度：

$$
\boxed{O(n^2p_{\max})}
$$

它不是真正的多项式时间，因为 $p_{\max}$ 可以用极小的输入规模表示极大的数字，此时 DP 要处理极其大量的数据，运行时间可能随实际输入长度呈指数级增长，这是 Pseudo-polynomial Time Algorithm (伪多项式时间算法)

### Knapsack 近似算法

#### Fractional Knapsack

   物品可以被切割，只拿其中的一部分。

   那么应该按照什么规则选择物品呢？

   - 优先选择价值最高的？
   - 优先选择重量最轻的？
   - 优先选择单位重量价值最高的？

   答案是第三种，即按照 Profit Density（价值密度） 从大到小选择。

   对于 Fractional Knapsack，按照价值密度进行贪心，一定能够得到最优解，时间复杂度为 $O(n\log n)$。

#### 0-1 Knapsack

   我们可以通过改进贪心算法实现 2-approximation。

   算法步骤：

   - 先排除超重物品，再按价值密度 $p_i/w_i$ 降序装入，遇到第一个装不下的物品时停止。
   - 单独寻找能够装入背包的价值最高的物品。
   - 比较两个方案，选择价值较大的方案。

#### Profit Scaling（价值缩放）与 FPTAS

我们可以牺牲一点精度，将物品的价值缩小，再运行动态规划。

👇将所有价值除以 100000，再向上取整。

![背包物品价值缩放的示例](images/profit-scaling.png)

只要合理地根据 $\varepsilon$ 设置缩放比例，就可以同时满足：

- 近似比为 $1+\varepsilon$。
- 时间复杂度关于 $n$ 和 $1/\varepsilon$ 均为多项式级。

因此，**0-1 Knapsack 存在 FPTAS**。

补充一个常见实现的复杂度结论：通过合适的价值缩放，将 $p'_{\max}$ 控制为 $O(n/\varepsilon)$，代入上述按价值定义状态的 DP，可以得到：

$$
O(n^2p'_{\max})
=\boxed{O\left(\frac{n^3}{\varepsilon}\right)}
$$

## Bin Packing { #bin-packing }

### 问题定义

给定 $n$ 个物品，每个物品的大小满足：

$$
0<s_i\leq1
$$

每个箱子的容量都是 1，要求使用尽可能少的箱子装下所有物品。

PPT 中的经典例子：

$$
0.2,\ 0.5,\ 0.4,\ 0.7,\ 0.1,\ 0.3,\ 0.8
$$

最优解需要 3 个箱子，即 $OPT=3$。

### Online Algorithm (只有当前状态信息)

| 算法 | 选择策略 |
| --- | --- |
| Next Fit（NF） | 只考虑当前箱子 |
| First Fit（FF） | 选择第一个能够装下的箱子 |
| Best Fit（BF） | 选择装入后剩余空间最小的箱子 |

👇下面的内容很重要！！！

| 算法 | 使用箱子数量上界 | 时间复杂度 |
| --- | --- | --- |
| Next Fit | $2OPT-1$ | $O(n)$ |
| First Fit | $1.7OPT$ | $O(n\log n)$ |
| Best Fit | $1.7OPT$ | $O(n\log n)$ |

*其中 FF 和 BF 的复杂度指采用高效数据结构实现的情况。*

### Offline Algorithm (可以提前获取所有物品信息)

因此我们可以先将物品按照大小降序排序：

$$
0.8,\ 0.7,\ 0.5,\ 0.4,\ 0.3,\ 0.2,\ 0.1
$$

然后执行 First Fit，这就是 First Fit Decreasing（FFD）。

$$
\boxed{FFD(I)\leq\frac{11}{9}OPT+\frac69}
$$

（绝对近似比为 $3/2$，渐近近似比为 $11/9$。）

## Minimum Vertex Cover (最小顶点覆盖) { #vertex-cover }

给定无向图 $G=(V,E)$，选择尽可能少的顶点，使每条边至少有一个端点被选中。

一般图的 Minimum Vertex Cover 是 NP-Hard 问题

### $O(\log n)$-approximation { #olog-n-approximation data-toc-label="O(log n) 近似" }

每次选择能够覆盖最多未覆盖边的顶点，近似比是 $O(\log n)$

具体步骤：
1. 选择当前度数最大的顶点。
2. 将其加入顶点覆盖集合。
3. 删除与该顶点相连的所有边。
4. 重复上述操作，直到没有剩余的边。

### 2-approximation

每次：
1. 任意选择一条尚未覆盖的边 $(u,v)$。
2. 将两个端点 $u,v$ 都加入集合。
3. 删除与 $u,v$ 相连的所有边。
4. 重复直到没有剩余的边。

使用邻接表可以在 $O(|V|+|E|)$ 中实现。算法选中的边两两没有公共端点，最优解必须为这些边各选至少一个端点，而算法各选两个。

## Minimum dominating set (最小支配集问题) { #dominating-set }

选择尽可能少的顶点，使每个顶点满足以下条件之一：
- 自己被选中；
- 至少有一个直接相邻的顶点被选中。

### Greedy Algorithm

每次选择能够覆盖最多尚未被覆盖顶点的顶点。

具体步骤：
1. 初始化支配集为空。
2. 计算每个候选顶点能够新增覆盖多少顶点（包括自己）。
3. 选择新增覆盖数量最多的顶点。
4. 重复，直到所有顶点都被覆盖。

设 $n$ 为顶点数量，该贪心算法是 $O(\log n)$-approximation

| 对照项 | Minimum Vertex Cover | Minimum Dominating Set |
| --- | --- | --- |
| 覆盖对象 | 边 | 顶点 |
| 贪心策略 | 覆盖最多未覆盖边 | 覆盖最多未覆盖顶点 |
| 贪心近似比 | $O(\log n)$ | $O(\log n)$ |
| 经典 2-approx 算法 | 有 | 一般图中没有这种常数近似保证（假设 P≠NP） |
| 优化问题类型 | NP-Hard | NP-Hard |

## Maximum Clique (最大团问题) { #max-clique }

寻找尽可能多的顶点，使它们两两之间都有边（等价于在原图的补图中找最大独立集）。

它是最难的 NP-Hard 问题之一

### $O(n)$-approximation { #on-approximation data-toc-label="O(n) 近似" }

非常简单。对于一个有 $n$ 个顶点的非空图，任意一个顶点都构成一个团，而最优解最多包含 $n$ 个顶点，因此有 $O(n)$ 的近似比。对任意固定的 $0<\varepsilon<1$，达到 $n^{1-\varepsilon}$ 的近似比是 NP-hard 的。

## Scheduling (调度问题) { #scheduling }

### 问题定义

给定：

- $m$ 台性能相同的机器；
- $n$ 个不可拆分的独立任务；
- 每个任务的执行时间 $t_i$。

要求将任务分配给各台机器，使得最大完工时间（Makespan）最小。

$$
\boxed{\min\max_{1\leq i\leq m}T_i}
$$

其中 $T_i$ 表示第 $i$ 台机器的总负载。

m machines

| 近似比 | 调度策略 |
| --- | --- |
| $2 - 1/m$ | always schedule the job into the machine whose total workload is the least, where $m$ denotes the number of machines. |
| $4/3 - 1/(3m)$ | Decreasing List scheduling |

## Traveling Salesman Problem (TSP) { #tsp }

在带权无向完全图中寻找总权重最小的 Hamilton Cycle。

度量 TSP 的距离满足下列性质。对一般非度量 TSP，除非 $P=NP$，否则不存在具有固定常数近似比的多项式时间算法。

| 性质 | 数学表达 |
| --- | --- |
| Non-negativity 非负性 | $d(x,y)\geq 0$ |
| Identity 同一性 | $d(x,y)=0\iff x=y$ |
| Symmetry 对称性 | $d(x,y)=d(y,x)$ |
| Triangle Inequality 三角不等式 | $d(x,y)\leq d(x,z)+d(z,y)$ |

### 2-approximation

1. 使用 Prim 或 Kruskal 构造最小生成树 MST。
2. 从任意顶点出发，对生成树进行遍历，每条边走两次。
3. 跳过已经访问过的顶点，最后回到起点。由三角不等式，直接连接的距离不超过被替代的路径长度，因此所得回路的总权重不超过 MST 权重的两倍。

**存在 Christofides Algorithm 实现 1.5-approximation**

*固定维数的欧氏空间中，TSP 存在 PTAS。*

## Activity Selection { #activity-selection }

![活动选择问题的时间区间示意图](images/activity-selection.png)

👆我们需要在上述活动中选择尽可能多的互不冲突的活动

| 贪心策略 | 是否保证最优 |
| --- | --- |
| Earliest Start Time：最早开始 | ✗ |
| Shortest Duration：持续时间最短 | ✗(2-approx) |
| Earliest Finish Time：最早结束 | ✓(optimal) |
| Fewest Conflicts：冲突数量最少 | ✗(1.5-approx) |

???+ example "最早结束策略的正确性证明"

    证明：假设：

    - $g_1$ 是贪心算法选择的第一个活动。
    - $o_1$ 是某个最优解选择的第一个活动。

    因为 $g_1$ 的结束时间不晚于 $o_1$，所以可以将最优解中的 $o_1$ 替换为 $g_1$。

    替换之后：

    - 不会与后续活动产生新的冲突。
    - 选择的活动数量没有减少。
    - 得到的仍然是一个最优解。

    这说明一定存在一个包含贪心选择的最优解。

    然后对剩余活动重复这一过程，即可证明整个贪心算法能够得到最优解。

## K-Center { #k-center }

给定 $n$ 个居民点，从中选择 $K$ 个点建立医院，使距离最近医院最远的居民，其距离尽可能小。

$$
dist(s_i,C)=\min_{c\in C}dist(s_i,c)
$$

表示某个点到最近中心的距离。

$$
r(C)=\max_i dist(s_i,C)
$$

表示整个方案的覆盖半径（Covering Radius）。

优化目标就是：

$$
\boxed{\min_{|C|=K}r(C)}
$$

注意：K-Center 最小化的是最大距离，不是距离之和。

度量 K-Center 存在 2-approximation。对于不满足三角不等式的一般距离，除非 $P=NP$，否则不存在具有固定常数近似比的多项式时间算法。

### Greedy-2r 算法
这个算法有一个前提：我们先猜测最优覆盖半径为 $r$ 或者不超过 $r$。

算法步骤：
1. 任意选择一个尚未被覆盖的点作为中心。
2. 删除距离该中心不超过 $2r$ 的所有点。
3. 重复上述操作，直到所有点被覆盖。
4. 检查使用的中心数量是否超过 $K$。

如果我们事先并不知道最优半径是多少，可以通过 Binary Search（二分查找） 来寻找合适的 $r$。在课件讨论的整数半径情形下，这可以得到 2-approximation

### **Greedy-Kcenter 算法**

也称为 Farthest First（最远点优先）。

算法步骤只有三个：
1. 任意选择一个点作为第一个中心。
2. 选择距离当前中心集合最远的点作为新中心。
3. 重复直到选择了 $K$ 个中心。

对度量 K-Center，这是 2-approximation，时间复杂度为 $O(nK)$（维护每个点到最近中心的距离）。另外，通过 Minimum Dominating Set 归约可得：
$$
\boxed{\rho<2\text{ is impossible unless }P=NP}
$$
因此，若 $P\ne NP$，一般 Metric K-Center 的最佳多项式时间近似比为 2，也不存在 PTAS。

## Maximum Cut { #max-cut }

将无向图的所有顶点划分为两个集合 $S,T$，使两个集合之间的边数尽可能多(这是一个最大化问题)

### Randomized Algorithm

对于每个顶点，独立地以 $1/2$ 的概率将其放入 S 或 T，每条边被切割的概率是 1/2，因此有期望意义上的 2-approximation(并不是每一次都能保证！)

### Greedy Algorithm

依次处理每个顶点，将其放入能够产生更多新割边的集合, 这个算法每次都能保证至少切割当前顶点与已处理顶点之间一半的边。因此它是确定性的2-approximation

## 需要掌握 { #review }

| 主题 | 复习重点 |
| --- | --- |
| [背包问题](#knapsack) | 掌握按容量和按价值定义状态的两种动态规划，以及 0-1 背包的 2-近似算法和基于价值缩放的 FPTAS。 |
| [装箱问题](#bin-packing) | 记住 Next Fit 的箱数上界 $2OPT-1$、First Fit 的 $1.7OPT$，以及 First Fit Decreasing 的 $\frac{11}{9}OPT+\frac{6}{9}$。 |
| [调度问题](#scheduling) | 理解列表调度如何把任务分给当前负载最小的机器，并记住近似比 $2-\frac{1}{m}$。 |
| [最小顶点覆盖](#vertex-cover) | 掌握每次覆盖最多剩余边的 $O(\log n)$ 近似，以及每次选一条剩余边并取两个端点的 2-近似算法。 |
| [旅行商问题（TSP）](#tsp) | 知道一般非度量 TSP 的不可近似性（除非 $P=NP$），掌握度量 TSP 的 2-近似算法，并知道 Christofides 算法给出 $1.5$-近似。 |
| [活动选择](#activity-selection) | 掌握最早结束策略求最优解的方法，并记住最短持续时间策略的 2-近似和最少冲突策略的 $1.5$-近似。 |
| [K-Center](#k-center) | 知道一般非度量情形的不可近似性（除非 $P=NP$），掌握度量情形下的 2-近似算法。 |
| [最大割](#max-cut) | 掌握随机分配和贪心分配这两种 2-近似算法。 |
| [最小支配集](#dominating-set) | 记住每次覆盖最多新顶点的贪心算法具有 $O(\log n)$ 近似比。 |
| [最大团](#max-clique) | 记住任取一个顶点即可得到 $O(n)$ 近似。 |

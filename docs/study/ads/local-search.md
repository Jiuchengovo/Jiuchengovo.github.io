---
description: 高级数据结构与算法分析第 12 讲，涵盖局部搜索、模拟退火、Hopfield 网络和加权最大割。
---

# Lec 12 局部搜索（Local Search）

## Local Search 基本框架

| 概念 | 含义 |
| --- | --- |
| Feasible Set（FS） | 所有可行解组成的集合 |
| $cost(S)$ | 解 $S$ 的目标函数值 |
| Neighbor Relation | 通过小幅修改从一个解得到另一个解 |
| Neighborhood $N(S)$ | 解 $S$ 的所有邻居构成的集合 |
| Local Optimum | 邻域中没有比当前解更优的可行解 |
| Global Optimum | 在整个可行解集合中最优的解 |

### Gradient Descent (梯度下降)

```cpp
S = an arbitrary feasible solution;

while (true) {
    S1 = Search(N(S));
    if (cost(S1) < cost(S))
        S = S1;
    else
        break;
}
return S;
```

这里的 `Search` 在存在更优邻居时必须找到一个。邻域为空时直接终止。

算法一定会终止吗？

如果可行解集合有限，并且每次移动都严格降低 cost，那么算法一定在有限步内终止，因为不可能重复访问同一个解。

!!! note "终止性和解的质量"

    - 有限步终止不代表多项式时间终止。
    - 可行解集合无限时，不一定能在有限步内终止。
    - 终止时得到的是局部最优，不一定是全局最优。

### Vertex Cover

给定无向图 $G=(V,E)$，寻找最小的顶点集合 $S$，使每条边至少有一个端点属于 $S$。

| 要素 | 本题中的定义 |
| --- | --- |
| FS | 所有合法的 Vertex Cover |
| 初始解 | $S=V$，选择全部节点 |
| cost | $cost(S)=\lvert S\rvert$ |
| Neighbor | 增加或删除一个节点后的可行解 |
| 邻居数量 | 最多 $\lvert V\rvert$ 个 |
| Search | 尝试删除节点，同时保持覆盖合法 |

- **Case 0:** 没有边的图，所有节点都可以被删除，最终得到空集，成功找到全局最优解
- **Case 1：** 星形图，如果一开始删除了中心节点，那么剩下的 $n-1$ 个叶节点都不能再删除。最优解只需选中心节点，所以这个例子的近似比为 $n-1$。
- **Case 2：** 链形图。同一个图可能存在不同的局部最优解。即 Minimal Vertex Cover 可能有多种。

### Metropolis Algorithm

既然只允许下降容易陷入局部最优，那么为什么不允许偶尔上升呢？

Metropolis 算法的核心改进有两个：

- 随机选择邻居，而不是寻找最好的邻居。
- 以一定概率接受更差的解。

定义目标函数的变化量：

$$
\Delta cost=cost(S')-cost(S)
$$

接受新解的概率为：

$$
\boxed{
P=
\begin{cases}
1,&\Delta cost\leq 0\\
e^{-\frac{\Delta cost}{kT}},&\Delta cost>0
\end{cases}
}
$$

其中：

- $k$：正常数，通常可以取 1。
- $T>0$ 为温度（Temperature）。
- $\Delta cost$：代价增加量。

| 参数变化 | 接受较差解的概率 |
| --- | --- |
| $T$ 增大 | 增大 |
| $T$ 减小 | 减小 |
| $\Delta cost$ 增大 | 减小 |
| $T\to+\infty$ | 趋近于 1 |
| $T\to0^+$ | 趋近于 0 |

Metropolis 在温度过高时，可能在最优解附近不断增加、删除节点，产生震荡，不能保证有限步终止或找到全局最优解。

### Simulated Annealing (模拟退火)

Metropolis 存在矛盾，即高温容易跳出局部最优，却不容易稳定下来；低温容易稳定下来，却容易陷入局部最优。解决方法就是让温度逐渐降低。

## Hopfield Neural Networks

### Hopfield Network 的基本定义

给定无向图 $G=(V,E)$，每条边具有正或负的整数权重 $w_e$，每个节点具有两种可能的状态：

$$
s_u\in\{+1,-1\}
$$

边的权重代表节点之间的关系：负权边希望两个节点状态相同，正权边希望两个节点状态不同，权重的绝对值表示这种要求的强烈程度

Configuration（配置）指的是给网络中每个节点指定一个状态。
我们的目标是寻找一个足够好的 Configuration，但不一定能够满足所有边的要求。

### Definitions

**Good Edge & Bad Edge**：如果一条边的要求得到满足，则称为 Good Edge，否则为 Bad Edge。

**Satisfied Node**：对于节点 $u$，如果与它相连的 Good Edge 的权重绝对值之和不小于 Bad Edge 的权重绝对值之和，则该节点是 Satisfied 的。注意比较的是权重之和，而不是边的数量。等于时也算 satisfied。

**Stable Configuration**：如果所有节点都是 Satisfied，那么整个 Configuration 就是 Stable 的。注意稳定配置不代表所有边都是 Good Edge。

### State-flipping Algorithm (状态反转算法)

```cpp
S = an arbitrary configuration;

while (!IsStable(S)) {
    u = GetUnsatisfied(S);
    s[u] = -s[u];
}

return S;
```

即从任意配置开始，只要存在不满足的节点，就翻转它的状态。

翻转某个节点以后：

- 与该节点相连的 Good Edge 全部变成 Bad Edge。
- 与该节点相连的 Bad Edge 全部变成 Good Edge。
- 其他边不受影响。

但是翻转一个节点可能导致另一个节点变得不满足，那么算法会不会无限循环呢？

### 终止性与势函数

PPT 定义了一个衡量算法进展的函数：

$$
\boxed{\Phi(S)=\sum_{e\text{ is good}}|w_e|}
$$

称为 Potential Function（势函数）。

同时定义整个网络的边权绝对值之和：

$$
\boxed{W=\sum_{e\in E}|w_e|}
$$

显然：

$$
0\leq\Phi(S)\leq W
$$

???+ example "状态翻转的终止性证明"

    假设我们翻转一个不满足的节点。下面 Good 和 Bad 的求和都只涉及与该节点相连的边。翻转前有

    $$
    \sum_{\text{Bad}}|w_e|>
    \sum_{\text{Good}}|w_e|
    $$

    翻转后，Good 与 Bad 互换，因此：

    $$
    \begin{aligned}
    \Delta\Phi
    &=\Phi(S')-\Phi(S)\\
    &=\sum_{\text{Bad}}|w_e|
    -\sum_{\text{Good}}|w_e|\\
    &>0
    \end{aligned}
    $$

    因为所有边权都是整数，所以每次翻转至少使势函数增加 1。

    而势函数最大只能达到 $W$。

    因此得到 PPT 的重要结论：

    $$
    \boxed{\text{Maximum number of flips}\leq W}
    $$

    State-flipping 一定在有限步内终止，因此 Hopfield Network 一定存在稳定配置。

    注意，虽然最多只需要 $W$ 次翻转，但答案是：不能据此保证多项式时间。
    原因是计算复杂度取决于输入的编码长度，而不是输入数值本身。

## Maximum Cut

给定无向图 $G=(V,E)$，所有边具有正整数权重。将节点划分为两个集合 $A,B$，使跨集合的边权之和最大(注意和 Lec 11 的 Maximum Cut 有区别，这里是存在边权的)

我们可以发现，Maximum Cut 是所有边权均为正数的特殊 Hopfield Network。
因为正权边希望两端状态不同，而加权最大割希望跨集合边的权重之和尽可能大。

| Hopfield Network | Maximum Cut |
| --- | --- |
| $+1$ 状态 | 集合 A |
| $-1$ 状态 | 集合 B |
| Good Edge | 跨集合边 |
| State-flipping | 将节点移到另一集合 |
| $\Phi(S)$ | $w(A,B)$ |

### Single Flip Algorithm

```cpp
S = an arbitrary partition;
while (存在可以增加Cut Value的节点u) {
    Flip(u);
}
return S;
```

### Approximation Ratio

设 $(A,B)$ 是局部最优解，$(A^*,B^*)$ 是全局最优解，则：

$$
\boxed{w(A,B)\geq\frac12w(A^*,B^*)}
$$

这给出 **2-approximation**。局部最优时，每个顶点的跨集合边权之和至少等于同集合边权之和。对所有顶点求和，两类边均各计两次，因此割权重至少为总边权的一半，也至少为最优割权重的一半。

一些经典近似结论

| 研究者 | 结论 |
| --- | --- |
| Sahni–Gonzalez (1976) | 存在 2-approximation 算法 |
| Goemans-Williamson (1995) | 随机化算法的期望割权重至少约为最优值的 $0.87856$，按本笔记的约定，近似比约为 $1.1382$ |
| Håstad (1997) | 若 $P\ne NP$，多项式时间算法无法保证严格优于 $17/16$ 的近似比 |

### Big-improvement-flip

Single-flip 会接受只使割权重增加 1 的翻转。当 $W$ 很大时，翻转次数可能很多。给定 $0<\varepsilon\leq 1$，只接受能严格增加割权重且达到以下阈值的翻转。

$$
\boxed{\Delta w\geq\frac{2\varepsilon}{|V|}w(A,B)}
$$

令 $n=|V|$，当前 Cut Value 为 $C$，就可以写成：

$$
\Delta w\geq\frac{2\varepsilon}{n}C
$$

例如，$n=10,\varepsilon=0.1,C=100$，那么：

$$
\Delta w\geq\frac{2\times0.1}{10}\times100=2
$$

![最大割大步翻转算法的近似比与翻转次数上界](images/max-cut-big-improvement.png)

停止时，每个顶点的翻转收益都至多为 $2\varepsilon C/n$。将这些收益求和可得 $2(W-2C)\leq 2\varepsilon C$，因此 $OPT\leq W\leq(2+\varepsilon)C$。

当割权重为正时，每次翻转使它至少乘以 $1+2\varepsilon/n$。经过 $O(n/\varepsilon)$ 次翻转，割权重至少翻倍一次。总割权重至多为 $W$，因此翻转次数上界为

$$
\boxed{O\left(\frac n\varepsilon\log W\right)}
$$

### Kernighan-Lin Heuristic

前面的 Single-flip 只允许一次翻转一个节点，但如果翻转任意单个节点都不能改进，而同时翻转两个节点却能改进呢？这就需要扩大邻域。邻域越丰富，越不容易陷入较差的局部最优，但搜索成本也越高。这里介绍课件中的 Kernighan–Lin 式单点翻转启发式，逐步贪心构造候选解。

具体步骤：

1. 选择收益最大的节点进行翻转，标记该节点。
2. 在尚未标记的节点中，继续选择收益最大的节点翻转。
3. 每个节点恰好翻转一次，直到全部标记。
4. 在中间产生的配置中选择最好的一个；若优于原配置，则接受。

注意：构造候选解时允许负收益的翻转，这样才能跳出 Single-flip 的局部最优。

当全部节点翻转后：

$$
(A_n,B_n)=(B,A)
$$

两个集合完全交换，因此最终割权重与初始值相同。

PPT 定义的新邻域为：

$$
N(A,B)=\{(A_1,B_1),\ldots,(A_{n-1},B_{n-1})\}
$$

构造这一邻域所需的候选翻转考察次数为：

$$
n+(n-1)+\cdots+1=O(n^2)
$$

所以它无需付出枚举所有 k-flip 的代价。

K-L 是启发式算法，不能据此认为它一定找到全局最优解。
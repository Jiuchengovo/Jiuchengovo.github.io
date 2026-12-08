---
description: 高级数据结构与算法分析第 13 讲，涵盖随机聘用、随机排列、秘书问题和随机快速排序。
---

# Lec 13 随机算法（Randomized Algorithms）

## 随机算法基础

### What to randomize?

| 算法 | Average-case Analysis | Randomized Algorithms |
| --- | --- | --- |
| 随机对象 | 输入数据 | 算法自身的行为 |
| 算法 | 确定性的 | 随机性的 |
| 输入 | 假设随机分布 | 可以是任意输入 |
| 分析依据 | 输入的概率分布 | 算法内部的随机选择 |

例如对于快速排序：

- 普通快排以总选首元素作为 pivot 为例。对它做平均情况分析时，可假设输入排列均匀随机。
- 随机快排：输入可以完全有序，算法自己随机选择 pivot。

随机算法不要求输入数据具有随机性。它通过自身的随机决策，减少对特定输入的依赖。

### Why Randomize?

![Monte Carlo 与 Las Vegas 算法的保证和例子对照](images/monte-carlo-las-vegas.png)

!!! note "Monte Carlo 与 Las Vegas"

    Monte Carlo 赌正确性，Las Vegas 赌运行时间。

除此之外，PPT 还提到随机算法有两个优点：

- Simpler：算法设计可能更加简单。
- Symmetry-breaking：在分布式系统中打破进程之间的对称性，避免所有进程始终做出相同的决定。

高效且始终正确的确定性算法，可以视为上述两类算法的特殊情况。

## Hiring Problem

假设现在需要招聘一名助理，一共有 $N$ 位候选人。

每面试一个人的成本为 $C_i$，每雇佣一个人的成本为 $C_h$，其中：

$$
C_i\ll C_h
$$

希望最终雇佣到能力最强的人，同时尽可能降低成本。

### Naive Solution

只要发现新来的候选人比当前雇员优秀，就替换当前雇员。

```cpp
BestQ = -INF;
for (int i = 1; i <= N; i++) {
    Qi = interview(i);
    if (Qi > BestQ) {
        BestQ = Qi;
        hire(i);
    }
}
```

假设一共雇佣了 $M$ 次，总成本为：

$$
\boxed{O(NC_i+MC_h)}
$$

最坏情况就是候选人能力单调递增，每一个都比前一个优秀。

此时 $M=N$，由于雇佣成本远大于面试成本：

$$
\boxed{T_{\mathrm{worst}}=O(NC_h)}
$$

但这个算法一定能雇佣到最优秀的人。

### 随机顺序下的期望成本

现在假设候选人按照均匀随机顺序到达，且能力值互不相同。

令 $X$ 为总雇佣次数，定义指示随机变量：

$$
X_i=\begin{cases}
1,&\text{第 }i\text{ 位候选人被雇佣}\\
0,&\text{否则}
\end{cases}
$$

那么：

$$
X=\sum_{i=1}^{N}X_i
$$

关键问题来了：第 $i$ 位候选人被雇佣的概率是多少？

他被雇佣，当且仅当他是前 $i$ 个人中最优秀的那个。

由于顺序随机，前 $i$ 个人中的最优秀者等概率出现在每个位置，因此：

$$
P(X_i=1)=\frac1i
$$

由期望的线性性：

$$
\begin{aligned}
E(X)&=\sum_{i=1}^{N}E(X_i)\\
&=\sum_{i=1}^{N}\frac1i\\
&=\ln N+O(1)
\end{aligned}
$$

这个有限和是第 $N$ 个调和数。

所以期望雇佣次数为：

$$
\boxed{E(X)=\Theta(\log N)}
$$

期望总成本为：

$$
\boxed{O(NC_i+C_h\ln N)}
$$

### Randomized Hiring Algorithm

刚才的分析假设输入是随机的，但现实中的候选人不一定随机到达。

怎么办？算法自己先打乱候选人的顺序！

```cpp
RandomlyPermute(C);
Hiring(C, N);
```

这样就从 Average-case Analysis 转变成了真正的 Randomized Algorithm。
优点是不再需要假设原始输入随机，缺点是随机排列本身也需要时间。无论原来的输入顺序如何，随机化之后期望雇佣成本都是 $O(C_h\log N)$，但最坏情况依旧是 $O(NC_h)$。

### Randomized Permutation

给每个元素分配一个随机优先级，然后按照优先级排序。

```cpp
for (int i = 1; i <= N; i++)
    A[i].P = UniformInteger(1, N * N * N);

SortByPriorityWithRandomTies(A);
```

为什么优先级取值范围是 $1\sim N^3$？因为范围越大，越不容易发生优先级重复。各元素的优先级独立均匀抽取。

只要优先级互不相同，每种排列产生的概率均为 $1/N!$。如果抽到相同的优先级，对同优先级的元素做均匀随机排列，也能保持整体排列均匀。

时间复杂度为 $O(N\log N)$（采用高效的比较排序）。

## Online Hiring Problem

现在增加一个限制：只能雇佣一次，而且不能回头雇佣已经拒绝的人。这就麻烦了，因为面试一个人的时候，我们不知道后面会不会有更优秀的人，这个问题也被称为 Secretary Problem（秘书问题）。分析假设候选人水平互异、到达顺序均匀随机。伪代码先跳过前 $k$ 位候选人，若之后始终没人超过前 $k$ 位的最高水平，则在面试最后一人时选他。

```cpp
Best = N;
BestQ = -INF;
for (int i = 1; i <= k; i++)
    BestQ = max(BestQ, interview(i));
for (int i = k + 1; i <= N; i++) {
    if (interview(i) > BestQ) {
        Best = i;
        break;
    }
}
return Best;
```

显然，如果 $k$ 太小，观察不充分，容易过早雇佣；如果 $k$ 太大，又容易错过真正优秀的人。那么最好的 $k$ 是多少呢？

### 成功概率分析

令 $S_i$ 表示成功雇佣到位于第 $i$ 个位置的全局最优候选人，其中 $i>k$。

要成功，必须满足两个条件：

- A：全局最优者恰好位于第 $i$ 个位置。
- B：在第 $k+1$ 到第 $i-1$ 个位置没有提前雇佣别人。

第一个条件显然有：

$$
P(A)=\frac1N
$$

第二个条件等价于：前 $i-1$ 个人中的最优秀者位于前 $k$ 个位置。

所以在 A 发生的条件下：

$$
P(B\mid A)=\frac{k}{i-1}
$$

最终：

$$
\boxed{P(S_i)=\frac{k}{N(i-1)}}
$$

对所有可能的位置求和：

$$
\begin{aligned}
P(S)&=\sum_{i=k+1}^{N}P(S_i)\\
&=\frac{k}{N}\sum_{i=k}^{N-1}\frac1i
\end{aligned}
$$

这就是 PPT 中成功概率的精确表达式。

???+ example "从精确成功概率推导观察期"

    因为 $1/x$ 单调递减，所以当 $k>1$ 时：

    $$
    \int_k^N\frac1x\,dx
    \leq\sum_{i=k}^{N-1}\frac1i
    \leq\int_{k-1}^{N-1}\frac1x\,dx
    $$

    从而得到 PPT 中的上下界：

    $$
    \frac{k}{N}\ln\frac Nk
    \leq P(S)\leq
    \frac{k}{N}\ln\frac{N-1}{k-1}
    $$

    当 $N$ 较大时，可以近似认为：

    $$
    \boxed{P(S)\approx\frac{k}{N}\ln\frac Nk}
    $$

    接下来求最优的 $k$，令：

    $$
    f(k)=\frac{k}{N}\ln\frac Nk
    $$

    求导：

    $$
    f'(k)=\frac1N\left(\ln\frac Nk-1\right)
    $$

    令导数等于 0，得到连续近似下的最优观察期。实际的 $k$ 必须取整数，有限 $N$ 时可用上面的精确式比较。

    $$
    \boxed{k\approx\frac Ne}
    $$

    此时：

    $$
    \boxed{P(S)\approx\frac1e\approx36.8\%}
    $$

## Randomized Quicksort

普通快排的复杂度为：

| 情况 | 时间复杂度 |
| --- | --- |
| Best Case | $\Theta(N\log N)$ |
| Average Case | $\Theta(N\log N)$ |
| Worst Case | $\Theta(N^2)$ |

其中平均情况依赖于输入排列均匀随机等假设，
随机快排则是每次从当前子数组中均匀随机地选择 pivot。
因此，即便输入已经有序，对任意固定输入排列的期望时间仍为 $O(N\log N)$。如果每次都选到极端的 pivot，仍可能出现 $\Theta(N^2)$ 的最坏情况。

Central Splitter（中心分割点）：如果一个 pivot 将规模为 $n$ 的问题分成两部分，且排除 pivot 后两部分各至少有 $\lfloor n/4\rfloor$ 个元素，那么这个 pivot 就是 Central Splitter。这里假设元素互不相同。

$$
P(\text{Central Splitter})=\frac{n-2\lfloor n/4\rfloor}{n}\geq\frac12
$$

根据几何分布，找到一个 Central Splitter 所需的期望尝试次数为：

$$
\boxed{E(X)=\frac1{P(\text{Central Splitter})}\leq 2}
$$

PPT 的 Modified Quicksort 就是反复随机选择 pivot，直到找到 Central Splitter，再进行递归。期望复杂度为 $O(N\log N)$，这是因为即使每次 Central Splitter 的分割效果都达到允许的最差情况，也只会分成约 $n/4$ 和 $3n/4$ 两部分。每次尝试需要 $O(n)$ 时间，单层期望工作量为 $O(N)$，递归深度为 $O(\log N)$。

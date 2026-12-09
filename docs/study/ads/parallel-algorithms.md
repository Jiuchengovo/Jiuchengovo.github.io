---
description: 高级数据结构与算法分析第 14 讲，涵盖 PRAM、Work–Depth 模型、并行求和与归并、最大值查找。
---

# Lec 14 并行算法（Parallel Algorithms）

[跳到算法复杂度对照](#complexity-table)

## 并行模型与平衡二叉树

### What is parallel?

并行分为两个层面：

| 类型 | 含义 |
| --- | --- |
| Processor Parallelism | 多个处理器同时计算 |
| Pipelining | 不同指令的执行阶段重叠 |
| VLIW | 将多个可并行操作组织到超长指令中 |
| Parallel Algorithms | 从算法层面设计可以同时执行的任务 |

前三个属于 Machine Parallelism（机器并行），而 ADS 课程中主要研究最后一个。例如，计算数组中 8 个数的和，普通算法需要依次执行 7 次加法，而并行算法可以把互不依赖的加法安排在同一时间执行。这就引出了本章最重要的两个指标：Work 和 Depth。

![串行求和与并行求和](images/parallel-summation.png)

### PRAM Model

PRAM：Parallel Random Access Machine，并行随机访问机器。它是我们分析并行算法时使用的理想化计算模型。它假设多个处理器共享同一块内存，读、写及基本计算操作都可以在单位时间内完成，忽略现实中的通信开销等问题。

但如果两个处理器想同时访问同一个内存地址怎么办？我们有以下的解决办法（其中 Exclusive 意为独占，Concurrent 意为并发，计算能力从弱到强）：

1. Exclusive-Read Exclusive-Write (EREW)
2. Concurrent-Read Exclusive-Write (CREW)
3. Concurrent-Read Concurrent-Write (CRCW)
    - Arbitrary Rule: 任意一个处理器写入成功
    - Priority Rule: 编号最小者优先
    - Common Rule: 只有写入值完全相同时才允许

### Work-Depth Model

研究并行算法时需要同时考虑两个指标 Work $W(n)$，所有处理器执行的有效操作总数；以及 Depth $T(n)$，在处理器足够时，算法需要的并行计算时间。

!!! note "Work–Depth 时间上界"

    **WD-presentation Sufficiency Theorem** 如果有 $p$ 个处理器，那么算法可以在以下时间内完成，$W(n)/p$ 指的是总任务量分给 $p$ 个处理器。$T(n)$ 则指的是由于任务之间存在依赖关系，无法消除的计算深度。实际上，运行时间也不能低于这两个量中的较大者。

    $$
    \boxed{T_p=O\left(\frac{W(n)}p+T(n)\right)}
    $$

| 处理器条件 | 时间复杂度 |
| --- | --- |
| 处理器足够 | $O(T(n))$ |
| $p=W(n)/T(n)$ | $O(T(n))$ |
| $p\leq W(n)/T(n)$ | $O(W(n)/p)$ |
| 任意 $p$ | $O(W(n)/p+T(n))$ |

### Summation Problem (并行求和)

Technique：Balanced Binary Trees（平衡二叉树）

$B(h,i)$ 表示从下往上数第 $h$ 层、第 $i$ 个结点所覆盖的元素之和。则有递推公式

$$
\boxed{B(h,i)=B(h-1,2i-1)+B(h-1,2i)}
$$

**复杂度分析**

设 $n$ 是 2 的幂。按 PPT 的计数方法，深度和工作量均计入初始化与输出。

$$
T(n)=\log_2 n+2
$$

*包含初始复制输入和写出结果的常数项*

$$
\begin{aligned}
W(n)&=n+\frac n2+\frac n4+\cdots+1+1\\
&=2n
\end{aligned}
$$

*包含复制的 n 和输出结果的 1*

所以：

$$
\boxed{T(n)=O(\log n),\quad W(n)=O(n)}
$$

代入上一节的定理：

$$
T_p=O\left(\frac np+\log n\right)
$$

只需要 $\Theta(n/\log n)$ 个处理器，就可以在 $O(\log n)$ 的时间内完成。

该算法使用 EREW 即可，因为同一轮内不同处理器读取和写入的位置互不冲突。

### Prefix-Sums (并行前缀和)

普通算法从头加到尾，需要 $O(n)$ 的深度，但是可以利用平衡二叉树来加速：

**第一步：自底向上计算 B**

和刚才的 Summation 完全一致。

**第二步：自顶向下计算 C**

定义两个变量：

$$
B(h,i)=\sum_{k=(i-1)2^h+1}^{i2^h}A(k)
$$

$$
C(h,i)=\sum_{k=1}^{i2^h}A(k)
$$

区别是：

- B：当前结点覆盖的区间和。
- C：从数组开头到当前结点最右端的前缀和。

![平衡二叉树中的区间和与前缀和](images/parallel-prefix-sums.png)

如何利用已经计算出的 B，求出 C 呢？
分三种情况。

**情况一：** $i=1$，位于最左侧。

$$
C(h,1)=B(h,1)
$$

因为该结点覆盖的区间本身就从数组的第一个元素开始。

**情况二：** $i$ 是偶数，是右孩子。

$$
C(h,i)=C(h+1,i/2)
$$

因为右孩子与父结点覆盖区间的右端点相同，所以它们的前缀和相同。

**情况三：** $i>1$ 且为奇数，是非最左侧的左孩子。

$$
C(h,i)=C(h+1,(i-1)/2)+B(h,i)
$$

不需要背，理解 C 表示从数组开头一直加到当前结点最右端即可！

**复杂度分析**

第一阶段，自底向上：

$$
T=O(\log n),\quad W=O(n)
$$

第二阶段，自顶向下：

$$
T=O(\log n),\quad W=O(n)
$$

因此最终：

$$
\boxed{T(n)=O(\log n),\quad W(n)=O(n)}
$$

注意：PPT 将偶数结点和奇数结点分别并行计算，而不是全部一起计算，这是为了避免同时读取同一个 C 值，使算法可以在 EREW 模型下运行。此外，这个算法不仅能用于加法，也能用于具有结合律和单位元的其他运算，例如矩阵乘法。

## Parallel Merging

### Merging Problem

归并问题和归并排序中的 Merge 是一样的。

给定两个已经排序的数组：

$$
A=[11,12,15,17]
$$

$$
B=[13,14,16,18]
$$

要求输出：

$$
C=[11,12,13,14,15,16,17,18]
$$

普通的双指针归并算法需要依次比较元素，时间复杂度为 $O(n+m)$。

但是，如果每个元素都能提前知道自己在 C 中的位置，就可以同时将所有元素放进去！那么，如何知道元素的目标位置呢？这就引出了下面的 Ranking Problem。

### Ranking Problem

为了简化问题，我们有三个假设：

- A 和 B 中的所有元素互不相同。
- $n=m$，两个数组等长。
- $\log n$ 和 $n/\log n$ 都是整数。

定义：

$$
RANK(i,B)=|\{j:B(j)<A(i)\}|
$$

也就是 B 中有多少个元素比 A(i) 小。

例如：

$$
RANK(3,B)=2
$$

因为 $A(3)=15$，而 B 中只有 13 和 14 比它小。

如果 Ranking 已经求出，那么 Merging 只需要：

$$
\boxed{T=O(1),\quad W=O(n+m)}
$$

#### Ranking Algorithm - Parallel Binary Search

每个元素分配一个处理器，在另一个数组中进行二分查找。每个二分查找需要 $O(\log n)$ 时间，总共有 $2n$ 个元素。

因此：

$$
\boxed{T=O(\log n),\quad W=O(n\log n)}
$$

缺点：速度很快，但重复计算太多，工作量偏大。

由于不同处理器可能同时读取二分查找的中间元素，因此这种实现使用 CREW 模型即可。

#### Ranking Algorithm - Serial Ranking

就是传统的双指针归并，只是在归并时顺便记录 Rank。

当 A 的某个元素被选中时，B 指针已经经过的元素数量就是它的 Rank。

$$
\boxed{T=O(n),\quad W=O(n)}
$$

PPT 的伪代码使用了两个比所有实际元素都大的哨兵 $A(n+1)$ 和 $B(n+1)$，简化边界处理。

### Partitioning Paradigm

![并行归并的划分范式](images/parallel-ranking-partitioning.png)

#### 1. Partitioning

设：

$$
p=\frac{n}{\log n}
$$

在 A 和 B 中，每隔 $\log n$ 个元素选取一个分界元素：

$$
A_{\text{Select}}(i)=A(1+(i-1)\log n)
$$

B 同理。

使用 PPT 中的例子，$n=16,\log_2 n=4$。

所以每隔 4 项选取一个分界元素，共选择 8 个元素。

![从两个有序数组选取分界元素](images/parallel-ranking-splitters.png)

注意：只对这些分界元素使用二分查找求 Rank，而不是对所有元素进行二分查找。

分界元素数量：

$$
2p=\frac{2n}{\log n}
$$

每次二分查找的时间是 $O(\log n)$。

所以第一阶段：

$$
\begin{aligned}
T_1&=O(\log n)\\
W_1&=O\left(\frac{n}{\log n}\cdot\log n\right)\\
&=O(n)
\end{aligned}
$$

#### 2. Actual Ranking

根据第一阶段找到的分界元素，将整个归并任务拆成至多 $2p$ 个小问题。

![按分界元素拆分 Rank 计算](images/parallel-ranking-subproblems.png)

每个子问题的规模都是 $O(\log n)$，内部使用普通串行归并。

由于所有小任务并行执行，所以总时间取决于最大的子任务，而不是把所有子任务的时间相加。

$$
T_2=O(\log n)
$$

总工作量：

$$
W_2=O\left(\frac{n}{\log n}\cdot\log n\right)=O(n)
$$

最终：

$$
\boxed{
\begin{aligned}
T(n)&=O(\log n)\\
W(n)&=O(n)
\end{aligned}}
$$

这就是 PPT 中 Parallel Ranking 的完整思想。

## Maximum Finding

![并行最大值查找](images/parallel-maximum-finding.png)

### Balanced Binary Tree

就是第一节学习的并行求和，把加法换成 max 即可。每层同时比较，层与层之间依次执行，使用 EREW 模型即可。

$$
\boxed{W=O(n),\quad T=O(\log n)}
$$

### Compare All Pairs

既然有很多处理器，为什么不让所有元素两两比较一次呢？我们可以准备一个标记数组 B，初始全为 0。每次比较把落败元素在 $B$ 中的对应位置标记为 1。若值相等，下标较小者胜出。比较结束后，唯一未标记的位置对应最大值。

显然会出现访问冲突的问题。如何解决呢？

一个元素可能同时输给许多元素，导致多个处理器同时写入同一个 B[i]。但它们全部写入 1，没有写入不同值的情况。因此使用 Common CRCW 即可，不需要 Priority CRCW。

所有比较同时执行：

$$
T=O(1)
$$

但是需要比较：

$$
\binom n2=\frac{n(n-1)}2
$$

所以：

$$
\boxed{W=O(n^2),\quad T=O(1)}
$$

### Doubly-logarithmic Paradigm

**双对数范式**。二叉树算法的 Depth 是 $O(\log n)$，而两两比较的 Work 却又是 $O(n^2)$，都比较极端。所以我们现在尝试结合两者：不再每次将问题规模减半，而是每次将问题规模开平方。

假设 $n=65536$。只需要 4 次开平方，规模就从 65536 降到了 2。而普通二叉树需要约 16 个计算阶段。

![双对数范式的规模变化](images/parallel-doubly-logarithmic.png)

**算法过程**

将 $n$ 个元素分为 $\sqrt n$ 组，每组有 $\sqrt n$ 个元素。

每组递归寻找最大值，得到：

$$
M_1,M_2,\ldots,M_{\sqrt n}
$$

然后使用上一节的 Compare All Pairs，在常数时间内找出这些最大值中的最大值。

???+ example "双对数范式的深度与工作量推导"

    **推导 Depth**

    所有子问题同时执行，因此：

    $$
    T(n)=T(\sqrt n)+O(1)
    $$

    连续开平方 $k$ 次，直到规模降到 2 或更小。

    $$
    n^{1/2^k}\leq 2
    $$

    两边取对数：

    $$
    \frac{\log_2 n}{2^k}\leq 1
    $$

    因此：

    $$
    k=\left\lceil\log_2\log_2 n\right\rceil
    $$

    得到：

    $$
    \boxed{T(n)=O(\log\log n)}
    $$

    **推导 Work**

    共有 $\sqrt n$ 个子问题，最后对 $\sqrt n$ 个最大值进行两两比较。

    $$
    W(n)=\sqrt n\,W(\sqrt n)+O(n)
    $$

    为什么最后一项是 $O(n)$？

    $$
    O((\sqrt n)^2)=O(n)
    $$

    递归树的每一层总工作量都是 $O(n)$，一共有 $O(\log\log n)$ 层。

    所以：

    $$
    \boxed{W(n)=O(n\log\log n)}
    $$

    比之前的 $O(n^2)$ 好了很多，但仍未达到线性工作量。

### Accelerating Cascades

加速级联范式。它和上一节的并行归并有些类似：先用串行小任务减少问题规模，再使用快速并行算法。

![加速级联求最大值](images/parallel-accelerating-cascades.png)

令 $h=\lceil\log_2\log_2 n\rceil$，将输入分成若干组，每组至多 $h$ 项。
第一阶段，每组内部串行寻找最大值：

$$
T_1=O(h),\quad W_1=O(n)
$$

第二阶段，对剩余的 $n/h$ 个元素使用双对数算法：

$$
T_2=O(\log\log(n/h))
$$

$$
W_2=O\left(\frac nh\log\log(n/h)\right)
$$

代入 $h=\log\log n$，就可以约掉多余的双对数因子：

$$
W_2=O\left(\frac{n}{\log\log n}
\cdot\log\log n\right)=O(n)
$$

最终得到：

$$
\boxed{W(n)=O(n),\quad T(n)=O(\log\log n)}
$$

使用 Common CRCW 即可。

### Random Sampling

随机采样法可以在 Arbitrary CRCW 模型上以很高概率同时实现线性工作量和常数深度。

#### 1. 随机抽样

从原数组 A 的 $n$ 个元素中，随机、有放回地抽取：

$$
n^{7/8}
$$

个元素，构成数组 B。

抽样的目的不是直接找到全局最大值，而是找到一个足够大的值 M，从而淘汰绝大多数元素。

#### 2. 求样本最大值

如果直接对 $n^{7/8}$ 个元素进行两两比较，工作量仍然太大。因此对数据再进行三轮淘汰。这样每一轮的工作量都是 $O(n)$，且每轮使用两两比较，只需要常数时间，最终实现上面的目标

![随机采样中求样本最大值的三轮两两比较](images/parallel-random-sampling.png)

#### 3. 更新候选最大值

现在得到的 M 只是样本的最大值，不一定是全局最大值。

先将长度为 $n^{7/8}$ 的数组 $B$ 初始化为 $M$。原数组中所有大于 $M$ 的元素各自均匀随机选择一个位置写入，再用 $B$ 的最大值更新 $M$。

这里会发生一个问题：随机写入可能发生冲突。因此 PPT 使用的是 Arbitrary CRCW，而不是 Common CRCW，因为不同处理器可能写入不同的值。

#### 4. 验证与重复

PPT 最后使用了一个 while 循环：

```cpp
while (there exists an element larger than M):
    Randomly place all elements larger than M
        into a new array B
    Find a new maximum M
```

如果仍有元素比 M 大，就重新执行。

最终定理：

$$
\boxed{W=O(n),\quad T=O(1)}
$$

验证通过后返回的 $M$ 一定是全局最大值。很高概率（with very high probability）的限定适用于工作量和深度。

不满足上述时间和工作量复杂度的概率为：

$$
O(1/n^c),\quad c>0
$$

## Appendix · 算法复杂度对照 { #complexity-table }

| Algorithm | Work | Depth | PRAM |
| --- | --- | --- | --- |
| Summation | $n$ | $\log n$ | EREW |
| Prefix-Sums | $n$ | $\log n$ | EREW |
| Serial Ranking | $n$ | $n$ | EREW |
| Binary Search Ranking | $n\log n$ | $\log n$ | CREW |
| Parallel Ranking | $n$ | $\log n$ | CREW |
| Max: Binary Tree | $n$ | $\log n$ | EREW |
| Max: All Pairs | $n^2$ | $1$ | Common CRCW |
| Max: Doubly-log | $n\log\log n$ | $\log\log n$ | Common CRCW |
| Max: Cascades | $n$ | $\log\log n$ | Common CRCW |
| Max: Random Sampling（很高概率） | $n$ | $1$ | Arbitrary CRCW |
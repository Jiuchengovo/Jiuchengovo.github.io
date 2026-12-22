# Lec 5 运算符重载与类型转换

## 运算符重载基础

### 运算符重载

假设我们定义一个二维向量类，我们希望能够像普通整数一样进行加法，但是编译器并不知道两个 Vec2 对象相加是什么意思，因此，我们需要自己定义 + 的行为：

```cpp
class Vec2 {
private:
    int x, y;

public:
    Vec2(int x, int y) : x(x), y(y) {}

    Vec2 operator+(const Vec2& other) const {
        return Vec2(x + other.x, y + other.y);
    }
};
```

运算符重载本质上就是一种特殊的函数调用语法。以刚才的代码为例，它有以下的组成部分：

| 组成部分 | 含义 |
| --- | --- |
| `Vec2` | 返回值类型 |
| `operator+` | 函数名 |
| `const Vec2& other` | 右操作数 |
| 末尾的 `const` | 本例中保证左操作数的成员 `x`、`y` 不被修改 |
| `return Vec2(...)` | 创建并返回结果对象 |

当执行 a + b 时：

- 左操作数 a 对应 *this。
- 右操作数 b 对应 other。
- 返回值是一个新的 Vec2 对象。
注意，虽然 + 是二元运算符，但成员函数形式只需要一个显式参数，因为另一个操作数通过 this 传入。

### 返回对象还是引用？

可以看以下两个例子:

```cpp
Vec2 operator+(const Vec2& other) const {
    return Vec2(x + other.x, y + other.y);
}
```

应该按值返回，因为它创建了一个新的结果对象。

```cpp
Vec2& operator+=(const Vec2& other) {
    x += other.x;
    y += other.y;
    return *this;
}
```

对于复合赋值，通常按引用返回，因为它修改的是自身对象，这和拷贝赋值运算符 `operator=` 是一样的。

### 运算符重载的判断与限制

| 说法 | 正误 |
| --- | --- |
| 可以改变运算符的优先级 | ❌ |
| 可以改变运算符的结合性 | ❌ |
| 可以改变运算符的操作数数量 | ❌ |
| 可以创造新的运算符 | ❌ |
| 可以改变两个内置类型之间原有的运算规则 | ❌ |
| 同一个运算符可以有多个重载版本 | ✅ |
| 运算符重载函数可以是虚函数（适用的成员函数形式） | ✅ |

例如，你不能定义一种新的运算符 ** 表示乘方，也不能让 + 的优先级高于 *。对于我们常见的普通运算符重载，至少有一个操作数必须是类类型或枚举类型。

### 常见运算符能否重载

| 运算符 | 含义 | 能否重载 |
| --- | --- | --- |
| `.` | 成员访问 | ❌ |
| `.*` | 成员指针访问 | ❌ |
| `::` | 作用域限定 | ❌ |
| `?:` | 条件运算符 | ❌ |
| `sizeof` | 获取大小 | ❌ |
| `->` | 箭头运算符 | ✅ |
| `[]` | 下标运算符 | ✅ |
| `()` | 函数调用运算符 | ✅ |

尤其注意 `.` 和 `->`，前者不能重载，后者可以。此外，重载了 + 并不意味着编译器会自动帮你实现 +=。类似地，重载 * 也不会自动产生 /。

## 成员函数与非成员函数重载

什么时候应该把运算符重载写成成员函数，什么时候应该写成非成员函数呢？

### 两种重载方式

```cpp
// 成员函数重载
class Vec2 {
private:
    int x, y;

public:
    Vec2(int x, int y) : x(x), y(y) {}

    Vec2 operator+(const Vec2& b) const {
        return Vec2(x + b.x, y + b.y);
    }
};
```

```cpp
// 友元非成员函数重载
class Vec2 {
private:
    int x, y;

public:
    Vec2(int x, int y) : x(x), y(y) {}

    friend Vec2 operator+(const Vec2& a,
                          const Vec2& b) {
        return Vec2(a.x + b.x, a.y + b.y);
    }
};
```

这两种实现都支持`Vec2 c = a + b`，但内部的调用方式不一样

![成员函数重载与友元非成员函数重载的调用方式](images/image-11.png)

### 什么时候使用非成员函数？

```cpp
class Number {
private:
    int value;

public:
    Number(int n) : value(n) {}

    Number operator+(const Number& b) const {
        return Number(value + b.value);
    }
};
```

在这个例子中，由于构造函数没有加 explicit，所以允许从 int 隐式转换为 Number。

```cpp
Number a(10);

Number b = a + 5;  // 合法
// Number c = 5 + a;  // ❌ 编译错误
```

为什么加法交换顺序就不行了？因为成员函数形式的 operator+ 需要通过左操作数调用。在 `a.operator+(5)` 中，右操作数 5 可以隐式转换为 Number，但反过来显然不行，因为`int`没有这样的操作函数！

如果改为友元非成员函数，那么两种写法都合法，这是因为两个操作数现在都是显式参数，都可以进行隐式类型转换。因此，对于 +、-、== 等希望左右操作数具有对称地位的运算符，经常采用非成员函数实现。

### 流插入与流提取运算符

要支持 `cout << a`，通常将 `operator<<` 写成非成员函数，因为左操作数是输出流。如果把它写成 Vec2 的成员函数，左操作数就会是 Vec2 对象。访问私有数据时可以把非成员函数声明为友元。

```cpp
class Vec2 {
private:
    int x, y;

public:
    Vec2(int x, int y) : x(x), y(y) {}

    // 通常返回 ostream&，以支持连续输出
    friend ostream& operator<<(ostream& out,
                              const Vec2& a) {
        out << "(" << a.x << ", "
            << a.y << ")";
        return out;
    }
};
```

两个经典的重载如下：

```cpp
friend ostream& operator<<(ostream& out, const Vec2& a);
// 最后要写 return out
friend istream& operator>>(istream& in, Vec2& a);
// 最后要写 return in
```

### 常用运算符实现方式总结

| 运算符 | 推荐实现方式 | 常用返回类型 |
| --- | --- | --- |
| `+`、`-`、`*`、`/` | 非成员或成员 | 对象 |
| `==`、`!=` | 非成员或成员 | `bool` |
| `+=`、`-=` | 成员 | 对象引用 |
| `=` | 必须是成员 | 对象引用 |
| `[]` | 必须是成员 | 元素引用等 |
| `<<`（输出流） | 非成员，常用 `friend` | `ostream&` |
| `>>`（输入流） | 非成员，常用 `friend` | `istream&` |

## 算术、比较与复合赋值运算符

### 普通算术与复合赋值

```cpp
class Number {
private:
    int value;
public:
    Number(int n) : value(n) {}

    Number operator+(const Number& b) const {
        return Number(value + b.value);
    }

    Number& operator+=(const Number& b) {
        value += b.value;
        return *this;
    }
};
```

两者最大的区别是是否修改原对象。普通加法不需要修改左操作数，成员函数通常加末尾 `const`。复合赋值需要修改左操作数，因此这里不能加末尾 `const`。

`+=` 通常返回自身的引用，这样可以像内置赋值运算符一样连续操作（如 `a += b += c`）。运算符右结合的规则由 C++ 语法规定。所以对于 =、+=、-=、*= 等运算符，通常采用以下结构：

```cpp
Number& operator+=(const Number& other) {
    // 修改自身数据
    return *this;
}
```

### 比较运算符的重载

比较运算符一般返回 bool，并且不修改参与比较的对象。

```cpp
bool operator==(const Number& b) const {
    return value == b.value;
}

bool operator<(const Number& b) const {
    return value < b.value;
}
```

也可以写成友元函数：

```cpp
friend bool operator==(const Number& a,
                       const Number& b) {
    return a.value == b.value;
}
```

也可以利用已有运算符实现其他比较，这里就不展开了

## 前置与后置自增、自减

> 我们以 ++ 为例，--的原理是一样的

### 前置与后置

```cpp
class Counter {
private:
    int value;
public:
    Counter(int n = 0) : value(n) {}
    // 前置++
    Counter& operator++(){
        ++value;
        return *this;
    }
    // 后置++，C++规定后置自增重载函数需要额外添加一个 int 占位参数
    Counter operator++(int){
        Counter temp = *this;
        ++value;
        // 按值返回自增前的副本，避免返回局部对象的引用
        return temp;
    }
};
```

当我们执行`Counter b = a++`时，相当于执行`Counter b = a.operator++(0)`。这个 int 参数只是用来区分前置与后置，通常连参数名都不需要写。

### 嵌套实现

我们还可以通过前置 ++ 实现后置 ++，这样就只需要维护一份自增逻辑。

```cpp
Counter& operator++(){
    value++;
    return *this;
}
Counter operator++(int){
    Counter temp = *this;
    ++(*this);
    return temp;
}
```

由于后置自增通常需要额外保存旧对象，所以对于较复杂的类，当我们无需旧值时，一般优先使用前置自增。

## 下标、函数调用、解引用与箭头运算符重载

### 下标运算符 `operator[]`

设计一个数组类`Array`

```cpp
class Array{
private:
    int data[5]{};

public:
    int& operator[](int index){
        return data[index];
    }
};
```

这样，当我们使用`a[0]`时，本质上是使用`a.operator[](0)`。返回`int&`是为了能通过`a[0] = 100`的形式对原数组进行赋值，如果是 int 就只能返回元素的值而不能对其赋值。

如果我们不希望支持修改，可以提供一个新的支持`const`对象的版本

```cpp
const int& operator[](int index) const{
    return data[index];
}
```

### 函数调用运算符`operator()`

它可以让一个对象像函数一样被调用。

```cpp
class Multiply{
private:
    int factor;
public:
    Multiply(int n) : factor(n) {}

    int operator()(int x) const{
        return factor * x;
    }
};

// Usage（在 main 中）
Multiply twice(2);
Multiply triple(3);
cout << twice(5) << endl;
cout << triple(5) << endl;
// Output: 10, 15
```

这种能够像函数一样调用的对象称为函数对象（Function Object / Functor）。

### 解引用运算符`operator*` & 箭头运算符`operator->`

我们希望设计一个包装指针的类。

```cpp
class NumberPtr{
private:
    int *ptr;
public:
    NumberPtr(int* p) : ptr(p) {}

    int& operator*(){
        return *ptr;
    }
};
```

使用时`*p = 20`等价为`p.operator*() = 20`。

那如果包装的是一个类对象的指针呢？

```cpp
class Gear {
public:
    int power;

    void show() {
        cout << power << endl;
    }
};

class GearPtr {
private:
    Gear* ptr;

public:
    GearPtr(Gear* p) : ptr(p) {}

    Gear& operator*() {
        return *ptr;
    }
    Gear* operator->() {
        return ptr;
    }
};

// Usage
Gear g;
g.power = 100;
GearPtr p(&g);

// 下面两种写法是等价的
p->show();
(*p).show();
```

## 类型转换函数与 explicit

### C++ 中的两个类型转换方向

#### 转换构造函数

把其他类型转换为自己的类类型。

```cpp
class Number{
private:
    int value;

public:
    Number(int x) : value(x) {}
};

// Correct Usage
Number a(10);
Number b = 20; // 编译器允许把 int 隐式转换为 Number，并利用构造函数完成初始化；
Number c = Number(30);
```

#### 类型转换函数

把自己的类类型转换为其他类型。

```cpp
class Number{
private:
    int value;
public:
    Number(int x) : value(x) {}
    // 不需要返回类型！
    operator int() const{
        return value;
    }
};

// Usage
Number a(10);
int x = a;
cout << x << endl;
```

### explicit

explicit 的核心作用就是限制隐式类型转换。

#### 修饰构造函数

`explicit Number(int x) : value(x) {}`

| 操作 | 是否合法 |
| --- | --- |
| `Number a(10);` | 合法 |
| `Number a{10};` | 合法 |
| `Number a = 10;` | 不合法 |
| `Number a = Number(10);` | 合法 |
| `static_cast<Number>(10)` | 合法 |

#### 修饰类型转换函数

```cpp
explicit operator int() const {
    return value;
}
```

假设已有 `Number a(10);`。

| 操作 | 是否合法 |
| --- | --- |
| `int x = a;` | 不合法 |
| `int x(a);` | 合法 |
| `int x = static_cast<int>(a);` | 合法 |

通常需要通过直接初始化或显式转换来使用 `explicit` 声明的转换。`explicit operator bool()` 还有一个常见用途，它可以用于 `if (obj)` 等需要布尔值的上下文。

## Practice

!!! note "要点"

    1. `operator[]` 的普通版本返回 `int&`，可以修改元素，const 版本返回 `const int&`。
    2. `operator+=` 修改自身并返回 `*this` 的引用，`operator+` 先复制左操作数再累加，按值返回结果。若要支持 const 左操作数，成员 `operator+` 还可加末尾 `const`。
    3. 复合赋值 `c += b += Score(1)` 先更新 `b`，再把更新后的 `b` 加到 `c`。后置自增保存副本，再修改原对象。
    4. 输出流重载返回 `ostream&`，`explicit operator int()` 需要显式转换，例如 `static_cast<int>(c)`。

`Lec5_practice7.cpp`

```cpp
#include <iostream>
using namespace std;

class Score {
private:
    int data[3];

public:
    // TODO 1: 构造函数
    explicit Score(int n){
        for(int i = 0; i < 3; i++){
            data[i] = n;
        }
    }

    // TODO 2: 普通 operator[]
    int& operator[](int index){
        return data[index];
    }

    // TODO 3: const operator[]
    const int& operator[](int index) const{
        return data[index];
    }

    // TODO 4: operator+=
    Score& operator+=(const Score& other){
        for(int i = 0; i < 3; ++i){
            data[i] += other.data[i];
        }
        return *this;
    }

    // TODO 5: operator+
    Score operator+(const Score& other){
        // 注意你 temp 要初始化成什么东西！
        Score temp = *this;
        temp += other;
        return temp;
    }

    // TODO 6: operator<<
    friend ostream& operator<<(ostream &out, const Score& a){
        out << "(" << a.data[0] << ", " << a.data[1] << ", " << a.data[2] << ")";
        return out;
    }

    // TODO 7: 类型转换函数
    explicit operator int() const{
        return data[0] + data[1] + data[2];
    }

    // TODO 8: 后置 operator++
    // 后置自增要按值返回对象！！！！！初始化也要初始成值！！！！！
    // 包括 +, - 什么的也都要按值返回对象
    Score operator++(int){
        Score temp = *this;
        for(int i = 0; i < 3; i++){
            data[i]++;
        }
        return temp;
    }


};

int main() {
    Score a(2);
    Score b(3);

    a[1] = 7;

    const Score& r = a;
    cout << r[1] << endl;

    Score c = a + b;
    cout << c << endl;

    c += b += Score(1);

    Score old = c++;

    cout << old << endl;
    cout << c << endl;

    cout << static_cast<int>(c) << endl;
}
```

运行结果如下。

```text
7
(5, 10, 5)
(9, 14, 9)
(10, 15, 10)
35
```

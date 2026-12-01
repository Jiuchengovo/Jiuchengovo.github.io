# Lec 2 对象生命周期

![对象的创建、使用、拷贝与销毁流程](images/image.png)

## 构造函数（Constructor）

构造函数的作用是在对象创建时完成初始化，使对象进入合法的初始状态

不同的创建方式会调用不同的构造函数

```cpp
class A {
    int x;

public:
    A() : x(0) {}       // 默认构造函数
    A(int n) : x(n) {}  // 有参构造函数
};
```

### 编译器何时提供默认构造函数？

如果只有下面这个有参构造函数

```cpp
class A {
public:
    A(int n) {}
};
```

那么

```cpp
A a;      // ❌
A b(10);  // ✅
```

这说明如果程序员已经声明了构造函数，编译器就不会再隐式声明默认构造函数。如果我们仍然需要默认构造函数，可以主动声明 `A() = default;`。

### 初始化列表和函数体赋值有什么区别？

![初始化列表与构造函数体赋值的对照](images/image-1.png)

```cpp
// 写法一：在初始化列表中初始化 x
A(int n) : x(n) {}

// 写法二：进入构造函数体后给 x 赋值
A(int n) {
    x = n;
}
```

哪些情况下必须使用初始化列表？

| 成员类型 | 原因 |
| --- | --- |
| 没有默认成员初始化器的 const 成员 | 不能先创建再赋值 |
| 没有默认成员初始化器的引用成员 | 引用必须在初始化时绑定 |
| 没有可用默认构造函数的成员对象 | 必须指定如何构造它 |
| 没有可用默认构造函数的父类 | 必须指定如何构造父类 |

### 成员变量的初始化顺序

```cpp
class A {
    int x;
    int y;

public:
    A() : y(20), x(10) {}
};
```

虽然初始化列表中 y 写在前面，但实际上仍然是先初始化 x，再初始化 y。

成员变量的初始化顺序取决于它们在类中的声明顺序，而不是初始化列表中的书写顺序。

因此建议初始化列表的书写顺序与成员声明顺序保持一致。

```cpp
class A {
    int x;

public:
    A(int n) : x(n) {}
};

class B {
    A a;
    const int y;

public:
    // 此处补充构造函数
    B(int n, int m) : a(n), y(m) {}
};
```

## 析构函数（Destructor）

构造函数负责对象的创建，析构函数（Destructor）负责对象销毁时的清理工作。

析构函数有以下基本特点：

- 函数名为 ~类名()。
- 没有返回类型，也没有参数。
- 一个类不能重载出多个析构函数。
- 对象被销毁时自动调用析构函数。
- 如果没有自己声明析构函数，编译器会隐式声明析构函数。

### 执行时机

| 创建方式 | 析构时机 |
| --- | --- |
| `A a;`（普通局部变量） | 离开作用域 |
| `A* p = new A;` | 执行 `delete p` |
| `A a[3];`（局部数组） | 离开作用域 |
| `A* p = new A[3];` | 执行 `delete[] p` |
| `static A a;` | 正常程序终止时 |

特别注意下面这种情况：

```cpp
void f() {
    A* p = new A;
}
```

函数结束时，局部指针 p 消失了，但是 new A 创建的对象并没有被销毁，因此会产生内存泄漏。

正确写法：

```cpp
void f() {
    A* p = new A;
    delete p;
}
```

### 构造与析构顺序

```cpp
class A {
    int id;

public:
    A(int n) : id(n) {
        cout << "C" << id << endl;
    }

    ~A() {
        cout << "D" << id << endl;
    }
};

int main() {
    A a(1);
    A b(2);
    A c(3);
}
```

![三个局部对象按创建顺序构造、按相反顺序析构](images/image-2.png)

## 拷贝构造与拷贝赋值

```cpp
A a(10);
A b = a;
b = a;
```

这里面虽然第二行和第三行都有等号，但是它们调用的是完全不同的函数。

第二行是拷贝构造，`b` 原本不存在，现在创建 `b`。

第三行是拷贝赋值，`b` 已经存在，只是修改其内容。

### 拷贝构造

构造函数可以如下写

```cpp
A(const A& other) : x(other.x) {}


A a(10);
// 下面两种写法都会调用拷贝构造函数
A b(a);
A c = a;
```

### 拷贝赋值

```cpp
A& operator=(const A& other){
    x = other.x;
    return *this;
}

a = b = c;
a.operator=(b.operator=(c));
```

## 深拷贝与浅拷贝

编译器生成的拷贝构造函数和拷贝赋值运算符会逐个拷贝成员。像前面的 `int x`，直接拷贝它的值就可以了。但如果成员是指针，直接拷贝指针只会复制它保存的地址。

### 浅拷贝

假设 `Array` 的拷贝构造函数这样写：

```cpp
Array(const Array& other) : data(other.data), size(other.size) {}
```

这时 `Array b = a;` 会让 `a.data` 和 `b.data` 指向同一块数组。执行 `b.set(0, 100);`，再读 `a.get(0)` 也会得到 100。

如果两个对象的析构函数都会执行 `delete[] data`，先析构的对象会释放数组，另一个对象的指针就成了悬空指针。之后再释放同一块内存会导致未定义行为。

### 深拷贝

如果我们希望每个 `Array` 都有自己的数组，就要重新申请一块内存，再把原数组的元素逐个拷贝过去。这样修改其中一个对象，就不会影响另一个对象。

- 拷贝构造时，新的对象还没有数组，直接申请内存再拷贝。
- 拷贝赋值时，左边的对象已经有自己的数组。先申请新数组并拷贝元素，再释放旧数组。这样即使申请失败，原来的数组也还在。
- `this == &other` 表示自赋值（例如 `a = a;`），原来的内容直接保留。

```cpp
#include <iostream>
using namespace std;

class Array {
private:
    int* data;
    int size;

public:
    Array(int n) : data(new int[n]()), size(n) {}

    ~Array() {
        delete[] data;
    }

    Array(const Array& other) : data(new int[other.size]), size(other.size) {
        for (int i = 0; i < size; i++) {
            data[i] = other.data[i];
        }
    }

    Array& operator=(const Array& other) {
        if (this != &other) {
            int* temp = new int[other.size];
            for (int i = 0; i < other.size; i++) {
                temp[i] = other.data[i];
            }
            delete[] data;
            data = temp;
            size = other.size;
        }
        return *this;
    }

    void set(int index, int value) {
        data[index] = value;
    }

    int get(int index) const {
        return data[index];
    }
};

int main() {
    Array a(3);
    a.set(0, 10);
    a.set(1, 20);
    a.set(2, 30);

    Array b = a;  // 拷贝构造
    b.set(0, 100);

    cout << a.get(0) << endl;  // 10
    cout << b.get(0) << endl;  // 100

    Array c(2);
    c = a;       // 拷贝赋值，c 的长度也变成 3
    c.set(1, 200);

    cout << a.get(1) << endl;  // 20
    cout << c.get(1) << endl;  // 200
    cout << c.get(2) << endl;  // 30

    a = a;
    cout << a.get(0) << endl;  // 10
}
```

注意 `new int(n)` 只会创建一个值为 `n` 的整数。`new int[n]()` 才会创建一个长度为 `n`、元素初始值都是 0 的数组，对应的释放方式是 `delete[]`。

像 `Array` 这样自己管理动态内存的类，写析构函数时，也要一起考虑拷贝构造函数和拷贝赋值运算符。这就是三法则（Rule of Three）。

## Practice

!!! note "要点"

    1. `strlen` 不包含结尾的 `\0`，所以分配字符数组时要多留一个位置。用 `new[]` 申请的数组要用 `delete[]` 释放。
    2. `Text b = a;` 调用拷贝构造，`c = a;` 调用拷贝赋值。两种情况都要让每个对象有自己的一份字符数组。
    3. 改动 `b` 或 `c` 后，`a` 仍然输出 `Hello`。赋值时先申请、复制新数组，再释放旧数组，并用 `this != &other` 跳过自赋值。

`Lec2_practice4.cpp`

```cpp
#include <iostream>
#include <cstring>
using namespace std;

class Text {
private:
    char* data;

public:
    // TODO 1
    Text(const char* s) : data(new char[strlen(s)+1]()) {
        strcpy(data, s);
    }

    // TODO 2
    ~Text(){
        delete[] data;
    }

    // TODO 3
    Text(const Text& other) : data(new char[strlen(other.data)+1]){
        strcpy(data, other.data);
    }

    // TODO 4
    Text& operator=(const Text& other){
        if(this != &other){
            char *temp = new char[strlen(other.data)+1];
            strcpy(temp, other.data);
            delete[] data;
            data = temp;
        }
        return *this;
    }

    // 已实现，不需要修改
    void set(int i, char c) {
        data[i] = c;
    }

    void show() const {
        cout << data << endl;
    }
};

int main() {
    Text a("Hello");
    Text b = a;

    b.set(0, 'Y');

    a.show();
    b.show();

    Text c("Hi");
    c = a;
    c.set(1, 'a');

    a.show();
    c.show();

    a = a;
    a.show();
}
```

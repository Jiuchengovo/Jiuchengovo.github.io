# Lec 7 异常处理与资源管理

## 异常处理（Exception Handling）

### try、throw、catch

```cpp
#include <iostream>
using namespace std;

int divide(int a, int b){
    if(b == 0){
        throw 0;
    }
    return a / b;
}

int main(){
    try {
        cout << divide(10, 0) << endl;
        cout << "A" << endl;
    }
    catch(int e){
        cout << "Error" << endl;
    }

    cout << "End" << endl;
}
```

![throw 抛出异常后跳过后续代码，进入匹配的 catch](images/image-12.png)

| 关键字 | 作用 |
| --- | --- |
| `try` | 包含可能抛出异常的代码 |
| `throw` | 抛出异常 |
| `catch` | 捕获并处理匹配的异常 |

```cpp
try {
    throw 3.14;
}
catch(int e){
    cout << "Int" << endl;
}
catch(double e){
    cout << "Double" << endl;
}
catch(...){
    cout << "Other" << endl;
}
```

注意：

- throw 3.14 抛出的是 double 类型。
- 不会自动转换成 int 来匹配 catch(int e)。
- catch(...) 可以捕获任意类型的 C++ 异常，必须放在最后。
- 同一个 try 对应的多个 catch 中，只会执行第一个匹配的处理器。

### 异常传播

如果当前函数没有捕获异常，就向调用它的函数继续传播。

```cpp
void f(){
    cout << "F" << endl;
    throw 1;
}
void g(){
    cout << "G" << endl;
    f();
    cout << "G End" << endl;
}
int main(){
    try {
        g();
    }
    catch(int e){
        cout << "Catch" << endl;
    }
    cout << "End" << endl;
}

// Output:G F Catch End
```

如果始终没有找到匹配的 `catch`，程序会调用 `std::terminate()`。正常的栈展开示例都假定最终能找到处理器。

### 栈展开（Stack Unwinding）

```cpp
class A {
private:
    int id;
public:
    A(int n) : id(n){
        cout << "C" << id << endl;
    }
    ~A(){
        cout << "D" << id << endl;
    }
};
void f(){
    A a(2);
    A b(3);
    throw 10;
}
int main(){
    A a(1);
    try {
        f();
    }
    catch(int e){
        cout << "Catch" << endl;
    }
    cout << "End" << endl;
}
// Output:C1 C2 C3 D3 D2 Catch End D1
```

1. 注意异常传播过程中，退出作用域的、已经完成构造的局部对象会自动析构。
2. 析构顺序仍然与构造顺序相反。

但是，如果是通过 new 创建的堆对象，并不会仅仅因为指针离开作用域就自动释放。这也是下一节 RAII 要解决的问题。

那如果是构造函数中抛出异常呢？

```cpp
class A {
public:
    A(){
        cout << "A+" << endl;
    }
    ~A(){
        cout << "A-" << endl;
    }
};
class B {
private:
    A a;
public:
    B(){
        cout << "B+" << endl;
        throw 1;
    }

    ~B(){
        cout << "B-" << endl;
    }
};
```

如果在 try 块中创建 `B b;`，并成功捕获该异常，则输出：`A+ B+ A-`。这是因为 B 的构造函数没有正常执行完毕，所以 B 对象没有完成构造，不会调用 B 自己的析构函数。但是成员对象 A 已经完成构造，所以 A 必须正常析构。

### 异常与继承

```cpp
// 两个异常类
class BaseError {};
class DerivedError : public BaseError {};
```

```cpp
try {
    throw DerivedError();
}
catch(const BaseError& e){
    cout << "Base" << endl;
}
catch(const DerivedError& e){
    cout << "Derived" << endl;
}
```

这个写法会输出`Base`，这是因为 DerivedError 可以被父类的引用捕获，并且 catch 按照声明顺序进行匹配。规范写法是先捕获子类，再捕获父类。

### 标准异常

实际编程中，我们通常不会直接 throw 1，而是使用标准异常类型。

```cpp
#include <iostream>
#include <stdexcept>
int divide(int a, int b){
    if(b == 0){
        throw std::runtime_error("Division by zero");
    }
    return a / b;
}
int main() {
    try {
        divide(10, 0);
    }
    catch (const std::exception& e) {
        std::cout << e.what() << std::endl;
    }
}
```

输出`Division by zero`!

![标准异常 exception、logic_error、runtime_error 的部分继承关系](images/image-13.png)

| 语法 | 作用 |
| --- | --- |
| `throw;` | 重新抛出当前正在处理的异常，无当前异常时调用 `std::terminate()` |
| `noexcept` | 声明函数不允许异常逃逸，否则调用 `std::terminate()` |

一般不应该让异常从析构函数中逃逸。栈展开时，如果析构函数再次有异常逃出，程序会调用 `std::terminate()`。

## RAII、资源管理与智能指针

如何保证资源无论在正常退出还是异常退出时，都能够得到正确释放？

### RAII

在下面这个例子中，如果抛出异常，最后的 delete[] p 就不会执行。

```cpp
void test(){
    int* p = new int[100];
    throw 1;
    delete[] p;
}
```

虽然局部指针变量 p 离开了作用域，但它指向的堆内存没有自动释放，产生了内存泄漏（Memory Leak）。解决办法就是将资源交给一个对象管理。

```cpp
class Buffer {
private:
    int* data;
public:
    Buffer(int n) : data(new int[n]) {} // 获取资源
    ~Buffer(){
        delete[] data; // 释放资源
    }
    Buffer(const Buffer&) = delete;
    Buffer& operator=(const Buffer&) = delete;
};
```

![异常发生时裸指针与 RAII 的资源释放对比](images/image-14.png)

这就是 RAII（Resource Acquisition Is Initialization，资源获取即初始化）。其核心思想是：构造时获取资源，析构时释放资源，并将资源的生命周期绑定到对象的生命周期。`= delete` 禁止使用相应函数，从而防止浅拷贝。析构函数中的 `delete[] data` 则负责实际释放数组。

### 智能指针（Smart Pointer）

C++ 标准库 `#include <memory>` 已经提供了实现 RAII 的指针类，不需要我们每次都自己编写资源管理代码。主要有以下三种：

| 类型 | 所有权 | 特点 |
| --- | --- | --- |
| `unique_ptr` | 独占 | 只能有一个所有者 |
| `shared_ptr` | 共享 | 多个所有者共同管理 |
| `weak_ptr` | 不拥有 | 用于观察共享资源 |

#### unique_ptr

```cpp
// C++11 写法
std::unique_ptr<int> p(new int(10));
std::cout << *p << std::endl;

// C++14 起更推荐 std::make_unique
p = std::make_unique<int>(10);
// auto q = p; // ❌ 独占所有权，不能拷贝
// 通过 std::move 转移所有权，p 变为空指针
auto q = std::move(p);
```

#### shared_ptr

允许多个智能指针共享同一个对象，并用引用计数记录所有者数量。当最后一个所有者释放资源时，被管理的对象会被析构。

#### weak_ptr

C++ 标准库里的弱引用智能指针，用来“观察”由 shared_ptr 管理的对象，但不拥有该对象、不增加引用计数，常用于解决循环引用问题。如果需要访问资源，可以调用 `w.lock()`，获得一个 `shared_ptr`。如果资源已经被释放，得到的就是空智能指针。

```cpp
auto p = make_shared<int>(10);
weak_ptr<int> w = p;
cout << p.use_count() << endl; // 1，weak_ptr 不增加强引用计数

if (auto q = w.lock()) {
    cout << *q << endl;                // 10
    cout << p.use_count() << endl;     // 2，q 是新的共享所有者
}
cout << p.use_count() << endl;         // 1
```

## Practice

!!! note "要点"

    1. 构造函数先检查 `n <= 0`，再分配数组。无效尺寸抛出 `std::invalid_argument`。
    2. 数组资源由 Buffer 对象负责，析构函数用 `delete[]` 释放内存，通过 `= delete` 禁止浅拷贝。
    3. 下标重载先检查 `index < 0 || index >= size`，越界抛出 `std::out_of_range`。本题中 `b[5]` 抛出异常，栈展开销毁 b，随后 catch 输出异常信息。

`Lec7_practice4.cpp`

```cpp
#include <iostream>
#include <stdexcept>
using namespace std;

class Buffer {
private:
    int* data;
    int size;

public:
    // TODO 1：构造函数
    Buffer(int n){
        if(n <= 0) throw invalid_argument("Invalid size");
        data = new int[n];
        size = n;
        for(int i = 0; i < n; ++i) data[i] = 0;
    }

    // TODO 2：析构函数
    ~Buffer(){
        delete[] data;
    }

    // TODO 3：禁止拷贝构造和拷贝赋值
    Buffer(const Buffer&) = delete;
    Buffer& operator=(const Buffer&) = delete;

    // TODO 4：重载 operator[]
    // 越界时抛出 out_of_range("Invalid index")
    int& operator[](int index) {
        if(index < 0 || index >= size){
            throw out_of_range("Invalid index");
        }
        return data[index];
    }


};

int main(){
    try {
        Buffer b(3);

        b[0] = 10;
        b[1] = 20;

        cout << b[0] << endl;
        cout << b[2] << endl;

        cout << b[5] << endl;
    }
    catch(const exception& e){
        cout << e.what() << endl;
    }
}
```

运行结果如下。

```text
10
0
Invalid index
```

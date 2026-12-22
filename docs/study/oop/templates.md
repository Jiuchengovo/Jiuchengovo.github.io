# Lec 6 模板与泛型编程

## 函数模板（Function Template）

### typename

```cpp
// typename 也可以写成 class
template <typename T>
T MyMax(T a, T b){
    return a > b ? a : b;
}
```

`T` 是一个类型模板参数。调用函数时，编译器可以根据实参推导 `T` 的类型，这叫模板实参推导。确定模板实参后，编译器按需生成对应的模板实例，这叫模板实例化（Template Instantiation）。

模板也可以有多个类型参数 `template <typename T, typename U>`，两个类型参数可以分别推导。

### 自动类型推导与显式指定类型

```cpp
template<typename T>
T add(T a, T b){
    return a + b;
}
```

调用上述函数，`add(2, 3)` 正常，`add(2, 3.5)` 会产生编译错误，因为两个实参分别推导出 `int` 与 `double`，无法得到一致的 `T`。

但是我们可以直接告诉编译器 T 是什么，即`add<double>(3, 2.5)`。

### 函数模板与普通函数重载

```cpp
#include <iostream>
using namespace std;

void show(int x){
    cout << "Normal" << endl;
}

template <typename T>
void show(T x){
    cout << "Template" << endl;
}

int main(){
    show(10);
    show(2.5);
    show<int>(10);
}
// Output: Normal Template Template
```

重载决议先比较参数匹配程度。如果其他条件相同，普通函数优先。如果模板能更好地匹配参数（例如 `show(2.5)`），则选择模板。`show<int>(10)` 显式选择了函数模板。

### 函数模板和引用/运算符重载

```cpp
template <typename T>
void mySwap(T& a, T& b){
    T temp = a;
    a = b;
    b = temp;
}
```

这是一个交换的函数模板的例子。`T&` 保留引用语义，因此交换的是传入的对象。这里的 `T` 还需要支持从对象复制构造和赋值。

```cpp
template <typename T>
T add(const T& a, const T& b){
    return a + b;
}
```

假如我们有一个自己的类 Num，并且 Num 已经实现了模板所需要的 operator+，就也可以正常完成`add`这一操作。

## 类模板、非类型模板参数与模板特化

### 类模板（Class Template）

之前的函数模板是让函数中的类型不固定，而类模板则是让类中的类型不固定。

```cpp
template <typename T>
class Box{
private:
    T value;

public:
    Box(T v) : value(v) {}
    T get() const{
        return value;
    }
    void set(const T& v){
        value = v;
    }
};

// Usage
Box<int> a(10);
Box<double> b(3.14);
Box<string> c("Hello");

cout << a.get() << endl;
cout << b.get() << endl;
cout << c.get() << endl;
```

我们 STL 容器里面其实就是这样，比如`vector<int>`, `vector<double>`。这些都是类模板的应用。

如果要将类模板的成员函数在类外实现，需要先在类内声明函数。这里将 `Box` 的构造函数和 `get()` 移到类外定义。

```cpp
template <typename T>
class Box {
private:
    T value;
public:
    Box(T v);
    T get() const;
    void set(const T& v) { value = v; }
};

template <typename T>
Box<T>::Box(T v) : value(v) {}

template <typename T>
T Box<T>::get() const{
    return value;
}
```

### 非类型模板参数

模板的参数不一定是类型，也可以是编译器确定的值。

```cpp
template <typename T, int N>
class Array {
private:
    static_assert(N > 0, "N must be positive");
    T data[N]{};

public:
    int size() const {
        return N;
    }

    T& operator[](int index){
        return data[index];
    }

    const T& operator[](int index) const{
        return data[index];
    }
};

// Usage
// N 必须是编译时可确定的常量，此处还要求 N > 0。
// 也可以提前指定，比如说 template <typename T = int, int N = 10>
Array<int, 3> a;
Array<double, 5> b;

a[0] = 10;
b[0] = 3.14;
```

### 模板特化

对于某个特殊类型，可以单独提供一份实现。类模板支持全特化和偏特化，函数模板支持全特化，但不能偏特化（可以通过函数重载实现类似目的）。

```cpp
// 通用模板
template <typename T>
class Printer{
public:
    void print(){
        cout << "General" << endl;
    }
};
// 全特化：希望当 T 为 bool 时执行不同的逻辑
template <>
class Printer<bool>{
public:
    void print(){
        cout << "Boolean" << endl;
    }
};
// 偏特化：针对一类符合特定形式的类型。
// 例如所有指针类型都采取不同实现
template <typename T>
class Printer<T*> {
public:
    void print(){
        cout << "Pointer" << endl;
    }
};
```

最后注意，类模板中如果有静态数据成员，每种不同的类模板实例都有各自独立的静态成员。例如 `Box<int>` 和 `Box<double>` 分别维护自己的静态成员。

## Practice

!!! note "要点"

    1. `T` 决定元素类型，`N` 是编译时确定的正整数，两个模板实参共同决定 Vector 的具体类型。
    2. `operator[]` 的 const 和非 const 版本分别返回 `const T&` 和 `T&`。`operator+=` 逐个修改元素，返回自身引用。
    3. 类外定义成员必须重新写模板参数列表，返回类型写成 `Vector<T, N>`。`operator+` 复制左操作数再调用 `+=`，可以按需加末尾 `const` 来支持 const 对象。

`Lec6_practice3.cpp`

```cpp
#include <iostream>
using namespace std;

template <typename T, int N>
class Vector {
private:
    T data[N];

public:
    // TODO 1：构造函数
    Vector(const T& x){
        for(int i = 0; i < N; ++i){
            data[i] = x;
        }
    }

    // TODO 2：普通 operator[]
    T& operator[](int x){
        return data[x];
    }


    // TODO 3：const operator[]
    const T& operator[](int x) const{
        return data[x];
    }


    // TODO 4：operator+=
    Vector& operator+=(const Vector& b){
        for(int i = 0; i < N; ++i){
            data[i] += b.data[i];
        }
        return *this;
    }

    // TODO 5：operator+ 的声明
    Vector operator+(const Vector& b);
};

// TODO 5：在类外实现 operator+
template <typename T, int N>
Vector<T, N> Vector<T, N>::operator+(const Vector& b){
    Vector<T, N> temp = *this;
    temp += b;
    return temp;
}


int main(){
    Vector<int, 3> a(2);
    Vector<int, 3> b(3);

    a[1] = 5;

    Vector<int, 3> c = a + b;

    cout << a[1] << endl;

    const Vector<int, 3>& r = c;

    cout << r[0] << " "
         << r[1] << " "
         << r[2] << endl;

    c += b;

    cout << c[0] << " "
         << c[1] << " "
         << c[2] << endl;
}
```

运行结果如下。

```text
5
5 8 5
8 11 8
```

# Lec 4 多态

## 虚函数、静态绑定和动态绑定

### 什么是多态？

这里讨论运行时多态。同一个接口可以根据对象的实际类型表现出不同的行为。

```cpp
#include <iostream>
using namespace std;

class Animal {
public:
    virtual void speak() {
        cout << "Animal" << endl;
    }
};

class Dog : public Animal {
public:
    void speak() override {
        cout << "Dog" << endl;
    }
};

class Cat : public Animal {
public:
    void speak() override {
        cout << "Cat" << endl;
    }
};

void makeSound(Animal& a) {
    a.speak();
}

int main() {
    Dog d;
    Cat c;

    makeSound(d);  // Dog
    makeSound(c);  // Cat
}
```

`makeSound()` 的参数类型都是 `Animal&`，但其中的虚函数调用会根据实际对象选中 `Dog::speak()` 或 `Cat::speak()`。

### 静态类型与动态类型

```cpp
Derived d;
Base* p = &d;
```

| 概念 | 含义 | 本例 |
| --- | --- | --- |
| 静态类型 | 编译时确定的表达式类型 | `*p` 的静态类型是 `Base` |
| 动态类型 | 表达式所指代对象的实际类型 | `*p` 的动态类型是 `Derived` |
| 静态绑定 | 编译时确定调用哪个函数 | 非虚成员函数调用 |
| 动态绑定 | 根据实际对象类型选择最终重写函数 | 如下例中的 `p->f()` |

`p` 本身是 `Base*`，所以 `p->` 后的成员名会先在 `Base` 中查找。

```cpp
class Base {
public:
    virtual void f() {}
};

class Derived : public Base {
public:
    void f() override {}
    void g() {}
};

int main() {
    Derived d;
    Base* p = &d;

    p->f();  // ✅ 调用 Derived::f()
    // p->g();  // ❌ Base 没有声明 g()，取消注释会编译失败。
}
```

**名字查找 → 重载决议 → 访问权限检查 → 确定最终调用**

## override、虚函数表和多态实现原理

### override 的作用

```cpp
#include <iostream>
using namespace std;

class Base {
public:
    virtual void f() {
        cout << "Base";
    }
};

class Derived : public Base {
public:
    void f() {
        cout << "Derived";
    }
};

int main() {
    Derived d;
    Base* p = &d;
    p->f();  // 仍然输出 Derived
}
```

因为父类的 f() 已经是虚函数，子类正确重写它之后，它仍然是虚函数。

那么为什么我们之前一直写 override 呢？

override 的作用是让**编译器检查当前函数是否真的重写了父类虚函数**。

```cpp
class Base {
public:
    virtual void f(int x) {}
};

class Derived : public Base {
public:
    void f(double x) override {}
};
```

这段代码会直接编译报错。

因为参数类型不一样，子类的函数并没有成功重写父类虚函数。

### 重写虚函数

| 检查项目 | 要求 |
| --- | --- |
| 父类函数 | 必须是虚函数 |
| 函数名 | 相同 |
| 参数类型与数量 | 相同 |
| 末尾的 `const`、`volatile` | 必须匹配 |
| 引用限定符（如果有） | 必须匹配 |
| 返回类型 | 相同，或满足协变返回类型规则 |

其中，末尾的 const 需要重视。

### 虚函数表（Virtual Table）

常见的 C++ 编译器会为这样的多态类构建一张虚函数表（vtable），用来保存虚函数的调用入口。

对象内部通常还有一个隐藏的虚函数表指针（vptr），指向对应的虚函数表。

图中的 `f()` 和 `g()` 都是虚函数。`Derived` 重写了 `f()`，`g()` 仍使用 `Base` 的实现。

![虚函数表与虚函数表指针示意图](images/image-7.png)

### 一些判断

| 说法 | 正误 |
| --- | --- |
| 构造函数可以是虚函数 | ❌ |
| 析构函数可以是虚函数 | ✅ |
| 静态成员函数可以是虚函数 | ❌ |
| 虚函数必须是 public | ❌ |
| 子类重写虚函数必须写 virtual | ❌ |
| 子类重写虚函数必须写 override | ❌ |
| 虚函数可以被重载 | ✅ |
| 普通非成员函数可以是虚函数 | ❌ |

## 纯虚函数、抽象类与接口

### 纯虚函数（Pure Virtual Function）

假设我们需要设计一个图形类 `Shape`。

每种图形都应该能够计算面积，但矩形、圆形、三角形的面积计算方法完全不同。

那么 `Shape` 自己应该怎样计算面积呢？

实际上，没有必要给出统一的计算方法，只需要规定一个接口。

```cpp
class Shape {
public:
    virtual double area() const = 0;
};
```

这里的 `= 0` 是声明纯虚函数的语法。

| 对比项 | 非虚成员函数 | 非纯虚函数 | 纯虚函数 |
| --- | --- | --- | --- |
| 写法 | `void f() {}` | `virtual void f() {}` | `virtual void f() = 0;` |
| 绑定方式 | 静态绑定 | 支持动态绑定 | 支持动态绑定 |
| 对派生类的影响 | 可以声明同名成员 | 可以重写 | 具体类必须有非纯的最终重写函数 |

### 抽象类

只要有一个虚函数的最终重写函数仍是纯虚函数，这个类就是抽象类。派生类可以自己重写纯虚函数，也可以沿用中间基类已经提供的非纯重写。

抽象类可以用作指针或引用的类型。以上面的 `Shape` 为例：

```cpp
// Shape s;               // ❌ 抽象类不能直接实例化
// Shape* p = new Shape;  // ❌ 同样会尝试实例化 Shape
Shape* p = nullptr;       // ✅ 可以声明抽象类的指针
```

![Shape 是抽象类，Rectangle 和 Circle 是具体类](images/image-8.png)

![关于抽象类与纯虚函数的判断题](images/image-9.png)

## 对象切片与虚析构函数

### 对象切片（Object Slicing）

```cpp
Derived d;
Base b = d;
Base& r = d;
Base* p = &d;
```

`Base b = d;` 只拷贝 `d` 的 `Base` 子对象，得到一个独立的 `Base` 对象，这就是对象切片。`r` 和 `p` 都仍然访问原来的 `Derived` 对象。

![把 Derived 对象拷贝给 Base 对象时发生对象切片](images/image-10.png)

### 函数参数也会造成对象切片！

```cpp
#include <iostream>

class Base {
public:
    virtual void show() const { std::cout << "Base\n"; }
};

class Derived : public Base {
public:
    void show() const override { std::cout << "Derived\n"; }
};

void f(Base b) {
    b.show();
}
void g(Base& b) {
    b.show();
}
void h(Base* b) {
    b->show();
}

int main() {
    Derived d;
    f(d);   // Base
    g(d);   // Derived
    h(&d);  // Derived
}
```

如果函数只需读取对象，可以把 `g()` 的参数写成 `const Base&`，仍然可以调用这里的 `show()`。

### 虚析构函数

```cpp
class Base {
public:
    ~Base() {
        cout << "Base-" << endl;
    }
};
class Derived : public Base {
private:
    int* data = new int[100];
public:
    ~Derived() {
        delete[] data;
        cout << "Derived-" << endl;
    }
};

// execution
Base* p = new Derived;
delete p;
```

第一行是合法的，因为公有继承允许向上转型。但是第二行存在未定义行为，因为 Base 没有虚析构函数，却试图通过 Base 指针销毁 Derived 对象。正确写法如下，这样我们就能够根据实际对象进行正确的析构。

```cpp
class Base {
public:
    virtual ~Base() {
        cout << "Base-" << endl;
    }
};
```

注意：虚析构函数决定从哪个析构函数开始执行，但不会改变正常的析构顺序。析构顺序仍然是先子类，再父类。常见的写法可以是`virtual ~Base() = default`

## 向上转型、static_cast 与 dynamic_cast

### 向上转型与向下转型

假设有下面的继承关系：

```cpp
class Animal {
public:
    virtual void speak() {}
};
class Dog : public Animal {
public:
    void speak() override {}
    void run() {}
};

class Cat : public Animal {
public:
    void speak() override {}
};
```

向上转型(Upcasting), 每只 Dog 都是 Animal, 所以这种转换是安全的

```cpp
Dog d;
Animal* p = &d;  // 合法，隐式转换
```

向下转型(Downcasting), 虽然这里实际创建的是 Dog, 但编译器不能仅凭 `Animal *`的类型保证它指向 Dog, 因此，向下转型需要显式进行类型转换。

```cpp
Dog d;
Animal* p = &d;
// Dog* q = p;  // ❌ 向下转型需要显式转换。
```

### static_cast

```cpp
Dog d;
Animal* p = &d;

Dog* q = static_cast<Dog*>(p);
q->run();
```

这段代码完全合法。但是如果前面定义的是`Cat c`, `Animal* p = &c`, 这段代码也可以正常通过编译，但这里的错误转型会导致未定义行为。可以将它理解为程序员向编译器作出保证：我知道这个指针实际指向 Dog，请按照 Dog 的类型进行转换。如果这个保证不成立，就会出现问题。

### dynamic_cast

```cpp
Cat c;
Animal* p = &c;

Dog* q = dynamic_cast<Dog*>(p);

if (q != nullptr) {
    q->run();
} else {
    cout << "Not a Dog" << endl;
}
```

这个例子用 `dynamic_cast` 在运行时检查向下转型。源表达式的静态类型是 `Animal*`，这里要求 `Animal` 是多态类，也就是拥有至少一个虚函数（可以从基类继承）。如果 `p` 指向 `Dog`，转换会成功。本例实际指向 `Cat`，所以 `q` 是 `nullptr`。

运行时检查失败时，指针转换返回 `nullptr`，引用转换抛出 `std::bad_cast`。公开且无歧义的向上转型在编译时便可确定，基类和派生类可以没有虚函数。

## Practice

!!! note "要点"

    1. `Canvas` 统一接收绝对坐标。`RelativeCanvas::line()` 在调用 `RLine` 前，把终点换算成相对起点的位移 `(x2 - x1, y2 - y1)`。`point()` 直接传入坐标。
    2. `Graphic::render(Canvas&)` 是带末尾 `const` 的纯虚函数。`Line` 和 `Point` 重写时都保留 `const`，并通过 `Canvas&` 调用绘图接口。
    3. `drawAll()` 通过 `Graphic*` 逐个调用 `render()`，由实际图形决定调用 `line()` 还是 `point()`，再由实际的 `Canvas` 对象决定如何绘制。

`Lec4_practice6.cpp`

```cpp
#include <iostream>
using namespace std;

// 底层 SDK：使用起点和相对位移
void RLine(int x, int y, int dx, int dy) {
    cout << "Line: "
         << x << " " << y << " "
         << dx << " " << dy << endl;
}

void RPoint(int x, int y) {
    cout << "Point: "
         << x << " " << y << endl;
}

// 绘图接口：统一使用绝对坐标
class Canvas {
public:
    virtual void line(int x1, int y1,
                      int x2, int y2) = 0;

    virtual void point(int x, int y) = 0;

    virtual ~Canvas() = default;
};

class RelativeCanvas : public Canvas{
public:
    void line(int x1, int y1, int x2, int y2) override{
        RLine(x1, y1, x2-x1, y2-y1);
    }
    void point(int x, int y) override{
        RPoint(x, y);
    }
};


// 抽象图形类
class Graphic {
private:
    int x, y;

public:
    Graphic(int x, int y) : x(x), y(y) {}

    int getX() const { return x; }
    int getY() const { return y; }

    virtual void render(Canvas& c) const = 0;

    virtual ~Graphic() = default;
};

// TODO 2: 实现 Line
class Line : public Graphic {
private:
    int x2, y2;

public:
    Line(int x1, int y1, int x2, int y2)
        : Graphic(x1, y1), x2(x2), y2(y2) {}

    void render(Canvas& c) const override {
        c.line(getX(), getY(), x2, y2);
    }
};


// TODO 3: 实现 Point
class Point : public Graphic {
public:
    Point(int x, int y) : Graphic(x, y) {}

    void render(Canvas& c) const override {
        c.point(getX(), getY());
    }
};


// TODO 4: 实现 drawAll
void drawAll(Graphic* items[], int n, Canvas& c){
    for(int i = 0; i < n; i++){
        items[i] -> render(c);
    }
}

int main() {
    RelativeCanvas canvas;

    Line l(2, 3, 7, 9);
    Point p(4, 5);

    Graphic* items[] = {&l, &p};

    drawAll(items, 2, canvas);
}
```

程序输出如下。线段的位移是 `(5, 6)`。

```text
Line: 2 3 5 6
Point: 4 5
```

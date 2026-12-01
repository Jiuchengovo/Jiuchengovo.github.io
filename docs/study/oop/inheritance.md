# Lec 3 继承

## 基本概念与访问权限

### 基本概念

假设我们需要设计 Student 和 Teacher 两个类。

它们都有姓名、年龄等信息，但又各自拥有独特的属性。

![Student 和 Teacher 从 Person 继承共有属性](images/image-3.png)

```cpp
// Person 是父类 (Base Class)
class Person {
protected:
    string name;
    int age;

public:
    void showName() const {
        cout << name << endl;
    }
};

// Student 是子类 (Derived Class)
// public Person 表示采用公有继承
class Student : public Person {
private:
    int score;

public:
    void study() {
        cout << name << " is studying";
    }
};
```

### 访问权限

```cpp
class Base {
private:
    int a;

protected:
    int b;

public:
    int c;
};

class Derived : public Base {
public:
    void test() {
        a = 1;  // ❌
        b = 2;  // ✅
        c = 3;  // ✅
    }
};
```

| 父类成员权限（公有继承） | 父类内部访问 | 子类内部直接访问 | 外部直接访问 |
| --- | --- | --- | --- |
| `private` | ✓ | ✗ | ✗ |
| `protected` | ✓ | ✓ | ✗ |
| `public` | ✓ | ✓ | ✓ |

### 继承方式

除了公有继承，还存在保护继承和私有继承，这三种继承方式会改变父类成员在子类中的访问权限。

| 父类原有权限 | public 继承 | protected 继承 | private 继承 |
| --- | --- | --- | --- |
| `public` | `public` | `protected` | `private` |
| `protected` | `protected` | `protected` | `private` |
| `private` | 不可直接访问 | 不可直接访问 | 不可直接访问 |

```cpp
class Base {
public:
    int x;

protected:
    int y;
};

class Derived : private Base {
public:
    void test() {
        x = 10; // ✅
        y = 20; // ✅
    }
};

int main() {
    Derived d;

    d.test();  // ✅
    d.x = 30;  // ❌
}
```

## 父子类构造函数与初始化列表

### 创建子类对象

```cpp
class Base {
protected:
    int x;

public:
    Base(int n) : x(n) {}
};

class Derived : public Base {
private:
    int y;

public:
    Derived(int n, int m) : Base(n), y(m) {}
};

Derived d(10, 20); // 发生了什么？
```

1. 调用父类构造函数 Base(n)。

2. 初始化自己的成员 y(m)。

3. 执行 Derived 构造函数体。

**父类的构造一定先于子类自身成员的初始化**

### 如果不显式调用父类构造函数呢？

1. 父类有可用的默认构造函数 -> 直接默认初始化父类子对象，即调用Base()

2. 父类没有默认构造函数

```cpp
class Base {
public:
    Base(int n) {}
};

class Derived : public Base {
public:
    Derived(int n) {}  // 编译错误
    // 必须改成 Derived(int n) : Base(n) {}
};
```

这和第二讲中成员对象没有默认构造函数的情况，本质上是同一个道理

### 为什么不能直接初始化父类的成员变量？

```cpp
class Base {
protected:
    int x;

public:
    Base(int n) : x(n) {}
};
```

| 写法 | 结果 |
| --- | --- |
| `Derived(int n) : Base(n) {}` | ✅ 正确 |
| `Derived(int n) : x(n) {}` | ❌ 不能直接在初始化列表中初始化父类成员 |
| `Derived(int n) { x = n; }` | ❌ 父类没有默认构造函数（如果父类有可用的默认构造函数才可以，但本质上仍然是先构造父类，再对父类的 `protected` 成员变量赋值） |

总之 **父类 → 按声明顺序初始化成员 → 子类构造函数体** 实际初始化顺序不会因为列表的声明顺序改变！

## 父子类的构造与析构顺序

### 最基础的构造 + 析构

![构造时先父类后子类，析构时先子类后父类](images/image-4.png)

### 如果还有成员对象呢？

```cpp
class A {
public:
    A()  { cout << "A+" << endl; }
    ~A() { cout << "A-" << endl; }
};

class B {
public:
    B()  { cout << "B+" << endl; }
    ~B() { cout << "B-" << endl; }
};

class C : public A {
    B b;

public:
    C()  { cout << "C+" << endl; }
    ~C() { cout << "C-" << endl; }
};

int main() {
    C c;
}

// A+ B+ C+ C- B- A-
```

| 构造顺序 | 析构顺序 |
| --- | --- |
| ① 父类构造 | ① 子类析构函数体 |
| ② 成员按声明顺序初始化 | ② 成员按相反顺序销毁 |
| ③ 子类构造函数体 | ③ 父类析构 |

### 多层继承

```cpp
class A { /* ... */ };
class B : public A { /* ... */ };
class C : public B { /* ... */ };
```

![多层继承中 A、B、C 的构造与析构顺序](images/image-5.png)

## 名字隐藏、函数重载与继承

| 英文 | 中文 |
| --- | --- |
| Overloading | 重载 |
| Overriding | 重写 |
| Hiding | 隐藏 |

### Overloading

```cpp
class A {
public:
    void f(int x) {
        cout << "int";
    }

    void f(double x) {
        cout << "double";
    }
};
```

同一个作用域中存在同名、不同参数列表的函数，由编译器选择最合适的版本。

### Name Hiding

```cpp
class Base {
public:
    void f(int x) {
        cout << "Base int";
    }
};

class Derived : public Base {
public:
    void f(double x) {
        cout << "Derived double";
    }
};

Derived d;
d.f(10); // 输出 Derived double
```

为什么呢？

因为子类定义了名为 f 的函数，隐藏了父类中同名的函数，即使它们的参数类型不同。C++ 编译器处理函数调用时，会先进行名字查找，再进行重载决议。父类的`f(int)`在第一阶段就被隐藏了，根本没有机会参与第二阶段

![名字查找先找到 Derived::f，Base::f 被隐藏](images/image-6.png)

### 如何访问被隐藏的父类函数？

方法一：使用作用域限定符 ::

```cpp
Derived d;

d.f(10);        // Derived double
d.Base::f(10);  // Base int
```

显式指定调用父类版本。

方法二：使用 using 声明

```cpp
class Derived : public Base {
public:
    using Base::f;

    void f(double x) {
        cout << "Derived double";
    }
};
```

这样就把父类中的 f 引入了子类的重载集合。

```cpp
Derived d;

d.f(10);    // Base int
d.f(3.14);  // Derived double
```

现在两个函数都可以参与重载决议，编译器就能正常选择参数最匹配的版本了。

### Overriding

（具体内容第四讲展开）
重写又是另一回事，它要求父类存在虚函数。

```cpp
class Base {
public:
    virtual void f() {
        cout << "Base";
    }
};

class Derived : public Base {
public:
    void f() override {
        cout << "Derived";
    }
};

Derived d;
Base* p = &d;

p->f();  // Derived
```

由于 f() 是虚函数，所以通过父类指针调用时，会根据实际对象的类型选择子类版本。

如果去掉 virtual 和 override，那么 p->f() 就会输出 Base。

## 多重继承与菱形继承

### 多重继承的构造与析构顺序

```cpp
class A {
public:
    A() { cout << "A+" << endl; }

    void f() {
        cout << "A";
    }
};

class B {
public:
    B() { cout << "B+" << endl; }

    void g() {
        cout << "B";
    }
};

class C : public A, public B {
public:
    C() : B(), A() {
        cout << "C+" << endl;
    }
};
// 这样 C 拥有两个父类，拥有两个父类提供的功能
```

创建 `C` 对象时，输出为 `A+ B+ C+`。多个普通父类的构造顺序取决于继承列表中的声明顺序，而不是构造函数初始化列表中的顺序。析构时顺序相反。

### 多重继承中的二义性（Ambiguity）

```cpp
class A {
public:
    void f() {
        cout << "A";
    }
};
class B {
public:
    void f() {
        cout << "B";
    }
};
class C : public A, public B {};

int main(){
    C c;
    c.f(); // ❌ 编译错误, 编译器不知道你想调用 A 还是 B 的 f
}
```

解决方法和上一节学过的一样，可以使用作用域限定符：

```cpp
c.A::f(); // ✅ A
c.B::f(); // ✅ B
```

也可以在 C 中定义自己的 f()：

```cpp
class C : public A, public B {
public:
    void f() {
        A::f();
        B::f();
    }
};
```

这时执行 `c.f()` 就会输出 AB。

### 菱形继承（Diamond Inheritance）

```cpp
class A {
public:
    int x;
};
class B : public A {};
class C : public A {};
class D : public B, public C {};

int main(){
    D d;
    d.x = 10; // ❌ 二义性
    d.B::x = 10; // ✅
    d.C::x = 20; // ✅
}
```

D 通过 B 继承了一份 A，又通过 C 继承了一份 A。也就是说，D 中实际上存在两个独立的 A 子对象。因此不能在 D 里面直接写`d.x = 10`

### 虚继承

我们希望 D 中只有一个 A 子对象，这时可以在 B 和 C 的继承声明中加上 `virtual`, 可以实现共享虚基类子对象

```cpp
class A {
public:
    int x;
};

class B : virtual public A {};
class C : virtual public A {};
class D : public B, public C {};
```

### 虚继承中的构造函数

```cpp
class A {
public:
    A(int n) {
        cout << "A " << n << endl;
    }
};
class B : virtual public A {
public:
    B() : A(1) {}
};
class C : virtual public A {
public:
    C() : A(2) {}
};
class D : public B, public C {
public:
    D() : A(3), B(), C() {}
};
```

执行`D d`, 输出`A 3`

这是由于在虚继承中，虚基类由最派生类(Most-derived Class)负责初始化

- 单独创建 B 对象时，由 B 初始化 A。
- 单独创建 C 对象时，由 C 初始化 A。
- 创建 D 对象时，由 D 初始化共享的 A。
而且虚基类先于普通直接父类构造，完整的构造顺序如下（析构反过来）

**虚基类 → 普通直接父类 → 成员 → 构造函数体**

## Practice

!!! note "要点"

    1. `Student` 和 `Employee` 都虚继承 `Person`，所以 `TeachingAssistant` 中只有一个 `Person` 子对象。
    2. 创建 `TeachingAssistant` 对象时，由最派生类初始化虚基类 `Person`。随后构造 `Student` 和 `Employee`，再初始化 `const` 成员 `hours`。
    3. 两个父类都有 `getId()`，用 `Student::getId()` 和 `Employee::getId()` 分别取学号和工号。练习里的 `ta` 是 `const` 对象，所以 `show()` 也要声明为 `const`。

`Lec3_practice5.cpp`

```cpp
#include <iostream>
#include <string>
using namespace std;

class Person {
private:
    string name;

public:
    Person(const string& n) : name(n) {}

    string getName() const {
        return name;
    }
};

class Student : virtual public Person {
private:
    int studentId;

public:
    Student(const string& n, int id)
        : Person(n), studentId(id) {}

    int getId() const {
        return studentId;
    }
};

class Employee : virtual public Person {
private:
    int employeeId;

public:
    Employee(const string& n, int id)
        : Person(n), employeeId(id) {}

    int getId() const {
        return employeeId;
    }
};

// TODO：独立实现 TeachingAssistant 类
class TeachingAssistant : public Student, public Employee{
private:
    const int hours;
public:
    TeachingAssistant(const string& n, int id_stu, int id_emp, int h)
        : Person(n), Student(n, id_stu), Employee(n, id_emp), hours(h) {}

    void show() const{
        int id_stu = this->Student::getId();
        int id_emp = this->Employee::getId();
        cout << "Name: " << this->getName() << endl;
        cout << "Student ID: " << id_stu << endl;
        cout << "Employee ID: " << id_emp << endl;
        cout << "Hours: " << this->hours << endl;
    }
};

int main() {
    const TeachingAssistant ta(
        "Alice", 1001, 2001, 20
    );

    ta.show();
}
```

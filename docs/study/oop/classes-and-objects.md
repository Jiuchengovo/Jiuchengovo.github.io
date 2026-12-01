# Lec 1 类与对象

## 核心问题

| 问题 | 知识点 |
| --- | --- |
| 如何描述一个对象？ | class、struct、成员变量、成员函数 |
| 如何保护对象的数据？ | public、private、protected、封装 |
| 成员函数如何知道自己属于哪个对象？ | this 指针 |
| 如何限制成员函数修改对象？ | const |
| 如何实现对象之间的数据共享或特殊访问？ | static、friend |

## 封装（Encapsulation）

```cpp
class Student {
private:
    int score;

public:
    void setScore(int s) {
        if (s >= 0 && s <= 100)
            score = s;
    }

    int getScore() const {
        return score;
    }
};
```

外部不能直接修改 score，只能通过公开接口访问它，这样类就能够自行维护数据的合法性。

### 访问权限

| 访问权限 | 类内部 | 派生类内部 | 普通外部代码 |
| --- | --- | --- | --- |
| `public` | ✓ | ✓ | ✓ |
| `protected` | ✓ | ✓ | ✗ |
| `private` | ✓ | ✗ | ✗ |

### struct 和 class

C++ 中 class 和 struct 都可以拥有构造函数、成员函数，也都支持继承和多态。

在语言规则上的主要区别是：

| 对比项 | `class` | `struct` |
| --- | --- | --- |
| 默认成员访问权限 | `private` | `public` |
| 默认继承方式 | `private` | `public` |

## this 指针

一个类可以创建多个对象，但成员函数的代码通常不需要为每个对象单独保存一份。

那么，成员函数如何知道应该操作哪个对象？

```cpp
void setScore(int score) {
    this->score = score;
}
```

| 表达式 | 含义 |
| --- | --- |
| `this` | 当前对象的指针 |
| `*this` | 当前对象本身（如 `return *this;`） |
| `this->score` | 当前对象的 score 成员 |

## const

```cpp
const Student s;

s.getScore();    // 合法
s.setScore(90);  // 编译错误
```

```cpp
const Student& s = student; // 通过该引用只能以 const 方式访问 student
void f(const Student& s); // 修饰函数参数
int getScore() const;   // 修饰成员函数
```

## static

普通成员变量属于各个对象，而静态成员变量属于整个类。

```cpp
class Student {
    int score;
    static int count;

public:
    Student(int s) : score(s) {
        count++;
    }

    static int getCount() {
        return count;
    }
};

int Student::count = 0; // 可以在main外对静态成员变量进行定义与初始化，在main内是不合法的
```

| 对比项 | 普通成员函数 | 静态成员函数 |
| --- | --- | --- |
| 有无 this 指针 | 有 | 无 |
| 能否直接访问普通成员 | 能 | 不能 |
| 能否直接访问静态成员 | 能 | 能 |
| 是否必须依赖对象才能调用 | 是 | 否 |

## friend 友元

友元允许指定的外部函数或类访问本类的 private 和 protected 成员。

```cpp
class Student {
private:
    int score = 90;

public:
    friend void print(const Student& s);
};

void print(const Student& s) {
    std::cout << s.score;
}
```

虽然 friend 声明写在类里面，但它声明的函数并不是这个类的成员函数。

它相当于 Student 类主动授予外部函数访问私有成员的权限。

## Practice

!!! note "要点"

    1. 一定要注意函数的参数！
    2. `private` 可以定义在 `public` 前面或后面，类内函数体都能访问后面声明的成员。
    3. 本例在类外用 `int Student::count = 0;` 定义并初始化静态成员变量。
    4. 注意 `.` 和 `->` 的区别！`const Student& b` 是对象的引用，调用成员函数用 `.`。
    5. 注意const！注意const！要和函数声明对应的！

`Lec1_practice.cpp`

```cpp
#include <iostream>
#include <string>
using namespace std;

class Student {
private:
    string name;
    int score;
    static int count;
public:
    Student(string n, int s) : name(n), score(s){
        count++;
    }
    void setScore(int s){
        this->score = s;
    }
    int getScore() const{
        return score;
    }
    static int getCount(){
        return count;
    }
    friend void print(const Student& b);
};

int Student::count = 0;

void print(const Student& b){
    cout << b.name << " " << b.score << endl;
}

int main() {
    Student a("Alice", 90);
    const Student b("Bob", 85);

    a.setScore(95);

    print(a);
    print(b);

    cout << b.getScore() << endl;
    cout << Student::getCount() << endl;
}
```

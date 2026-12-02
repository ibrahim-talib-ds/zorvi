# Inheritance and a Student Marks Project

## What you will learn

This lesson introduces one C++ idea. Read the explanation, type the example, compile it, and run it.

## 1. The idea in plain English

Inheritance lets a derived class extend a base class when there is a genuine IS-A relationship. A project combines the ideas you have learned.

C++ is precise: spelling, punctuation, braces, and semicolons matter. If the program does not compile, read the first compiler error carefully.

## 2. Worked example

```cpp
class Person { public: void introduce() const { std::cout << "Hello\n"; } };
class Student: public Person {};
```

## 3. Read the code step by step

- Find the variables, functions, or classes.
- Look at braces to see which statements belong together.
- Follow the program in order.
- Predict the result before running it.

## 4. Guided practice

--- QUESTION ---

1. Explain **Inheritance and a Student Marks Project** in your own words.
2. Type and run the example.
3. Change one value or statement. What changes?
4. Predict the result before compiling again.
5. Describe one possible beginner mistake.

## Worked answers

--- SOLUTION ---

### Task 1

Inheritance lets a derived class extend a base class when there is a genuine IS-A relationship. A project combines the ideas you have learned.

### Task 2

```cpp
class Person { public: void introduce() const { std::cout << "Hello\n"; } };
class Student: public Person {};
```

### Task 3

Change one input or value, compile again, and compare the new result with the original.

### Task 4

Trace each statement in order and write down the important variable values.

### Task 5

Check the first compiler error. Inspect the named line and verify spelling, punctuation, types, and braces.

## Key takeaways

Learn by writing code, compiling it, reading the output, and making small changes. Do not only copy examples; explain what each line does.

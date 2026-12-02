# Follow a Function Call

## What you will learn

This lesson introduces one C++ idea. Read the explanation, type the example, compile it, and run it.

## 1. The idea in plain English

When a function is called, arguments are matched to parameters. After it finishes, the program continues after the call.

C++ is precise: spelling, punctuation, braces, and semicolons matter. If the program does not compile, read the first compiler error carefully.

## 2. Worked example

```cpp
int triple(int x){ return x*3; }
int main(){ int result=triple(7); std::cout << result; }
```

## 3. Read the code step by step

- Find the variables, functions, or classes.
- Look at braces to see which statements belong together.
- Follow the program in order.
- Predict the result before running it.

## 4. Guided practice

--- QUESTION ---

1. Explain **Follow a Function Call** in your own words.
2. Type and run the example.
3. Change one value or statement. What changes?
4. Predict the result before compiling again.
5. Describe one possible beginner mistake.

## Worked answers

--- SOLUTION ---

### Task 1

When a function is called, arguments are matched to parameters. After it finishes, the program continues after the call.

### Task 2

```cpp
int triple(int x){ return x*3; }
int main(){ int result=triple(7); std::cout << result; }
```

### Task 3

Change one input or value, compile again, and compare the new result with the original.

### Task 4

Trace each statement in order and write down the important variable values.

### Task 5

Check the first compiler error. Inspect the named line and verify spelling, punctuation, types, and braces.

## Key takeaways

Learn by writing code, compiling it, reading the output, and making small changes. Do not only copy examples; explain what each line does.

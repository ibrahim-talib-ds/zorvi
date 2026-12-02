#!/usr/bin/env python3
import json,re
from pathlib import Path
R=Path(__file__).resolve().parents[1]; F=chr(96)*3
COURSE={"title":"C++ Programming — From Beginner to Problem Solver","slug":"cpp-programming-from-beginner-to-problem-solver","short_description":"Learn C++ from your first program to functions, loops, arrays, classes, algorithms, and object-oriented programming.","long_description":"A beginner-first C++ course guided by the supplied introductory C++ reference. Learn programming basics, variables, functions, decisions, loops, arrays, references, pointers, algorithms, classes, constructors, strings, vectors, templates, recursion, efficiency, and inheritance through plain-English notes, modern code examples, exercises, and projects.","difficulty":"beginner","technologies":["C++","C++17","Programming Fundamentals"],"learning_path":"Programming and Computer Science","estimated_hours":36,"duration_weeks":9}
M=[
("Programming and Your First C++ Program",[
("What Is Programming?","Programming is writing instructions a computer follows to solve a problem.","A program receives input, processes it, and produces output."),
("How a Computer Runs a Program","A compiler translates C++ source code into a program the computer can execute.","Source code → compiler → executable → output."),
("Set Up a C++ Compiler","You need a compiler such as GCC or Clang and an editor for writing source files.","g++ --version\ng++ -std=c++17 main.cpp -o main\n./main"),
("Write Your First C++ Program","The main function is where a simple C++ program starts. cout prints text to the screen.","#include <iostream>\nint main() {\n std::cout << \"Hello, world!\\n\";\n return 0;\n}"),
("Understand Program Structure","Include statements provide library features. Braces group statements, semicolons end statements, and comments explain code.","#include <iostream>\nint main() {\n // Print a greeting\n std::cout << \"Welcome to C++!\\n\";\n return 0;\n}")]),
("Variables, Types, Input, and Expressions",[
("Store Values in Variables","A variable is a named place for a value. Choose a name that describes the information it stores.","int age = 20;\ndouble fee = 950.50;\nbool enrolled = true;"),
("Choose the Right Data Type","int stores whole numbers, double decimal numbers, char one character, bool true or false, and std::string text.","#include <string>\nint year=2026; double average=87.5; char grade='A'; std::string name=\"Amina\";"),
("Read Input from the User","cin reads values entered by the user. Store each value in a variable with a suitable type.","#include <iostream>\n#include <string>\nint main(){ std::string name; int age; std::cin >> name >> age; std::cout << name << \" is \" << age; }"),
("Calculate with Operators","Arithmetic operators perform calculations. Parentheses make the intended order easier to understand.","int price=120, quantity=3; int total=price*quantity; std::cout << total;"),
("Understand Scope and Memory","A variable's scope is where its name can be used. A local variable normally exists only inside its block.","int main(){ int score=90; { int bonus=5; score+=bonus; } std::cout << score; }")]),
("Functions and Reusable Code",[
("Why Functions Are Useful","A function gives a task a name so you can reuse it and divide a large problem into smaller pieces.","void greet(){ std::cout << \"Hello!\\n\"; }\nint main(){ greet(); greet(); }"),
("Define and Call a Function","A function definition has a return type, name, parameters, and body. Calling it runs its body.","int square(int n){ return n*n; }\nint main(){ std::cout << square(5); }"),
("Use Parameters and Arguments","Parameters are variables in a function definition. Arguments are the values supplied when the function is called.","int add(int a,int b){ return a+b; }\nint main(){ std::cout << add(4,6); }"),
("Return a Value or Use void","A function can return a result. A void function performs an action but does not return a value.","double half(double x){ return x/2.0; }\nvoid line(){ std::cout << \"------\\n\"; }"),
("Follow a Function Call","When a function is called, arguments are matched to parameters. After it finishes, the program continues after the call.","int triple(int x){ return x*3; }\nint main(){ int result=triple(7); std::cout << result; }")]),
("Conditions and Repetition",[
("Make Decisions with if","An if statement runs its block only when its condition is true.","int mark=78; if(mark>=50){ std::cout << \"Passed\\n\"; }"),
("Choose Between if, else if, and else","else provides an alternative. else if checks another condition when earlier conditions were false.","int mark=78; if(mark>=80) std::cout << \"Excellent\"; else if(mark>=50) std::cout << \"Passed\"; else std::cout << \"Try again\";"),
("Compare Values and Combine Conditions","Comparison operators produce true or false. Use && for AND, || for OR, and ! for NOT.","int age=21; bool has_id=true; if(age>=18 && has_id) std::cout << \"Allowed\";"),
("Repeat with a while Loop","A while loop repeats while its condition is true. Change something in the loop so it can eventually stop.","int count=1; while(count<=3){ std::cout << count << \" \"; ++count; }"),
("Use for and do while Loops","A for loop is useful for counter-based repetition. A do while loop always runs its body at least once.","for(int i=1;i<=5;++i) std::cout << i << \" \";")]),
("Arrays, References, and Pointers",[
("Store Many Values in an Array","An array stores several values of one type in a fixed-size sequence. Its first index is zero.","int marks[4]={80,75,92,88}; std::cout << marks[0];"),
("Process Array Elements with a Loop","A loop can visit every array element. For four elements, valid indexes are 0, 1, 2, and 3.","int marks[]={80,75,92,88}; for(int i=0;i<4;++i) std::cout << marks[i] << \"\\n\";"),
("Pass by Reference","A reference is another name for an existing variable. A reference parameter can let a function change the caller's value.","void bonus(int& mark){ mark+=5; }\nint main(){ int score=70; bonus(score); std::cout << score; }"),
("Understand Pointers and Addresses","A pointer stores an object's memory address. & obtains an address and * accesses the pointed-to value.","int score=90; int* pointer=&score; std::cout << *pointer;"),
("Use Dynamic Memory Safely","Dynamic memory has a lifetime that must be managed. Modern C++ usually prefers containers and smart pointers over manual new and delete.","#include <memory>\nauto value=std::make_unique<int>(42); std::cout << *value;")]),
("Algorithms, Searching, and Sorting",[
("Turn a Problem into Steps","An algorithm is a clear sequence of steps. Identify the input, expected output, and the steps between them.","// Find the largest value: compare each item and keep the largest seen so far."),
("Find the Smallest or Largest Value","Keep the best value found so far and compare each new element with it.","int a[]={7,2,9,4}; int smallest=a[0]; for(int i=1;i<4;++i) if(a[i]<smallest) smallest=a[i]; std::cout << smallest;"),
("Swap Two Values","Swapping exchanges two values. A temporary variable can hold one value while the other is moved.","int a=10,b=20; int temp=a; a=b; b=temp;"),
("Understand Selection Sort","Selection sort repeatedly finds the smallest remaining value and moves it into the next position.","int a[]={5,2,4,1}; for(int i=0;i<4;++i){ int m=i; for(int j=i+1;j<4;++j) if(a[j]<a[m]) m=j; int t=a[i]; a[i]=a[m]; a[m]=t; }"),
("Use Standard Library Algorithms","The standard library contains tested algorithms. std::sort is usually better than writing your own sorting code in everyday programs.","#include <algorithm>\n#include <vector>\nstd::vector<int> v{5,2,4,1}; std::sort(v.begin(),v.end());")]),
("Classes and Object-Oriented Programming",[
("Why Create a Class?","A class groups related data and functions into one type. It can represent a student, course, or bank account.","class Student { public: std::string name; int year; };"),
("Create and Use Objects","An object is a value created from a class. Dot notation accesses its public members.","Student learner; learner.name=\"Amina\"; learner.year=2;"),
("Protect Data with public and private","Public members can be used through an object. Private members are controlled by the class itself.","class Score { int mark=0; public: void set(int x){ if(x>=0 && x<=100) mark=x; } int get() const { return mark; } };"),
("Write Member Functions","Member functions belong to a class and can work with its data. const marks a function that does not modify the object.","class Rectangle { double w,h; public: Rectangle(double a,double b):w(a),h(b){} double area() const { return w*h; } };"),
("Use Constructors","A constructor runs when an object is created and sets its starting state.","class Student { public: std::string name; int year; Student(const std::string& n,int y):name(n),year(y){} };")]),
("Modern C++, Recursion, and Final Project",[
("Work with std::string","std::string manages text and is usually easier and safer than raw character arrays.","#include <string>\nstd::string name=\"Ibrahim\"; std::string greeting=\"Hello, \"+name;"),
("Store Flexible Lists with std::vector","A vector stores a sequence that can grow or shrink and manages its own memory.","#include <vector>\nstd::vector<int> scores{80,90}; scores.push_back(95); std::cout << scores.size();"),
("Understand const and Templates","const prevents accidental changes. A template lets one function work with several types.","template <typename T> T larger(T a,T b){ return a>b?a:b; }\nconst double pi=3.14159;"),
("Understand Recursion and Efficiency","A recursive function calls itself and needs a base case. Efficiency describes how resource use grows with input size.","int factorial(int n){ if(n<=1) return 1; return n*factorial(n-1); }"),
("Inheritance and a Student Marks Project","Inheritance lets a derived class extend a base class when there is a genuine IS-A relationship. A project combines the ideas you have learned.","class Person { public: void introduce() const { std::cout << \"Hello\\n\"; } };\nclass Student: public Person {};")])
]
M.extend([
("Operator Overloading and Object Lifetime",[
("What Is Operator Overloading?","Operator overloading lets a class define how an operator works with its objects. Use it only when the meaning is natural and clear.","class Point { public: int x,y; Point(int a,int b):x(a),y(b){} Point operator+(const Point& p) const { return Point(x+p.x,y+p.y); } };"),
("Follow Operator Overloading Rules","You cannot invent new operator symbols or change operator precedence. At least one operand must be a user-defined type.","// A class can define operator+ for Point objects.
// It cannot redefine addition for built-in integers."),
("Understand References and Increment Operators","References let an operator work with an existing object. Prefix increment changes the value and returns the updated object.","class Counter { int value=0; public: Counter& operator++(){ ++value; return *this; } int get() const { return value; } };"),
("Overload Stream Output","A stream insertion operator can make an object easy to print with cout. It normally returns the output stream by reference.","#include <iostream>
class Point { public: int x=2,y=3; };
std::ostream& operator<<(std::ostream& out,const Point& p){ return out << p.x << p.y; }"),
("Understand Const, Destructors, and Copying","A const member function does not modify the object. A destructor runs when an object's lifetime ends. Copy constructors and copy assignment define how objects are copied.","class Student { std::string name; public: Student(const std::string& n):name(n){} const std::string& get_name() const { return name; } ~Student() = default; };")
]),
("Multidimensional Data and Class Relationships",[
("Work with Two-Dimensional Arrays","A two-dimensional array stores rows and columns like a grid. Use two indexes to select one element.","int marks[2][3]={{80,75,90},{88,92,84}};
std::cout << marks[1][2];"),
("Understand C-Style Strings","A C-style string is a character array ending with a null character. Prefer std::string for normal C++ text because it manages its storage.","char code[] = {67,80,80,0};
std::cout << code;"),
("Understand Arrays and Pointers Together","In many expressions an array name converts to a pointer to its first element. The array and pointer are related but are not the same thing.","int values[3]={10,20,30};
int* first=values;
std::cout << first[1];"),
("Use Static Members and Class Relationships","A static member belongs to the class rather than one object. Inheritance models an IS-A relationship; composition models a HAS-A relationship.","class Student { public: inline static int count=0; Student(){ ++count; } };
class Person { public: void introduce() const {} };
class Learner: public Person {};"),
("Design a Small Class-Based Project","A good class protects its data, gives objects a valid starting state, and exposes clear operations. Prefer standard containers and strings before manual memory management.","#include <string>
#include <vector>
class Course { std::string title; std::vector<int> marks; public: Course(std::string t):title(std::move(t)){} void add_mark(int m){ if(m>=0 && m<=100) marks.push_back(m); } std::size_t size() const { return marks.size(); } };")
])
])
def make_md(module,title,idea,code):
 return f"""# {title}

## What you will learn

This lesson introduces one C++ idea. Read the explanation, type the example, compile it, and run it.

## 1. The idea in plain English

{idea}

C++ is precise: spelling, punctuation, braces, and semicolons matter. If the program does not compile, read the first compiler error carefully.

## 2. Worked example

{F}cpp
{code}
{F}

## 3. Read the code step by step

- Find the variables, functions, or classes.
- Look at braces to see which statements belong together.
- Follow the program in order.
- Predict the result before running it.

## 4. Guided practice

--- QUESTION ---

1. Explain **{title}** in your own words.
2. Type and run the example.
3. Change one value or statement. What changes?
4. Predict the result before compiling again.
5. Describe one possible beginner mistake.

## Worked answers

--- SOLUTION ---

### Task 1

{idea}

### Task 2

{F}cpp
{code}
{F}

### Task 3

Change one input or value, compile again, and compare the new result with the original.

### Task 4

Trace each statement in order and write down the important variable values.

### Task 5

Check the first compiler error. Inspect the named line and verify spelling, punctuation, types, and braces.

## Key takeaways

Learn by writing code, compiling it, reading the output, and making small changes. Do not only copy examples; explain what each line does.
"""
def main():
 modules=[]
 for mi,(name,lessons) in enumerate(M,1):
  base=R/"modules"/f"module-{mi:02d}"
  for folder in ("lessons","questions","examples"):(base/folder).mkdir(parents=True,exist_ok=True)
  mod={"title":name,"description":f"Learn {name.lower()} with plain-English notes and practical C++ examples.","sort_order":mi,"lessons":[]}
  for li,(title,idea,code) in enumerate(lessons,1):
   slug=re.sub(r"[^a-z0-9]+","-",title.lower()).strip("-"); body=make_md(name,title,idea,code)
   (base/"lessons"/f"{li:02d}-{slug}.md").write_text(body,encoding="utf-8")
   q=[
    {"type":"multiple_choice","prompt":f"What is the main idea of {title}?","options":[idea,"It disables the compiler.","It deletes all source code."],"answer":idea,"hint":"Review the plain-English explanation.","explanation":idea,"points":1},
    {"type":"multiple_choice","prompt":"What translates C++ source code into an executable?","options":["A compiler","A spreadsheet","A web browser"],"answer":"A compiler","hint":"It checks and translates source code.","explanation":"A compiler translates C++ source code into a program the computer can run.","points":1},
    {"type":"multiple_choice","prompt":"What should you do after changing an example?","options":["Compile and run it again","Assume it works","Delete the source file"],"answer":"Compile and run it again","hint":"Test your change.","explanation":"Compilation and execution help verify the program's behaviour.","points":1},
    {"type":"true_false","prompt":"A beginner should try to understand and type code instead of only copying it.","answer":True,"hint":"Active practice builds understanding.","explanation":"Typing and explaining code helps develop programming skills.","points":1},
    {"type":"short_answer","prompt":f"Explain one important point about {title}.","answer":"A correct explanation of the lesson's central concept.","hint":"Answer in your own words.","explanation":"The response should demonstrate understanding.","points":1}]
   ex=[
    {"title":"Main example","explanation":"Compile and run the lesson example, then explain its important lines.","code":code,"language":"cpp","expected_output":"The behaviour described in the lesson; run the code to see the exact output."},
    {"title":"Print a message","explanation":"Practise the basic structure of a C++ program.","code":"#include <iostream>\nint main(){ std::cout << \"C++ practice\\n\"; return 0; }","language":"cpp","expected_output":"C++ practice"},
    {"title":"Change a value","explanation":"Change the value and predict the new output.","code":"#include <iostream>\nint main(){ int value=10; std::cout << value+5 << \"\\n\"; }","language":"cpp","expected_output":"15"}]
   (base/"questions"/f"lesson-{li:02d}.json").write_text(json.dumps(q,ensure_ascii=False,indent=2)+"\n")
   (base/"examples"/f"lesson-{li:02d}.json").write_text(json.dumps(ex,ensure_ascii=False,indent=2)+"\n")
   mod["lessons"].append({"title":title,"description":idea,"content_markdown":body,"code_example":code,"code_language":"cpp","exercise":f"Practise {title.lower()}: type the example, run it, change one thing, and explain the result.","practical_examples":ex,"practice_questions":q,"duration_minutes":40,"sort_order":li})
  modules.append(mod)
 (R/"build").mkdir(exist_ok=True)
 (R/"build/course-import.json").write_text(json.dumps({"course":COURSE,"modules":modules},ensure_ascii=False,indent=2)+"\n")
 n=sum(len(x["lessons"]) for x in modules); print(f"Built {COURSE['title']}: {len(modules)} modules, {n} lessons, {n*5} questions, {n*3} examples.")
if __name__=="__main__":main()

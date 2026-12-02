#!/usr/bin/env python3
"""Build the standalone beginner Python course from authored lesson notes and source quizzes."""
from __future__ import annotations
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULES_DIR = ROOT / "modules"
QUESTIONS_SOURCE = ROOT / "source" / "source_quizzes.json"
OUTPUT = ROOT / "build" / "course-import.json"
COURSE_FILE = ROOT / "course.json"

COURSE = {
    "title": "Python Programming: From Zero to Confident Coder",
    "slug": "python-programming-from-zero-to-confident-coder",
    "short_description": "Learn Python from your first command to functions, decisions, loops, data structures, files, errors and modules.",
    "long_description": "A beginner-first Python course built around eight modules and 32 guided lessons. Start by installing Python and writing simple programs, then learn variables, data types, expressions, input, clean code, functions, decisions, loops, strings, arrays, lists, tuples, dictionaries, files, exceptions and modules. Each lesson uses plain explanations, small runnable examples, expected output, a practical task and five knowledge-check questions. The lessons are written as original teaching notes and follow the topics in the supplied eight-module course PDFs.",
    "difficulty": "beginner",
    "technologies": ["Python 3", "IDLE", "Visual Studio Code", "Terminal"],
    "learning_path": "Programming and Data Science",
    "estimated_hours": 18,
    "duration_weeks": 8
}

MODULES = [
    ("Getting Started with Python", "Install Python, run your first commands, and understand the values and instructions used in a Python program."),
    ("Expressions, Input and Clean Code", "Learn how Python evaluates expressions, uses operators, accepts input, converts types, and keeps code readable."),
    ("Functions", "Create reusable functions, pass information into them, return results, and understand variable scope."),
    ("Making Decisions", "Use Boolean values and conditions to make a program choose which instructions to run."),
    ("Loops and Recursion", "Repeat instructions with while and for loops, control loop execution, and understand simple recursion."),
    ("Strings and Arrays", "Work with text using indexes, slices and string methods, then explore typed arrays."),
    ("Lists, Tuples and Dictionaries", "Store collections of values and choose the right data structure for each task."),
    ("Files, Errors and Modules", "Read and write files, accept command-line arguments, handle exceptions, and reuse modules and packages.")
]

# Each entry: title, description, plain-language explanation, details, code, output,
# second code example, second output, practice task, common mistake, learning goals.
LESSONS = [
(1, "What Is Python and How to Install It", "Understand what Python is, install Python 3, and check that it runs.",
 "Python is a programming language: a way to write instructions that a computer can follow. People use it for automation, websites, data analysis and artificial intelligence. You do not need to understand all of those uses before you begin. First, you need a working Python 3 installation and a place to type code.",
 ["Download Python 3 from the official python.org website.", "On Windows, select **Add Python to PATH** in the installer when that option appears.", "Open a terminal and check the installation with `python --version`. On some macOS and Linux systems, use `python3 --version`.", "The Python shell is an interactive prompt. The `>>>` symbol means it is waiting for an instruction.", "Longer programs are saved in files ending in `.py`, such as `hello.py`."],
 "print(2 + 3)", "5", "print(\"Python is ready\")", "Python is ready",
 "Install Python 3, check its version, open the Python shell, calculate 10 * 7, and exit with `exit()`. Then create a file named `hello.py` for the next lesson.",
 "Do not install Python 2 for this course. Use Python 3. If the `python` command is not found, try `python3` or review the PATH option.",
 ["Explain what Python is used for", "Check a Python 3 installation", "Recognise the Python shell prompt", "Identify the `.py` file extension"]),
(2, "Your First Program and Comments", "Display messages with print(), write strings, and add comments.",
 "A Python program is a set of instructions. The `print()` function displays information in the terminal. Text is called a string and must be placed inside quotation marks. You can use single or double quotes, but the opening and closing quote must match. A comment begins with `#`; Python ignores it when running the program.",
 ["`print()` displays text or values.", "A string is text inside quotes, for example `\"Hello\"` or `'Hello'`.", "Separate several values in `print()` with commas. Python places a space between them by default.", "Use `#` for a comment. A comment explains the reason for code or leaves a note for another reader."],
 "print(\"Hello, World!\")\nprint(\"I am learning Python.\")\nprint(\"Age:\", 20)", "Hello, World!\nI am learning Python.\nAge: 20", "# This program displays a welcome message\nprint('Welcome to Python!')  # Show a message", "Welcome to Python!",
 "Create `hello.py`. Print your name, print two lines about something you enjoy, and add a comment at the top explaining what the program does.",
 "Do not write `print(Hello)` when you mean text. Without quotes, Python treats Hello as a variable name and may raise a NameError.",
 ["Use print() to display output", "Write strings with matching quotes", "Print multiple values with commas", "Write comments with #"]),
(3, "Variables: Storing Values", "Create variables, choose clear names, and update stored values.",
 "A variable is a name that refers to a value. The assignment sign `=` stores the value on its right in the variable on its left. Think of a variable as a labelled container. When you assign a new value to the same name, the old value is replaced. Choose names that explain what the value represents.",
 ["Use `name = value` to create or update a variable.", "Names can contain letters, digits and underscores, but cannot begin with a digit.", "Python is case-sensitive: `score` and `Score` are different names.", "Use lowercase words joined by underscores, such as `student_age`.", "Do not use Python keywords such as `class` or `if` as variable names."],
 "student_name = \"Amina\"\nstudent_age = 19\nprint(student_name, \"is\", student_age, \"years old\")", "Amina is 19 years old", "score = 10\nprint(score)\nscore = score + 5\nprint(score)", "10\n15",
 "Create variables for your name, city and birth year. Print one sentence using all three. Change the city value and print the sentence again.",
 "Do not confuse assignment `=` with comparison `==`. Assignment stores a value; comparison checks whether two values are equal.",
 ["Create and update variables", "Follow Python naming rules", "Recognise case-sensitive names", "Use variables inside print()"]),
(4, "Data Types: Numbers, True/False, and Text", "Recognise int, float, bool and str values and check types with type().",
 "Every value has a data type. The type tells Python what kind of information it is working with. An integer is a whole number, a float has a decimal part, a Boolean is either True or False, and a string is text. The quotation marks matter: `5` is a number, while `\"5\"` is text.",
 ["`int`: whole numbers, such as `7` or `-3`.", "`float`: decimal numbers, such as `2.5`.", "`bool`: only `True` or `False`. The first letter must be uppercase.", "`str`: text inside quotes.", "Use `type(value)` to ask Python for a value's type."],
 "age = 19\nheight = 1.72\nis_student = True\nname = \"Amina\"\nprint(type(age))\nprint(type(height))\nprint(type(is_student))\nprint(type(name))", "<class 'int'>\n<class 'float'>\n<class 'bool'>\n<class 'str'>", "print(2 + 3)\nprint(\"2\" + \"3\")", "5\n23",
 "Create one variable of each type: int, float, bool and str. Print each value and its type. Then compare `5 + 5` with `\"5\" + \"5\"`.",
 "Do not put quotes around True or False if you need a Boolean. `\"True\"` is a string, and lowercase `true` is not the Python Boolean keyword.",
 ["Identify four basic Python data types", "Use type()", "Distinguish numbers from numeric text", "Explain why data types matter"]),
(5, "Expressions and Statements", "Tell the difference between code that produces a value and a complete instruction.",
 "An expression is a piece of code that produces a value. For example, `10 + 5` produces `15`. A statement is a complete instruction that Python performs. An assignment such as `total = 10 + 5` is a statement because it stores the result. A print call is also a statement because it performs an action.",
 ["Expressions can contain numbers, variables, operators or function calls.", "Statements tell Python to do something, such as assign a value or display output.", "Python normally runs statements from top to bottom.", "An expression can be part of a statement, such as the right side of an assignment."],
 "total = 10 + 5 * 2\nprint(total)", "20", "width = 4\nheight = 6\narea = width * height\nprint(area)", "24",
 "Write an expression for the area of a rectangle with width 4 and height 6. Store the result in `area` and print it.",
 "Do not assume every line that contains a calculation is only an expression. `area = width * height` is an assignment statement containing an expression.",
 ["Define an expression", "Define a statement", "Identify assignment statements", "Trace simple statements in order"]),
(6, "Operators and Precedence", "Use arithmetic operators and understand the order in which Python calculates expressions.",
 "Operators tell Python what calculation to perform. Addition, subtraction, multiplication and division work like their maths equivalents. Python also has floor division `//`, remainder `%` and power `**`. When an expression contains several operators, Python follows precedence rules. Parentheses let you make the intended order clear.",
 ["`+`, `-`, `*` and `/` perform the familiar arithmetic operations.", "`//` divides and keeps the whole-number part; `%` gives the remainder.", "`**` raises a number to a power.", "Multiplication and division happen before addition and subtraction.", "Use parentheses to control or clarify the order."],
 "print(7 / 2)\nprint(7 // 2)\nprint(7 % 2)\nprint(2 ** 3)", "3.5\n3\n1\n8", "print(2 + 3 * 4)\nprint((2 + 3) * 4)", "14\n20",
 "Predict the result of `10 - 4 * 2` before running it. Use `%` to check whether 17 is odd or even, then calculate the average of 80, 90 and 70.",
 "Do not use `/` when you specifically need floor division. `7 / 2` is 3.5, while `7 // 2` is 3.",
 ["Use the main arithmetic operators", "Explain floor division and remainder", "Apply operator precedence", "Use parentheses to control calculations"]),
(7, "Getting Input and Changing Types", "Ask a user for information with input() and convert text into numbers.",
 "The `input()` function pauses the program and waits for the user to type something. It always gives your program a string, even when the user types digits. If you want to calculate with that answer, convert it with `int()` for a whole number or `float()` for a decimal number. Use `str()` when a number needs to become text.",
 ["`input(\"Question\")` displays a prompt and returns the user's text.", "Use `int(text)` to convert text such as `\"21\"` to the integer `21`.", "Use `float(text)` for decimal input such as `\"1.75\"`.", "Use `str(value)` to convert a number to text.", "A conversion fails if the text is not a valid number; error handling is covered later."],
 "name = input(\"What is your name? \")\nprint(\"Hello,\", name)", "If the user types Amina:\nHello, Amina", "age_text = input(\"How old are you? \")\nage = int(age_text)\nprint(\"Next year you will be\", age + 1)", "If the user types 19:\nNext year you will be 20",
 "Ask for a person's name and age. Convert the age to an integer and print how old the person will be next year.",
 "Do not add a number directly to the text returned by input(). Convert it first, or Python will raise a TypeError.",
 ["Use input()", "Explain why input() returns a string", "Convert text with int() and float()", "Convert values with str()"]),
(8, "Clean Code: Comments and Style", "Write code that is easy for another person to read and maintain.",
 "Clean code is code that communicates its purpose clearly. Python allows many ways to write a program, but readable code is easier to understand and fix. Use meaningful variable names, consistent spacing, sensible line lengths and comments when they explain why something is done. Python uses indentation to group blocks, so indentation must be consistent.",
 ["Use names such as `total_price` instead of unclear names such as `tp`.", "Put spaces around operators: `total = price * quantity`.", "Use four spaces for each indentation level.", "Use comments for useful context, not to repeat every obvious line.", "Keep one main instruction per line while learning."],
 "# Calculate the total cost of three notebooks\nprice_per_book = 12\nnumber_of_books = 3\ntotal_cost = price_per_book * number_of_books\nprint(total_cost)", "36", "# Convert a distance from kilometres to metres\ndistance_km = 2.5\ndistance_m = distance_km * 1000\nprint(distance_m)", "2500.0",
 "Rewrite a short program using clear variable names, consistent spaces and one helpful comment. Ask another person to read it and explain what it does.",
 "Do not add comments that simply repeat the code. A comment should explain a reason, assumption or important detail.",
 ["Choose meaningful variable names", "Use consistent spacing and indentation", "Write useful comments", "Explain why readability matters"]),
(9, "Defining and Calling Functions", "Create a reusable function with def and run it by calling its name.",
 "A function is a named group of instructions that performs one job. It helps you avoid copying the same code into many places. The keyword `def` begins a function definition. The indented lines below it are the function body. Defining a function does not run it; you must call it by writing its name followed by parentheses.",
 ["Start a function with `def`.", "Choose a clear function name, usually describing an action.", "Put a colon after the function header.", "Indent the function body consistently.", "Call the function with `function_name()`.", "A function can be called more than once."],
 "def greet():\n    print(\"Hello from a function!\")\n\ngreet()\ngreet()", "Hello from a function!\nHello from a function!", "def show_banner():\n    print(\"----------------\")\n    print(\"  PYTHON CLASS  \")\n    print(\"----------------\")\n\nshow_banner()", "A three-line banner is displayed.",
 "Write a function named `show_banner` that prints a line of stars. Call it three times. Then write a second function that prints your name.",
 "Writing `greet` without parentheses refers to the function; it does not call it. Use `greet()` to run it.",
 ["Explain why functions are useful", "Define a function with def", "Indent a function body", "Call a function more than once"]),
(10, "Parameters and Arguments", "Pass information into functions using parameters and arguments.",
 "A parameter is a name written inside a function definition. An argument is the actual value supplied when the function is called. Parameters let one function work with different information each time. You can pass arguments by position or by keyword. A parameter can also have a default value used when the caller leaves it out.",
 ["In `def greet(name):`, `name` is a parameter.", "In `greet(\"Amina\")`, `\"Amina\"` is an argument.", "Positional arguments are matched by their order.", "Keyword arguments use parameter names, such as `greet(name=\"Amina\")`.", "A default value makes an argument optional. Missing required arguments cause a TypeError."],
 "def greet(name):\n    print(\"Hello,\", name)\n\ngreet(\"Amina\")\ngreet(\"Omar\")", "Hello, Amina\nHello, Omar", "def welcome(name, message=\"Welcome!\"):\n    print(message, name)\n\nwelcome(\"Amina\")\nwelcome(name=\"Omar\", message=\"Good morning!\")", "Welcome! Amina\nGood morning! Omar",
 "Write `area(width, height)` to calculate a rectangle's area. Call it with positional arguments and keyword arguments. Give `height` a default value of 10.",
 "Do not confuse parameters in the definition with arguments in the call. They are related, but they are not the same thing.",
 ["Distinguish parameters from arguments", "Pass positional arguments", "Pass keyword arguments", "Use default parameter values"]),
(11, "Return Values: Functions That Give Back Results", "Return results from functions and understand the difference between print() and return.",
 "`print()` shows information to a person. `return` sends a value back to the part of the program that called the function. A returned value can be stored, compared or used in another calculation. If a function reaches its end without a return statement, Python returns the special value `None`.",
 ["Use `return expression` to send a result back.", "Store a result: `answer = add(3, 4)`.", "Use a returned result directly in another expression.", "A function can return more than one value; Python groups them in a tuple.", "A function with no return statement returns `None`."],
 "def add(a, b):\n    return a + b\n\nresult = add(3, 4)\nprint(result)", "7", "def square(number):\n    return number * number\n\nprint(square(4) + square(3))", "25",
 "Write `square(number)` so it returns the square of a number. Use it in `print(square(4) + square(3))`. Then write a function that prints a message but returns nothing, and inspect its result.",
 "Do not replace `return` with `print()` when another part of your program needs to use the calculated value.",
 ["Explain print() versus return", "Return a calculated value", "Use a returned value in another expression", "Recognise None"]),
(12, "Scope and Flow of Execution", "Trace the order of execution and understand local and global variables.",
 "Python normally reads a program from top to bottom. When it reaches a function call, it runs the function body and then returns to the next instruction after the call. Scope means the part of a program where a variable name can be used. A variable created inside a function is local to that function. A variable created outside functions is global.",
 ["A function body runs when the function is called, not when it is defined.", "A local variable belongs to the function where it is created.", "A global variable is created outside functions.", "Assigning to a name inside a function normally creates a local variable.", "Function composition means using one function's result as another function's input."],
 "count = 10\n\ndef show_count():\n    count = 5\n    print(\"inside:\", count)\n\nshow_count()\nprint(\"outside:\", count)", "inside: 5\noutside: 10", "def double(number):\n    return number * 2\n\ndef add_one(number):\n    return number + 1\n\nprint(add_one(double(5)))", "11",
 "Create a global variable named `price` and a function with a local variable that has the same name. Print both values. Then compose `triple()` and `add_one()`.",
 "Do not assume a local assignment changes a global variable with the same name. The two names refer to different variables in this example.",
 ["Trace a function call", "Define local and global scope", "Explain why local names do not automatically change global values", "Use function composition"]),
(13, "Boolean Values and Operators", "Compare values and combine conditions using and, or and not.",
 "A Boolean value is either `True` or `False`. Comparison operators produce Boolean results. For example, `5 > 3` is True. Logical operators combine or reverse conditions: `and` requires both sides to be True, `or` needs at least one side to be True, and `not` flips a Boolean value.",
 ["Use `==` for equality and `!=` for inequality.", "Use `>`, `<`, `>=` and `<=` to compare sizes or limits.", "`and` is True only when both conditions are True.", "`or` is True when at least one condition is True.", "`not` reverses True and False. Do not confuse `=` with `==`."],
 "age = 20\nhas_id = True\nprint(age >= 18 and has_id)\nprint(age < 18 or has_id)\nprint(not has_id)", "True\nTrue\nFalse", "number = 17\nprint(number > 0 and number < 10)\nprint(number % 2 == 1)", "False\nTrue",
 "Write a condition that is True only when a number is between 1 and 10. Use `%` to test whether a favourite number is even.",
 "Do not write `age = 18` inside a condition when you mean to compare. Use `age == 18` for equality.",
 ["Use comparison operators", "Explain and, or and not", "Predict Boolean results", "Distinguish assignment from comparison"]),
(14, "The if Statement", "Run a block of code only when a condition is True.",
 "An `if` statement lets a program make a decision. Python checks the condition after `if`. If the result is True, it runs the indented block. If the result is False, it skips that block and continues with the next instruction. The colon starts the block, and indentation shows which lines belong to it.",
 ["Write `if condition:` followed by an indented block.", "The condition must produce a truth value.", "Use four spaces for the indented block.", "When indentation returns to the previous level, the block has ended.", "Lines outside the block run regardless of the condition."],
 "temperature = 35\nif temperature > 30:\n    print(\"It is hot today.\")\nprint(\"Have a nice day.\")", "It is hot today.\nHave a nice day.", "quantity = 12\nif quantity > 10:\n    print(\"Large order\")", "Large order",
 "Create a variable called `number`. Print `Positive` only when the number is greater than zero. Test the program with a positive number and with zero.",
 "Do not forget the colon or the indentation. Incorrect indentation can cause an IndentationError or change which lines belong to the block.",
 ["Write a simple if statement", "Understand the True condition", "Indent the if block", "Identify code outside the block"]),
(15, "The if-else Statement", "Choose between two paths with if and else.",
 "An `if` statement handles the True case. Add `else` when you also need instructions for the False case. Python runs one of the two blocks: the first when the condition is True, or the second when it is False. This is useful for decisions such as pass or fail, even or odd, and adult or minor.",
 ["Write the `if` block first and the `else` block after it.", "Both block headers end with a colon.", "Indent the instructions inside each block.", "Exactly one of the two branches runs.", "Use `% 2` to test whether a number is even or odd."],
 "marks = 45\nif marks >= 50:\n    print(\"Pass\")\nelse:\n    print(\"Fail\")", "Fail", "age = 20\nif age >= 18:\n    print(\"Adult\")\nelse:\n    print(\"Minor\")", "Adult",
 "Ask for a whole number and print `Even` if its remainder after division by 2 is zero; otherwise print `Odd`. Then write an adult/minor check using an age variable.",
 "Do not write a second independent `if` when the two outcomes must be alternatives. Use `else` for the opposite case.",
 ["Explain the purpose of else", "Write a two-way decision", "Use comparison and remainder operators in conditions", "Test both branches"]),
(16, "Multiple Choices: if-elif-else", "Handle three or more possible outcomes in one decision structure.",
 "Sometimes a program needs more than two choices. Use `if`, one or more `elif` branches, and an optional `else`. Python checks the conditions from top to bottom and runs the first branch whose condition is True. It skips the remaining branches. Put the most specific or highest-priority conditions in the right order.",
 ["`if` starts the decision.", "`elif` means 'otherwise, if' and adds another condition.", "`else` handles every case not matched earlier.", "Only the first matching branch runs.", "The order of conditions matters. A broad condition placed too early can hide a more specific one."],
 "score = 82\nif score >= 90:\n    print(\"Grade A\")\nelif score >= 75:\n    print(\"Grade B\")\nelif score >= 50:\n    print(\"Grade C\")\nelse:\n    print(\"Needs more practice\")", "Grade B", "hour = 14\nif hour < 12:\n    period = \"morning\"\nelif hour < 18:\n    period = \"afternoon\"\nelse:\n    period = \"evening\"\nprint(period)", "afternoon",
 "Write a grading program with at least four score ranges. Test a value in every range and check that only one message is printed.",
 "Do not put `score >= 50` before `score >= 90`; a score of 95 would match the first condition and never reach the A grade branch.",
 ["Use elif for additional choices", "Explain first-match behaviour", "Order conditions correctly", "Use else as a final fallback"]),
(17, "The while Loop", "Repeat instructions while a condition remains True.",
 "A `while` loop repeats a block as long as its condition is True. It is useful when you do not know in advance how many repetitions are needed. The loop needs a condition and usually a change to a variable inside the loop. That change should eventually make the condition False so the loop can stop.",
 ["Write `while condition:` followed by an indented block.", "Check that the loop condition can become False.", "Update the counter or state inside the loop.", "A loop that never reaches a stopping condition is an infinite loop.", "Press Ctrl+C in a terminal to interrupt a program that is stuck in a loop."],
 "count = 1\nwhile count <= 3:\n    print(count)\n    count = count + 1", "1\n2\n3", "password = \"\"\nwhile password != \"python123\":\n    password = input(\"Enter the practice password: \")\nprint(\"Access granted\")", "The loop continues until the user enters python123.",
 "Use a while loop to print the numbers from 1 to 10. Then change the program so it counts down from 5 to 1.",
 "Do not forget to update the variable used in the condition. If `count` never changes, the loop may run forever.",
 ["Explain when while is useful", "Write a while loop", "Update a loop variable", "Recognise an infinite loop"]),
(18, "The for Loop and range()", "Repeat code for each item or for a chosen sequence of numbers.",
 "A `for` loop takes items from a sequence one at a time and runs the indented block for each item. Use it when you want to visit every item in a collection or repeat a known number of times. The `range()` function creates a sequence of integers. Its stop value is not included.",
 ["Use `for item in sequence:` to visit each item.", "`range(5)` produces 0, 1, 2, 3 and 4.", "`range(start, stop)` begins at start and stops before stop.", "`range(start, stop, step)` changes the value by step each time.", "Use `for` when the sequence or number of repetitions is known."],
 "for number in range(5):\n    print(number)", "0\n1\n2\n3\n4", "for number in range(2, 10, 3):\n    print(number)", "2\n5\n8",
 "Use a for loop to print the numbers 1 through 10. Then use `range()` with a step of 2 to print the even numbers from 2 to 10.",
 "Remember that the stop value is excluded. `range(1, 5)` ends at 4, not 5.",
 ["Write a for loop", "Loop through a sequence", "Use range() with start and stop", "Use a step value"]),
(19, "break and continue", "Stop a loop early or skip the current repetition.",
 "Loops normally continue until their condition ends or all items have been visited. `break` exits the nearest loop immediately. `continue` skips the rest of the current repetition and moves to the next one. These statements are useful when a special value is found or when one item should be ignored.",
 ["Use `break` when the loop should stop immediately.", "Use `continue` when the current item should be skipped.", "Both statements affect the nearest enclosing loop.", "Code after the loop runs when the loop finishes or is exited.", "Use these statements only when they make the loop logic clearer."],
 "for number in range(1, 6):\n    if number == 4:\n        break\n    print(number)", "1\n2\n3", "for number in range(1, 6):\n    if number == 3:\n        continue\n    print(number)", "1\n2\n4\n5",
 "Loop through the numbers 1 to 10. Use `continue` to skip 5 and `break` when the loop reaches 8. Observe the difference.",
 "Do not confuse the two: `break` ends the loop, while `continue` only skips the current repetition.",
 ["Explain break", "Explain continue", "Predict which loop iterations run", "Choose the right loop-control statement"]),
(20, "Recursion: Functions That Call Themselves", "Understand recursive functions, their base case and their smaller repeated step.",
 "Recursion happens when a function calls itself to solve a smaller version of the same problem. A recursive function needs a base case: a condition that stops the calls. It also needs a recursive step that moves the problem closer to that base case. Without a base case, the calls continue until Python raises a recursion error.",
 ["The base case is the stopping condition.", "The recursive case calls the same function with a smaller or simpler input.", "Each call has its own local variables and execution state.", "Trace a small input by hand to see the order of calls.", "Recursion is useful for naturally nested or repeated problems, but a loop can be simpler for basic counting."],
 "def countdown(number):\n    if number == 0:\n        print(\"Done\")\n    else:\n        print(number)\n        countdown(number - 1)\n\ncountdown(3)", "3\n2\n1\nDone", "def factorial(number):\n    if number <= 1:\n        return 1\n    return number * factorial(number - 1)\n\nprint(factorial(4))", "24",
 "Write a recursive countdown function from 5 to 1 with a base case that prints `Finished`. Explain which line moves the function toward its base case.",
 "Do not write a recursive function without a base case. Every call must move toward a condition that stops recursion.",
 ["Define recursion", "Identify a base case", "Identify the recursive step", "Trace a small recursive example"]),
(21, "String Basics and Slices", "Read individual characters and extract parts of a string with indexes and slices.",
 "A string is a sequence of characters. Each character has an index, and Python starts counting at zero. For the word `Python`, P is at index 0 and n is at index 5. Negative indexes count from the end: -1 means the last character. A slice selects a range of characters using `[start:stop]`; the stop position is not included.",
 ["Use `text[0]` to get the first character.", "Use `text[-1]` to get the last character.", "Use `text[1:4]` to select indexes 1, 2 and 3.", "Leave start or stop empty to use the beginning or end.", "Use `len(text)` to count characters."],
 "word = \"Python\"\nprint(word[0])\nprint(word[-1])\nprint(word[0:3])\nprint(len(word))", "P\nn\nPyt\n6", "word = \"Programming\"\nprint(word[2:])\nprint(word[:4])\nprint(word[-3:])", "ogramming\nProg\ning",
 "Store your name in a variable. Print its first character, last character, first three characters and total length.",
 "Do not expect the stop index in a slice to be included. `word[0:3]` selects indexes 0, 1 and 2.",
 ["Explain string indexes", "Use positive and negative indexes", "Create slices", "Use len()"]),
(22, "Strings Are Immutable", "Understand why strings cannot be changed in place and how to create a new string.",
 "Strings are immutable, which means their characters cannot be replaced in place after the string is created. A method such as `upper()` returns a new string instead of changing the original. You can build a replacement string by joining pieces together or by using a slice.",
 ["A string cannot be changed with item assignment such as `text[0] = \"H\"`.", "Methods such as `upper()` return a new string.", "The original variable still refers to the original string unless you assign the new result back to it.", "Use concatenation and slices to build a replacement string."],
 "text = \"hello\"\nupper_text = text.upper()\nprint(text)\nprint(upper_text)", "hello\nHELLO", "name = \"ravi\"\nname = \"R\" + name[1:]\nprint(name)", "Ravi",
 "Create a string and store its uppercase version in a second variable. Then rebuild `ravi` as `Ravi` using a slice.",
 "Do not try to assign a character directly inside a string. That causes a TypeError because strings are immutable.",
 ["Define immutable", "Explain why string item assignment fails", "Use string methods without changing the original", "Build a new string with slicing"]),
(23, "String Methods and the string Module", "Clean, search, split and join text using string methods and the string module.",
 "Python strings have useful methods for everyday text work. `strip()` removes spaces at the beginning and end. `lower()` and `upper()` change letter case. `replace()` substitutes text. `split()` breaks a string into a list, while `join()` combines a list of strings with a separator. The `string` module also provides ready-made character groups.",
 ["`strip()` removes surrounding whitespace.", "`lower()` and `upper()` return lowercase and uppercase versions.", "`replace(old, new)` substitutes matching text.", "`split(separator)` breaks text into a list.", "`separator.join(items)` joins strings together.", "`find(text)` returns the index of the first match, or -1 if it is not found.", "Use `import string` to access `string.ascii_lowercase` and `string.digits`."],
 "text = \"  Python Is Fun  \"\nprint(text.strip())\nprint(text.strip().lower())\nprint(\"a,b,c\".split(\",\"))", "Python Is Fun\npython is fun\n['a', 'b', 'c']", "words = [\"learn\", \"python\"]\nprint(\"-\".join(words))\nprint(\"ABC\".find(\"B\"))", "learn-python\n1",
 "Ask for a short sentence. Remove extra spaces, convert it to lowercase, replace one word and split it into words. Print the final list.",
 "Remember that `join()` is called on the separator string, not on the list. Use `\"-\".join(words)`.",
 ["Use common string methods", "Split and join text", "Search within a string", "Import the string module"]),
(24, "Arrays with the array Module", "Create and use arrays that store values of one type.",
 "An array stores several values of one data type. Python lists are more flexible and can hold different types, while the standard `array` module is designed for compact sequences of values with a consistent type. You must import the module before creating an array. The type code tells Python what kind of values the array stores.",
 ["Import the module with `import array`.", "Create an integer array with `array.array('i', [10, 20, 30])`.", "The type code `'i'` represents signed integers.", "Access items using indexes, starting at zero.", "Use `append()` to add another value of the same type.", "An array does not accept a value of an incompatible type."],
 "import array\nnums = array.array('i', [10, 20, 30])\nprint(nums[1])\nnums.append(40)\nprint(nums)", "20\narray('i', [10, 20, 30, 40])", "import array\nmeasurements = array.array('d', [1.2, 2.5, 3.1])\nprint(len(measurements))", "3",
 "Create an integer array with five values. Print the last value, append one more integer and print the updated array. Try adding text and read the error.",
 "Do not assume an array can mix strings and numbers like a list can. An array uses one declared type code.",
 ["Explain a typed array", "Import the array module", "Create and index an array", "Append a compatible value"]),
(25, "Lists: Basics, Methods, and Loops", "Create lists, access items, change contents and loop through them.",
 "A list stores several items in a specific order. Lists use square brackets and can contain values of different types. Each item has an index starting at zero. Lists are mutable, so you can add, remove or replace items after creating them. A `for` loop is a common way to visit every item.",
 ["Create a list with square brackets, such as `fruits = [\"apple\", \"mango\"]`.", "Use indexes and slices to read part of a list.", "`append(x)` adds to the end; `insert(i, x)` adds at a position.", "`remove(x)` removes the first matching value; `pop()` removes and returns the last item.", "Use `len(list)` to count items and a for loop to visit them.", "Avoid removing items from a list while looping over that same list."],
 "fruits = [\"apple\", \"mango\", \"banana\"]\nprint(fruits[0])\nfruits.append(\"grape\")\nfruits.insert(1, \"kiwi\")\nprint(fruits)", "apple\n['apple', 'kiwi', 'mango', 'banana', 'grape']", "scores = [80, 90, 75]\nfor score in scores:\n    print(score)", "80\n90\n75",
 "Create a list of five favourite movies. Print the third movie, add a sixth, print the list length and loop through the list to display every movie.",
 "Remember that the first item is at index 0, so the third item is at index 2.",
 ["Create and access lists", "Use indexes and slices", "Add and remove items with methods", "Loop through a list"]),
(26, "Aliasing, Cloning, and List Comprehensions", "Understand shared list references, make independent copies and build lists with comprehensions.",
 "When you assign one list variable to another, Python does not automatically make a copy. Both names refer to the same list; this is called aliasing. A change through either name is visible through the other. To make an independent shallow copy, use a slice such as `items[:]` or the `copy()` method. A list comprehension builds a new list from an existing sequence.",
 ["`second = first` creates another reference to the same list.", "`first[:]` and `first.copy()` create a separate shallow copy.", "Changes to a copied list do not change the original list's top-level items.", "A list comprehension follows the pattern `[expression for item in sequence]`.", "You can add a condition to filter items: `[n for n in numbers if n > 0]`."],
 "a = [1, 2, 3]\nb = a\nb.append(4)\nprint(a)", "[1, 2, 3, 4]", "numbers = [1, 2, 3, 4, 5]\nsquares = [n * n for n in numbers]\nevens = [n for n in numbers if n % 2 == 0]\nprint(squares)\nprint(evens)", "[1, 4, 9, 16, 25]\n[2, 4]",
 "Create a list `x = [5, 6]`, assign `y = x`, change y and print x. Then make `z = x[:]`, change z and compare the two lists. Create a list of cubes with a comprehension.",
 "Do not use `copy = original` when you need an independent list. That only creates an alias.",
 ["Explain aliasing", "Create an independent list copy", "Use list comprehensions", "Filter values in a comprehension"]),
(27, "Tuples: Fixed Groups of Values", "Create tuples, unpack values and understand tuple immutability.",
 "A tuple is an ordered collection like a list, but it cannot be changed after it is created. Tuples usually use round brackets. They are useful when a group of values should stay together as one fixed record. Tuple unpacking assigns each item to its own variable. A function that returns several comma-separated values returns them together as a tuple.",
 ["Create a tuple: `point = (4, 9)`.", "Read tuple items by index, just like a list.", "Unpack a tuple with `x, y = point`.", "Tuples are immutable: you cannot assign to `point[0]`.", "A function can return multiple values with `return minimum, maximum`.", "Use `tuple()` to create a tuple from an iterable."],
 "point = (4, 9)\nx, y = point\nprint(x, y)\nprint(point[0])", "4 9\n4", "def min_max(numbers):\n    return min(numbers), max(numbers)\n\nlow, high = min_max([3, 8, 1, 6])\nprint(low, high)", "1 8",
 "Create a tuple containing your name and age, then unpack it into two variables. Write a function that returns the sum and average of a list of numbers.",
 "Do not try to change a tuple item after creation. If the values must change, use a list instead.",
 ["Create and read tuples", "Unpack tuple values", "Explain tuple immutability", "Return multiple values from a function"]),
(28, "Dictionaries: Values by Key", "Store information as key-value pairs and safely read or update dictionary values.",
 "A dictionary stores information as key-value pairs. Each key is used to find its value, much like looking up a word in a dictionary. Dictionaries use curly brackets. Keys are unique. You can add a new pair by assigning a value to a new key, update an existing key, and use `get()` when a key might be missing.",
 ["Create a dictionary with `{\"name\": \"Amina\", \"age\": 19}`.", "Read a value with `student[\"name\"]`.", "Add or update a value with `student[\"city\"] = \"Dushanbe\"`.", "Use `get(key, default)` to avoid a KeyError for a missing key.", "Use `items()` to loop over keys and values together.", "A dictionary comprehension builds a dictionary from an expression and a loop."],
 "student = {\"name\": \"Amina\", \"age\": 19}\nprint(student[\"name\"])\nstudent[\"city\"] = \"Dushanbe\"\nprint(student.get(\"phone\", \"not given\"))", "Amina\nnot given", "scores = {\"Math\": 90, \"Python\": 95}\nfor subject, score in scores.items():\n    print(subject, \"->\", score)", "Math -> 90\nPython -> 95",
 "Create a dictionary about yourself with name, age and city. Update the age, add a hobby, and loop through every key and value.",
 "Do not assume a missing key can always be read with square brackets. Use `get()` when the key may not exist.",
 ["Create dictionaries", "Read and update values by key", "Use get() and items()", "Build a dictionary comprehension"]),
(29, "Reading and Writing Text Files", "Open text files, write and read content, and close files safely.",
 "A file lets a program keep information after it finishes running. Python's `open()` function opens a file. The mode tells Python what you want to do: `r` reads, `w` writes and replaces existing content, and `a` adds content to the end. The `with` statement is recommended because it closes the file automatically when the block finishes.",
 ["Use `open(filename, mode)` to open a file.", "`r` reads an existing file; `w` creates or replaces a file; `a` appends to the end.", "Use `with open(...) as file:` to close the file automatically.", "Use `write()` to save text. Add `\\n` when you want a new line.", "Loop over a file to read it line by line.", "Use `strip()` to remove surrounding whitespace and newline characters."],
 "with open(\"notes.txt\", \"w\") as file:\n    file.write(\"First line\\n\")\n    file.write(\"Second line\\n\")\n\nwith open(\"notes.txt\", \"r\") as file:\n    for line in file:\n        print(line.strip())", "First line\nSecond line", "with open(\"notes.txt\", \"a\") as file:\n    file.write(\"Added later\\n\")", "The new line is added to the end of notes.txt.",
 "Write three favourite songs to `songs.txt`, one per line. Read the file and print each song. Then append one more song and read the file again.",
 "Be careful with write mode `w`: it replaces the file's previous content. Use append mode `a` when you want to add to an existing file.",
 ["Explain read, write and append modes", "Write text to a file", "Read a file line by line", "Use with to close files safely"]),
(30, "Command-Line Arguments", "Pass information to a program when it starts and read it with sys.argv.",
 "A command-line argument is information typed after the program name when you start a script in a terminal. Python makes these values available through `sys.argv`, a list from the `sys` module. The item at index 0 is the script name. The first value supplied by the user is at index 1.",
 ["Import the module with `import sys`.", "`sys.argv` contains the script name and the arguments typed after it.", "`sys.argv[0]` is the script name.", "`sys.argv[1]` is the first user-supplied argument.", "Check `len(sys.argv)` before reading an argument that might be missing."],
 "# Run: python greet.py Amina\nimport sys\nname = sys.argv[1]\nprint(\"Hello,\", name)", "Hello, Amina", "import sys\nif len(sys.argv) < 2:\n    print(\"Please give your name.\")\nelse:\n    print(\"Hello,\", sys.argv[1])", "Without an argument: Please give your name.\nWith Amina: Hello, Amina",
 "Save a greeting program as `greet.py`. Run it with your name, then run it without a name. Add a check that displays a helpful message when the argument is missing.",
 "Do not read `sys.argv[1]` before checking that the list contains at least two items. Otherwise, a missing argument can cause an IndexError.",
 ["Explain command-line arguments", "Import sys", "Read sys.argv indexes", "Check for missing arguments"]),
(31, "Errors and Exceptions", "Recognise common Python errors and handle expected problems with try and except.",
 "An error message helps explain why a program could not continue. Common errors include NameError for an unknown name, TypeError for an operation used with the wrong type, ValueError when a value has the right general type but an invalid form, and ZeroDivisionError when dividing by zero. An exception can be handled with `try` and `except` so the program can respond in a controlled way.",
 ["Put code that may fail inside a `try` block.", "Use `except SomeError:` to handle a specific expected error.", "Use `except SomeError as error:` when you need to inspect the error message.", "A `finally` block runs whether or not an exception occurred.", "Catch only errors you expect; a bare `except` can hide programming mistakes."],
 "try:\n    number = int(\"abc\")\nexcept ValueError:\n    print(\"That is not a valid number.\")", "That is not a valid number.", "try:\n    result = 10 / 0\nexcept ZeroDivisionError as error:\n    print(\"Error:\", error)\nfinally:\n    print(\"Finished\")", "Error: division by zero\nFinished",
 "Ask the user for a number and convert it to int inside a try block. Print a helpful message if the conversion fails. Then write a division example that handles division by zero.",
 "Do not catch every possible error without a reason. Handle the specific exception you expect so other problems remain visible.",
 ["Recognise common exception types", "Use try and except", "Handle a specific exception", "Explain finally"]),
(32, "Modules and Packages", "Import reusable code from Python modules and understand how packages are installed.",
 "A module is a Python file containing reusable code. The `import` statement makes that code available in your program. Python includes a standard library with modules for mathematics, dates, calendars, files and more. A package is a collection of modules that can be installed separately. The `pip` tool installs third-party packages from the terminal.",
 ["Use `import math` and call a function as `math.sqrt(16)`.", "Use `from math import factorial` to import one named item.", "The `datetime` module works with dates and times.", "The `calendar` module provides calendar-related functions.", "The `time` and `os` modules provide timing and operating-system utilities.", "Use the pip tool from the terminal to manage third-party packages. Follow the official installation instructions for each package.", "Run package-management commands in the terminal, not inside the Python shell."],
 "import math\nprint(math.sqrt(16))\nprint(math.pi)\nprint(math.ceil(2.1))", "4.0\n3.141592653589793\n3", "from math import factorial\nprint(factorial(5))", "120",
 "Use `math.sqrt()` to calculate the square root of 49. Use `calendar.isleap()` to test 2100. Then write a short program that imports math and calculates the area of a circle with radius 3.",
 "Do not confuse a module included with Python and a third-party package. Package-management commands belong in the terminal, not inside the Python shell.",
 ["Define a module and a package", "Import a complete module", "Import one named function", "Explain what pip does"])
]


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

def main():
    source_quizzes = load(QUESTIONS_SOURCE)
    if len(LESSONS) != 32 or len(source_quizzes) != 32:
        raise SystemExit(f"Expected 32 authored lessons and 32 source quizzes; got {len(LESSONS)} and {len(source_quizzes)}")
    MODULES_DIR.mkdir(parents=True, exist_ok=True)
    COURSE_FILE.write_text(json.dumps(COURSE, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    manifest_modules = []
    for module_index, (module_title, module_description) in enumerate(MODULES, start=1):
        module_dir = MODULES_DIR / f"module-{module_index:02d}"
        for sub in ("lessons", "questions", "examples"):
            (module_dir / sub).mkdir(parents=True, exist_ok=True)
        lesson_specs = []
        module_lessons = LESSONS[(module_index-1)*4:module_index*4]
        for lesson_index, item in enumerate(module_lessons, start=1):
            (global_no, title, description, concept, details, code, output, code2, output2, practice, mistake, objectives) = item
            slug = f"{global_no:02d}-" + re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
            language = "python"
            markdown = f"""# {title}

## What you will learn

""" + "".join(f"- {goal}\n" for goal in objectives) + f"""
## Lesson notes

### Start with the idea

{concept}

### Important points

""" + "".join(f"- {detail}\n" for detail in details) + f"""

### Example 1: Follow the code

```python
{code}
```

Expected output:

```text
{output}
```

Read the example from top to bottom. Notice which values are created, what each instruction does, and how the output follows from the code.

### Example 2: Try a small variation

```python
{code2}
```

Expected result:

```text
{output2}
```

### A common beginner mistake

{mistake}

## Practice task

{practice}

Before checking your work, predict what the program will display. Run it, compare the result, and change one value to see what happens.

## Summary

""" + "".join(f"- {point}\n" for point in objectives[:3]) + f"- Practise by changing the example and explaining the result in your own words.\n"
            metadata = {
                "lesson_number": global_no, "slug": slug, "title": title,
                "description": description, "duration_minutes": 30,
                "free_preview_candidate": True,
                "learning_objectives": objectives, "practice_questions_target": 5,
                "code_language": language, "code_example": code,
                "exercise": {"type": "written", "title": f"Practice: {title}", "instructions": practice,
                             "expected_answer": "A working Python 3 program that completes the task and produces the expected result. The learner should be able to explain the main lines."}
            }
            quiz = source_quizzes[str(global_no)]
            if len(quiz.get("questions", [])) != 5:
                raise SystemExit(f"Lesson {global_no} must have five source questions")
            examples = {"lesson_slug": slug, "examples": [
                {"title": "Example 1: Core concept", "explanation": f"This short example demonstrates the main idea in {title.lower()}. Run it and compare the output with the explanation in the lesson.", "code": code, "language": language, "expected_output": output},
                {"title": "Example 2: A small variation", "explanation": f"This second example applies the same topic in a slightly different situation. Change one value and run it again.", "code": code2, "language": language, "expected_output": output2}
            ]}
            (module_dir / "lessons" / f"{lesson_index:02d}.md").write_text(markdown, encoding="utf-8")
            (module_dir / "lessons" / f"{lesson_index:02d}.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
            (module_dir / "questions" / f"lesson-{lesson_index:02d}.json").write_text(json.dumps({"lesson_slug": slug, "questions": quiz["questions"]}, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
            (module_dir / "examples" / f"lesson-{lesson_index:02d}.json").write_text(json.dumps(examples, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
            lesson_specs.append({"lesson_number": lesson_index, "slug": slug, "title": title, "description": description,
                                 "duration_minutes": 30, "content_file": f"lessons/{lesson_index:02d}.md",
                                 "metadata_file": f"lessons/{lesson_index:02d}.json",
                                 "questions_file": f"questions/lesson-{lesson_index:02d}.json",
                                 "examples_file": f"examples/lesson-{lesson_index:02d}.json"})
        module_json = {"module_number": module_index, "title": module_title, "description": module_description,
                       "learning_outcomes": [module_description, "Complete the lesson practice tasks using Python 3.", "Check your understanding with lesson-specific questions."],
                       "assessment": {"type": "module_quiz", "question_count": 20, "pass_mark_percent": 70},
                       "lessons": lesson_specs}
        (module_dir / "module.json").write_text(json.dumps(module_json, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
        manifest_lessons = []
        for spec in lesson_specs:
            base = module_dir
            meta = load(base / spec["metadata_file"])
            content = (base / spec["content_file"]).read_text(encoding="utf-8")
            questions = load(base / spec["questions_file"])["questions"]
            examples = load(base / spec["examples_file"])["examples"]
            exercise = meta["exercise"]
            if len(questions) != 5 or len(examples) != 2 or len({x["code"] for x in examples}) != 2:
                raise SystemExit(f"Invalid questions or examples for {meta['title']}")
            if content.count("```") % 2:
                raise SystemExit(f"Unbalanced code fences in {meta['title']}")
            manifest_lessons.append({"title": meta["title"], "description": meta["description"],
                "content_markdown": content, "code_example": meta["code_example"], "code_language": "python",
                "exercise": "--- QUESTION ---\n"+exercise["instructions"]+"\n\n--- SOLUTION ---\n"+exercise["expected_answer"],
                "practical_examples": examples, "practice_questions": questions,
                "duration_minutes": meta["duration_minutes"]})
        manifest_modules.append({"title": module_title, "description": module_description,
                                 "sort_order": module_index, "lessons": manifest_lessons})
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps({"course": COURSE, "modules": manifest_modules}, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(f"Built {OUTPUT.relative_to(ROOT)}: 8 modules, 32 lessons, 160 questions, 64 practical examples.")

if __name__ == "__main__":
    main()

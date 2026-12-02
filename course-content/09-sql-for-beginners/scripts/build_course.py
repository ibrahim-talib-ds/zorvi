#!/usr/bin/env python3
"""Build a separate, beginner-friendly SQL course for ibrant."""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COURSE = {
 "title":"SQL for Beginners — Step by Step",
 "slug":"sql-for-beginners-step-by-step",
 "short_description":"Start with zero database experience and learn SQL through small steps, clear examples, practice tables, and guided exercises.",
 "long_description":"A student-friendly SQL course for absolute beginners. Learn what databases are, create tables, read and filter data, add and change records safely, combine tables, summarize information, and build a small student database. Every lesson uses plain English, one idea at a time, practical SQL, readable result tables, and exercises with worked answers.",
 "difficulty":"beginner","technologies":["SQL","Relational Databases"],"learning_path":"Data and Database Fundamentals","estimated_hours":24,"duration_weeks":6
}
MODULES = [
("Getting Started with Databases",[
("What Is Data?","Data is information we collect and use. A student's name, age, and course are examples of data.","SELECT 'Amina' AS student_name, 20 AS age;"),
("What Is a Database?","A database is an organized place to store information so it can be found, changed, and protected.","-- A database stores related information\n-- Example: students, courses, and registrations"),
("What Is SQL?","SQL means Structured Query Language. We use it to ask a relational database questions and to manage its data.","SELECT 'Hello, SQL!' AS message;"),
("Tables, Rows, and Columns","A table looks like a spreadsheet. Columns describe the kind of information; rows are individual records.","SELECT 1 AS student_id, 'Amina' AS first_name, 'Dushanbe' AS city;"),
("Your First Database Vocabulary","A record is one row, a field is one value, and a query is an instruction sent to the database.","SELECT 'row' AS record, 'column' AS field, 'query' AS instruction;")]),
("Setting Up a Practice Database",[
("Choose a SQL Database Tool","A database tool lets you connect to a database and run SQL. The SQL ideas in this course work across common relational systems, with small syntax differences.","SELECT CURRENT_DATE AS today;"),
("Create Your First Table","CREATE TABLE makes a new table. Each column needs a name and a data type.","CREATE TABLE students (student_id INTEGER, first_name VARCHAR(40), city VARCHAR(40));"),
("Choose Data Types","A data type tells the database what kind of value a column can store, such as whole numbers, text, dates, or true and false.","CREATE TABLE courses (course_id INTEGER, course_name VARCHAR(80), fee DECIMAL(8,2), start_date DATE, is_open BOOLEAN);"),
("Understand Primary Keys","A primary key gives each row a unique identity. It must be unique and cannot be NULL.","CREATE TABLE learners (learner_id INTEGER PRIMARY KEY, full_name VARCHAR(80));"),
("Understand Foreign Keys","A foreign key connects a row to a row in another table and helps prevent invalid relationships.","CREATE TABLE enrollments (enrollment_id INTEGER PRIMARY KEY, student_id INTEGER REFERENCES students(student_id));")]),
("Read Data with SELECT",[
("Your First SELECT Query","SELECT asks the database to return information. Start by choosing the columns you want to see.","SELECT first_name FROM students;"),
("Select More Than One Column","Separate column names with commas. Choose only the information needed for the task.","SELECT first_name, city FROM students;"),
("Read All Columns with *","The asterisk means all columns. It is useful while learning, but real reports should usually select only needed columns.","SELECT * FROM students;"),
("Use Column Aliases","AS gives a result column a temporary, readable label. It does not rename the stored column.","SELECT first_name AS student_name FROM students;"),
("Remove Duplicate Results","DISTINCT returns unique values or unique combinations of selected columns.","SELECT DISTINCT city FROM students ORDER BY city;")]),
("Find and Sort the Right Records",[
("Filter Rows with WHERE","WHERE keeps only rows that meet a condition. The condition is checked for every row.","SELECT first_name, age FROM students WHERE age >= 20;"),
("Compare Values","Use =, <>, >, <, >=, and <= to compare values. <> means not equal.","SELECT first_name, age FROM students WHERE age <> 20;"),
("Combine Conditions with AND and OR","AND requires every condition to be true. OR needs at least one condition to be true.","SELECT first_name, city, age FROM students WHERE city = 'Dushanbe' AND age >= 20;"),
("Search Text with LIKE","LIKE finds text patterns. % stands for any number of characters; _ stands for one character.","SELECT first_name FROM students WHERE first_name LIKE 'A%';"),
("Sort and Limit Results","ORDER BY sorts rows. LIMIT returns only a chosen number of rows in PostgreSQL and several other systems.","SELECT first_name, age FROM students ORDER BY age DESC LIMIT 3;")]),
("Add, Change, and Remove Data Safely",[
("Add One Row with INSERT","INSERT INTO adds a new record. Name the columns so the values are easy to match.","INSERT INTO students (student_id, first_name, city, age) VALUES (5, 'Laylo', 'Dushanbe', 21);"),
("Add Several Rows","A single INSERT can add multiple rows. Each set of values must follow the same column order.","INSERT INTO students (student_id, first_name, city, age) VALUES (6, 'Rustam', 'Khujand', 22), (7, 'Nodira', 'Bokhtar', 19);"),
("Change Records with UPDATE","UPDATE changes existing values. Always check the WHERE condition before running it.","UPDATE students SET city = 'Khujand' WHERE student_id = 2;"),
("Remove Records with DELETE","DELETE removes rows from a table. WHERE limits which rows are removed.","DELETE FROM students WHERE student_id = 7;"),
("NULL Means Missing Information","NULL means a value is missing or unknown. Use IS NULL and IS NOT NULL, not = NULL.","SELECT first_name FROM students WHERE email IS NULL;")]),
("Work with More Than One Table",[
("Why Do Tables Need Relationships?","Related facts belong in separate tables. A student can join several courses, and a course can have many students.","SELECT s.first_name, e.course_id FROM students AS s JOIN enrollments AS e ON e.student_id = s.student_id;"),
("INNER JOIN","INNER JOIN returns rows where the join condition matches in both tables.","SELECT s.first_name, e.course_id FROM students AS s INNER JOIN enrollments AS e ON e.student_id = s.student_id;"),
("LEFT JOIN","LEFT JOIN keeps every row from the left table, even when there is no matching row on the right.","SELECT s.first_name, e.course_id FROM students AS s LEFT JOIN enrollments AS e ON e.student_id = s.student_id;"),
("Use Table Aliases","A short alias makes queries easier to read, especially when several tables have similar column names.","SELECT s.first_name, c.course_name FROM students AS s JOIN enrollments AS e ON e.student_id = s.student_id JOIN courses AS c ON c.course_id = e.course_id;"),
("Avoid Ambiguous Column Names","When two tables contain a column with the same name, prefix it with the table name or alias.","SELECT students.student_id, students.first_name FROM students;")]),
("Summarize Information",[
("Count Rows with COUNT","COUNT(*) counts rows. COUNT(column) counts only rows where that column is not NULL.","SELECT COUNT(*) AS student_count FROM students;"),
("Add Values with SUM","SUM adds numeric values. It is often used to calculate total fees, quantities, or scores.","SELECT SUM(fee) AS total_fees FROM courses;"),
("Find Averages with AVG","AVG calculates the average of non-NULL numeric values.","SELECT AVG(age) AS average_age FROM students;"),
("Group Rows with GROUP BY","GROUP BY creates one result group for each distinct value. Aggregate functions calculate a result for each group.","SELECT city, COUNT(*) AS students_in_city FROM students GROUP BY city;"),
("Filter Groups with HAVING","WHERE filters rows before grouping. HAVING filters groups after GROUP BY.","SELECT city, COUNT(*) AS student_count FROM students GROUP BY city HAVING COUNT(*) >= 2;")]),
("Build a Small Student Database",[
("Plan the Student Database","Start by listing the information the system must store. Identify students, courses, and registrations as separate things.","-- Plan three tables: students, courses, enrollments"),
("Create the Students and Courses Tables","Create one table for student details and one for course details. Give each table a primary key.","CREATE TABLE courses (course_id INTEGER PRIMARY KEY, course_name VARCHAR(80) NOT NULL);"),
("Create the Enrollments Table","The enrollment table connects students and courses. Its foreign keys point to the two parent tables.","CREATE TABLE enrollments (student_id INTEGER REFERENCES students(student_id), course_id INTEGER REFERENCES courses(course_id), enrolled_on DATE, PRIMARY KEY (student_id, course_id));"),
("Write Useful Student Reports","Combine tables to answer a real question, such as which students are registered in each course.","SELECT s.first_name, c.course_name FROM students AS s JOIN enrollments AS e ON e.student_id = s.student_id JOIN courses AS c ON c.course_id = e.course_id ORDER BY c.course_name, s.first_name;"),
("Review and Improve Your Queries","Read a query carefully: check its tables, join conditions, filters, selected columns, and expected result.","SELECT city, COUNT(*) AS student_count FROM students GROUP BY city ORDER BY student_count DESC;")])
]
DATA = """| student_id | first_name | city | age | active |
|---:|---|---|---:|---|
| 1 | Amina | Dushanbe | 20 | TRUE |
| 2 | Yusuf | Khujand | 22 | TRUE |
| 3 | Madina | Dushanbe | 19 | TRUE |
| 4 | Farid | Bokhtar | 24 | FALSE |

| course_id | course_name | fee |
|---:|---|---:|
| 10 | Data Science | 1200.00 |
| 20 | Web Development | 950.00 |
| 30 | Database Systems | 800.00 |"""
SCHEMA = """\`\`\`sql
CREATE TABLE students (
  student_id INTEGER PRIMARY KEY,
  first_name VARCHAR(40) NOT NULL,
  city VARCHAR(40),
  age INTEGER,
  active BOOLEAN DEFAULT TRUE
);
CREATE TABLE courses (
  course_id INTEGER PRIMARY KEY,
  course_name VARCHAR(80) NOT NULL,
  fee DECIMAL(8,2) NOT NULL
);
CREATE TABLE enrollments (
  student_id INTEGER REFERENCES students(student_id),
  course_id INTEGER REFERENCES courses(course_id),
  enrolled_on DATE,
  PRIMARY KEY (student_id, course_id)
);
\`\`\`"""
def lesson_md(module,title,idea,sql):
 return f"""# {title}

## What you will learn

In this lesson, you will learn one new SQL idea, see how it works, and practise it with a small example.

## 1. Start with a simple explanation

{idea}

Think of SQL as a way to give clear instructions to a database. You do not need to memorize everything at once. Read the query, identify each part, and run it in a practice database.

## 2. Look at our practice data

We will use the same small example throughout the course. These are fictional teaching records.

{DATA}

## 3. See the SQL

\`\`\`sql
{sql}
\`\`\`

## 4. Read the query step by step

- First, find the SQL keyword that performs the action.
- Next, identify the table or columns being used.
- Then, look for any condition, relationship, or calculation.
- Finally, predict what the result should look like before running it.

## 5. Understand the result

For example, a simple list of students can look like this:

| first_name | city |
|---|---|
| Amina | Dushanbe |
| Yusuf | Khujand |
| Madina | Dushanbe |

The actual result depends on the query you run. Use the table to compare column names and values, not as a substitute for running the SQL.

## 6. Remember these points

- SQL keywords are often written in uppercase to make queries easier to read.
- Text values normally use single quotation marks.
- A semicolon marks the end of a SQL statement.
- Use clear column names and indentation.
- Practise with sample data before changing important records.

## 7. Guided practice

Try these tasks before reading the answers.

--- QUESTION ---

1. In your own words, explain the idea from this lesson.
2. Write a query that demonstrates **{title}**.
3. Change one column, value, or condition in your query.
4. Predict what the database should return.
5. Explain one mistake a beginner might make with this topic.

## Worked answers

--- SOLUTION ---

### Task 1

{idea}

### Task 2

\`\`\`sql
{sql}
\`\`\`

### Task 3

\`\`\`sql
SELECT first_name, city
FROM students
WHERE active = TRUE
ORDER BY first_name;
\`\`\`

### Task 4

The query returns the rows that match its selected columns and conditions. Run it and compare the actual result with your prediction.

### Task 5

A common beginner mistake is to forget which table or column is being used. Read the query from the selected columns to the source table and then to its condition.

## Key takeaways

You do not need to learn every SQL command in one day. Understand the idea, type the example yourself, change it slightly, and explain what changed.
"""
def main():
 (ROOT/"modules").mkdir(parents=True,exist_ok=True)
 modules=[]
 for mi,(mt,lessons) in enumerate(MODULES,1):
  base=ROOT/"modules"/f"module-{mi:02d}"
  for folder in ("lessons","questions","examples"):(base/folder).mkdir(parents=True,exist_ok=True)
  m={"title":mt,"description":f"Learn {mt.lower()} through short explanations, worked SQL examples, and guided practice.","sort_order":mi,"lessons":[]}
  for li,(title,idea,sql) in enumerate(lessons,1):
   slug=re.sub(r"[^a-z0-9]+","-",title.lower()).strip("-")
   md=lesson_md(mt,title,idea,sql)
   (base/"lessons"/f"{li:02d}-{slug}.md").write_text(md,encoding="utf-8")
   questions=[
    {"type":"multiple_choice","prompt":f"What is the main idea of {title}?","options":[idea,"It shuts down the database.","It changes the computer's operating system."],"answer":idea,"hint":"Think about the lesson explanation.","explanation":idea,"points":1},
    {"type":"multiple_choice","prompt":"Which keyword identifies the table used by a basic SELECT query?","options":["FROM","ORDER BY","AS"],"answer":"FROM","hint":"It follows the selected columns.","explanation":"FROM names the table that supplies the rows.","points":1},
    {"type":"multiple_choice","prompt":"What is a safe habit when learning SQL?","options":["Practise with sample data","Delete tables to test every query","Skip checking the result"],"answer":"Practise with sample data","hint":"Use data that can be recreated.","explanation":"Sample data lets you learn without risking important information.","points":1},
    {"type":"true_false","prompt":"SQL queries should be read and understood before they are run.","answer":True,"hint":"Understanding a query helps you predict its effect.","explanation":"Read the statement and check its target tables and conditions first.","points":1},
    {"type":"short_answer","prompt":f"Name one thing you learned about {title}.","answer":"A response that accurately explains the lesson's main idea.","hint":"Use one or two sentences in your own words.","explanation":"The goal is to explain the concept clearly, not simply memorize a keyword.","points":1}
   ]
   examples=[
    {"title":"Main example","explanation":"Run this example and identify the main SQL feature.","code":sql,"language":"sql","expected_output":"A result or database change that matches the statement."},
    {"title":"Inspect sample students","explanation":"Read a few columns from the practice table.","code":"SELECT student_id, first_name, city FROM students ORDER BY student_id;","language":"sql","expected_output":"The student identifiers, names, and cities."},
    {"title":"Practise with a condition","explanation":"Change the condition and compare the result.","code":"SELECT first_name, age FROM students WHERE age >= 20 ORDER BY age;","language":"sql","expected_output":"Students aged 20 or older, ordered by age."}
   ]
   (base/"questions"/f"lesson-{li:02d}.json").write_text(json.dumps(questions,ensure_ascii=False,indent=2)+"\n")
   (base/"examples"/f"lesson-{li:02d}.json").write_text(json.dumps(examples,ensure_ascii=False,indent=2)+"\n")
   m["lessons"].append({"title":title,"description":idea,"content_markdown":md,"code_example":sql,"code_language":"sql","exercise":f"Practise {title.lower()} with the sample student database. Write the query, run it, and explain the result.","practical_examples":examples,"practice_questions":questions,"duration_minutes":30,"sort_order":li})
  modules.append(m)
 manifest={"course":COURSE,"modules":modules}
 (ROOT/"build").mkdir(exist_ok=True)
 (ROOT/"build/course-import.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n")
 total=sum(len(m["lessons"]) for m in modules)
 print(f"Built {COURSE['title']}: {len(modules)} modules, {total} lessons, {total*5} questions, {total*3} examples.")
if __name__=="__main__":main()

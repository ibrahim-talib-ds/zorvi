#!/usr/bin/env python3
"""Generate original, beginner-first Markdown for the existing ibrant SQL course."""
import json,re,urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
API='https://ibrant-api.onrender.com/api/v1/courses/complete-sql-course'
DATA='''| student_id | first_name | last_name | city | age | active |
|---:|---|---|---|---:|---|
| 1 | Amina | Rahimova | Dushanbe | 20 | TRUE |
| 2 | Yusuf | Karimov | Khujand | 22 | TRUE |
| 3 | Madina | Saidova | Dushanbe | 19 | TRUE |
| 4 | Farid | Niyozov | Bokhtar | 24 | FALSE |

| course_id | course_name | fee |
|---:|---|---:|
| 10 | Data Science | 1200.00 |
| 20 | Web Development | 950.00 |
| 30 | Database Systems | 800.00 |'''
SCHEMA='''```sql
CREATE TABLE students (
  student_id INTEGER PRIMARY KEY,
  first_name VARCHAR(50) NOT NULL,
  last_name VARCHAR(50) NOT NULL,
  email VARCHAR(120) UNIQUE,
  city VARCHAR(60),
  age INTEGER,
  active BOOLEAN DEFAULT TRUE
);
CREATE TABLE courses (
  course_id INTEGER PRIMARY KEY,
  course_name VARCHAR(100) NOT NULL,
  fee DECIMAL(8,2) NOT NULL
);
CREATE TABLE enrollments (
  enrollment_id INTEGER PRIMARY KEY,
  student_id INTEGER NOT NULL REFERENCES students(student_id),
  course_id INTEGER NOT NULL REFERENCES courses(course_id),
  enrolled_on DATE NOT NULL,
  grade DECIMAL(5,2)
);
```'''
TOPICS={
'SELECT':("SELECT chooses which columns appear. FROM tells SQL which table to read. The asterisk (*) means all columns.","SELECT first_name, city\nFROM students;"),
'FROM':("FROM identifies the source table. A SELECT query reads rows; it does not change stored data.","SELECT *\nFROM students;"),
'WHERE':("WHERE keeps only rows that satisfy a condition. SQL checks the condition for each row.","SELECT first_name, age\nFROM students\nWHERE age >= 21;"),
'ORDER BY':("ORDER BY controls result order. ASC is ascending and DESC is descending. Without it, row order is not guaranteed.","SELECT first_name, age\nFROM students\nORDER BY age DESC, first_name ASC;"),
'DISTINCT':("DISTINCT removes duplicate result rows. With several columns, it compares the complete selected combination.","SELECT DISTINCT city\nFROM students\nORDER BY city;"),
'LIKE':("LIKE compares text patterns. % matches any number of characters; _ matches one character.","SELECT first_name FROM students WHERE first_name LIKE 'A%';"),
'AND':("AND is true only when every connected condition is true.","SELECT first_name, city, age FROM students WHERE city = 'Dushanbe' AND age >= 20;"),
'OR':("OR is true when at least one condition is true. Use parentheses when mixing AND and OR.","SELECT first_name, city FROM students WHERE city = 'Dushanbe' OR city = 'Khujand';"),
'NOT':("NOT reverses a condition and is useful when excluding a group of rows.","SELECT first_name, active FROM students WHERE NOT active;"),
'IN':("IN checks whether a value matches one item in a list. It can replace several OR comparisons.","SELECT first_name, city FROM students WHERE city IN ('Dushanbe', 'Khujand');"),
'BETWEEN':("BETWEEN checks an inclusive range: the lower and upper values are both included.","SELECT first_name, age FROM students WHERE age BETWEEN 19 AND 22;"),
'NULL':("NULL represents a missing or unknown value. It is not zero, an empty string, or the word NULL.","SELECT enrollment_id, grade FROM enrollments WHERE grade IS NULL;"),
'INSERT':("INSERT INTO adds new rows. Naming columns makes the statement easier to read and safer if table order changes.","INSERT INTO students (student_id, first_name, last_name, city, age) VALUES (5, 'Laylo', 'Usmonova', 'Dushanbe', 21);"),
'UPDATE':("UPDATE changes existing rows. WHERE chooses which rows to change; without WHERE every row can be changed.","UPDATE students SET city = 'Khujand' WHERE student_id = 2;"),
'DELETE':("DELETE removes rows but leaves the table. WHERE limits which rows are removed.","DELETE FROM students WHERE student_id = 5;"),
'CREATE TABLE':("CREATE TABLE defines a new table. Each column needs a name and data type; constraints protect the data.",SCHEMA),
'ALTER TABLE':("ALTER TABLE changes a table structure, such as adding a column. Exact options can differ between database products.","ALTER TABLE students ADD COLUMN phone VARCHAR(25);"),
'DROP TABLE':("DROP TABLE removes a table definition and its data. This is different from DELETE, which removes rows only.","-- Destructive: use only in a disposable practice database\nDROP TABLE old_students;"),
'JOIN':("JOIN combines related rows from tables. ON describes how their keys match.","SELECT s.first_name, c.course_name, e.enrolled_on\nFROM students AS s\nINNER JOIN enrollments AS e ON e.student_id = s.student_id\nINNER JOIN courses AS c ON c.course_id = e.course_id;"),
'GROUP BY':("GROUP BY collects rows with the same value so aggregate functions can calculate one result per group.","SELECT city, COUNT(*) AS student_count FROM students GROUP BY city;"),
'HAVING':("HAVING filters groups after grouping. WHERE filters individual rows before grouping.","SELECT city, COUNT(*) AS student_count FROM students GROUP BY city HAVING COUNT(*) >= 2;"),
'COUNT':("COUNT(*) counts rows; COUNT(column) ignores NULL values; COUNT(DISTINCT column) counts unique non-NULL values.","SELECT COUNT(*) AS total_students, COUNT(email) AS students_with_email FROM students;"),
'SUM':("SUM adds numeric values and is often used with GROUP BY to calculate totals per category.","SELECT course_id, SUM(grade) AS grade_total FROM enrollments GROUP BY course_id;"),
'AVG':("AVG calculates the mean of non-NULL numeric values.","SELECT course_id, AVG(grade) AS average_grade FROM enrollments GROUP BY course_id;"),
'MIN':("MIN returns the smallest value; MAX returns the largest. They work with numbers, dates, and comparable text.","SELECT MIN(age) AS youngest, MAX(age) AS oldest FROM students;"),
'CASE':("CASE returns a value based on conditions. SQL checks WHEN branches in order and uses ELSE if none match.","SELECT first_name, age, CASE WHEN age < 20 THEN 'Under 20' WHEN age < 23 THEN '20 to 22' ELSE '23 or older' END AS age_group FROM students;"),
'SUBQUERY':("A subquery is a query inside another statement. It can return one value, a list, or a result set for the outer query.","SELECT first_name, age FROM students WHERE age > (SELECT AVG(age) FROM students);"),
'EXISTS':("EXISTS checks whether a subquery returns at least one row.","SELECT s.student_id, s.first_name FROM students AS s WHERE EXISTS (SELECT 1 FROM enrollments AS e WHERE e.student_id = s.student_id);"),
'UNION':("UNION combines compatible SELECT results and removes duplicates. UNION ALL keeps duplicates.","SELECT city AS place FROM students UNION SELECT 'Outside sample' AS place;"),
'TRANSACTION':("A transaction groups changes into one unit. COMMIT saves them; ROLLBACK cancels uncommitted work.","BEGIN;\nUPDATE courses SET fee = fee * 1.05 WHERE course_id = 10;\nSELECT course_id, fee FROM courses WHERE course_id = 10;\nCOMMIT;"),
'INDEX':("An index can help a database find rows faster. It uses storage and adds work to data changes, so create indexes for a reason.","CREATE INDEX idx_students_city ON students (city);"),
'VIEW':("A view is a named query that can be used like a table. It can simplify repeated queries and expose selected columns.","CREATE VIEW active_students AS SELECT student_id, first_name, last_name, email FROM students WHERE active = TRUE;"),
'EXPLAIN':("EXPLAIN asks the database to show its planned approach to a query. It helps you investigate performance; it does not automatically make a slow query fast.","EXPLAIN SELECT student_id, first_name FROM students WHERE city = 'Dushanbe';"),
'NORMALIZE':("Normalization organizes related facts into suitable tables to reduce unnecessary repetition and avoid update, insert, and delete anomalies. A key identifies each fact and foreign keys connect the tables.","CREATE TABLE departments (department_id INTEGER PRIMARY KEY, department_name VARCHAR(80) UNIQUE NOT NULL);"),
'PROJECT':("A database project starts with requirements. Identify the entities, decide what each table stores, choose primary keys, connect related tables with foreign keys, and test the design with realistic queries.","CREATE TABLE departments (department_id INTEGER PRIMARY KEY, department_name VARCHAR(80) NOT NULL);"),
'PROJECT_STUDENT':("A student management database keeps each student's details once and stores course registrations in a separate enrollment table. The foreign keys connect a student to the courses they take.","CREATE TABLE students (student_id INTEGER PRIMARY KEY, full_name VARCHAR(100) NOT NULL, email VARCHAR(120) UNIQUE);\nCREATE TABLE courses (course_id INTEGER PRIMARY KEY, course_name VARCHAR(100) NOT NULL);\nCREATE TABLE enrollments (student_id INTEGER REFERENCES students(student_id), course_id INTEGER REFERENCES courses(course_id), PRIMARY KEY (student_id, course_id));"),
'PROJECT_BLOG':("A blog database separates authors, posts, and comments. This avoids repeating author details on every post and lets each comment refer to the post it belongs to.","CREATE TABLE authors (author_id INTEGER PRIMARY KEY, display_name VARCHAR(80) NOT NULL);\nCREATE TABLE posts (post_id INTEGER PRIMARY KEY, author_id INTEGER NOT NULL REFERENCES authors(author_id), title VARCHAR(160) NOT NULL, body TEXT NOT NULL);\nCREATE TABLE comments (comment_id INTEGER PRIMARY KEY, post_id INTEGER NOT NULL REFERENCES posts(post_id), comment_text TEXT NOT NULL);"),
'PROJECT_ECOMMERCE':("An online store database separates customers, products, orders, and order items. Order items resolve the many-to-many relationship between orders and products and store the quantity and price at purchase time.","CREATE TABLE customers (customer_id INTEGER PRIMARY KEY, full_name VARCHAR(100) NOT NULL);\nCREATE TABLE products (product_id INTEGER PRIMARY KEY, product_name VARCHAR(100) NOT NULL, price DECIMAL(10,2) NOT NULL);\nCREATE TABLE orders (order_id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL REFERENCES customers(customer_id));\nCREATE TABLE order_items (order_id INTEGER REFERENCES orders(order_id), product_id INTEGER REFERENCES products(product_id), quantity INTEGER NOT NULL, unit_price DECIMAL(10,2) NOT NULL, PRIMARY KEY (order_id, product_id));")}
def topic(title):
 t=title.upper()
 # Match whole words while accepting common plurals.
 patterns=[(r'\bSUBQUER(?:Y|IES)\b','SUBQUERY'),(r'\bTRANSACTIONS?\b','TRANSACTION'),(r'\bNORMALIZ\w*','NORMALIZE'),(r'\bEXPLAIN\b','EXPLAIN'),(r'\bPROJECT\w*','PROJECT'),(r'\bORDER BY\b','ORDER BY'),(r'\bCREATE TABLE\b','CREATE TABLE'),(r'\bALTER TABLE\b|\bALTERING\b','ALTER TABLE'),(r'\bDROP TABLE\b|\bDROPPING\b','DROP TABLE'),(r'\bINSERT\w*','INSERT'),(r'\bUPDAT(?:E|ING)\b','UPDATE'),(r'\bDELET(?:E|ING)\b','DELETE'),(r'\bJOIN\w*','JOIN'),(r'\bGROUP BY\b','GROUP BY'),(r'\bHAVING\b','HAVING'),(r'\bCOUNT\b','COUNT'),(r'\bSUM\b','SUM'),(r'\bAVG\b','AVG'),(r'\bMIN\b|\bMAX\b','MIN'),(r'\bCASE\b','CASE'),(r'\bEXISTS\b','EXISTS'),(r'\bUNION\b','UNION'),(r'\bINDEX\w*','INDEX'),(r'\bVIEW\w*','VIEW'),(r'\bDISTINCT\b','DISTINCT'),(r'\bLIKE\b','LIKE'),(r'\bBETWEEN\b','BETWEEN'),(r'\bNULL\b','NULL'),(r'\bAND OPERATOR\b|\bCONDITIONS WITH AND\b','AND'),(r'\bOR OPERATOR\b|\bCONDITIONS WITH OR\b','OR'),(r'\bNEGATING CONDITIONS WITH NOT\b','NOT'),(r'\bIN\b','IN'),(r'\bWHERE\b','WHERE'),(r'\bFROM\b','FROM'),(r'\bSELECT\b','SELECT')]
 for pattern,key in patterns:
  if re.search(pattern,t):
   if key=='PROJECT':
    if 'STUDENT' in t: return 'PROJECT_STUDENT'
    if 'BLOG' in t: return 'PROJECT_BLOG'
    if 'COMMERCE' in t: return 'PROJECT_ECOMMERCE'
   return key
 return 'SELECT'
def markdown(module,title,desc,key):
 idea,sql=TOPICS[key]
 return f'''# {title}

## What you will learn

By the end of this lesson, you can explain **{title.lower()}**, recognize when it is useful, write a clear SQL statement, and check the result.

## Lesson notes

### 1. Start with the idea

{desc} This topic belongs to **{module}**. We will learn the idea in small steps and use a consistent student database so the examples are easy to follow.

### 2. Understand the concept

{idea}

SQL statements are instructions sent to a relational database. Keywords describe the operation; table and column names identify the data. SQL keywords are commonly written in uppercase for readability, although keyword casing is generally not significant.

### 3. Our sample data

The following rows are teaching examples, not real student records.

{DATA}

### 4. Build the SQL statement

```sql
{sql}
```

Read the statement from top to bottom. Identify the table, the columns, and the condition or operation. Run the query in a practice database and compare its output with your prediction.

### 5. Understand the table structure

{SCHEMA}

A primary key identifies a row. A foreign key connects a row to a related table. These relationships help the database keep information consistent.

### 6. Important notes

- Use single quotes for text values.
- Use `IS NULL` rather than `= NULL` to test missing values.
- Add `ORDER BY` whenever the result needs a guaranteed order.
- Preview rows with `SELECT` before running `UPDATE` or `DELETE`.
- SQL dialects differ. This course teaches SQL concepts; product-specific administration belongs in a separate course.

## Practical work

--- QUESTION ---

Complete each task using the sample database. Write the query yourself before checking the solutions.

1. Write a statement that demonstrates **{title}**.
2. Change the example to use another relevant column or condition.
3. Explain what each important clause does.
4. Predict the result, run the query, and compare the output.

## Solutions

--- SOLUTION ---

### Solution 1

```sql
{sql}
```

### Solution 2

```sql
SELECT student_id, first_name, last_name, city
FROM students
WHERE active = TRUE
ORDER BY last_name, first_name;
```

### Solution 3

`SELECT` chooses the output columns, `FROM` identifies the source table, and the main clause or function performs the lesson's operation.

### Solution 4

The result should contain only the rows that satisfy the statement. Check the returned columns, number of rows, and order rather than assuming the result is correct.

## Key takeaways

- SQL helps people retrieve and manage structured information.
- Clear queries are easier to test and maintain.
- Understand the data and the expected result before executing a statement.
- Use practice data when learning commands that change or remove records.

## Quick review

Can you explain **{title}** without reading the example? If not, run the query one clause at a time and describe what each part does.
'''
def main():
 req=urllib.request.Request(API,headers={'User-Agent':'ibrant-course-author/1.0'})
 course=json.load(urllib.request.urlopen(req,timeout=45))
 if course.get('slug')!='complete-sql-course' or len(course.get('modules',[]))!=12: raise SystemExit('Course identity/structure mismatch; stopped.')
 (ROOT/'source').mkdir(parents=True,exist_ok=True)
 (ROOT/'source/existing-course-structure.json').write_text(json.dumps(course,ensure_ascii=False,indent=2)+'\n')
 meta={'title':course['title'],'slug':course['slug'],'short_description':'Learn SQL from your first SELECT query to joins, subqueries, data changes, database design, transactions, and practical projects.','long_description':'A beginner-first practical SQL course. Learn relational tables, retrieve and filter records, combine information, calculate summaries, modify data safely, define database structures, and build complete database projects. Lessons use plain English, consistent sample tables, SQL examples, Markdown result tables, practice tasks, and worked solutions. Database-product administration is taught separately.','difficulty':'beginner','technologies':['SQL','Relational Databases'],'learning_path':'Data and Database Fundamentals','estimated_hours':32,'duration_weeks':8,'status':course['status'],'author':'Ibrahim Talib'}
 (ROOT/'course.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
 modules_out=[]
 for mi,m in enumerate(course['modules'],1):
  base=ROOT/'modules'/f'module-{mi:02d}'
  for folder in ('lessons','questions','examples'):(base/folder).mkdir(parents=True,exist_ok=True)
  lessons=[]
  for li,l in enumerate(m['lessons'],1):
   key=topic(l['title']); sql=TOPICS[key][1]; slug=re.sub(r'[^a-z0-9]+','-',l['title'].lower()).strip('-')
   md=markdown(m['title'],l['title'],l.get('description',l['title']),key)
   (base/'lessons'/f'{li:02d}.md').write_text(md,encoding='utf-8')
   qs=[
    {'type':'multiple_choice','prompt':f'What is the main purpose of {l["title"]}?','options':[f'To perform the SQL task described by {l["title"]}','To shut down the database','To change the operating system'],'answer':f'To perform the SQL task described by {l["title"]}','hint':'Connect the feature to the lesson objective.','explanation':f'{l["title"]} is used for the database operation explained in this lesson.','points':1},
    {'type':'multiple_choice','prompt':'Which clause identifies the source table?','options':['FROM','ORDER BY','AS'],'answer':'FROM','hint':'Look for the clause that names the table.','explanation':'FROM identifies the table or tables from which rows are read.','points':1},
    {'type':'multiple_choice','prompt':'What should you do before a statement that changes or removes rows?','options':['Preview target rows with SELECT','Remove all conditions','Run it twice'],'answer':'Preview target rows with SELECT','hint':'Check which records match your condition.','explanation':'A SELECT preview helps confirm that only intended records are targeted.','points':1},
    {'type':'multiple_choice','prompt':'Which clause makes row order predictable?','options':['ORDER BY','DISTINCT','AS'],'answer':'ORDER BY','hint':'Think about sorting.','explanation':'ORDER BY explicitly defines the result order.','points':1},
    {'type':'multiple_choice','prompt':'How are text values normally written in SQL?','options':['Inside single quotes','Inside square brackets','Without quotes'],'answer':'Inside single quotes','hint':'A text literal needs quotation marks.','explanation':'Single quotes mark text values in standard SQL.','points':1}]
   ex=[{'title':'Main worked example','explanation':'Run the query and inspect the returned rows.','code':sql,'language':'sql','expected_output':'A result set matching the query and the lesson explanation.'},{'title':'Read the student records','explanation':'Use a simple query to inspect the sample table.','code':'SELECT student_id, first_name, last_name, age FROM students;','language':'sql','expected_output':'Student identifiers, names, and ages.'},{'title':'Filter active students','explanation':'Compare the rows before and after a condition is applied.','code':'SELECT first_name, city FROM students WHERE active = TRUE ORDER BY first_name;','language':'sql','expected_output':'Active students listed alphabetically.'}]
   (base/'questions'/f'lesson-{li:02d}.json').write_text(json.dumps({'lesson_slug':slug,'questions':qs},ensure_ascii=False,indent=2)+'\n')
   (base/'examples'/f'lesson-{li:02d}.json').write_text(json.dumps({'lesson_slug':slug,'examples':ex},ensure_ascii=False,indent=2)+'\n')
   lesson={'title':l['title'],'description':l.get('description',l['title']),'duration_minutes':l.get('duration_minutes',20),'content_markdown':md,'code_example':sql,'code_language':'sql','exercise':'--- QUESTION ---\nComplete the four practical tasks in the lesson.\n\n--- SOLUTION ---\nUse the worked solutions in the lesson notes to check your answers.','practice_questions':qs,'practical_examples':ex,'sort_order':li}
   lessons.append(lesson)
  (base/'module.json').write_text(json.dumps({'module_number':mi,'title':m['title'],'description':m.get('description',''),'lessons':[{'lesson_number':i,'title':l['title'],'description':l['description'],'duration_minutes':l['duration_minutes']} for i,l in enumerate(lessons,1)]},ensure_ascii=False,indent=2)+'\n')
  modules_out.append({'title':m['title'],'description':m.get('description',''),'sort_order':mi,'lessons':lessons})
 total=sum(len(m['lessons']) for m in modules_out)
 if total!=88:raise SystemExit(f'Expected 88 lessons, got {total}')
 (ROOT/'build').mkdir(exist_ok=True)
 (ROOT/'build/course-import.json').write_text(json.dumps({'course':meta,'modules':modules_out},ensure_ascii=False,indent=2)+'\n')
 (ROOT/'README.md').write_text(f'''# Complete SQL Course — Source\n\n**Course:** {meta['title']}\n**Slug:** `complete-sql-course`\n**Author:** Ibrahim Talib\n**Level:** Beginner to advanced\n**Structure:** 12 existing modules · 88 existing lessons\n**Reference:** `SQLl.pdf` (119-page scanned SQL manual)\n\nThe course keeps the existing ibrant module and lesson structure. Its foundation follows the reference manual: relational databases, basic queries, filtering, expressions, functions, joins, subqueries, table maintenance, and database objects. It is rewritten in original, beginner-friendly English and expanded with data integrity, normalization, transactions, indexes, performance, and projects.\n\nMarkdown tables use pipe-table syntax supported by `LessonMarkdown.tsx`. SQL is kept separate from the PostgreSQL-specific course.\n\nRun `python3 course-content/08-complete-sql-course/scripts/generate_sql_course.py` to regenerate source and the import manifest from the existing course outline.\n''',encoding='utf-8')
 print(f'Generated {len(modules_out)} modules, {total} lessons, {total*5} lesson questions and {total*3} examples.')
 print('Manifest:',ROOT/'build/course-import.json')
if __name__=='__main__':main()

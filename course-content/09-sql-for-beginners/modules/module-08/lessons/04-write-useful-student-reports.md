# Write Useful Student Reports

## What you will learn

In this lesson, you will learn one new SQL idea, see how it works, and practise it with a small example.

## 1. Start with a simple explanation

Combine tables to answer a real question, such as which students are registered in each course.

Think of SQL as a way to give clear instructions to a database. You do not need to memorize everything at once. Read the query, identify each part, and run it in a practice database.

## 2. Look at our practice data

We will use the same small example throughout the course. These are fictional teaching records.

| student_id | first_name | city | age | active |
|---:|---|---|---:|---|
| 1 | Amina | Dushanbe | 20 | TRUE |
| 2 | Yusuf | Khujand | 22 | TRUE |
| 3 | Madina | Dushanbe | 19 | TRUE |
| 4 | Farid | Bokhtar | 24 | FALSE |

| course_id | course_name | fee |
|---:|---|---:|
| 10 | Data Science | 1200.00 |
| 20 | Web Development | 950.00 |
| 30 | Database Systems | 800.00 |

## 3. See the SQL

\`\`\`sql
SELECT s.first_name, c.course_name FROM students AS s JOIN enrollments AS e ON e.student_id = s.student_id JOIN courses AS c ON c.course_id = e.course_id ORDER BY c.course_name, s.first_name;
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
2. Write a query that demonstrates **Write Useful Student Reports**.
3. Change one column, value, or condition in your query.
4. Predict what the database should return.
5. Explain one mistake a beginner might make with this topic.

## Worked answers

--- SOLUTION ---

### Task 1

Combine tables to answer a real question, such as which students are registered in each course.

### Task 2

\`\`\`sql
SELECT s.first_name, c.course_name FROM students AS s JOIN enrollments AS e ON e.student_id = s.student_id JOIN courses AS c ON c.course_id = e.course_id ORDER BY c.course_name, s.first_name;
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

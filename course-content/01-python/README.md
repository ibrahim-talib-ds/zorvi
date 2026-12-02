# Python Programming: From Zero to Confident Coder

A standalone, beginner-first Python 3 course for ibrant Academy.

**Authoring credit:** Ibrahim Talib
**Course slug:** `python-programming-from-zero-to-confident-coder`
**Curriculum:** 8 modules · 32 lessons · 160 knowledge-check questions · 64 practical examples

## Course structure

1. Getting Started with Python
2. Expressions, Input and Clean Code
3. Functions
4. Making Decisions
5. Loops and Recursion
6. Strings and Arrays
7. Lists, Tuples and Dictionaries
8. Files, Errors and Modules

Each lesson contains learning goals, simple explanations, two runnable Python examples with expected output, a practice task, a common beginner mistake, and five questions with hints and explanations.

## Source materials

The eight PDFs in `source/` and the original `Python-Course.zip` were supplied in the PDF Inbox. They define the topic sequence and lesson coverage. The lesson notes and worked examples in this repository are newly written for beginner readability; the quiz questions are adapted from the five-question checks in the corresponding source PDF.

Two source-related constraints are preserved: Python 3 is used throughout, and the course covers only the topics in the eight-module archive. No unrelated advanced topics have been added.

## Build

Run:

```bash
python3 course-content/01-python/scripts/build_course_import.py
```

This validates the authored material and writes `build/course-import.json` for the ibrant admin API importer.

## Import

The GitHub Actions workflow `.github/workflows/import-python-course.yml` creates the course as a draft, imports all eight modules and 32 lessons, and verifies the saved content by reading it back from the production API. The existing published **Python Programming** course is not modified; this curriculum uses its own slug and course record.

The course remains a draft until it has been reviewed and explicitly approved for publication.

# HTML and CSS — Course Source

**Course:** HTML and CSS: From Zero to Building Websites
**Author:** Ibrahim Talib
**Level:** Beginner
**Structure:** 8 modules · 32 lessons
**Technologies:** HTML5 and CSS3
**JavaScript:** Not included

This is a standalone course. It is independent of the Git/GitHub course and every other course in Ibrant.

## Curriculum

1. HTML Foundations
2. HTML Content and Media
3. Semantic HTML and Page Structure
4. HTML Forms and Tables
5. CSS Foundations
6. CSS Box Model and Layout
7. Flexbox and CSS Grid
8. Responsive Design and Projects

## Lesson format

Every lesson starts with learning objectives and beginner-level notes. It then teaches the topic in small steps, uses relevant code examples, gives a practical task, and ends with five topic-specific multiple-choice questions. Each question has its own hint and explanation. Lessons finish with a short summary.

The lesson Markdown is stored in `modules/`. Lesson metadata, question sets, and practical code examples are stored beside it. `build/course-import.json` is generated from those editable files by `scripts/build_course_import.py`.

## Source material and quality notes

The course was prepared from the eight module PDFs in `Documents/Ibrant_Course_Materials/PDF_Inbox/files.zip`. The separate 857-page reference book in the inbox was not copied into the lessons.

Two clear source errors were corrected and are recorded here for transparency:

- In Module 5, Lesson 17, the source answer key marked option **b** for the recommended CSS method, but its own explanation says an external stylesheet. The correct option is **c — External stylesheet**.
- The source notes described CSS comments as `/ ... /`. The correct syntax is `/* ... */`; HTML comments use `<!-- ... -->`.

The import builder checks the 8-module/32-lesson structure, five questions per lesson, distinct practical examples, and balanced Markdown code fences. It accepts between one and five real code examples per lesson rather than padding the course with duplicate examples.

## Import

Run:

```bash
python course-content/07-html-and-css/scripts/build_course_import.py
python backend/scripts/import_html_css_course.py
```

The import script is a dry run by default. The GitHub Actions workflow applies approved source changes to Ibrant and verifies the saved content through the API. The course must remain in Draft until Ibrahim reviews and approves publication.

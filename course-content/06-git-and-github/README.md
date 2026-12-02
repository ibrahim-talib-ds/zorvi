# Git and GitHub: From Beginner to Collaborative Developer

This folder is the version-controlled source of the Git and GitHub course. Keep course metadata, modules, lessons, questions and examples separate so an individual lesson can be updated without editing unrelated content.

## Folder structure

- `course.json` — course title, slug, descriptions, level, technologies and status.
- `modules/module-01/module.json` through `modules/module-08/module.json` — module metadata and ordered lesson references.
- `modules/module-NN/lessons/NN.md` — student-facing Markdown lesson.
- `modules/module-NN/lessons/NN.json` — lesson description, duration, code example and exercise.
- `modules/module-NN/questions/lesson-NN.json` — the lesson's independent practice questions.
- `modules/module-NN/questions/module-assessment.json` — module assessment questions where authored.
- `modules/module-NN/examples/lesson-NN.json` — practical examples for that lesson.
- `scripts/build_module_import.py` — validates Module 1 and builds the existing ibrant import payload.
- `build/` — generated import payloads; do not edit by hand.

## Curriculum plan

- 8 modules, 4 lessons per module, 32 lessons total.
- 5 knowledge-check questions per lesson.
- 10 questions per module assessment and 20 questions in the final assessment.
- Estimated learner effort: approximately 18 hours over 4 weeks.

Only Module 1 currently has complete authored lesson content. Modules 2–8 are curriculum outlines and must not be represented as complete lessons yet.

## Lesson authoring format

Each lesson Markdown file begins with its clean title (without an automatic lesson number), followed by `## Introduction`, structured explanations and examples, `## Key Takeaways`, and `## What's Next?`. The app handles module and lesson numbering. Keep code examples and exercises in the corresponding lesson JSON, and questions and practical examples in their separate files.

## Validate and build Module 1

From the repository root:

```bash
python3 course-content/06-git-and-github/scripts/build_module_import.py --module 1
```

This validates all four lessons, their 20 knowledge-check questions and 20 practical examples, and the 10-question module assessment. It writes `course-content/06-git-and-github/build/module-01-import.json`. It does not call the API or change a database.

To include an existing draft course UUID in the generated request:

```bash
python3 course-content/06-git-and-github/scripts/build_module_import.py --module 1 --course-id YOUR-DRAFT-COURSE-UUID
```

## Publishing rules

A Git push updates this source repository only. The production ibrant website reads course content from PostgreSQL through the backend API. Importing and publishing are separate operations and require a verified backup, reviewed payload, admin approval and student-reader checks. Never publish a draft merely because its source was pushed.

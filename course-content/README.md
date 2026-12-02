# ibrant Course Content Repository

Course source is organized by course, then by module, then by lesson and its supporting assessment material. The numbered prefixes show the intended course catalogue order.

## Course catalogue

| Order | Course | Source folder | Source status |
|---:|---|---|---|
| 1 | Python | `01-python/` | Not yet migrated from ibrant |
| 2 | HTML | `02-html/` | Not yet migrated from ibrant |
| 3 | CSS | `03-css/` | Not yet migrated from ibrant |
| 4 | JavaScript | `04-javascript/` | Not yet migrated from ibrant |
| 5 | Web Development and Application Engineering | `05-web-development-application-engineering/` | Course metadata and modules 3–5 source available |
| 6 | Git and GitHub: From Beginner to Collaborative Developer | `06-git-and-github/` | Course outline and Module 1 authored |

## Standard course layout

```text
course-content/
  01-course-name/
    course.json
    modules/
      module-01/
        module.json
        lessons/
          01.md
          01.json
        questions/
          lesson-01.json
          module-assessment.json
        examples/
          lesson-01.json
```

- `course.json` stores course-level metadata.
- `modules/module-NN/module.json` stores module metadata and the ordered lesson list.
- `lessons/NN.md` stores the student-facing lesson explanation.
- `lessons/NN.json` stores lesson metadata, code examples and exercises.
- `questions/lesson-NN.json` stores that lesson's practice questions.
- `questions/module-assessment.json` stores the module assessment.
- `examples/lesson-NN.json` stores that lesson's practical examples.

Update one lesson without editing unrelated lessons. Keep question answer keys in the source files and never expose them in student-facing payloads.

**Important:** A Git push updates this source repository. It does not, by itself, import course data into the production ibrant database or publish a course.

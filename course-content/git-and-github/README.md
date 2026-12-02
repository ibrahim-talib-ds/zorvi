# Git and GitHub Course — Authoring Source

This directory is the version-controlled source of truth for the Git and GitHub course. It is an authoring package, not a live database export. The course remains a draft until all lessons are authored, validated, imported into the existing course platform, reviewed in the student reader, and explicitly published by an administrator.

## Structure

- `course.json` — course metadata and assessment policy.
- `modules/module-01.json` through `modules/module-08.json` — module descriptions, outcomes, ordered lesson outlines, durations, and assessment targets.
- `lessons/` — student-facing Markdown lesson chapters.
- `questions/` — structured lesson knowledge checks and the authored 10-question Module 1 assessment, including answer keys.
- `examples-module-01.json` — structured practical examples for Module 1.
- `scripts/build_module_import.py` — validates Module 1 and builds the existing ibrant import payload.
- `build/` — generated import payloads; never edit these by hand.
- `assets/` — optional diagrams and downloadable practice files, organized by module.

## Curriculum plan

- 8 modules
- 4 lessons per module
- 32 lessons total
- 5 knowledge-check questions per lesson (course authoring target)
- 10 questions per module assessment
- 20 questions in the final assessment
- Estimated learner effort: approximately 18 hours over 4 weeks

## Required lesson authoring format

Each Markdown lesson contains learning objectives, prerequisites, explanations, terminal commands in fenced code blocks, expected output, worked examples, guided practice, independent exercises, common errors and troubleshooting, a summary, and completion criteria.

Structured question data uses the platform's `practice_questions` format: `type`, `prompt`, `options`, `answer`, `explanation`, `hint`, and `points`. Practical examples use `title`, `explanation`, `code`, `language`, and `expected_output`. The importer keeps these fields separate from `content_markdown`.

## Local validation and build

From the repository root:

```bash
python3 course-content/git-and-github/scripts/build_module_import.py --module 1
```

The command validates the authored lesson files, checks question and example counts, and writes `course-content/git-and-github/build/module-01-import.json`. It is local-only: it does not contact Render, call the admin API, or modify a database.

To add an existing draft course UUID to the generated request body:

```bash
python3 course-content/git-and-github/scripts/build_module_import.py --module 1 --course-id YOUR-DRAFT-COURSE-UUID
```

This still only builds a file. It does not import or publish anything.

## Publishing and deployment rules

1. Keep the course in draft while authoring.
2. Validate JSON, Markdown structure, lesson order, question counts, code fences, and command safety.
3. Back up existing course data before any import.
4. Use the authenticated admin import API only after confirming the target course ID and reviewing the exact request payload.
5. Verify the lesson in the admin preview and the student-facing reader. Check formatting, code blocks, practical examples, questions, hints, answers, navigation, and preview/enrollment gating.
6. Publish only after explicit review and approval.

The current backend import endpoint creates new modules and lessons; it is not idempotent. Do not submit the same module import twice. A safe, repeatable GitHub Actions sync must first be implemented with idempotent upsert semantics and a draft-only guard.

## GitHub-to-website automation

The content in this directory is not read directly by the live website. The current platform stores course content in PostgreSQL and serves it through the backend API. Therefore, a Git push alone does not update the course database. A protected GitHub Actions workflow must validate changes and call a secure, idempotent backend import process. Secrets belong in GitHub Actions Secrets, never in this repository. Content pushes must not automatically publish a draft course.

A Vercel preview deployment can verify frontend code changes, but it does not prove that course content has been imported into the backend database. The current CourseModule model has no module-assessment field or module-quiz reader, so the Module 1 assessment is authored in source but is not yet importable as a separate website assessment.

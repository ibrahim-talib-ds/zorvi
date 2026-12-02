# Git and GitHub Course — Authoring Source

This directory is the version-controlled source of truth for the Git and GitHub course. It is an authoring package, not a live database export. The course remains a draft until lesson content is written, validated, imported into the existing course platform, reviewed, and explicitly published by an administrator.

## Structure

- `course.json` — course metadata and assessment policy.
- `modules/module-01.json` through `module-08.json` — module descriptions, outcomes, ordered lesson outlines, durations, and assessment targets.
- `lessons/` — full Markdown lesson files will be added in the next authoring stage.
- `assets/` — optional diagrams and downloadable practice files, organized by module.

## Curriculum plan

- 8 modules
- 4 lessons per module
- 32 lessons total
- 5 knowledge-check questions per lesson (target)
- 10 questions per module assessment
- 20 questions in the final assessment
- Estimated learner effort: approximately 18 hours over 4 weeks

## Required lesson authoring format

Each Markdown lesson should contain: learning objectives; prerequisites; explanation; terminal commands in fenced code blocks; expected output; worked example; guided practice; independent exercise; common errors and troubleshooting; summary; and completion criteria. Commands must be safe to copy, explain their working directory and expected effects, and never include real credentials or personal tokens.

Structured question data will be authored separately in JSON using the existing platform's supported `practice_questions` format. Answer keys must remain instructor-side until the student-safe API response is verified.

## Publishing rules

1. Keep the course in draft while authoring.
2. Validate JSON, Markdown links, lesson order, question counts, code fences, and command safety.
3. Back up existing course data before any import.
4. Import through the existing authenticated admin API using a dry run first.
5. Verify student-facing lesson responses do not expose answer keys.
6. Publish only after explicit review and approval.

## Planned automation

A later GitHub Actions workflow will validate changes and invoke a protected import process. Secrets will be stored in GitHub Actions secrets, never committed to this repository. Content pushes must not automatically publish a draft course.

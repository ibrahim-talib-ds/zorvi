# Git and GitHub: From Beginner to Collaborative Developer

This course is authored for learners who have never used version control. It explains one idea at a time, introduces commands with context, gives expected results, and includes guided practice, worked examples, lesson checks, and module assessments.

## Course structure

The course contains 8 modules and 32 lessons:

1. **Version Control and Git Foundations** — why version control matters, what Git is, GitHub versus Git, and the three Git areas.
2. **Installing and Configuring Git** — installation, terminal basics, identity, configuration, and help.
3. **Creating Repositories and Recording Changes** — init, clone, status, history, differences, staging, and commits.
4. **Branching and Integrating Work** — branches, switching, merging, rebasing, and safe integration.
5. **Working with GitHub Remotes** — creating repositories, remotes, push, fetch, pull, and synchronization.
6. **Pull Requests and Team Collaboration** — pull requests, reviews, issues, labels, and branch protection.
7. **Troubleshooting, Recovery, and Repository Hygiene** — conflicts, undo strategies, .gitignore, secrets, and history recovery.
8. **Professional Git Workflow and Capstone** — daily workflow, tags, releases, GitHub Actions, and a team-ready project.

## Lesson format

Every lesson includes:
- A plain-language introduction and explanation of the underlying idea.
- Commands or a browser workflow with context and expected results.
- A step-by-step explanation.
- A worked example and guided practice.
- Common beginner mistakes and key terms.
- Five knowledge-check questions with answers and explanations.
- Five practical examples.
- A next-step connection to the following lesson.

Each module includes a ten-question assessment. The course is designed to be approachable for beginners while teaching safe habits used in real software teams.

## Source layout

- course.json — course metadata.
- modules/module-XX/module.json — module outline and lesson index.
- modules/module-XX/lessons/XX.md — complete lesson content.
- modules/module-XX/lessons/XX.json — lesson metadata, code sample, and exercise.
- modules/module-XX/questions/lesson-XX.json — five lesson questions.
- modules/module-XX/questions/module-assessment.json — ten module assessment questions.
- modules/module-XX/examples/lesson-XX.json — five worked practical examples.
- scripts/generate_course_content.py — reproducible authoring generator for modules 2–8.
- scripts/build_module_import.py — validates the complete course and builds the import manifest.

## Validate and build

From the repository root:

~~~bash
python3 course-content/06-git-and-github/scripts/generate_course_content.py
python3 course-content/06-git-and-github/scripts/build_module_import.py
~~~

The builder checks all eight modules, all lesson files, five questions and five practical examples per lesson, and ten assessment questions per module. It writes build/course-import.json.

**Important:** Building this manifest does not modify the ibrant database. Importing content into the live academy is a separate authenticated admin operation. Course publication status is managed separately from source files.

## Import into the live academy

The authenticated importer is `backend/scripts/import_git_course.py`. It creates the course as a draft when requested, imports or updates lessons by title, saves a pre-import backup, and verifies the saved modules and lessons by reading them back from the API. It never deletes existing modules or lessons.

After setting `IBRANT_ADMIN_TOKEN` in the shell, use a dry run first:

~~~bash
python3 course-content/06-git-and-github/scripts/build_module_import.py
python3 backend/scripts/import_git_course.py --create-course
~~~

Only after reviewing the plan, run with `--apply`. Add `--publish` only when you want the completed course made visible to students. The importer defaults to the production ibrant API; it does not read credentials from the repository `.env` file.

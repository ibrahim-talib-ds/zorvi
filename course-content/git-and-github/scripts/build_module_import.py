#!/usr/bin/env python3
"""Validate authored Git & GitHub lessons and build the existing ibrant import payload.

This tool is local-only. It does not contact the API or modify a database.
"""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path
from uuid import UUID

ROOT = Path(__file__).resolve().parents[1]
MODULES_DIR = ROOT / "modules"
QUESTIONS_FILE = ROOT / "questions" / "module-01-questions.json"
EXAMPLES_FILE = ROOT / "examples-module-01.json"
ASSESSMENT_FILE = ROOT / "questions" / "module-01-assessment.json"
BUILD_DIR = ROOT / "build"


def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"{path.relative_to(ROOT)}: {exc}") from exc


def validate_question(question: dict, lesson_title: str, index: int, errors: list[str]):
    prefix = f"{lesson_title} question {index}"
    for field in ("type", "prompt", "options", "answer", "explanation", "hint", "points"):
        if field not in question:
            errors.append(f"{prefix}: missing {field}")
    if question.get("type") != "multiple_choice":
        errors.append(f"{prefix}: unsupported question type {question.get('type')!r}")
    options = question.get("options")
    if not isinstance(options, list) or len(options) < 3:
        errors.append(f"{prefix}: expected at least 3 answer options")
    elif question.get("answer") not in options:
        errors.append(f"{prefix}: answer must exactly match one option")
    for field in ("prompt", "answer", "explanation", "hint"):
        if not isinstance(question.get(field), str) or not question[field].strip():
            errors.append(f"{prefix}: {field} must be a non-empty string")
    if question.get("points") != 1:
        errors.append(f"{prefix}: points must be 1 for this course policy")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--module", type=int, default=1, choices=range(1, 9))
    parser.add_argument("--course-id", help="Optional existing draft course UUID. No API request is made.")
    args = parser.parse_args()
    if args.module != 1:
        raise SystemExit("Only Module 1 has complete authored content at this stage.")

    errors: list[str] = []
    module = load_json(MODULES_DIR / "module-01.json")
    question_data = load_json(QUESTIONS_FILE)
    examples_data = load_json(EXAMPLES_FILE)
    assessment_data = load_json(ASSESSMENT_FILE)
    assessment_questions = assessment_data.get("questions", [])
    if len(assessment_questions) != assessment_data.get("question_count", 10):
        errors.append(f"Module assessment: expected {assessment_data.get('question_count', 10)} questions, found {len(assessment_questions)}")
    for q_index, question in enumerate(assessment_questions, start=1):
        validate_question(question, "Module assessment", q_index, errors)
    lessons_out = []
    total_questions = total_examples = 0

    for item in module.get("lessons", []):
        title = item["title"]
        content_path = ROOT / item["content_file"]
        if not content_path.is_file():
            errors.append(f"{title}: missing lesson file {item['content_file']}")
            continue
        markdown = content_path.read_text(encoding="utf-8")
        if len(markdown.strip()) < 1500:
            errors.append(f"{title}: lesson content is unexpectedly short")
        if markdown.count("```") % 2:
            errors.append(f"{title}: unbalanced fenced code blocks")
        if not markdown.startswith("# ") or markdown.startswith("# Lesson "):
            errors.append(f"{title}: use a clean title heading without an automatic lesson number")
        for section in ("## Introduction", "## Key Takeaways", "## What's Next?"):
            if section not in markdown:
                errors.append(f"{title}: required lesson section missing: {section}")

        slug = item["slug"]
        questions = question_data.get("questions_by_lesson", {}).get(slug, [])
        examples = examples_data.get(slug, [])
        expected_questions = item.get("practice_questions_target", 5)
        if len(questions) != expected_questions:
            errors.append(f"{title}: expected {expected_questions} questions, found {len(questions)}")
        if len(examples) != 5:
            errors.append(f"{title}: expected 5 practical examples, found {len(examples)}")
        for q_index, question in enumerate(questions, start=1):
            validate_question(question, title, q_index, errors)
        for ex_index, example in enumerate(examples, start=1):
            for field in ("title", "explanation", "code", "language", "expected_output"):
                if not isinstance(example.get(field), str) or not example[field].strip():
                    errors.append(f"{title} practical example {ex_index}: missing {field}")
        total_questions += len(questions)
        total_examples += len(examples)
        lessons_out.append({
            "title": title,
            "description": item["description"],
            "duration_minutes": item["duration_minutes"],
            "is_free_preview": bool(item.get("free_preview_candidate", False)),
            "content_markdown": markdown,
            "code_example": ({
                "language": item.get("code_language", "text"),
                "filename": "terminal-commands.txt" if item.get("code_language") == "text" else "commands.sh",
                "code": item.get("code_example", ""),
                "supporting_files": [],
            } if item.get("code_example") else None),
            "exercise": item.get("exercise"),
            "practical_examples": examples,
            "practice_questions": questions,
        })

    if len(lessons_out) != 4:
        errors.append(f"Module 1 must contain 4 authored lessons; found {len(lessons_out)}")
    if args.course_id:
        try:
            UUID(args.course_id)
        except ValueError:
            errors.append("--course-id must be a valid UUID")
    if errors:
        print("VALIDATION FAILED")
        for error in errors:
            print(f"- {error}")
        return 1

    payload = {"modules": [{
        "title": module["title"],
        "description": module["description"],
        "lessons": lessons_out,
    }]}
    if args.course_id:
        payload["course_id"] = args.course_id
    BUILD_DIR.mkdir(exist_ok=True)
    output = BUILD_DIR / "module-01-import.json"
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("VALIDATION PASSED")
    print(f"Module: {module['title']}")
    print(f"Lessons: {len(lessons_out)}")
    print(f"Knowledge-check questions: {total_questions}")
    print(f"Practical examples: {total_examples}")
    print(f"Module assessment questions: {len(assessment_questions)} (authoring only; platform support not yet confirmed)")
    print(f"Free preview candidates: {sum(1 for lesson in lessons_out if lesson['is_free_preview'])}")
    print(f"Import payload: {output.relative_to(ROOT)}")
    print("No API request was made and no database was changed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

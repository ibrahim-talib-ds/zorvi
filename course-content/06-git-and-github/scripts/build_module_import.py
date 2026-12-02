#!/usr/bin/env python3
"""Validate all Git course source files and build a complete ibrant import manifest."""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULES_DIR = ROOT / "modules"
BUILD_DIR = ROOT / "build"

def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"{path.relative_to(ROOT)}: {exc}") from exc

def validate_question(question, label, index, errors):
    prefix = f"{label} question {index}"
    for field in ("type", "prompt", "options", "answer", "explanation", "hint", "points"):
        if field not in question:
            errors.append(f"{prefix}: missing {field}")
    if question.get("type") != "multiple_choice":
        errors.append(f"{prefix}: unsupported question type")
    options = question.get("options")
    if not isinstance(options, list) or len(options) < 3:
        errors.append(f"{prefix}: expected at least 3 answer options")
    elif question.get("answer") not in options:
        errors.append(f"{prefix}: answer must match one option")
    for field in ("prompt", "answer", "explanation", "hint"):
        if not isinstance(question.get(field), str) or not question[field].strip():
            errors.append(f"{prefix}: {field} must be non-empty")
    if question.get("points") != 1:
        errors.append(f"{prefix}: points must be 1")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--module", type=int, choices=range(1, 9), help="Validate one module; default validates all eight.")
    args = parser.parse_args()
    course = load_json(ROOT / "course.json")
    errors = []
    selected = [args.module] if args.module else list(range(1, 9))
    manifest_modules = []
    total_lessons = total_questions = total_examples = total_assessments = 0

    for number in selected:
        module_dir = MODULES_DIR / f"module-{number:02d}"
        module = load_json(module_dir / "module.json")
        if module.get("module_number") != number:
            errors.append(f"Module {number}: module_number mismatch")
        if len(module.get("lessons", [])) != 4:
            errors.append(f"Module {number}: expected 4 lessons")
        lesson_specs = []
        assessment_data = load_json(module_dir / "questions" / "module-assessment.json")
        assessment_questions = assessment_data.get("questions", [])
        expected_assessment = assessment_data.get("question_count", 10)
        if len(assessment_questions) != expected_assessment or expected_assessment != 10:
            errors.append(f"Module {number}: expected 10 module assessment questions, found {len(assessment_questions)}")
        for qi, q in enumerate(assessment_questions, 1):
            validate_question(q, f"Module {number} assessment", qi, errors)
        total_assessments += len(assessment_questions)

        for item in module.get("lessons", []):
            title = item["title"]
            metadata = load_json(module_dir / item["metadata_file"])
            markdown_path = module_dir / item["content_file"]
            if not markdown_path.is_file():
                errors.append(f"{title}: missing lesson Markdown")
                continue
            markdown = markdown_path.read_text(encoding="utf-8")
            if len(markdown.strip()) < 1500:
                errors.append(f"{title}: lesson content is too short")
            if markdown.count("~~~") % 2:
                errors.append(f"{title}: unbalanced code fences")
            for section in ("## Introduction", "## Key Takeaways", "## What's Next?"):
                if section not in markdown:
                    errors.append(f"{title}: missing required section {section}")
            if not markdown.startswith("# ") or markdown.startswith("# Lesson "):
                errors.append(f"{title}: title heading should not include an automatic lesson number")
            questions = load_json(module_dir / item["questions_file"]).get("questions", [])
            examples = load_json(module_dir / item["examples_file"]).get("examples", [])
            expected_questions = metadata.get("practice_questions_target", 5)
            if len(questions) != expected_questions or expected_questions != 5:
                errors.append(f"{title}: expected 5 lesson questions, found {len(questions)}")
            if len(examples) != 5:
                errors.append(f"{title}: expected 5 practical examples, found {len(examples)}")
            for qi, q in enumerate(questions, 1):
                validate_question(q, title, qi, errors)
            for ei, example in enumerate(examples, 1):
                for field in ("title", "explanation", "code", "language", "expected_output"):
                    if not isinstance(example.get(field), str) or not example[field].strip():
                        errors.append(f"{title} example {ei}: missing {field}")
            exercise = metadata.get("exercise") or {}
            exercise_text = (
                "--- QUESTION ---\n\n" + exercise.get("instructions", "") +
                "\n\n--- SOLUTION ---\n\n" + exercise.get("expected_answer", "")
            )
            if not exercise.get("instructions") or not exercise.get("expected_answer"):
                errors.append(f"{title}: exercise instructions and expected answer are required")
            lesson_specs.append({
                "title": title,
                "description": metadata["description"],
                "content_markdown": markdown,
                "code_example": metadata.get("code_example", ""),
                "code_language": metadata.get("code_language", "text"),
                "exercise": exercise_text,
                "duration_minutes": metadata.get("duration_minutes", 35),
                "practical_examples": examples,
                "practice_questions": questions,
            })
            total_lessons += 1
            total_questions += len(questions)
            total_examples += len(examples)
        manifest_modules.append({
            "title": module["title"],
            "description": module["description"],
            "sort_order": number,
            "lessons": lesson_specs,
        })

    if not args.module and len(manifest_modules) != 8:
        errors.append(f"Course must contain 8 modules; found {len(manifest_modules)}")
    if errors:
        print("VALIDATION FAILED")
        for error in errors:
            print(f"- {error}")
        return 1

    BUILD_DIR.mkdir(exist_ok=True)
    output = BUILD_DIR / ("course-import.json" if not args.module else f"module-{args.module:02d}-import.json")
    payload = {"course": course, "modules": manifest_modules}
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("VALIDATION PASSED")
    print(f"Modules: {len(manifest_modules)}")
    print(f"Lessons: {total_lessons}")
    print(f"Lesson knowledge checks: {total_questions}")
    print(f"Practical examples: {total_examples}")
    print(f"Module assessments: {total_assessments}")
    print(f"Import manifest: {output.relative_to(ROOT)}")
    print("This command only validates and writes a local manifest; it does not call the API or modify a database.")
    return 0

if __name__ == "__main__":
    sys.exit(main())

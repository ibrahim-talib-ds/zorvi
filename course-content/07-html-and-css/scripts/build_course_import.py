#!/usr/bin/env python3
"""Build the standalone HTML and CSS API import manifest from its source files."""
from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COURSE = ROOT / "course.json"
MODULES = ROOT / "modules"
OUTPUT = ROOT / "build" / "course-import.json"

def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))

def main():
    course = load(COURSE)
    module_payloads = []
    for module_file in sorted(MODULES.glob("module-*/module.json")):
        module = load(module_file)
        lessons = []
        for item in module["lessons"]:
            base = module_file.parent
            metadata = load(base / item["metadata_file"])
            content = (base / item["content_file"]).read_text(encoding="utf-8")
            questions = load(base / item["questions_file"])["questions"]
            examples = load(base / item["examples_file"])["examples"]
            exercise = metadata["exercise"]
            lesson = {
                "title": metadata["title"],
                "description": metadata["description"],
                "content_markdown": content,
                "code_example": metadata.get("code_example"),
                "code_language": metadata.get("code_language", "text"),
                "exercise": (
                    "--- QUESTION ---\n" + exercise["instructions"].strip()
                    + "\n\n--- SOLUTION ---\n" + exercise["expected_answer"].strip()
                ),
                "practical_examples": examples,
                "practice_questions": questions,
                "duration_minutes": metadata["duration_minutes"],
            }
            if len(questions) != 5 or not (1 <= len(examples) <= 5):
                raise SystemExit(f"Expected 5 questions and 1–5 distinct practical examples: {metadata['title']}")
            example_codes = [item.get("code", "").strip() for item in examples]
            if any(not code for code in example_codes) or len(set(example_codes)) != len(example_codes):
                raise SystemExit(f"Missing or duplicate practical examples: {metadata['title']}")
            if content.count("```") % 2:
                raise SystemExit(f"Unbalanced Markdown code fences: {metadata['title']}")
            lessons.append(lesson)
        module_payloads.append({
            "title": module["title"],
            "description": module["description"],
            "sort_order": module["module_number"],
            "lessons": lessons,
        })
    if len(module_payloads) != 8 or sum(len(m["lessons"]) for m in module_payloads) != 32:
        raise SystemExit("Expected exactly 8 modules and 32 lessons.")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps({"course": course, "modules": module_payloads}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Built {OUTPUT.relative_to(ROOT)}: {len(module_payloads)} modules, 32 lessons.")

if __name__ == "__main__":
    main()

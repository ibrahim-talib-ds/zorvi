#!/usr/bin/env python3
"""Create and import the standalone beginner Python course into ibrant through the admin API.

Dry-run is the default. --apply performs writes. --create-course creates a draft
when needed. --publish publishes only after all modules and lessons verify.
"""
from __future__ import annotations
import argparse
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[2]
COURSE_ROOT = ROOT / "course-content" / "01-python"
MANIFEST = COURSE_ROOT / "build" / "course-import.json"

def api(base, token, path, method="GET", payload=None):
    body = None if payload is None else json.dumps(payload, ensure_ascii=False).encode("utf-8")
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/json"}
    if body is not None:
        headers["Content-Type"] = "application/json"
    request = Request(base.rstrip("/") + path, data=body, headers=headers, method=method)
    try:
        with urlopen(request, timeout=35) as response:
            raw = response.read()
            # Keep the production API below its edge rate limit during bulk lesson imports.
            time.sleep(1.25)
            return json.loads(raw.decode("utf-8")) if raw else None
    except HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        preview = detail[:500] + ("\n...[response body truncated]...\n" + detail[-2500:] if len(detail) > 3000 else "")
        raise RuntimeError(f"{method} {path} returned HTTP {exc.code}: {preview}") from exc
    except URLError as exc:
        raise RuntimeError(f"Cannot reach configured API: {exc.reason}") from exc

def key(value):
    return " ".join(str(value).split()).casefold()

def unique(items, label):
    result = {}
    for item in items:
        name = key(item["title"])
        if name in result:
            raise RuntimeError(f"Duplicate {label} title: {item['title']}")
        result[name] = item
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Write to the live ibrant database.")
    parser.add_argument("--create-course", action="store_true", help="Create the course as a draft if it does not exist.")
    parser.add_argument("--publish", action="store_true", help="Publish after all content passes read-back verification.")
    parser.add_argument("--allow-published", action="store_true", help="Allow updating an already-published course.")
    parser.add_argument("--cleanup-identical-duplicates", action="store_true", help="Remove only exact duplicate lesson rows sharing the same module position.")
    args = parser.parse_args()

    if not MANIFEST.is_file():
        raise SystemExit("Build the manifest first with course-content/01-python/scripts/build_course_import.py.")
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    course_spec = data["course"]
    if course_spec.get("title") != "Python Programming: From Zero to Confident Coder" or course_spec.get("slug") != "python-programming-from-zero-to-confident-coder":
        raise SystemExit("Refusing import: course identity does not match the standalone beginner Python course.")
    if len(data.get("modules", [])) != 8 or sum(len(m.get("lessons", [])) for m in data["modules"]) != 32:
        raise SystemExit("Refusing import: expected exactly 8 modules and 32 lessons.")
    for module_spec in data["modules"]:
        for lesson_spec in module_spec["lessons"]:
            examples = lesson_spec.get("practical_examples", [])
            if len(lesson_spec.get("practice_questions", [])) != 5 or not (1 <= len(examples) <= 5):
                raise SystemExit(f"Refusing import: {lesson_spec.get('title')} must have 5 questions and 1–5 examples.")
            example_codes = [item.get("code", "").strip() for item in examples]
            if any(not code for code in example_codes) or len(set(example_codes)) != len(example_codes):
                raise SystemExit(f"Refusing import: missing or duplicate examples in {lesson_spec.get('title')}.")
            content = lesson_spec.get("content_markdown", "")
            if content.count("```") % 2:
                raise SystemExit(f"Refusing import: unbalanced code fences in {lesson_spec.get('title')}.")
    base = os.getenv("IBRANT_API_BASE", "https://ibrant-api.onrender.com/api/v1").strip()
    token = os.getenv("IBRANT_ADMIN_TOKEN", "").strip()
    if not token:
        raise SystemExit("Set IBRANT_ADMIN_TOKEN in your shell before running this import. No API request was made.")

    courses = api(base, token, "/admin/courses")
    matches = [c for c in courses if c.get("slug") == course_spec["slug"]]
    if len(matches) > 1:
        raise SystemExit(f"Found multiple courses with slug {course_spec['slug']!r}; refusing to continue.")
    created = False
    if not matches:
        if not args.create_course:
            raise SystemExit(f"Course {course_spec['slug']!r} does not exist. Re-run with --create-course.")
        payload = {field: course_spec[field] for field in (
            "title", "slug", "short_description", "long_description", "difficulty",
            "technologies", "learning_path", "estimated_hours", "duration_weeks",
        ) if field in course_spec}
        course = api(base, token, "/admin/courses", "POST", payload)
        created = True
    else:
        course = api(base, token, f"/admin/courses/{matches[0]['id']}")
        if course.get("title") != course_spec["title"]:
            raise SystemExit("A different course already uses this slug. No changes made.")
        allowed_modules = {key(m["title"]) for m in data["modules"]}
        # Accept the previous title of module 8 so it can be renamed in place by sort order.
        allowed_modules.add(key("Responsive Design and Complete Projects"))
        unexpected = [m.get("title") for m in (course.get("modules") or []) if key(m.get("title", "")) not in allowed_modules]
        if unexpected:
            raise SystemExit(f"Existing course contains modules outside this curriculum: {unexpected}. No changes made.")

    if course.get("status") == "archived":
        raise SystemExit("Course is archived; no changes made.")
    if course.get("status") == "published" and not args.allow_published and not created:
        raise SystemExit("Course is published. Add --allow-published only when you approve a live content update.")

    modules = unique(course.get("modules") or [], "module")
    plan = []
    duplicate_lesson_ids = []
    creates = updates = 0
    for index, spec in enumerate(data["modules"], start=1):
        existing = modules.get(key(spec["title"]))
        if existing is None:
            existing = next((m for m in (course.get("modules") or []) if m.get("sort_order") == index), None)
        existing_list = (existing or {}).get("lessons") or []
        # Titles can temporarily duplicate after an interrupted/older title-first import.
        # Position is authoritative; keep the first title entry only as a fallback.
        existing_lessons = {}
        for existing_lesson in existing_list:
            existing_lessons.setdefault(key(existing_lesson.get("title", "")), existing_lesson)
        lessons = []
        for lesson_index, lesson in enumerate(spec["lessons"], start=1):
            # Match by position first. Some new titles intentionally reuse an old
            # title from a different position (for example, Links and Navigation
            # moved from lesson 1 to lesson 3). Title-first matching can patch the
            # same database row twice and leave another lesson unchanged.
            position_matches = [item for item in existing_list if str(item.get("sort_order", "")) == str(lesson_index)]
            if len(position_matches) > 1:
                signatures = {
                    (item.get("title"), item.get("description"), item.get("content_markdown"), item.get("sort_order"))
                    for item in position_matches
                }
                if len(signatures) != 1 or not args.cleanup_identical_duplicates:
                    raise RuntimeError(
                        f"Conflicting duplicate lessons at {spec['title']} position {lesson_index}; "
                        "refusing to delete unless they are identical and cleanup is explicitly enabled."
                    )
                position_matches.sort(key=lambda item: item.get("created_at") or "")
                match = position_matches[0]
                for duplicate in position_matches[1:]:
                    duplicate_lesson_ids.append((duplicate["id"], spec["title"], lesson_index))
                    print(f"CLEANUP identical duplicate: module={spec['title']} position={lesson_index} "
                          f"keep={match['id']} remove={duplicate['id']}")
            else:
                match = position_matches[0] if position_matches else existing_lessons.get(key(lesson["title"]))
            lessons.append((lesson_index, lesson, match))
            if match:
                updates += 1
            else:
                creates += 1
        plan.append((index, spec, existing, lessons))

    print(f"Course: {course_spec['title']} ({course_spec['slug']})")
    print(f"Current status: {course.get('status')}")
    print(f"Modules: {len(plan)} | Lessons: {creates + updates} ({creates} create, {updates} update)")
    for index, spec, existing, lessons in plan:
        print(f"  {'USE' if existing else 'CREATE'} module {index}: {spec['title']} — {len(lessons)} lessons")
    if not args.apply:
        print("DRY RUN — no database changes made. Add --apply to import.")
        return 0

    backup_dir = COURSE_ROOT / "build" / "backups"
    backup_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    backup_path = backup_dir / f"python-course-before-import-{stamp}.json"
    backup_path.write_text(json.dumps(course, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Pre-import backup: {backup_path.relative_to(COURSE_ROOT)}")

    for index, spec, module, lessons in plan:
        if module is None:
            module = api(base, token, f"/admin/courses/{course['id']}/modules", "POST", {
                "title": spec["title"], "description": spec.get("description", ""),
                "sort_order": spec.get("sort_order", index),
            })
        else:
            patch = {}
            if module.get("title") != spec["title"]:
                patch["title"] = spec["title"]
            if module.get("description") != spec.get("description", ""):
                patch["description"] = spec.get("description", "")
            if module.get("sort_order") != spec.get("sort_order", index):
                patch["sort_order"] = spec.get("sort_order", index)
            if patch:
                api(base, token, f"/admin/modules/{module['id']}", "PATCH", patch)

        for lesson_index, lesson_spec, existing in lessons:
            payload = {field: lesson_spec[field] for field in (
                "description", "content_markdown", "code_example", "code_language",
                "exercise", "practical_examples", "practice_questions", "duration_minutes",
            ) if field in lesson_spec}
            payload["title"] = lesson_spec["title"]
            payload["sort_order"] = lesson_index
            payload["is_free_preview"] = True
            if existing:
                if all(existing.get(field) == value for field, value in payload.items()):
                    print(f"SKIP unchanged lesson {spec['title']} #{lesson_index}: {lesson_spec['title']}", flush=True)
                else:
                    print(f"UPDATE lesson {spec['title']} #{lesson_index}: {lesson_spec['title']}", flush=True)
                    api(base, token, f"/admin/lessons/{existing['id']}", "PATCH", payload)
            else:
                print(f"CREATE lesson {spec['title']} #{lesson_index}: {lesson_spec['title']}", flush=True)
                payload.update({"title": lesson_spec["title"], "is_free_preview": True})
                api(base, token, f"/admin/modules/{module['id']}/lessons", "POST", payload)

    for duplicate_id, module_title, lesson_position in duplicate_lesson_ids:
        print(f"Deleting identical duplicate lesson from {module_title}, position {lesson_position}: {duplicate_id}")
        api(base, token, f"/admin/lessons/{duplicate_id}", "DELETE")

    verified = api(base, token, f"/admin/courses/{course['id']}")
    verified_modules = unique(verified.get("modules") or [], "module")
    failures = []
    if len(verified_modules) != len(plan):
        failures.append(f"Expected {len(plan)} modules after import; found {len(verified_modules)}")
    for _, spec, _, lessons in plan:
        actual = verified_modules.get(key(spec["title"]))
        if actual is None:
            failures.append(f"Missing module: {spec['title']}")
            continue
        actual_lessons = actual.get("lessons") or []
        if len(actual_lessons) != len(lessons):
            failures.append(f"Wrong lesson count in {spec['title']}: expected {len(lessons)}, found {len(actual_lessons)}")
        for lesson_index, lesson_spec, _ in lessons:
            saved = next((item for item in actual_lessons if str(item.get("sort_order", "")) == str(lesson_index)), None)
            if saved is None:
                saved = next((item for item in actual_lessons if key(item.get("title", "")) == key(lesson_spec["title"])), None)
            if saved is None:
                failures.append(f"Missing lesson at position {lesson_index}: {lesson_spec['title']}")
            elif (saved.get("title") != lesson_spec["title"]
                  or saved.get("content_markdown") != lesson_spec["content_markdown"]
                  or saved.get("description") != lesson_spec["description"]):
                failures.append(f"Lesson content verification failed: {lesson_spec['title']}")
    if failures:
        raise SystemExit("Read-back verification failed:\n- " + "\n- ".join(failures))

    if args.publish and verified.get("status") != "published":
        verified = api(base, token, f"/admin/courses/{course['id']}", "PATCH", {"status": "published"})
    print("SUCCESS — all Python modules and lessons verified from the API.")
    print(f"Course status: {verified.get('status')}")
    print("All 32 lessons are marked as free previews. The existing published Python Programming course was not modified.")

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (RuntimeError, ValueError, KeyError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)

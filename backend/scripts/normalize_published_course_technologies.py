"""Normalize legacy published-course technology tags for Academy filtering."""
import json
import os
import urllib.error
import urllib.request

BASE = os.getenv("IBRANT_API_BASE", "https://ibrant-api.onrender.com/api/v1").rstrip("/")
TOKEN = os.getenv("IBRANT_ADMIN_TOKEN", "").strip()

# These corrections are based on the live published-course records checked on 2026-12-02.
# They only change discovery tags; course content, lessons and publication status stay untouched.
TARGETS = {
    "python-programming-from-beginner-to-advanced": ["Python"],
    "python-programming-from-zero-to-confident-coder": ["Python"],
    "html-and-css": ["HTML", "CSS"],
    "web-development-and-application-engineering": [
        "HTML", "CSS", "JavaScript", "React", "REST APIs", "JSON",
        "PostgreSQL", "Git", "GitHub", "ibrant Studio",
    ],
}


def request_json(path: str, method: str = "GET", payload=None):
    headers = {"Authorization": f"Bearer {TOKEN}", "Accept": "application/json"}
    body = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        body = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(f"{BASE}{path}", data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            raw = response.read()
            return json.loads(raw) if raw else None
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", "replace")[:1000]
        raise RuntimeError(f"{method} {path} failed: HTTP {error.code}: {detail}") from error


def main():
    if not TOKEN:
        raise SystemExit("IBRANT_ADMIN_TOKEN is required; no API request was made.")

    courses = request_json("/admin/courses")
    by_slug = {course.get("slug"): course for course in courses if isinstance(course, dict)}

    for slug, expected in TARGETS.items():
        course = by_slug.get(slug)
        if not course:
            print(f"SKIP {slug}: course not found")
            continue
        if course.get("status") != "published":
            print(f"SKIP {slug}: status is {course.get('status')!r}, not published")
            continue
        current = course.get("technologies") or []
        if current != expected:
            request_json(f"/admin/courses/{course['id']}", "PATCH", {"technologies": expected})
        verified = request_json(f"/admin/courses/{course['id']}")
        if (verified.get("technologies") or []) != expected:
            raise RuntimeError(f"Verification failed for {slug}: {verified.get('technologies')!r}")
        print(f"OK {verified['title']}: {', '.join(expected)}")

    print("Technology-tag normalization completed. No course content or enrollment records were changed.")


if __name__ == "__main__":
    main()

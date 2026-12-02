#!/usr/bin/env python3
"""Restore the original published SQL course from its pre-import snapshot."""
import json, os, sys
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

def api(base, token, path, method="GET", payload=None):
    body = None if payload is None else json.dumps(payload, ensure_ascii=False).encode("utf-8")
    headers={"Authorization":f"Bearer {token}","Accept":"application/json"}
    if body is not None: headers["Content-Type"]="application/json"
    req=Request(base.rstrip("/") + path,data=body,headers=headers,method=method)
    try:
        with urlopen(req,timeout=35) as r:
            raw=r.read()
            return json.loads(raw.decode("utf-8")) if raw else None
    except HTTPError as e:
        raise RuntimeError(f"{method} {path}: HTTP {e.code}: {e.read().decode('utf-8','replace')[:500]}") from e
    except URLError as e:
        raise RuntimeError(str(e.reason)) from e

def main():
    backup_dir=Path(os.getenv("SQL_BACKUP_DIR","original-sql-backup"))
    files=list(backup_dir.glob("*.json"))
    if len(files)!=1: raise SystemExit(f"Expected one SQL backup JSON; found {len(files)}")
    old=json.loads(files[0].read_text(encoding="utf-8"))
    if old.get("slug")!="complete-sql-course" or len(old.get("modules",[]))!=12:
        raise SystemExit("Backup identity/structure mismatch; refusing restore.")
    lessons=sum(len(m.get("lessons",[])) for m in old["modules"])
    if lessons!=88: raise SystemExit(f"Expected 88 original lessons, found {lessons}")
    base=os.getenv("IBRANT_API_BASE","https://ibrant-api.onrender.com/api/v1")
    token=os.getenv("IBRANT_ADMIN_TOKEN","").strip()
    if not token: raise SystemExit("IBRANT_ADMIN_TOKEN is missing.")
    courses=api(base,token,"/admin/courses")
    matches=[c for c in courses if c.get("slug")=="complete-sql-course"]
    if len(matches)!=1: raise SystemExit(f"Expected one existing original SQL course, found {len(matches)}")
    course=api(base,token,f"/admin/courses/{matches[0]['id']}")
    if course.get("id")!=old.get("id"): raise SystemExit("Course ID does not match backup; refusing restore.")
    fields=("short_description","long_description","thumbnail_url","cover_image_url","difficulty","technologies","prerequisites","learning_path","estimated_hours","duration_weeks","is_featured","resources","status")
    patch={k:old.get(k) for k in fields if course.get(k)!=old.get(k)}
    if patch: api(base,token,f"/admin/courses/{course['id']}","PATCH",patch)
    restored=0
    for mi,module in enumerate(old["modules"],1):
        mp={k:module.get(k) for k in ("title","description","sort_order")}
        api(base,token,f"/admin/modules/{module['id']}","PATCH",mp)
        for lesson in module.get("lessons",[]):
            lf=("title","description","content_markdown","code_example","code_language","exercise","practical_examples","practice_questions","duration_minutes","sort_order","is_free_preview","video_provider","video_url","video_file_key")
            lp={k:lesson.get(k) for k in lf}
            api(base,token,f"/admin/lessons/{lesson['id']}","PATCH",lp)
            restored+=1
    check=api(base,token,f"/admin/courses/{old['id']}")
    if check.get("status")!=old.get("status") or len(check.get("modules",[]))!=12:
        raise SystemExit("Restore read-back failed: course metadata/modules do not match.")
    actual=sum(len(m.get("lessons",[])) for m in check.get("modules",[]))
    if actual!=88: raise SystemExit(f"Restore read-back failed: expected 88 lessons, found {actual}")
    print(f"RESTORED original course: {check['title']} | {check['status']} | 12 modules | {actual} lessons")
    print(f"Restored lesson records: {restored}")
    print("No courses, modules, or lessons were deleted.")

if __name__=="__main__":
    try: main()
    except (RuntimeError,ValueError,KeyError) as e:
        print(f"RESTORE ERROR: {e}",file=sys.stderr); raise SystemExit(1)

"""Structured contracts for admin-only AI course preparation and import."""
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, Field


class ImportCodeFile(BaseModel):
    filename: str = ""
    language: str = "text"
    code: str = ""


class ImportCodeExample(BaseModel):
    language: str = "text"
    filename: str = "main.txt"
    code: str = ""
    supporting_files: list[ImportCodeFile] = Field(default_factory=list)


class ImportLesson(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    description: str = ""
    duration_minutes: int = Field(default=30, ge=0, le=600)
    is_free_preview: bool = False
    content_markdown: str = ""
    code_example: ImportCodeExample | None = None
    exercise: dict[str, Any] | None = None
    practical_examples: list[dict[str, Any]] = Field(default_factory=list)
    practice_questions: list[dict[str, Any]] = Field(default_factory=list)


class ImportModule(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    description: str = ""
    lessons: list[ImportLesson] = Field(default_factory=list, max_length=40)


class ParsedCourseImport(BaseModel):
    course_title: str = ""
    course_short_description: str = ""
    course_long_description: str = ""
    modules: list[ImportModule] = Field(default_factory=list, max_length=12)
    warnings: list[str] = Field(default_factory=list)


class CourseImportParseRequest(BaseModel):
    source_text: str = Field(min_length=30, max_length=60000)


class CourseImportCommitRequest(BaseModel):
    course_id: UUID
    modules: list[ImportModule] = Field(min_length=1, max_length=12)

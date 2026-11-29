"""Tests for instruction-led, multi-pass admin curriculum generation."""
import pytest

from app.api.v1.admin import course_ai


@pytest.mark.asyncio
async def test_lesson_generation_uses_separate_output_budgets_and_preserves_full_lists(monkeypatch):
    calls = []
    practical_examples = [
        {"title": f"Example {index}", "explanation": "Detailed explanation", "language": "javascript", "code": "console.log(1);", "expected_output": "1"}
        for index in range(10)
    ]
    questions = [
        {"type": "short_answer", "prompt": f"Question {index}", "options": [], "answer": "Answer", "explanation": "Explanation", "hint": "Hint", "points": 1}
        for index in range(18)
    ]

    async def fake_ask_model(system_prompt, user_payload, max_tokens, response_model):
        calls.append((system_prompt, user_payload, max_tokens, response_model))
        if response_model is course_ai.AdminAiLessonOutline:
            value = {
                "title": "Functions and Parameters in JavaScript",
                "description": "A complete JavaScript lesson.",
                "duration_minutes": 60,
                "is_free_preview": False,
                "sections": [
                    {"heading": f"Section {index}", "learning_objective": "Teach the concept", "subtopics": ["Concept", "Example"]}
                    for index in range(10)
                ],
                "warnings": [],
            }
        elif response_model is course_ai.AdminAiLessonContentChunk:
            value = {"content_markdown": "## Detailed JavaScript section\n\n" + ("Detailed teaching. " * 1000)}
        elif response_model is course_ai.AdminAiLessonMaterials:
            value = {
                "code_language": "javascript",
                "code_example": {"language": "javascript", "filename": "functions.js", "code": "function add(a, b) { return a + b; }", "supporting_files": []},
                "exercise": {"type": "code", "title": "Create a function", "instructions": "Write a JavaScript function.", "language": "javascript", "hint": "Use function."},
                "practical_examples": practical_examples,
                "warnings": [],
            }
        else:
            value = {"practice_questions": questions, "warnings": []}
        return response_model.model_validate(value)

    monkeypatch.setattr(course_ai, "_ask_model", fake_ask_model)
    instruction = "Create a comprehensive JavaScript lesson with detailed explanations, code, exercises and 18 questions. " + ("Follow this instruction carefully. " * 400)
    payload = course_ai.AdminAiGenerateRequest(
        kind="lesson",
        instruction=instruction,
        context={"course": {"title": "JavaScript Fundamentals", "technologies": ["JavaScript"]}},
    )

    result = await course_ai.generate_admin_curriculum(payload, _user=None)

    assert len(calls) == 7  # outline + four content batches + materials + questions
    assert [call[2] for call in calls] == [6000, 12000, 12000, 12000, 12000, 12000, 12000]
    assert all("JavaScript" in call[0] for call in calls)
    assert all(call[1]["additional_instruction"] == instruction.strip() for call in calls)
    assert len(result.content_markdown) > 50000
    assert result.code_language == "javascript"
    assert len(result.practical_examples) == 10
    assert len(result.practice_questions) == 18


@pytest.mark.asyncio
async def test_module_generation_does_not_drop_requested_lesson_outlines(monkeypatch):
    lessons = [
        {"title": f"Lesson {index}", "description": "A detailed module lesson description " * 30, "duration_minutes": 45, "is_free_preview": False}
        for index in range(12)
    ]

    async def fake_ask_model(system_prompt, user_payload, max_tokens, response_model):
        return response_model.model_validate({"title": "JavaScript Advanced Topics", "description": "Complete module description", "lessons": lessons})

    monkeypatch.setattr(course_ai, "_ask_model", fake_ask_model)
    result = await course_ai.generate_admin_curriculum(
        course_ai.AdminAiGenerateRequest(kind="module", instruction="Create exactly 12 lessons."),
        _user=None,
    )

    assert len(result.lessons) == 12
    assert len(result.lessons[0].description) > 500

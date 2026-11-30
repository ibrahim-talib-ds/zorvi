"""Tests for instruction-led, multi-pass admin curriculum generation."""
import asyncio
import pytest

from app.api.v1.admin import course_ai


def test_course_ai_checkpoint_preserves_blueprint_and_completed_lessons():
    blueprint = course_ai.CourseBlueprint.model_validate({
        "course_title": "Reliable Python Engineering",
        "course_short_description": "A complete introduction to reliable Python engineering.",
        "course_long_description": "A comprehensive course description. " * 8,
        "learning_outcomes": [f"Outcome {index}" for index in range(5)],
        "prerequisites": ["Basic computer literacy"],
        "warnings": ["Source is incomplete."],
        "modules": [
            {
                "title": f"Module {module_index}: Core Skills",
                "description": "A detailed description of this module and its learning sequence.",
                "lessons": [
                    {
                        "title": f"Lesson {module_index}.{lesson_index}: Core Topic",
                        "description": "A detailed lesson description that satisfies the curriculum contract.",
                        "learning_objectives": ["Explain the concept", "Apply the workflow", "Verify the result"],
                        "source_topics": ["Core topic"],
                    }
                    for lesson_index in range(1, 5)
                ],
            }
            for module_index in range(1, 5)
        ],
    })
    completed = {
        (0, 0): course_ai.ImportLesson(
            title="Saved lesson",
            description="A previously completed lesson.",
            content_markdown="# Saved lesson\n\nCompleted teaching content.",
        )
    }

    checkpoint = course_ai._course_ai_checkpoint_payload(blueprint, ["Checkpoint warning"], completed)
    restored = course_ai._restore_course_ai_checkpoint(checkpoint)

    assert restored is not None
    restored_blueprint, restored_warnings, restored_lessons = restored
    assert restored_blueprint.course_title == blueprint.course_title
    assert restored_warnings == ["Checkpoint warning"]
    assert restored_lessons[(0, 0)].content_markdown == completed[(0, 0)].content_markdown

    from types import SimpleNamespace
    response = course_ai._course_ai_job_response(SimpleNamespace(
        id="job-123",
        status="failed",
        stage="Generation needs attention",
        progress=1,
        total_steps=16,
        result=checkpoint,
        quality_report=None,
        error="Provider capacity exhausted.",
        source_text="Extracted PDF source text with enough characters to retry.",
    ))
    assert response["partial_progress"] == {
        "completed_lessons": 1,
        "total_lessons": 16,
        "retryable": True,
    }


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

    assert len(calls) == 15  # three source-segment outlines + ten sections + materials + questions
    assert all(call[2] == 16384 for call in calls)
    assert all("JavaScript" in call[0] for call in calls)
    outline_calls = [call for call in calls if call[3] is course_ai.AdminAiLessonOutline]
    assert len(outline_calls) == 3
    assert "".join(call[1]["additional_instruction"] for call in outline_calls) == instruction.strip()
    assert all(
        call[1]["additional_instruction"] == instruction.strip()
        for call in calls if call[3] is not course_ai.AdminAiLessonOutline
    )
    assert all("source_reference_text_for_this_section" in call[1] for call in calls if call[3] is course_ai.AdminAiLessonContentChunk)
    assert len(result.content_markdown) > 50000
    assert result.content_markdown.count("## Detailed JavaScript section") == 10
    assert "12-16 substantial numbered teaching sections" in calls[0][0]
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


@pytest.mark.asyncio
async def test_short_teaching_section_is_retried_for_full_detail(monkeypatch):
    calls = []
    section_attempts = 0

    async def fake_ask_model(system_prompt, user_payload, max_tokens, response_model):
        nonlocal section_attempts
        calls.append((system_prompt, user_payload, max_tokens, response_model))
        if response_model is course_ai.AdminAiLessonOutline:
            value = {
                "title": "JavaScript Functions",
                "description": "Learn JavaScript functions.",
                "duration_minutes": 45,
                "sections": [{"heading": "Understanding Functions", "subtopics": ["Declaration", "Calling"]}],
            }
        elif response_model is course_ai.AdminAiLessonContentChunk:
            section_attempts += 1
            value = {"content_markdown": "Too short." if section_attempts == 1 else "## Understanding Functions\\n\\n" + ("Detailed JavaScript explanation and example. " * 100)}
        elif response_model is course_ai.AdminAiLessonMaterials:
            value = {
                "code_language": "javascript",
                "practical_examples": [
                    {"title": f"Example {index}", "explanation": "Example explanation", "language": "javascript", "code": "console.log(1);", "expected_output": "1"}
                    for index in range(3)
                ],
            }
        else:
            value = {
                "practice_questions": [
                    {"type": "short_answer", "prompt": f"Question {index}", "answer": "Answer", "explanation": "Explanation", "hint": "Hint"}
                    for index in range(9)
                ]
            }
        return response_model.model_validate(value)

    monkeypatch.setattr(course_ai, "_ask_model", fake_ask_model)
    result = await course_ai.generate_admin_curriculum(
        course_ai.AdminAiGenerateRequest(
            kind="lesson",
            instruction="Write a detailed JavaScript lesson about functions.",
            context={"course": {"title": "JavaScript Fundamentals", "technologies": ["JavaScript"]}},
        ),
        _user=None,
    )

    assert section_attempts == 2
    assert any("QUALITY CHECK" in call[0] for call in calls)
    assert len(result.content_markdown) > 900
    assert len(result.practical_examples) == 3
    assert len(result.practice_questions) == 9



def test_instruction_splitter_preserves_every_character_in_order():
    source = ("A" * 7000) + "\n" + ("B" * 7000) + "\nTAIL-OF-INPUT"
    chunks = course_ai._split_instruction_text(source, target_chars=6000)

    assert len(chunks) >= 3
    assert "".join(chunks) == source
    assert all(chunks)


def test_question_field_aliases_are_normalized_for_student_renderer():
    raw = {
        "title": "Git staging",
        "content": "## Objectives\n" + ("Detailed lesson content. " * 180),
        "questions": [
            {
                "type": "multiple choice",
                "question": "What does git add do?",
                "options": "A) Commit\nB) Stage\nC) Delete",
                "correct_answer": "B) Stage",
                "rationale": "It places selected changes into the index for the next commit.",
                "clue": "Think about the staging area.",
            }
        ],
        "worked_examples": [{"name": "Stage a file", "description": "Place one file in the index using Git's staging command.", "command": "git add README.md", "output": "No output; the file is staged."}],
    }

    normalized = course_ai._normalize_lesson_payload(raw)

    assert normalized["content_markdown"].startswith("## Objectives")
    assert normalized["practice_questions"][0]["prompt"] == "What does git add do?"
    assert normalized["practice_questions"][0]["answer"] == "B) Stage"
    assert normalized["practice_questions"][0]["type"] == "multiple_choice"
    assert normalized["practice_questions"][0]["options"] == ["A) Commit", "B) Stage", "C) Delete"]
    assert normalized["practical_examples"][0]["title"] == "Stage a file"
    assert normalized["practical_examples"][0]["code"] == "git add README.md"


def _valid_generated_lesson_payload():
    markdown = "# A complete lesson\n\n## Learning objectives\n- Explain the concept\n- Perform the workflow\n- Verify the result\n\n"
    for index in range(1, 6):
        markdown += f"## Section {index}: Detailed instruction\n\n" + ("This section explains the topic with context, reasoning, commands, expected outcomes, and troubleshooting. " * 12) + "\n\n"
    markdown += "## Key takeaways\n- Verify each step\n- Keep commits focused\n"
    return {
        "title": "Stage and commit changes",
        "description": "Learn how to inspect, stage and commit focused changes in a Git repository.",
        "duration_minutes": 55,
        "content_markdown": markdown,
        "code_example": {"language": "bash", "filename": "workflow.sh", "code": "git status\ngit add README.md\ngit commit -m 'Update README'"},
        "exercise": {"type": "code", "title": "Commit a focused change", "instructions": "Create a repository, add a README, inspect status, stage only the README, commit it with a clear message, and verify the new commit in the history. Explain each command and provide the final git status output.", "language": "bash", "starter_code": "git status"},
        "practical_examples": [
            {"title": f"Practical workflow {index}", "explanation": "This worked example demonstrates a distinct Git operation and explains when to use it and how to verify its effect.", "language": "bash", "code": f"git status # operation {index}", "expected_output": "Git reports the current repository state."}
            for index in range(1, 6)
        ],
        "practice_questions": [
            {"type": "multiple_choice", "prompt": f"Question {index}: Which command inspects the repository state before staging?", "options": ["git status", "git init", "git clone"], "answer": "git status", "explanation": "git status reports the state of the working tree and staging area so you can decide what to stage.", "hint": "It is the command used to inspect current changes.", "points": 1}
            for index in range(1, 11)
        ],
    }


def _valid_lesson_teaching_markdown():
    headings = [
        "Concepts and terminology",
        "Prerequisites and preparation",
        "Core workflow",
        "Worked walkthrough and verification",
        "Common errors and troubleshooting",
        "Practical application and best practices",
    ]
    detail = "This detailed lesson section explains the Git concept, why it matters, when to use it, the exact steps, expected results, verification methods, practical context, and safe troubleshooting guidance. "
    return "\n\n".join(f"## {heading}\n\n{detail * 6}" for heading in headings)


@pytest.mark.asyncio
async def test_lesson_generator_repairs_empty_content_and_incomplete_bundle(monkeypatch):
    calls = []
    valid = _valid_generated_lesson_payload()
    invalid_questions = [
        {**question, "prompt": ""}
        for question in valid["practice_questions"]
    ]
    content_attempts = 0
    bundle_attempts = 0

    async def fake_ask_model(system_prompt, user_payload, max_tokens, response_model):
        nonlocal content_attempts, bundle_attempts
        calls.append((system_prompt, user_payload, max_tokens, response_model))
        if response_model is course_ai.AdminAiLessonContentChunk:
            content_attempts += 1
            return {"content_markdown": "" if content_attempts == 1 else _valid_lesson_teaching_markdown()}
        if response_model is course_ai.CourseAILessonBundle:
            bundle_attempts += 1
            return {
                "code_language": "bash",
                "code_example": valid["code_example"],
                "exercise": valid["exercise"],
                "practical_examples": valid["practical_examples"],
                "practice_questions": invalid_questions if bundle_attempts == 1 else valid["practice_questions"],
            }
        raise AssertionError(f"Unexpected response model: {response_model}")

    monkeypatch.setattr(course_ai, "_ask_model", fake_ask_model)
    module = course_ai.CourseBlueprintModule(
        title="Git repository workflow",
        description="Learn to manage working tree changes and create reliable commits.",
        lessons=[course_ai.CourseBlueprintLesson(
            title="Stage and commit changes",
            description="Learn how to inspect, stage and commit focused changes in a Git repository.",
            learning_objectives=["Inspect repository state", "Stage selected changes", "Create and verify a commit"],
            source_topics=["staging area", "git status", "git add", "git commit"],
            content_origin="source",
            requires_code=True,
        )] * 4,
    )

    result = await course_ai._generate_complete_lesson(
        "Git fundamentals", module,
        module.lessons[0],
        "Git staging area git add git status git commit working tree.",
        asyncio.Semaphore(1),
    )

    assert content_attempts == 2
    assert bundle_attempts == 2
    assert len(result.content_markdown) >= course_ai.COURSE_AI_LESSON_MIN_CHARS
    assert all(question["prompt"] for question in result.practice_questions)
    assert len(result.practical_examples) == 5
    assert len(result.practice_questions) == 10
    assert "## Learning objectives" in result.content_markdown
    assert "## Key takeaways" in result.content_markdown


@pytest.mark.asyncio
async def test_lesson_generator_uses_two_model_requests_without_retries(monkeypatch):
    valid = _valid_generated_lesson_payload()
    calls = []

    async def fake_ask_model(system_prompt, user_payload, max_tokens, response_model):
        calls.append(response_model)
        if response_model is course_ai.AdminAiLessonContentChunk:
            return {"content_markdown": _valid_lesson_teaching_markdown()}
        if response_model is course_ai.CourseAILessonBundle:
            return {
                "code_language": "bash",
                "code_example": valid["code_example"],
                "exercise": valid["exercise"],
                "practical_examples": valid["practical_examples"],
                "practice_questions": valid["practice_questions"],
            }
        raise AssertionError(f"Unexpected response model: {response_model}")

    monkeypatch.setattr(course_ai, "_ask_model", fake_ask_model)
    lesson = course_ai.CourseBlueprintLesson(
        title="Stage and commit changes",
        description="Learn how to inspect, stage and commit focused changes in a Git repository.",
        learning_objectives=["Inspect repository state", "Stage selected changes", "Create and verify a commit"],
        source_topics=["staging area", "git status", "git add", "git commit"],
        content_origin="source",
        requires_code=True,
    )
    module = course_ai.CourseBlueprintModule(
        title="Git repository workflow",
        description="Learn to manage working tree changes and create reliable commits.",
        lessons=[lesson] * 4,
    )

    result = await course_ai._generate_complete_lesson(
        "Git fundamentals", module, lesson,
        "Git staging area git add git status git commit working tree.",
        asyncio.Semaphore(1),
    )

    assert calls == [course_ai.AdminAiLessonContentChunk, course_ai.CourseAILessonBundle]
    assert len(result.practice_questions) == 10
    assert len(result.practical_examples) == 5


def test_course_blueprint_normalizes_glm_field_aliases():
    raw = {
        "course_title": "Git and GitHub Collaboration",
        "course_short_description": "Learn version control and collaborative development with Git and GitHub.",
        "course_long_description": "A complete practical curriculum for managing source history, branches, remotes, and team collaboration workflows. " * 2,
        "learning_outcomes": [f"Outcome {index}" for index in range(5)],
        "modules": [
            {
                "module_title": f"Module {module_index}",
                "module_description": "A detailed module purpose that explains the skills students will develop.",
                "lessons": [
                    {
                        "lesson_title": f"Lesson {module_index}-{lesson_index}",
                        "lesson_description": "A detailed lesson purpose describing the practical skills students will learn.",
                        "objectives": ["Explain the concept", "Apply the workflow", "Verify the result"],
                        "topics": ["Git workflow", "version control"],
                        "coverage": "source" if lesson_index % 2 else "mixed",
                    }
                    for lesson_index in range(4)
                ],
            }
            for module_index in range(4)
        ],
    }

    normalized = course_ai._normalize_course_blueprint(raw)
    blueprint = course_ai.CourseBlueprint.model_validate(normalized)

    assert len(blueprint.modules) == 4
    assert all(len(module.lessons) == 4 for module in blueprint.modules)
    assert blueprint.modules[0].title == "Module 0"
    assert blueprint.modules[0].lessons[0].title == "Lesson 0-0"
    assert blueprint.modules[0].lessons[0].content_origin == "mixed"
    assert blueprint.modules[0].lessons[1].content_origin == "source"


@pytest.mark.asyncio
async def test_course_blueprint_does_not_retry_provider_quota_errors(monkeypatch):
    from fastapi import HTTPException

    calls = 0

    async def quota_error(*args, **kwargs):
        nonlocal calls
        calls += 1
        raise HTTPException(status_code=429, detail="Provider quota exhausted")

    monkeypatch.setattr(course_ai, "_ask_model", quota_error)

    with pytest.raises(HTTPException) as exc_info:
        await course_ai._make_course_blueprint("A short source document about Git version control.")

    assert exc_info.value.status_code == 429
    assert calls == 1


def test_course_blueprint_rejects_incomplete_curriculum():
    one_module = {
        "course_title": "Git and GitHub",
        "course_short_description": "Learn Git and GitHub through practical workflows and projects.",
        "course_long_description": "A complete technical curriculum that teaches version control and online collaboration.",
        "learning_outcomes": [f"Outcome {index}" for index in range(5)],
        "modules": [{
            "title": "Introduction to Git",
            "description": "Learn the essential concepts and tools used in version control.",
            "lessons": [{
                "title": "What is Git?",
                "description": "Understand what Git tracks and why version control matters.",
                "learning_objectives": ["Define Git", "Explain version control", "Compare Git and GitHub"],
                "source_topics": ["Git", "version control"],
            }] * 2,
        }],
    }
    with pytest.raises(Exception):
        course_ai.CourseBlueprint.model_validate(one_module)


def test_final_course_quality_report_requires_full_teachable_course():
    from app.schemas.course_import import ParsedCourseImport

    modules = []
    for module_index in range(4):
        lessons = []
        for lesson_index in range(4):
            payload = _valid_generated_lesson_payload()
            payload["title"] = f"Module {module_index + 1} lesson {lesson_index + 1}"
            payload["description"] = "A complete, specific description for this practical Git lesson."
            payload["practice_questions"] = [
                {**question, "prompt": f"Module {module_index + 1}, lesson {lesson_index + 1}: {question['prompt']}"}
                for question in payload["practice_questions"]
            ]
            lessons.append(course_ai.ImportLesson.model_validate(payload))
        modules.append({"title": f"Module {module_index + 1}", "description": "A coherent module that builds practical version-control skills.", "lessons": lessons})
    course = ParsedCourseImport(
        course_title="Professional Git and GitHub",
        course_short_description="A practical course in version control and GitHub collaboration.",
        course_long_description="A complete course teaching source control, repository workflows, collaboration, and project delivery." * 2,
        modules=modules,
    )

    report = course_ai._course_quality_report(course)
    assert report["passed"] is True
    assert report["modules"] == 4
    assert report["lessons"] == 16
    assert report["worked_examples"] == 80
    assert report["assessment_questions"] == 160
    assert report["question_prompts_complete"] is True

    course.modules[0].lessons[0].practice_questions[0]["prompt"] = ""
    failed_report = course_ai._course_quality_report(course)
    assert failed_report["passed"] is False
    assert any("failed the final instructional quality checks" in issue for issue in failed_report["issues"])

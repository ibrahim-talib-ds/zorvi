from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from app.api.v1 import ai_build


def _settings(**overrides):
    values = {
        "AI_PROVIDER": "sandbase",
        "AI_API_KEY": None,
        "SANDBASE_API_KEY": "sandbase-test-key",
        "AI_BASE_URL": None,
        "AI_MODEL": None,
        "AI_FREE_MODELS_ONLY": True,
        "AI_REQUEST_TIMEOUT_SECONDS": 10,
        "AI_FREE_PROVIDER_POOL": "",
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def test_groq_provider_uses_dedicated_key_and_free_gpt_oss_model(monkeypatch):
    settings = _settings(
        AI_PROVIDER="groq",
        GROQ_API_KEY="groq-test-key",
        SANDBASE_API_KEY="legacy-sandbase-key",
        AI_MODEL=None,
        AI_BASE_URL=None,
    )
    monkeypatch.setattr(ai_build, "get_settings", lambda: settings)
    base_url, api_key, model, bearer = ai_build._provider_config()
    assert base_url == "https://api.groq.com/openai/v1"
    assert api_key == "groq-test-key"
    assert model == "openai/gpt-oss-20b"
    assert bearer is True
    assert ai_build._provider_status()["configured"] is True


def test_groq_is_verified_free_and_selected_exclusively(monkeypatch):
    settings = _settings(
        AI_PROVIDER="groq",
        GROQ_API_KEY="groq-test-key",
        SANDBASE_API_KEY="legacy-sandbase-key",
        AI_MODEL=None,
        AI_BASE_URL=None,
    )
    monkeypatch.setattr(ai_build, "get_settings", lambda: settings)
    pool = ai_build._free_provider_pool()
    assert len(pool) == 1
    assert pool[0]["id"] == "groq-free"
    assert pool[0]["kind"] == "groq"
    assert pool[0]["base_url"] == "https://api.groq.com/openai/v1"
    assert pool[0]["model"] == "openai/gpt-oss-20b"
    assert ai_build._is_verified_free_endpoint(pool[0]["base_url"], pool[0]["model"])


@pytest.mark.asyncio
async def test_groq_route_is_exclusive_when_legacy_sandbase_key_exists(monkeypatch):
    groq = {
        "id": "groq-free",
        "kind": "openai-compatible",
        "base_url": "https://api.groq.com/openai/v1",
        "model": "openai/gpt-oss-20b",
        "api_key": "groq-test-key",
        "max_output_tokens": 16384,
    }
    sandbase = {
        "id": "sandbase-free",
        "kind": "openai-compatible",
        "base_url": "https://api.sandbase.ai/v1",
        "model": "deepseek/deepseek-v4.1-flash:free",
        "api_key": "sandbase-test-key",
        "max_output_tokens": 16384,
    }
    monkeypatch.setattr(ai_build, "_free_provider_pool", lambda: [groq, sandbase])
    pool = await ai_build._load_free_provider_pool()
    assert pool == [groq]


def test_sandbase_provider_uses_server_key_and_free_deepseek_model(monkeypatch):
    monkeypatch.setattr(ai_build, "get_settings", lambda: _settings())
    base_url, api_key, model, bearer = ai_build._provider_config()
    assert base_url == "https://api.sandbase.ai/v1"
    assert api_key == "sandbase-test-key"
    assert model == "deepseek/deepseek-v4.1-flash:free"
    assert bearer is True
    assert ai_build._provider_status()["configured"] is True


def test_sandbase_auto_selects_free_model_over_stale_provider_settings(monkeypatch):
    settings = _settings(
        AI_PROVIDER="openai-compatible",
        AI_BASE_URL="https://api.z.ai/api/paas/v4",
        AI_MODEL="glm-4.7-flash",
    )
    monkeypatch.setattr(ai_build, "get_settings", lambda: settings)
    base_url, api_key, model, bearer = ai_build._provider_config()
    assert base_url == "https://api.sandbase.ai/v1"
    assert api_key == "sandbase-test-key"
    assert model == "deepseek/deepseek-v4.1-flash:free"
    assert bearer is True


def test_sandbase_strict_free_mode_rejects_paid_models(monkeypatch):
    settings = _settings(AI_FREE_MODELS_ONLY=False)
    monkeypatch.setattr(ai_build, "get_settings", lambda: settings)
    # The dedicated SandBase integration pins its only allowed model even if
    # the general provider setting has been configured for a paid model.
    base_url, _, model, _ = ai_build._provider_config()
    assert base_url == "https://api.sandbase.ai/v1"
    assert model == "deepseek/deepseek-v4.1-flash:free"
    assert ai_build._is_verified_free_endpoint(base_url, model)


def test_sandbase_free_route_is_in_provider_pool(monkeypatch):
    monkeypatch.setattr(ai_build, "get_settings", lambda: _settings())
    pool = ai_build._free_provider_pool()
    assert len(pool) == 1
    assert pool[0]["id"] == "sandbase-free"
    assert pool[0]["base_url"] == "https://api.sandbase.ai/v1"
    assert pool[0]["model"] == "deepseek/deepseek-v4.1-flash:free"


def test_sandbase_allowlist_is_exact():
    assert ai_build._is_verified_free_endpoint(
        "https://api.sandbase.ai/v1", "deepseek/deepseek-v4.1-flash:free"
    )
    assert not ai_build._is_verified_free_endpoint(
        "https://api.sandbase.ai/v1", "deepseek/deepseek-v4-flash"
    )
    assert not ai_build._is_verified_free_endpoint(
        "https://api.sandbase.ai/v1", "openai/gpt-6.2-sol"
    )


@pytest.mark.asyncio
async def test_sandbase_is_exclusive_and_skips_legacy_openrouter_pool(monkeypatch):
    sandbase = {
        "id": "sandbase-free",
        "kind": "openai-compatible",
        "base_url": "https://api.sandbase.ai/v1",
        "model": "deepseek/deepseek-v4.1-flash:free",
        "api_key": "sandbase-test-key",
        "max_output_tokens": 16384,
    }
    legacy_openrouter = {
        "id": "openrouter:legacy-test:some-model:free",
        "kind": "openai-compatible",
        "base_url": "https://openrouter.ai/api/v1",
        "model": "some-model:free",
        "api_key": "legacy-test-key",
        "max_output_tokens": 8192,
    }
    monkeypatch.setattr(ai_build, "_free_provider_pool", lambda: [sandbase, legacy_openrouter])

    def database_must_not_be_read():
        raise AssertionError("Legacy OpenRouter database pool must not be loaded when SandBase is configured")

    monkeypatch.setattr(ai_build, "AsyncSessionLocal", database_must_not_be_read)
    pool = await ai_build._load_free_provider_pool()

    assert [item["id"] for item in pool] == ["sandbase-free"]
    assert pool[0]["model"] == "deepseek/deepseek-v4.1-flash:free"

from types import SimpleNamespace

import pytest
from fastapi import HTTPException
from pydantic import ValidationError

from app.api.v1.admin import ai_providers
from app.api.v1 import ai_build


def test_provider_key_encryption_round_trip_and_ciphertext(monkeypatch):
    monkeypatch.setattr(
        ai_providers,
        "get_settings",
        lambda: SimpleNamespace(SECRET_KEY="unit-test-secret-that-is-not-production"),
    )
    secret = "sk-or-test-example-credential"
    encrypted = ai_providers._encrypt(secret)
    assert encrypted != secret
    assert secret not in encrypted
    assert ai_providers._decrypt(encrypted) == secret


def test_provider_pool_rejects_more_than_ten_keys():
    with pytest.raises(ValidationError):
        ai_providers.ProviderPoolUpdate(
            keys=[
                ai_providers.ProviderKeyInput(label=f"account-{index}", api_key=f"key-{index}")
                for index in range(11)
            ]
        )


def test_provider_input_rejects_unexpected_secret_fields():
    with pytest.raises(ValidationError):
        ai_providers.ProviderKeyInput(
            label="account",
            api_key="test-key",
            api_secret="should-not-be-accepted",
        )


def test_free_model_token_limit_is_bounded():
    assert ai_providers._safe_token_limit(32768) == 16384
    assert ai_providers._safe_token_limit(1) == 1
    assert ai_providers._safe_token_limit("not-a-number") == 16384


@pytest.mark.asyncio
async def test_catalogue_accepts_only_zero_price_free_models(monkeypatch):
    class FakeResponse:
        def raise_for_status(self):
            return None

        def json(self):
            return {
                "data": [
                    {
                        "id": "vendor/model-a:free",
                        "name": "Free Model A",
                        "pricing": {"prompt": "0", "completion": "0"},
                        "top_provider": {"max_completion_tokens": 32768},
                    },
                    {
                        "id": "vendor/model-b",
                        "name": "Paid marker missing",
                        "pricing": {"prompt": "0", "completion": "0"},
                    },
                    {
                        "id": "vendor/model-c:free",
                        "name": "Actually priced",
                        "pricing": {"prompt": "0", "completion": "0.000001"},
                    },
                ]
            }

    class FakeAsyncClient:
        def __init__(self, timeout):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, traceback):
            return False

        async def get(self, url, headers):
            assert url.endswith("/models")
            assert headers["Authorization"] == "Bearer account-key"
            return FakeResponse()

    monkeypatch.setattr(ai_providers.httpx, "AsyncClient", FakeAsyncClient)
    models = await ai_providers._catalogue("account-key")
    assert [item["id"] for item in models] == ["vendor/model-a:free"]
    assert models[0]["max_completion_tokens"] == 16384


@pytest.mark.asyncio
async def test_admin_keys_load_as_independent_interleaved_routes(monkeypatch):
    class FakeSession:
        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, traceback):
            return False

    async def fake_read_config(db):
        return {
            "version": 2,
            "keys": [
                {
                    "id": "account-one",
                    "api_key_encrypted": "encrypted-one",
                    "models": [
                        {"id": "vendor/a1:free", "prompt_price": "0", "completion_price": "0", "max_completion_tokens": 8192},
                        {"id": "vendor/a2:free", "prompt_price": "0", "completion_price": "0"},
                    ],
                },
                {
                    "id": "account-two",
                    "api_key_encrypted": "encrypted-two",
                    "models": [
                        {"id": "vendor/b1:free", "prompt_price": "0", "completion_price": "0"},
                        {"id": "vendor/b2:free", "prompt_price": "0", "completion_price": "0"},
                    ],
                },
            ],
        }

    monkeypatch.setattr(ai_build, "_free_provider_pool", lambda: [])
    monkeypatch.setattr(ai_build, "AsyncSessionLocal", lambda: FakeSession())
    monkeypatch.setattr(ai_providers, "_read_config", fake_read_config)
    monkeypatch.setattr(ai_providers, "_decrypt", lambda value: "secret-for-" + value)

    pool = await ai_build._load_free_provider_pool()
    assert [item["id"] for item in pool] == [
        "openrouter:account-one:vendor/a1:free",
        "openrouter:account-two:vendor/b1:free",
        "openrouter:account-one:vendor/a2:free",
        "openrouter:account-two:vendor/b2:free",
    ]
    assert pool[0]["api_key"] != pool[1]["api_key"]
    assert pool[0]["max_output_tokens"] == 8192
    assert all(item["model"].endswith(":free") for item in pool)


@pytest.mark.asyncio
async def test_rejected_key_is_skipped_without_blocking_other_account(monkeypatch):
    monkeypatch.setattr(ai_build, "get_settings", lambda: SimpleNamespace(AI_FREE_MODELS_ONLY=True))
    async def fake_pool_loader():
        return _fake_pool()

    monkeypatch.setattr(ai_build, "_load_free_provider_pool", fake_pool_loader)
    calls = []

    async def fake_single(system_prompt, user_payload, max_tokens, response_model, model_override):
        active = ai_build.ACTIVE_AI_PROVIDER.get()
        calls.append(active["id"])
        if active["key_id"] == "account-one":
            raise HTTPException(status_code=401, detail="key rejected")
        return {"ok": True}

    monkeypatch.setattr(ai_build, "_ask_model_single_provider", fake_single)
    ai_build.AI_PROVIDER_COOLDOWNS.clear()
    result = await ai_build._ask_model("system", {"input": "test"})
    assert result == {"ok": True}
    assert calls == ["route-one-a", "route-two-a"]
    assert "openrouter-key:account-one" in ai_build.AI_PROVIDER_COOLDOWNS
    assert ai_build.ACTIVE_AI_PROVIDER.get() is None


def _fake_pool():
    return [
        {
            "id": "route-one-a",
            "key_id": "account-one",
            "kind": "openai-compatible",
            "base_url": "https://openrouter.ai/api/v1",
            "model": "vendor/a:free",
            "api_key": "key-one",
            "max_output_tokens": 16384,
        },
        {
            "id": "route-one-b",
            "key_id": "account-one",
            "kind": "openai-compatible",
            "base_url": "https://openrouter.ai/api/v1",
            "model": "vendor/b:free",
            "api_key": "key-one",
            "max_output_tokens": 16384,
        },
        {
            "id": "route-two-a",
            "key_id": "account-two",
            "kind": "openai-compatible",
            "base_url": "https://openrouter.ai/api/v1",
            "model": "vendor/a:free",
            "api_key": "key-two",
            "max_output_tokens": 16384,
        },
    ]


@pytest.mark.asyncio
async def test_update_endpoint_saves_two_encrypted_keys_and_catalogues(monkeypatch):
    saved = {}
    async def fake_read(db):
        return {"version": 2, "keys": []}

    async def fake_check(api_key):
        return {
            "models": [
                {
                    "id": "vendor/model:free",
                    "name": "Free route",
                    "prompt_price": "0",
                    "completion_price": "0",
                    "max_completion_tokens": 16384,
                }
            ],
            "usage": {"available": True, "remaining": 12},
            "status": "ready",
            "last_checked_at": "2026-11-30T00:00:00+00:00",
            "last_error": None,
        }

    def fake_encrypt(value):
        return "encrypted::" + value[::-1]

    async def fake_save(db, config):
        saved.update(config)

    monkeypatch.setattr(ai_providers, "_read_config", fake_read)
    monkeypatch.setattr(ai_providers, "_check_key", fake_check)
    monkeypatch.setattr(ai_providers, "_encrypt", fake_encrypt)
    monkeypatch.setattr(ai_providers, "_save_config", fake_save)

    payload = ai_providers.ProviderPoolUpdate(keys=[
        ai_providers.ProviderKeyInput(label="Personal key", api_key="secret-key-one"),
        ai_providers.ProviderKeyInput(label="Backup key", api_key="secret-key-two"),
    ])
    result = await ai_providers.update_provider_pool(payload, db=object())

    assert result["saved"] is True
    assert result["key_count"] == 2
    assert len(saved["keys"]) == 2
    assert saved["keys"][0]["api_key_encrypted"] == "encrypted::eno-yek-terces"
    assert saved["keys"][1]["api_key_encrypted"] == "encrypted::owt-yek-terces"
    assert "secret-key-one" not in str(saved)
    assert "secret-key-two" not in str(saved)


@pytest.mark.asyncio
async def test_update_endpoint_rejects_duplicate_credentials_without_saving(monkeypatch):
    saved = False

    async def fake_read(db):
        return {"version": 2, "keys": []}

    async def fake_check(api_key):
        return {"models": [], "usage": {"available": False}, "status": "no_free_models"}

    async def fake_save(db, config):
        nonlocal saved
        saved = True

    monkeypatch.setattr(ai_providers, "_read_config", fake_read)
    monkeypatch.setattr(ai_providers, "_check_key", fake_check)
    monkeypatch.setattr(ai_providers, "_encrypt", lambda value: "encrypted")
    monkeypatch.setattr(ai_providers, "_save_config", fake_save)

    payload = ai_providers.ProviderPoolUpdate(keys=[
        ai_providers.ProviderKeyInput(label="First key", api_key="same-key"),
        ai_providers.ProviderKeyInput(label="Second key", api_key="same-key"),
    ])
    with pytest.raises(HTTPException) as error:
        await ai_providers.update_provider_pool(payload, db=object())
    assert error.value.status_code == 422
    assert "duplicate" in error.value.detail.lower()
    assert saved is False


@pytest.mark.asyncio
async def test_legacy_single_key_config_migrates_without_losing_free_models():
    import json

    row = SimpleNamespace(value=json.dumps({
        "api_key_encrypted": "legacy-ciphertext",
        "enabled_models": ["vendor/old-free-model:free", "vendor/paid-model"],
        "priority": ["vendor/old-free-model:free"],
        "model_limits": {"vendor/old-free-model:free": 4096},
    }))

    class FakeResult:
        def scalar_one_or_none(self):
            return row

    class FakeDb:
        async def execute(self, statement):
            return FakeResult()

    migrated = await ai_providers._read_config(FakeDb())
    assert migrated["version"] == 2
    assert len(migrated["keys"]) == 1
    assert migrated["keys"][0]["api_key_encrypted"] == "legacy-ciphertext"
    assert migrated["keys"][0]["models"][0]["id"] == "vendor/old-free-model:free"
    assert migrated["keys"][0]["models"][0]["max_completion_tokens"] == 4096
    assert all(model["id"].endswith(":free") for model in migrated["keys"][0]["models"])


def test_public_key_response_masks_secret_and_excludes_plaintext(monkeypatch):
    monkeypatch.setattr(ai_providers, "_decrypt", lambda encrypted: "sk-or-private-1234")
    entry = {
        "id": "key-id",
        "label": "Primary",
        "api_key_encrypted": "ciphertext",
        "models": [{
            "id": "vendor/free:free",
            "name": "Free route",
            "prompt_price": "0",
            "completion_price": "0",
        }],
    }
    public = ai_providers._public_key(entry, {}, ai_providers.datetime.now(ai_providers.timezone.utc))
    assert public["masked_key"].endswith("1234")
    assert "api_key" not in public
    assert "sk-or-private-1234" not in str(public)

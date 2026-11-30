"""Admin-only management for up to ten independent OpenRouter API keys.

Credentials are encrypted at rest. Only zero-priced OpenRouter models explicitly
suffixed with :free are exposed to the inference router.
"""
import asyncio
import base64
import hashlib
import json
import logging
import uuid
from datetime import datetime, timezone
from typing import Annotated

import httpx
from cryptography.fernet import Fernet, InvalidToken
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.database import get_db
from app.core.rbac import require_role
from app.models.platform_setting import PlatformSetting

logger = logging.getLogger(__name__)
router = APIRouter(
    prefix="/admin/ai-providers",
    tags=["admin:ai-providers"],
    dependencies=[Depends(require_role("admin", "super_admin"))],
)
SETTING_KEY = "ai_provider_pool_v1"
OPENROUTER_BASE = "https://openrouter.ai/api/v1"
MAX_PROVIDER_KEYS = 10
MAX_OUTPUT_TOKENS = 16384


def _cipher() -> Fernet:
    secret = get_settings().SECRET_KEY.encode()
    key = base64.urlsafe_b64encode(hashlib.sha256(secret + b"zorvi-ai-provider-pool-v1").digest())
    return Fernet(key)


def _encrypt(value: str) -> str:
    return _cipher().encrypt(value.encode()).decode()


def _decrypt(value: str) -> str:
    try:
        return _cipher().decrypt(value.encode()).decode()
    except (InvalidToken, ValueError):
        raise HTTPException(
            status_code=500,
            detail="Saved provider credentials cannot be decrypted. Check the server SECRET_KEY.",
        )


def _empty_config() -> dict:
    return {"version": 2, "keys": []}


async def _read_config(db: AsyncSession) -> dict:
    result = await db.execute(select(PlatformSetting).where(PlatformSetting.key == SETTING_KEY))
    row = result.scalar_one_or_none()
    if not row or not row.value:
        return _empty_config()
    try:
        value = json.loads(row.value)
    except (TypeError, ValueError):
        logger.error("AI provider pool setting contains invalid JSON")
        return _empty_config()
    if not isinstance(value, dict):
        return _empty_config()

    # Backward-compatible migration of the previous single-key configuration.
    # The already verified free-model IDs are retained until the admin refreshes.
    if isinstance(value.get("api_key_encrypted"), str) and value.get("api_key_encrypted"):
        old_models = value.get("enabled_models") or []
        limits = value.get("model_limits") or {}
        models = [
            {
                "id": model,
                "name": model,
                "context_length": None,
                "max_completion_tokens": limits.get(model, MAX_OUTPUT_TOKENS),
                "prompt_price": "0",
                "completion_price": "0",
            }
            for model in old_models
            if isinstance(model, str) and model.endswith(":free")
        ]
        return {
            "version": 2,
            "keys": [{
                "id": "legacy-" + hashlib.sha256(value["api_key_encrypted"].encode()).hexdigest()[:12],
                "label": "Migrated OpenRouter key",
                "api_key_encrypted": value["api_key_encrypted"],
                "models": models,
                "usage": {"available": False},
                "status": "needs_refresh",
                "last_checked_at": None,
                "last_error": None,
            }],
        }

    keys = value.get("keys")
    if not isinstance(keys, list):
        return _empty_config()
    return {"version": 2, "keys": [item for item in keys if isinstance(item, dict)][:MAX_PROVIDER_KEYS]}


async def _save_config(db: AsyncSession, config: dict) -> None:
    result = await db.execute(select(PlatformSetting).where(PlatformSetting.key == SETTING_KEY))
    row = result.scalar_one_or_none()
    encoded = json.dumps(config, separators=(",", ":"))
    if row:
        row.value = encoded
    else:
        db.add(PlatformSetting(
            key=SETTING_KEY,
            value=encoded,
            description="Encrypted multi-key OpenRouter free-model provider pool",
        ))
    await db.commit()


def _safe_token_limit(value) -> int:
    try:
        return max(1, min(MAX_OUTPUT_TOKENS, int(value or MAX_OUTPUT_TOKENS)))
    except (TypeError, ValueError, OverflowError):
        return MAX_OUTPUT_TOKENS


async def _catalogue(api_key: str) -> list[dict]:
    """Return only OpenRouter models explicitly identified as free and zero-priced."""
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.get(
                f"{OPENROUTER_BASE}/models",
                headers={"Authorization": f"Bearer {api_key}"},
            )
            response.raise_for_status()
            payload = response.json()
            data = payload.get("data", []) if isinstance(payload, dict) else []
            if not isinstance(data, list):
                raise ValueError("Invalid catalogue shape")
    except httpx.HTTPStatusError as exc:
        status = exc.response.status_code
        if status in (401, 403):
            raise HTTPException(status_code=400, detail="OpenRouter rejected this API key. Check this key and try again.")
        raise HTTPException(status_code=502, detail=f"OpenRouter model catalogue returned HTTP {status}.")
    except (httpx.HTTPError, ValueError, TypeError):
        raise HTTPException(status_code=502, detail="Could not read the OpenRouter model catalogue.")

    models = []
    for item in data:
        if not isinstance(item, dict):
            continue
        model_id = str(item.get("id") or "").strip()
        pricing = item.get("pricing") or {}
        if not model_id.endswith(":free") or not isinstance(pricing, dict):
            continue
        try:
            free = float(pricing.get("prompt", -1)) == 0 and float(pricing.get("completion", -1)) == 0
        except (TypeError, ValueError, OverflowError):
            free = False
        if not free:
            continue
        top_provider = item.get("top_provider") or {}
        models.append({
            "id": model_id,
            "name": str(item.get("name") or model_id)[:180],
            "context_length": item.get("context_length"),
            "max_completion_tokens": _safe_token_limit(top_provider.get("max_completion_tokens")),
            "prompt_price": "0",
            "completion_price": "0",
        })
    return sorted(models, key=lambda item: item["id"].lower())


async def _key_usage(api_key: str) -> dict:
    try:
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.get(
                f"{OPENROUTER_BASE}/key",
                headers={"Authorization": f"Bearer {api_key}"},
            )
        if response.status_code != 200:
            return {"available": False}
        payload = response.json()
        data = payload.get("data", {}) if isinstance(payload, dict) else {}
        if not isinstance(data, dict):
            return {"available": False}
        limit = data.get("limit")
        usage = data.get("usage")
        remaining = data.get("limit_remaining")
        if remaining is None and limit is not None and usage is not None:
            remaining = max(0, float(limit) - float(usage))
        return {
            "available": True,
            "label": data.get("label"),
            "is_free_tier": data.get("is_free_tier"),
            "limit": limit,
            "usage": usage,
            "remaining": remaining,
            "limit_reset": data.get("limit_reset"),
            "rate_limit": data.get("rate_limit"),
        }
    except (httpx.HTTPError, ValueError, TypeError, OverflowError):
        return {"available": False}


def _public_key(entry: dict, cooldowns: dict, now: datetime) -> dict:
    encrypted = entry.get("api_key_encrypted") or ""
    api_key = _decrypt(encrypted) if encrypted else ""
    models = [
        model for model in (entry.get("models") or [])
        if isinstance(model, dict)
        and str(model.get("id") or "").endswith(":free")
        and str(model.get("prompt_price", "0")) == "0"
        and str(model.get("completion_price", "0")) == "0"
    ]
    model_status = {}
    for model in models:
        model_id = str(model.get("id") or "")
        until = cooldowns.get(f"openrouter:{entry.get('id')}:{model_id}")
        if until:
            model_status[model_id] = {
                "cooldown_until": until.isoformat(),
                "cooling_down": until > now,
            }
    key_cooldown = cooldowns.get(f"openrouter-key:{entry.get('id')}")
    return {
        "id": entry.get("id"),
        "label": entry.get("label") or "OpenRouter key",
        "masked_key": ("••••••••" + api_key[-4:]) if api_key else "",
        "models": models,
        "model_count": len(models),
        "usage": entry.get("usage") or {"available": False},
        "status": entry.get("status") or ("ready" if models else "needs_refresh"),
        "last_checked_at": entry.get("last_checked_at"),
        "last_error": entry.get("last_error"),
        "key_cooling_down": bool(key_cooldown and key_cooldown > now),
        "key_cooldown_until": key_cooldown.isoformat() if key_cooldown else None,
        "model_status": model_status,
    }


class ProviderKeyInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str | None = Field(default=None, max_length=64)
    label: str = Field(default="OpenRouter key", min_length=1, max_length=64)
    api_key: str | None = Field(default=None, max_length=500)


class ProviderPoolUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    keys: list[ProviderKeyInput] = Field(default_factory=list, max_length=MAX_PROVIDER_KEYS)


async def _check_key(api_key: str) -> dict:
    models, usage = await asyncio.gather(_catalogue(api_key), _key_usage(api_key))
    return {
        "models": models,
        "usage": usage,
        "status": "ready" if models else "no_free_models",
        "last_checked_at": datetime.now(timezone.utc).isoformat(),
        "last_error": None,
    }


@router.get("")
async def get_provider_pool(db: Annotated[AsyncSession, Depends(get_db)]):
    config = await _read_config(db)
    from app.api.v1.ai_build import AI_PROVIDER_COOLDOWNS

    now = datetime.now(timezone.utc)
    keys = [_public_key(entry, AI_PROVIDER_COOLDOWNS, now) for entry in config["keys"]]
    return {
        "configured": bool(keys),
        "max_keys": MAX_PROVIDER_KEYS,
        "key_count": len(keys),
        "total_free_models": sum(item["model_count"] for item in keys),
        "keys": keys,
    }


@router.put("")
async def update_provider_pool(
    payload: ProviderPoolUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    config = await _read_config(db)
    current = {str(item.get("id")): item for item in config["keys"] if item.get("id")}
    seen_ids: set[str] = set()
    seen_fingerprints: set[str] = set()
    prepared: list[dict] = []

    # Resolve IDs and credentials, and reject duplicates before making network calls.
    for index, supplied in enumerate(payload.keys, start=1):
        entry_id = supplied.id or str(uuid.uuid4())
        if entry_id in seen_ids:
            raise HTTPException(status_code=422, detail="The same provider key was submitted more than once.")
        seen_ids.add(entry_id)
        existing = current.get(entry_id)
        if supplied.id and existing is None:
            raise HTTPException(status_code=422, detail="One submitted provider key no longer exists. Reload and try again.")

        entered_key = (supplied.api_key or "").strip()
        if entered_key:
            api_key = entered_key
            encrypted = ""
            needs_check = True
        elif existing:
            encrypted = str(existing.get("api_key_encrypted") or "")
            if not encrypted:
                raise HTTPException(status_code=422, detail="A saved key is missing its encrypted credential. Enter it again.")
            api_key = _decrypt(encrypted)
            needs_check = False
        else:
            raise HTTPException(status_code=422, detail=f"Enter an API key for slot {index}.")

        fingerprint = hashlib.sha256(api_key.encode()).hexdigest()
        if fingerprint in seen_fingerprints:
            raise HTTPException(status_code=422, detail="Duplicate API keys are not useful. Each slot must contain a different key.")
        seen_fingerprints.add(fingerprint)

        label = supplied.label.strip()
        if not label:
            raise HTTPException(status_code=422, detail=f"Add a label for provider key {index}.")
        prepared.append({
            "id": entry_id,
            "label": label,
            "api_key": api_key,
            "encrypted": encrypted,
            "needs_check": needs_check,
            "existing": existing,
            "slot": index,
        })

    # Validate changed credentials concurrently, but cap outbound requests to
    # five accounts at a time. Existing saved credentials are not re-queried.
    semaphore = asyncio.Semaphore(5)

    async def validate(item: dict) -> tuple[dict, str]:
        if not item["needs_check"]:
            existing = item["existing"]
            checked = {
                "models": existing.get("models") or [],
                "usage": existing.get("usage") or {"available": False},
                "status": existing.get("status") or "needs_refresh",
                "last_checked_at": existing.get("last_checked_at"),
                "last_error": existing.get("last_error"),
            }
            return checked, item["encrypted"]
        async with semaphore:
            checked = await _check_key(item["api_key"])
        return checked, _encrypt(item["api_key"])

    validation_results = await asyncio.gather(
        *(validate(item) for item in prepared),
        return_exceptions=True,
    )

    updated: list[dict] = []
    for item, outcome in zip(prepared, validation_results, strict=True):
        if isinstance(outcome, asyncio.CancelledError):
            raise outcome
        if isinstance(outcome, Exception):
            if isinstance(outcome, HTTPException):
                detail = str(outcome.detail)
                raise HTTPException(
                    status_code=outcome.status_code,
                    detail=f"Key slot {item['slot']} ({item['label']}): {detail}",
                ) from outcome
            logger.error("Unexpected provider validation failure for slot %s (%s)", item["slot"], type(outcome).__name__)
            raise HTTPException(
                status_code=502,
                detail=f"Could not validate key slot {item['slot']} ({item['label']}). No provider changes were saved.",
            ) from outcome
        checked, encrypted = outcome
        updated.append({
            "id": item["id"],
            "label": item["label"],
            "api_key_encrypted": encrypted,
            **checked,
        })

    # Commit the complete set only after every new/replacement credential passes.
    await _save_config(db, {"version": 2, "keys": updated})
    total_models = sum(len(item.get("models") or []) for item in updated)
    return {
        "saved": True,
        "key_count": len(updated),
        "total_free_models": total_models,
        "message": f"Saved {len(updated)} separate OpenRouter key(s). Only verified free models are enabled.",
    }


@router.post("/refresh")
async def refresh_provider_catalogue(db: Annotated[AsyncSession, Depends(get_db)]):
    config = await _read_config(db)
    if not config["keys"]:
        raise HTTPException(status_code=409, detail="Add at least one OpenRouter API key first.")
    from app.api.v1.ai_build import AI_PROVIDER_COOLDOWNS

    async def refresh_one(entry: dict) -> dict:
        try:
            checked = await _check_key(_decrypt(entry["api_key_encrypted"]))
            AI_PROVIDER_COOLDOWNS.pop(f"openrouter-key:{entry.get('id')}", None)
            return {**entry, **checked}
        except HTTPException as exc:
            return {
                **entry,
                "status": "error",
                "last_error": str(exc.detail)[:240],
                "last_checked_at": datetime.now(timezone.utc).isoformat(),
            }

    # Ten requests per account run concurrently; one failing key does not block
    # refresh of the other independently supplied accounts.
    keys = await asyncio.gather(*(refresh_one(entry) for entry in config["keys"]))
    await _save_config(db, {"version": 2, "keys": keys})
    from app.api.v1.ai_build import AI_PROVIDER_COOLDOWNS

    now = datetime.now(timezone.utc)
    public_keys = [_public_key(entry, AI_PROVIDER_COOLDOWNS, now) for entry in keys]
    return {
        "keys": public_keys,
        "key_count": len(public_keys),
        "total_free_models": sum(item["model_count"] for item in public_keys),
        "ready_keys": sum(item["status"] == "ready" for item in public_keys),
    }


@router.post("/test")
async def test_provider_pool(db: Annotated[AsyncSession, Depends(get_db)]):
    config = await _read_config(db)
    if not config["keys"]:
        raise HTTPException(status_code=409, detail="Add and save at least one OpenRouter API key first.")
    from app.api.v1.ai_build import AI_PROVIDER_COOLDOWNS

    async def test_one(entry: dict) -> dict:
        try:
            checked = await _check_key(_decrypt(entry["api_key_encrypted"]))
            AI_PROVIDER_COOLDOWNS.pop(f"openrouter-key:{entry.get('id')}", None)
            return {
                "id": entry.get("id"),
                "label": entry.get("label"),
                "connected": True,
                "free_models_found": len(checked["models"]),
                "usage": checked["usage"],
                "status": checked["status"],
            }
        except HTTPException as exc:
            return {
                "id": entry.get("id"),
                "label": entry.get("label"),
                "connected": False,
                "free_models_found": 0,
                "status": "error",
                "error": str(exc.detail)[:240],
            }

    results = await asyncio.gather(*(test_one(entry) for entry in config["keys"]))
    return {
        "tested_keys": len(results),
        "connected_keys": sum(item["connected"] for item in results),
        "results": results,
        "note": "This validates key access and the model catalogue. It does not guarantee an inference route has live capacity.",
    }

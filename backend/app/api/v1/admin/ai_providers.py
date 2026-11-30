"""Admin-only OpenRouter free-model pool management."""
import base64
import hashlib
import json
import logging
from datetime import datetime, timezone
from typing import Annotated

import httpx
from cryptography.fernet import Fernet, InvalidToken
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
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
        raise HTTPException(status_code=500, detail="Saved provider credentials cannot be decrypted. Check the server SECRET_KEY.")


async def _read_config(db: AsyncSession) -> dict:
    result = await db.execute(select(PlatformSetting).where(PlatformSetting.key == SETTING_KEY))
    row = result.scalar_one_or_none()
    if not row or not row.value:
        return {"api_key_encrypted": "", "enabled_models": [], "priority": []}
    try:
        value = json.loads(row.value)
        return value if isinstance(value, dict) else {"api_key_encrypted": "", "enabled_models": [], "priority": []}
    except ValueError:
        return {"api_key_encrypted": "", "enabled_models": [], "priority": []}


async def _save_config(db: AsyncSession, config: dict) -> None:
    result = await db.execute(select(PlatformSetting).where(PlatformSetting.key == SETTING_KEY))
    row = result.scalar_one_or_none()
    encoded = json.dumps(config, separators=(",", ":"))
    if row:
        row.value = encoded
    else:
        db.add(PlatformSetting(key=SETTING_KEY, value=encoded, description="Encrypted OpenRouter free-model pool configuration"))
    await db.commit()


async def _catalogue(api_key: str) -> list[dict]:
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.get(f"{OPENROUTER_BASE}/models", headers={"Authorization": f"Bearer {api_key}"})
            response.raise_for_status()
            data = response.json().get("data", [])
    except httpx.HTTPStatusError as exc:
        status = exc.response.status_code
        if status in (401, 403):
            raise HTTPException(status_code=400, detail="OpenRouter rejected this API key. Check the key and try again.")
        raise HTTPException(status_code=502, detail=f"OpenRouter model catalogue returned HTTP {status}.")
    except (httpx.HTTPError, ValueError):
        raise HTTPException(status_code=502, detail="Could not reach the OpenRouter model catalogue.")
    models = []
    for item in data:
        if not isinstance(item, dict):
            continue
        model_id = str(item.get("id") or "")
        pricing = item.get("pricing") or {}
        # Fail closed: only model IDs explicitly marked :free AND zero-priced
        # for both prompt and completion are eligible for automatic execution.
        if not model_id.endswith(":free"):
            continue
        try:
            free = float(pricing.get("prompt", -1)) == 0 and float(pricing.get("completion", -1)) == 0
        except (TypeError, ValueError):
            free = False
        if not free:
            continue
        models.append({
            "id": model_id,
            "name": str(item.get("name") or model_id),
            "context_length": item.get("context_length"),
            "max_completion_tokens": (item.get("top_provider") or {}).get("max_completion_tokens"),
            "prompt_price": str(pricing.get("prompt", "0")),
            "completion_price": str(pricing.get("completion", "0")),
        })
    return sorted(models, key=lambda item: item["id"].lower())


async def _key_usage(api_key: str) -> dict:
    try:
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.get(f"{OPENROUTER_BASE}/key", headers={"Authorization": f"Bearer {api_key}"})
        if response.status_code != 200:
            return {"available": False}
        data = response.json().get("data", {})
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
    except (httpx.HTTPError, ValueError, TypeError):
        return {"available": False}


class ProviderPoolUpdate(BaseModel):
    api_key: str | None = Field(default=None, max_length=500)
    enabled_models: list[str] = Field(default_factory=list)
    priority: list[str] = Field(default_factory=list)


@router.get("")
async def get_provider_pool(db: Annotated[AsyncSession, Depends(get_db)]):
    config = await _read_config(db)
    encrypted = config.get("api_key_encrypted") or ""
    if not encrypted:
        return {"configured": False, "masked_key": "", "models": [], "enabled_models": [], "priority": [], "usage": {"available": False}}
    api_key = _decrypt(encrypted)
    models = await _catalogue(api_key)
    enabled = [model for model in config.get("enabled_models", []) if model in {item["id"] for item in models}]
    usage = await _key_usage(api_key)
    from app.api.v1.ai_build import AI_PROVIDER_COOLDOWNS
    now = datetime.now(timezone.utc)
    model_status = {
        model: {"cooldown_until": until.isoformat(), "cooling_down": until > now}
        for model in config.get("enabled_models", [])
        if (until := AI_PROVIDER_COOLDOWNS.get("openrouter:" + model)) is not None
    }
    return {"configured": True, "masked_key": "••••••••" + api_key[-4:], "models": models, "enabled_models": enabled, "priority": config.get("priority", []), "usage": usage, "model_status": model_status}


@router.put("")
async def update_provider_pool(payload: ProviderPoolUpdate, db: Annotated[AsyncSession, Depends(get_db)]):
    config = await _read_config(db)
    api_key = payload.api_key.strip() if payload.api_key and payload.api_key.strip() else (_decrypt(config["api_key_encrypted"]) if config.get("api_key_encrypted") else "")
    if not api_key:
        raise HTTPException(status_code=422, detail="Enter your OpenRouter API key.")
    models = await _catalogue(api_key)
    allowed = {item["id"] for item in models}
    invalid = [model for model in payload.enabled_models if model not in allowed]
    if invalid:
        raise HTTPException(status_code=422, detail="Only models currently verified as free by OpenRouter can be enabled.")
    # One OpenRouter key exposes the account's full model catalogue. Automatically
    # enable every model verified as free; admins do not need to select models one by one.
    enabled = [item["id"] for item in models]
    priority = enabled.copy()
    model_limits = {
        item["id"]: max(1024, min(16384, int(item.get("max_completion_tokens") or 16384)))
        for item in models if item["id"] in enabled
    }
    await _save_config(db, {
        "api_key_encrypted": _encrypt(api_key),
        "enabled_models": enabled,
        "priority": priority,
        "model_limits": model_limits,
    })
    return {"saved": True, "enabled_count": len(enabled), "message": "Free-only provider pool saved."}


@router.post("/refresh")
async def refresh_provider_catalogue(db: Annotated[AsyncSession, Depends(get_db)]):
    config = await _read_config(db)
    if not config.get("api_key_encrypted"):
        raise HTTPException(status_code=409, detail="Add and save an OpenRouter API key first.")
    api_key = _decrypt(config["api_key_encrypted"])
    models = await _catalogue(api_key)
    # Refresh automatically adds newly listed free models and removes models
    # that are no longer verified free. Keep catalogue order as failover priority.
    enabled = [item["id"] for item in models]
    model_limits = {
        item["id"]: max(1024, min(16384, int(item.get("max_completion_tokens") or 16384)))
        for item in models
    }
    await _save_config(db, {
        **config,
        "enabled_models": enabled,
        "priority": enabled.copy(),
        "model_limits": model_limits,
    })
    return {"models": models, "enabled_models": enabled, "usage": await _key_usage(api_key)}


@router.post("/test")
async def test_provider_pool(db: Annotated[AsyncSession, Depends(get_db)]):
    config = await _read_config(db)
    if not config.get("api_key_encrypted"):
        raise HTTPException(status_code=409, detail="Save an OpenRouter API key first.")
    api_key = _decrypt(config["api_key_encrypted"])
    models = await _catalogue(api_key)
    usage = await _key_usage(api_key)
    return {"connected": True, "free_models_found": len(models), "enabled_count": len(config.get("enabled_models", [])), "usage": usage}

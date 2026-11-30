"""Admin-only APInex free-tier connection and model discovery."""
import json
import logging
from datetime import datetime, timezone
from typing import Annotated

import httpx
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.rbac import require_role
from app.models.platform_setting import PlatformSetting
from app.api.v1.admin.ai_providers import _decrypt, _encrypt

logger = logging.getLogger(__name__)
router = APIRouter(
    prefix="/admin/ai-providers/apinex",
    tags=["admin:ai-providers:apinex"],
    dependencies=[Depends(require_role("admin", "super_admin"))],
)
BASE = "https://api.apinex.bond/v1"
SETTING = "ai_provider_apinex_v1"


class APInexKeyInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    api_key: str = Field(min_length=8, max_length=500)


async def _read(db: AsyncSession) -> dict:
    result = await db.execute(select(PlatformSetting).where(PlatformSetting.key == SETTING))
    row = result.scalar_one_or_none()
    if not row or not row.value:
        return {}
    try:
        data = json.loads(row.value)
        return data if isinstance(data, dict) else {}
    except (ValueError, TypeError):
        return {}


async def _save(db: AsyncSession, value: dict) -> None:
    result = await db.execute(select(PlatformSetting).where(PlatformSetting.key == SETTING))
    row = result.scalar_one_or_none()
    encoded = json.dumps(value, separators=(",", ":"))
    if row:
        row.value = encoded
    else:
        db.add(PlatformSetting(key=SETTING, value=encoded, description="Encrypted APInex free-tier API credential and verified catalogue"))
    await db.commit()


async def _inspect(api_key: str) -> dict:
    headers = {"Authorization": f"Bearer {api_key}"}
    try:
        async with httpx.AsyncClient(timeout=25) as client:
            sub_response, models_response, balance_response = await __import__("asyncio").gather(
                client.get(f"{BASE}/subscription", headers=headers),
                client.get(f"{BASE}/models", headers=headers),
                client.get(f"{BASE}/balance", headers=headers),
            )
        if sub_response.status_code in (401, 403) or models_response.status_code in (401, 403):
            raise HTTPException(status_code=400, detail="APInex rejected this API key. Check the key in your APInex dashboard.")
        sub_response.raise_for_status()
        models_response.raise_for_status()
        subscription = sub_response.json()
        model_payload = models_response.json()
        balance = balance_response.json() if balance_response.status_code == 200 else {}
        if not isinstance(subscription, dict) or not isinstance(model_payload, dict):
            raise ValueError("Unexpected APInex response format")
        if subscription.get("allowed") is not True:
            raise HTTPException(status_code=403, detail="APInex currently reports that free/subscription requests are not allowed for this account.")
        data = model_payload.get("data", [])
        if not isinstance(data, list):
            raise ValueError("APInex model catalogue is not a list")
        free_models = []
        for item in data:
            if not isinstance(item, dict):
                continue
            model_id = str(item.get("id") or "").strip()
            # Fail closed: free/ prefix and allowFree=true are both required.
            if not model_id.startswith("free/") or item.get("allowFree") is not True:
                continue
            pricing = item.get("pricing") if isinstance(item.get("pricing"), dict) else {}
            try:
                prompt_price = float(pricing.get("prompt", pricing.get("input", -1)))
                completion_price = float(pricing.get("completion", pricing.get("output", -1)))
            except (TypeError, ValueError):
                continue
            if prompt_price != 0 or completion_price != 0:
                continue
            free_models.append({
                "id": model_id,
                "name": str(item.get("name") or model_id)[:180],
                "context_length": item.get("context_length"),
                "max_completion_tokens": min(16384, max(1, int(item.get("max_completion_tokens") or 8192))),
                "prompt_price": "0",
                "completion_price": "0",
                "allow_free": True,
            })
        if not free_models:
            raise HTTPException(status_code=502, detail="APInex returned no models that pass strict free-tier eligibility (free/ ID, allowFree=true, zero input/output price).")
        return {
            "models": sorted(free_models, key=lambda m: m["id"]),
            "subscription": {
                "mode": subscription.get("mode"),
                "plan": subscription.get("plan"),
                "allowed": subscription.get("allowed"),
                "token_limit": subscription.get("token_limit"),
                "tokens_used": subscription.get("tokens_used"),
                "tokens_remaining": subscription.get("tokens_remaining"),
                "resets_at_utc": subscription.get("resets_at_utc"),
                "expires_at_utc": subscription.get("expires_at_utc"),
            },
            "balance": {
                "balance_usd": balance.get("balance_usd"),
                "rpm": balance.get("rpm"),
            },
            "checked_at": datetime.now(timezone.utc).isoformat(),
        }
    except HTTPException:
        raise
    except httpx.HTTPStatusError as exc:
        raise HTTPException(status_code=502, detail=f"APInex returned HTTP {exc.response.status_code} while checking the account.") from exc
    except (httpx.HTTPError, ValueError, TypeError, OverflowError) as exc:
        logger.warning("APInex account check failed (%s)", type(exc).__name__)
        raise HTTPException(status_code=502, detail="Could not verify the APInex account or free-model catalogue.") from exc


@router.get("")
async def get_apinex(db: Annotated[AsyncSession, Depends(get_db)]):
    saved = await _read(db)
    if not saved.get("api_key_encrypted"):
        return {"configured": False, "models": [], "subscription": {}, "balance": {}}
    key = _decrypt(saved["api_key_encrypted"])
    return {"configured": True, "masked_key": "••••••••" + key[-4:], "models": saved.get("models", []),
            "subscription": saved.get("subscription", {}), "balance": saved.get("balance", {}),
            "checked_at": saved.get("checked_at"), "status": saved.get("status", "needs_refresh"),
            "last_error": saved.get("last_error")}


@router.put("")
async def save_apinex(payload: APInexKeyInput, db: Annotated[AsyncSession, Depends(get_db)]):
    api_key = payload.api_key.strip()
    if not api_key:
        raise HTTPException(status_code=422, detail="Enter an APInex API key.")
    checked = await _inspect(api_key)
    await _save(db, {"api_key_encrypted": _encrypt(api_key), **checked, "status": "ready", "last_error": None})
    return {"saved": True, "configured": True, "masked_key": "••••••••" + api_key[-4:],
            "model_count": len(checked["models"]), "subscription": checked["subscription"],
            "balance": checked["balance"], "checked_at": checked["checked_at"]}


@router.post("/refresh")
async def refresh_apinex(db: Annotated[AsyncSession, Depends(get_db)]):
    saved = await _read(db)
    if not saved.get("api_key_encrypted"):
        raise HTTPException(status_code=409, detail="Save an APInex API key first.")
    checked = await _inspect(_decrypt(saved["api_key_encrypted"]))
    await _save(db, {**saved, **checked, "status": "ready", "last_error": None})
    return {"refreshed": True, "model_count": len(checked["models"]), "subscription": checked["subscription"], "balance": checked["balance"], "checked_at": checked["checked_at"]}


@router.post("/test")
async def test_apinex(db: Annotated[AsyncSession, Depends(get_db)]):
    saved = await _read(db)
    if not saved.get("api_key_encrypted"):
        raise HTTPException(status_code=409, detail="Save an APInex API key first.")
    api_key = _decrypt(saved["api_key_encrypted"])
    checked = await _inspect(api_key)
    model = checked["models"][0]["id"]
    try:
        async with httpx.AsyncClient(timeout=45) as client:
            response = await client.post(f"{BASE}/chat/completions",
                headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                json={"model": model, "messages": [{"role": "user", "content": "Reply with exactly: ZORVI APINEX TEST OK"}], "max_tokens": 32})
        response.raise_for_status()
        body = response.json()
        content = body.get("choices", [{}])[0].get("message", {}).get("content")
        if not isinstance(content, str) or not content.strip():
            raise ValueError("Empty model response")
    except httpx.HTTPStatusError as exc:
        raise HTTPException(status_code=502, detail=f"APInex free-model inference test failed with HTTP {exc.response.status_code}.") from exc
    except (httpx.HTTPError, ValueError, TypeError, IndexError) as exc:
        raise HTTPException(status_code=502, detail="APInex inference test returned an invalid response.") from exc
    await _save(db, {**saved, **checked, "status": "ready", "last_error": None})
    return {"passed": True, "model": model, "response": content[:160], "subscription": checked["subscription"]}

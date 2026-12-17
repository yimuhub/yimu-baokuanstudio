# SPDX-License-Identifier: BUSL-1.1
"""团队/MCN 子账号协同与草稿三态审校工作流（V15.12.0）。

补齐能力矩阵中 Studio 级 `sub_accounts` 的真实业务逻辑：
1. 成员与权限分配：支持按团队/工作区添加子成员（admin / reviewer / writer），
   设置每日/周期积分限额与允许访问的工作区范围；
2. 草稿审校工作流：写手提交审校 (pending_review) → 主编审稿批注 →
   通过 (approved) 或退回修改 (changes_requested)，全过程审计留痕。
"""
from __future__ import annotations

import json
import re
import time
import uuid
from pathlib import Path
from typing import Any

from core import db

VALID_ROLES = {"admin", "reviewer", "writer"}
REVIEW_STATES = {"pending_review", "approved", "changes_requested"}


def _safe_id(raw: str, fallback: str = "default") -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9._-]", "_", str(raw or "").strip())
    return cleaned.strip("._") or fallback


def _team_dir(owner_id: str = "") -> Path:
    oid = _safe_id(owner_id or "default", "default")
    p = (db.DATA / "teams" / oid).resolve()
    p.mkdir(parents=True, exist_ok=True)
    return p


def _members_file(owner_id: str = "") -> Path:
    return _team_dir(owner_id) / "members.json"


def _reviews_file(owner_id: str = "") -> Path:
    return _team_dir(owner_id) / "reviews.json"


def _read_list(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []


def _write_list(path: Path, items: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")


def list_team_members(owner_id: str = "") -> list[dict[str, Any]]:
    return _read_list(_members_file(owner_id))


def upsert_team_member(
    *,
    owner_id: str = "",
    username: str,
    role: str = "writer",
    daily_credit_limit: int = 5000,
    workspace_ids: list[str] | None = None,
    can_export_skills: bool = False,
) -> dict[str, Any]:
    """新增或更新团队子成员及其角色、额度与工作区权限。"""
    uname = str(username or "").strip()
    if len(uname) < 2:
        raise ValueError("成员用户名至少 2 个字符")
    clean_role = (role or "writer").strip().lower()
    if clean_role not in VALID_ROLES:
        raise ValueError(f"不支持的角色：{clean_role}（可选 admin/reviewer/writer）")

    members = list_team_members(owner_id)
    now = int(time.time())
    existing = next((m for m in members if m.get("username") == uname), None)
    if existing:
        existing.update({
            "role": clean_role,
            "daily_credit_limit": max(0, int(daily_credit_limit or 0)),
            "workspace_ids": [str(w) for w in (workspace_ids or ["ws-default"]) if str(w).strip()],
            "can_export_skills": bool(can_export_skills) if clean_role != "admin" else True,
            "updated_at": now,
        })
        rec = existing
    else:
        rec = {
            "id": f"tm-{uuid.uuid4().hex[:8]}",
            "owner_id": owner_id or "default",
            "username": uname,
            "role": clean_role,
            "daily_credit_limit": max(0, int(daily_credit_limit or 0)),
            "workspace_ids": [str(w) for w in (workspace_ids or ["ws-default"]) if str(w).strip()],
            "can_export_skills": bool(can_export_skills) if clean_role != "admin" else True,
            "status": "active",
            "created_at": now,
            "updated_at": now,
        }
        members.append(rec)

    _write_list(_members_file(owner_id), members)
    return rec


def remove_team_member(*, owner_id: str = "", member_id: str) -> dict[str, Any]:
    members = list_team_members(owner_id)
    kept = [m for m in members if m.get("id") != member_id and m.get("username") != member_id]
    if len(kept) == len(members):
        raise FileNotFoundError(f"未找到成员：{member_id}")
    _write_list(_members_file(owner_id), kept)
    return {"ok": True, "removed": member_id, "remaining": len(kept)}


def resolve_member_role(username: str, owner_id: str = "") -> str:
    """按用户名解析成员角色；未登记默认按 writer/owner 兼容处理。"""
    members = list_team_members(owner_id)
    m = next((x for x in members if x.get("username") == username), None)
    return str(m.get("role") or "writer") if m else ""


def submit_draft_review(
    *,
    draft_id: str,
    submitted_by: str,
    note: str = "",
    owner_id: str = "",
    workspace_id: str = "",
) -> dict[str, Any]:
    """写手将草稿提交至主编/团队审校队列。"""
    draft = db.get_draft(draft_id)
    if not draft:
        raise FileNotFoundError(f"草稿不存在：{draft_id}")

    reviews = _read_list(_reviews_file(owner_id))
    now = int(time.time())
    rec = {
        "id": f"rev-{uuid.uuid4().hex[:8]}",
        "draft_id": draft_id,
        "draft_title": draft.get("title") or "未命名草稿",
        "workspace_id": workspace_id or draft.get("workspace_id") or "ws-default",
        "status": "pending_review",
        "submitted_by": submitted_by or "creator",
        "submit_note": str(note or "").strip()[:300],
        "reviewer": "",
        "review_comment": "",
        "history": [
            {"action": "submit", "actor": submitted_by or "creator", "note": str(note or "").strip(), "ts": now}
        ],
        "created_at": now,
        "updated_at": now,
    }
    reviews = [r for r in reviews if r.get("draft_id") != draft_id]
    reviews.insert(0, rec)
    _write_list(_reviews_file(owner_id), reviews[:100])
    return rec


def decide_draft_review(
    *,
    draft_id: str,
    decision: str,
    reviewer: str,
    comment: str = "",
    owner_id: str = "",
) -> dict[str, Any]:
    """主编对审校中草稿进行审批（approved / changes_requested）并记录批注。"""
    dec = (decision or "").strip().lower()
    if dec not in ("approved", "changes_requested"):
        raise ValueError("decision 仅支持 approved 或 changes_requested")

    reviews = _read_list(_reviews_file(owner_id))
    target = next((r for r in reviews if r.get("draft_id") == draft_id), None)
    now = int(time.time())
    if not target:
        draft = db.get_draft(draft_id)
        if not draft:
            raise FileNotFoundError(f"草稿不存在：{draft_id}")
        target = {
            "id": f"rev-{uuid.uuid4().hex[:8]}",
            "draft_id": draft_id,
            "draft_title": draft.get("title") or "未命名草稿",
            "workspace_id": draft.get("workspace_id") or "ws-default",
            "status": dec,
            "submitted_by": "",
            "submit_note": "",
            "history": [],
            "created_at": now,
        }
        reviews.insert(0, target)

    target["status"] = dec
    target["reviewer"] = reviewer or "reviewer"
    target["review_comment"] = str(comment or "").strip()[:500]
    target["updated_at"] = now
    hist = target.get("history") if isinstance(target.get("history"), list) else []
    hist.append({
        "action": dec,
        "actor": reviewer or "reviewer",
        "note": target["review_comment"],
        "ts": now,
    })
    target["history"] = hist[-20:]
    _write_list(_reviews_file(owner_id), reviews[:100])
    return target


def list_reviews(*, owner_id: str = "", status: str = "") -> list[dict[str, Any]]:
    items = _read_list(_reviews_file(owner_id))
    if status:
        return [r for r in items if r.get("status") == status]
    return items

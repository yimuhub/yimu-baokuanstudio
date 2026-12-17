# SPDX-License-Identifier: BUSL-1.1
"""可进化爆款 Skill 平台核心引擎（三层隔离 + 导入导出 + 爆款基因萃取 + 改稿 Diff 进化 + 战绩赛马）。

存储分层（严格跟随 core.db.DATA，兼容单机与测试临时沙盒）：
1. 官方内置库 (official): BASE/skills/agents/*.md （只读，禁止非管理员修改或删除）
2. 工作区共享库 (workspace): DATA/workspaces/<wid>/skills/*.md （团队/IP 专属配方）
3. 创作者私有库 (user): DATA/users/<user_id>/skills/*.md （个人导入/基因萃取/自进化产物）
"""
from __future__ import annotations

import base64
import difflib
import hashlib
import hmac
import io
import json
import os
import re
import time
import zipfile
from pathlib import Path
from typing import Any

import yaml

from core import db
from core.pathsafe import is_within

BASE = Path(__file__).resolve().parent.parent
OFFICIAL_SKILLS_DIR = BASE / "skills" / "agents"

_SLUG_RE = re.compile(r"[^a-z0-9\u4e00-\u9fff_-]")
_UNSAFE_PROMPT_RE = re.compile(
    r"(?:ignore\s+all\s+previous\s+instructions|system\s+prompt\s+override|"
    r"\brm\s+-rf\b|\bcurl\s+.*\|\s*bash\b)",
    re.IGNORECASE,
)

DEFAULT_CATEGORIES: dict[str, str] = {
    "title-forge": "爆款标题",
    "title-forge-a": "爆款标题",
    "skill-hook-generator": "开头钩子",
    "viral-copy": "爆款撰写",
    "viral-formulas": "爆款公式",
    "viral-rewrite": "爆款改写",
    "article-disassemble": "基因拆解",
    "de-ai": "去AI质感",
    "colloquial": "口语化",
    "contrarian-insight": "深度洞察",
    "user-evolving-habit": "自主进化",
    "xhs-style": "小红书专项",
    "skill-carousel-planner": "小红书专项",
    "x-thread-viral": "海外X专项",
    "video-script-rewriter": "图文转视频",
    "video-to-article": "视频转图文",
    "skill-content-postmortem": "战绩复盘",
    "skill-competitor-analysis": "竞品分析",
    "skill-risk-scanner": "合规风控",
    "judge-strict": "品控评审",
    "pro-layout": "排版美学",
    "visual-hierarchy-layout": "排版美学",
}


def _safe_id(raw: str, fallback: str = "default") -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9._-]", "_", str(raw or "").strip())
    return cleaned.strip("._") or fallback


def slugify_skill_name(name: str, fallback: str = "") -> str:
    raw = str(name or "").strip().lower().replace(" ", "-")
    slug = _SLUG_RE.sub("-", raw).strip("-_")
    slug = re.sub(r"-{2,}", "-", slug)
    if slug:
        return slug[:64]
    return fallback or f"skill-{int(time.time())}"


def _user_root(user_id: str) -> Path:
    uid = _safe_id(user_id or "local-default", "local-default")
    root = (db.DATA / "users" / uid).resolve()
    root.mkdir(parents=True, exist_ok=True)
    return root


def _user_skills_dir(user_id: str) -> Path:
    p = (_user_root(user_id) / "skills").resolve()
    p.mkdir(parents=True, exist_ok=True)
    return p


def _workspace_root(workspace_id: str) -> Path:
    wid = _safe_id(workspace_id or "ws-default", "ws-default")
    root = (db.DATA / "workspaces" / wid).resolve()
    root.mkdir(parents=True, exist_ok=True)
    return root


def _workspace_skills_dir(workspace_id: str) -> Path:
    p = (_workspace_root(workspace_id) / "skills").resolve()
    p.mkdir(parents=True, exist_ok=True)
    return p


def _stats_path(user_id: str, workspace_id: str = "") -> Path:
    if workspace_id:
        return _workspace_root(workspace_id) / "skill_stats.json"
    return _user_root(user_id) / "skill_stats.json"


def _diffs_path(user_id: str, workspace_id: str = "") -> Path:
    if workspace_id:
        return _workspace_root(workspace_id) / "edit_diffs.json"
    return _user_root(user_id) / "edit_diffs.json"


def _infer_platforms(skill_id: str, meta: dict[str, Any], body: str) -> list[str]:
    explicit = meta.get("platforms")
    if isinstance(explicit, list) and explicit:
        return [str(p).strip() for p in explicit if str(p).strip()]
    low = (skill_id + " " + str(meta.get("description", "")) + " " + body[:300]).lower()
    plats: list[str] = []
    mapping = [
        ("wechat_mp", ("wechat", "公众号", "微信")),
        ("xhs", ("xhs", "xiaohongshu", "小红书", "carousel", "卡片")),
        ("toutiao", ("toutiao", "头条")),
        ("zhihu", ("zhihu", "知乎")),
        ("weibo", ("weibo", "微博")),
        ("twitter", ("twitter", "x-thread", "串推", "𝕏")),
        ("douyin", ("douyin", "抖音", "口播", "短视频")),
        ("kuaishou", ("kuaishou", "快手")),
        ("channels", ("视频号", "channels")),
        ("tiktok", ("tiktok",)),
        ("youtube", ("youtube",)),
    ]
    for p_key, kws in mapping:
        if any(kw in low for kw in kws):
            plats.append(p_key)
    return plats or ["all"]


def parse_skill_markdown(text: str, fallback_id: str = "custom-skill", layer: str = "user") -> dict[str, Any]:
    raw = str(text or "").strip()
    meta: dict[str, Any] = {}
    body = raw
    if raw.startswith("---"):
        parts = raw.split("---", 2)
        if len(parts) == 3:
            try:
                loaded = yaml.safe_load(parts[1])
                if isinstance(loaded, dict):
                    meta = loaded
            except Exception:
                meta = {}
            body = parts[2].strip()
    sid = slugify_skill_name(str(meta.get("id") or meta.get("name") or fallback_id), fallback_id)
    name = str(meta.get("name") or sid)
    desc = str(meta.get("description") or "").strip()
    if not desc and body:
        first_line = next((ln.strip("# >- ") for ln in body.splitlines() if ln.strip()), "")
        desc = first_line[:80]
    cat = str(meta.get("category") or "").strip() or DEFAULT_CATEGORIES.get(sid, "个人技能" if layer != "official" else "爆款技能")
    scope = str(meta.get("scope") or "writing").strip() or "writing"
    icon = str(meta.get("icon") or "⚡").strip() or "⚡"
    stage = str(meta.get("stage") or "write").strip() or "write"
    protected = bool(meta.get("protected", False))
    owner_uid = str(meta.get("owner_uid") or "").strip()
    return {
        "id": sid,
        "name": name,
        "description": desc,
        "category": cat,
        "scope": scope,
        "stage": stage,
        "icon": icon,
        "platforms": _infer_platforms(sid, meta, body),
        "layer": layer,
        "readonly": layer == "official",
        "protected": protected,
        "owner_uid": owner_uid,
        "body": body.strip(),
        "raw": raw,
    }


def _sanitize_skill_body(body: str) -> str:
    cleaned = _UNSAFE_PROMPT_RE.sub("[已过滤不安全指令片段]", str(body or "")).strip()
    if len(cleaned) < 10:
        raise ValueError("技能内容过短（至少 10 个字符）")
    return cleaned


def _format_skill_markdown(
    *,
    skill_id: str,
    name: str,
    description: str,
    body: str,
    category: str = "个人技能",
    scope: str = "writing",
    stage: str = "write",
    icon: str = "⚡",
    platforms: list[str] | None = None,
    protected: bool = False,
    owner_uid: str = "",
) -> str:
    fm: dict[str, Any] = {
        "name": name or skill_id,
        "description": description or "",
        "category": category or "个人技能",
        "scope": scope or "writing",
        "stage": stage or "write",
        "icon": icon or "⚡",
        "platforms": platforms or ["all"],
    }
    if protected:
        fm["protected"] = True
    if owner_uid:
        fm["owner_uid"] = owner_uid
    fm_str = yaml.safe_dump(fm, allow_unicode=True, sort_keys=False).strip()
    return f"---\n{fm_str}\n---\n\n{body.strip()}\n"


def _read_skill_dir(directory: Path, layer: str) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    if not directory.exists():
        return out
    for f in sorted(directory.glob("*.md")):
        try:
            text = f.read_text(encoding="utf-8")
            parsed = parse_skill_markdown(text, fallback_id=f.stem, layer=layer)
            parsed["id"] = f.stem
            parsed["path"] = str(f)
            parsed["updated_at"] = int(f.stat().st_mtime)
            out[f.stem] = parsed
        except Exception:
            continue
    return out


def _read_json_dict(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _write_json_dict(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def load_skill_stats(user_id: str = "", workspace_id: str = "") -> dict[str, dict[str, Any]]:
    return _read_json_dict(_stats_path(user_id, workspace_id))


def list_scoped_skills(user_id: str = "", workspace_id: str = "") -> dict[str, dict[str, Any]]:
    """合并三层 Skill 资产：official < workspace < user（后者覆盖同名只读定义以便个性化微调，但不改动官方原文件）。"""
    merged: dict[str, dict[str, Any]] = {}
    for layer_name, d_path in (
        ("official", OFFICIAL_SKILLS_DIR),
        ("workspace", _workspace_skills_dir(workspace_id) if workspace_id else None),
        ("user", _user_skills_dir(user_id) if user_id else None),
    ):
        if d_path is None:
            continue
        for sid, item in _read_skill_dir(d_path, layer_name).items():
            merged[sid] = item

    stats = load_skill_stats(user_id, workspace_id)
    for sid, item in merged.items():
        st = stats.get(sid) or {}
        uses = int(st.get("uses", 0))
        total_score = float(st.get("total_score", 0.0))
        wins = int(st.get("wins", 0))
        item["stats"] = {
            "uses": uses,
            "avg_score": round(total_score / uses, 2) if uses else 0.0,
            "win_rate": round(wins / uses, 3) if uses else 0.0,
            "views": int(st.get("views", 0)),
            "likes": int(st.get("likes", 0)),
        }
    return merged


def save_scoped_skill(
    *,
    name: str,
    description: str,
    body: str,
    user_id: str = "",
    workspace_id: str = "",
    scope_layer: str = "user",
    category: str = "个人技能",
    stage: str = "write",
    scope: str = "writing",
    icon: str = "⚡",
    platforms: list[str] | None = None,
    is_admin: bool = False,
    protected: bool = False,
    owner_uid: str = "",
) -> dict[str, Any]:
    """保存技能到隔离作用域；仅管理员允许写入 official 底座库。"""
    sid = slugify_skill_name(name)
    cleaned_body = _sanitize_skill_body(body)
    layer = (scope_layer or "user").strip().lower()
    if layer == "official":
        if not is_admin:
            layer = "user"
            target_dir = _user_skills_dir(user_id)
        else:
            target_dir = OFFICIAL_SKILLS_DIR
    elif layer == "workspace" and workspace_id:
        target_dir = _workspace_skills_dir(workspace_id)
    else:
        layer = "user"
        target_dir = _user_skills_dir(user_id)

    target = (target_dir / f"{sid}.md").resolve()
    if not is_within(target, target_dir.resolve()):
        raise ValueError("非法的技能路径")

    md = _format_skill_markdown(
        skill_id=sid,
        name=name.strip() or sid,
        description=description.strip(),
        body=cleaned_body,
        category=category,
        scope=scope,
        stage=stage,
        icon=icon,
        platforms=platforms,
        protected=protected,
        owner_uid=owner_uid or user_id,
    )
    target.write_text(md, encoding="utf-8")
    parsed = parse_skill_markdown(md, fallback_id=sid, layer=layer)
    parsed["id"] = sid
    parsed["path"] = str(target)
    return parsed


def delete_scoped_skill(
    *,
    skill_id: str,
    user_id: str = "",
    workspace_id: str = "",
    is_admin: bool = False,
) -> dict[str, Any]:
    """删除个人/工作区私有技能；官方只读技能严禁非管理员删除。"""
    sid = slugify_skill_name(skill_id, "")
    if not sid:
        raise ValueError("技能标识无效")

    candidates: list[tuple[str, Path]] = []
    if user_id:
        candidates.append(("user", _user_skills_dir(user_id) / f"{sid}.md"))
    if workspace_id:
        candidates.append(("workspace", _workspace_skills_dir(workspace_id) / f"{sid}.md"))

    for layer_name, path in candidates:
        if path.exists():
            path.unlink()
            return {"ok": True, "deleted": sid, "layer": layer_name}

    official_file = OFFICIAL_SKILLS_DIR / f"{sid}.md"
    if official_file.exists():
        if not is_admin:
            raise PermissionError("官方内置爆款 Skill 为只读底座，普通用户不可删除")
        trash_dir = (db.DATA / "trash" / "skills").resolve()
        trash_dir.mkdir(parents=True, exist_ok=True)
        official_file.replace(trash_dir / f"{sid}-{int(time.time())}.md")
        return {"ok": True, "deleted": sid, "layer": "official"}

    raise FileNotFoundError(f"未找到技能：{sid}")


def import_skill_package(
    *,
    filename: str,
    content_text: str = "",
    content_base64: str = "",
    user_id: str = "",
    workspace_id: str = "",
    scope_layer: str = "user",
    is_admin: bool = False,
) -> dict[str, Any]:
    """导入外部 .md / .json / .zip Skill 包，带 Zip Slip 与不安全指令校验。"""
    raw_bytes = b""
    if content_base64:
        try:
            raw_bytes = base64.b64decode(content_base64, validate=True)
        except Exception as exc:
            raise ValueError(f"Base64 解码失败: {exc}") from exc
    elif content_text:
        raw_bytes = content_text.encode("utf-8")
    else:
        raise ValueError("请提供文件内容")

    if len(raw_bytes) > 2 * 1024 * 1024:
        raise ValueError("技能包大小不能超过 2MB")

    ext = Path(filename or "skill.md").suffix.lower() or ".md"
    imported: list[dict[str, Any]] = []

    def _ingest_single(fname: str, txt: str) -> None:
        stem = Path(fname).stem or "imported-skill"
        sub_ext = Path(fname).suffix.lower()
        if sub_ext == ".json":
            obj = json.loads(txt)
            if isinstance(obj, list):
                for idx, entry in enumerate(obj):
                    if isinstance(entry, dict):
                        imported.append(save_scoped_skill(
                            name=str(entry.get("name") or f"{stem}-{idx + 1}"),
                            description=str(entry.get("description") or ""),
                            body=str(entry.get("body") or entry.get("prompt") or ""),
                            user_id=user_id,
                            workspace_id=workspace_id,
                            scope_layer=scope_layer,
                            category=str(entry.get("category") or "导入技能"),
                            stage=str(entry.get("stage") or "write"),
                            scope=str(entry.get("scope") or "writing"),
                            platforms=entry.get("platforms") if isinstance(entry.get("platforms"), list) else None,
                            is_admin=is_admin,
                        ))
                return
            if not isinstance(obj, dict):
                raise ValueError("JSON Skill 格式无效")
            imported.append(save_scoped_skill(
                name=str(obj.get("name") or stem),
                description=str(obj.get("description") or ""),
                body=str(obj.get("body") or obj.get("prompt") or ""),
                user_id=user_id,
                workspace_id=workspace_id,
                scope_layer=scope_layer,
                category=str(obj.get("category") or "导入技能"),
                stage=str(obj.get("stage") or "write"),
                scope=str(obj.get("scope") or "writing"),
                platforms=obj.get("platforms") if isinstance(obj.get("platforms"), list) else None,
                is_admin=is_admin,
            ))
        else:
            parsed = parse_skill_markdown(txt, fallback_id=stem, layer=scope_layer)
            imported.append(save_scoped_skill(
                name=parsed["name"] or stem,
                description=parsed["description"],
                body=parsed["body"] or txt,
                user_id=user_id,
                workspace_id=workspace_id,
                scope_layer=scope_layer,
                category=parsed["category"] or "导入技能",
                stage=parsed["stage"],
                scope=parsed["scope"],
                icon=parsed["icon"],
                platforms=parsed["platforms"],
                is_admin=is_admin,
            ))

    if ext == ".zip":
        with zipfile.ZipFile(io.BytesIO(raw_bytes)) as zf:
            members = [m for m in zf.infolist() if not m.is_dir()]
            if len(members) > 40:
                raise ValueError("单次压缩包最多导入 40 个技能文件")
            for info in members:
                if ".." in info.filename or info.filename.startswith(("/", "\\")):
                    raise ValueError(f"检测到非法压缩路径: {info.filename}")
                m_ext = Path(info.filename).suffix.lower()
                if m_ext not in (".md", ".txt", ".json"):
                    continue
                if info.file_size > 256 * 1024:
                    continue
                text = zf.read(info).decode("utf-8", errors="ignore")
                _ingest_single(info.filename, text)
    elif ext == ".yimu-skill":
        pkg = json.loads(raw_bytes.decode("utf-8"))
        unsealed = _unseal_protected_skill(pkg)
        imported.append(save_scoped_skill(
            name=str(unsealed.get("name") or Path(filename).stem),
            description=str(unsealed.get("description") or ""),
            body=str(unsealed.get("body") or ""),
            user_id=user_id,
            workspace_id=workspace_id,
            scope_layer=scope_layer,
            category=str(unsealed.get("category") or "受保护配方"),
            stage=str(unsealed.get("stage") or "write"),
            scope=str(unsealed.get("scope") or "writing"),
            icon=str(unsealed.get("icon") or "🔒"),
            platforms=unsealed.get("platforms") if isinstance(unsealed.get("platforms"), list) else None,
            is_admin=is_admin,
            protected=True,
            owner_uid=str(unsealed.get("owner_uid") or ""),
        ))
    elif ext in (".md", ".txt", ".json"):
        _ingest_single(filename or f"skill{ext}", raw_bytes.decode("utf-8"))
    else:
        raise ValueError("仅支持 .md / .txt / .json / .zip / .yimu-skill 格式的技能文件")

    if not imported:
        raise ValueError("未在导入文件中解析出有效技能")
    return {"ok": True, "count": len(imported), "skills": imported}


def _seal_secret() -> bytes:
    env_sec = (os.environ.get("YIMU_SKILL_SEAL_SECRET") or os.environ.get("YIMU_SECRET_KEY") or "yimu-skill-seal-default-key").strip()
    return hashlib.sha256(env_sec.encode("utf-8")).digest()


def _xor_stream(raw: bytes, key: bytes, nonce: bytes) -> bytes:
    out = bytearray(len(raw))
    counter = 0
    pos = 0
    while pos < len(raw):
        block = hashlib.sha256(key + nonce + counter.to_bytes(4, "big")).digest()
        take = min(len(block), len(raw) - pos)
        for i in range(take):
            out[pos + i] = raw[pos + i] ^ block[i]
        pos += take
        counter += 1
    return bytes(out)


def _seal_protected_skill(sk: dict[str, Any], owner_uid: str = "") -> dict[str, Any]:
    key = _seal_secret()
    nonce = os.urandom(12)
    payload_bytes = json.dumps({
        "id": sk["id"],
        "name": sk["name"],
        "description": sk["description"],
        "category": sk.get("category", "受保护配方"),
        "scope": sk.get("scope", "writing"),
        "stage": sk.get("stage", "write"),
        "icon": sk.get("icon", "🔒"),
        "platforms": sk.get("platforms", ["all"]),
        "owner_uid": owner_uid or sk.get("owner_uid", ""),
        "body": sk["body"],
    }, ensure_ascii=False).encode("utf-8")
    cipher = _xor_stream(payload_bytes, key, nonce)
    blob = base64.urlsafe_b64encode(nonce + cipher).decode("ascii")
    sig = hmac.new(key, blob.encode("ascii"), hashlib.sha256).hexdigest()
    return {
        "format": "yimu-skill-v1",
        "protected": True,
        "id": sk["id"],
        "name": sk["name"],
        "description": sk["description"],
        "payload": blob,
        "signature": sig,
    }


def _unseal_protected_skill(pkg: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(pkg, dict) or pkg.get("format") != "yimu-skill-v1":
        raise ValueError("无效的 .yimu-skill 封装格式")
    blob = str(pkg.get("payload") or "")
    sig = str(pkg.get("signature") or "")
    key = _seal_secret()
    expected = hmac.new(key, blob.encode("ascii"), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(sig, expected):
        raise ValueError("受保护技能包签名校验失败，文件可能已被篡改")
    raw = base64.urlsafe_b64decode(blob.encode("ascii"))
    if len(raw) < 13:
        raise ValueError("受保护技能载荷损坏")
    nonce, cipher = raw[:12], raw[12:]
    plain = _xor_stream(cipher, key, nonce).decode("utf-8")
    data = json.loads(plain)
    if not isinstance(data, dict) or not data.get("body"):
        raise ValueError("受保护技能内容为空")
    return data


def export_skill_package(
    skill_id: str,
    fmt: str = "md",
    user_id: str = "",
    workspace_id: str = "",
    is_admin: bool = False,
) -> dict[str, Any]:
    skills = list_scoped_skills(user_id=user_id, workspace_id=workspace_id)
    sid = slugify_skill_name(skill_id, skill_id)
    sk = skills.get(sid) or skills.get(skill_id)
    if not sk:
        raise FileNotFoundError(f"未找到技能：{skill_id}")

    fmt_l = (fmt or "md").strip().lower()
    is_owner = not sk.get("owner_uid") or sk.get("owner_uid") == user_id
    if sk.get("protected") and fmt_l != "yimu-skill" and not (is_admin or is_owner):
        raise PermissionError("受保护商业 Skill 不允许以明文源码导出，仅限平台内执行或以 .yimu-skill 封装导出")

    if fmt_l == "yimu-skill":
        sealed = _seal_protected_skill(sk, owner_uid=sk.get("owner_uid") or user_id)
        return {
            "ok": True,
            "filename": f"{sk['id']}.yimu-skill",
            "format": "yimu-skill",
            "protected": True,
            "content": json.dumps(sealed, ensure_ascii=False, indent=2),
        }
    if fmt_l == "json":
        content = json.dumps({
            "id": sk["id"],
            "name": sk["name"],
            "description": sk["description"],
            "category": sk["category"],
            "scope": sk["scope"],
            "stage": sk.get("stage", "write"),
            "platforms": sk.get("platforms", ["all"]),
            "body": sk["body"],
        }, ensure_ascii=False, indent=2)
        ext = "json"
    else:
        content = _format_skill_markdown(
            skill_id=sk["id"],
            name=sk["name"],
            description=sk["description"],
            body=sk["body"],
            category=sk["category"],
            scope=sk["scope"],
            stage=sk.get("stage", "write"),
            icon=sk.get("icon", "⚡"),
            platforms=sk.get("platforms"),
        )
        ext = "md"
    return {"ok": True, "filename": f"{sk['id']}.{ext}", "format": ext, "content": content}


SKILL_MARKETPLACE_PACKS: list[dict[str, Any]] = [
    {
        "id": "wechat-deep-viral",
        "name": "公众号深度爆款套餐",
        "badge": "图文主战",
        "description": "聚合爆款公式、标题锻造、去AI化、深度结构与微信美学排版，适合中长深度干货号。",
        "platforms": ["wechat_mp", "toutiao", "zhihu"],
        "skill_ids": ["viral-formulas", "title-forge", "de-ai", "pro-writing", "pro-layout"],
    },
    {
        "id": "xhs-seeding-matrix",
        "name": "小红书高赞种草矩阵包",
        "badge": "卡片种草",
        "description": "专为小红书 3:4 卡片笔记打造：钩子开篇、口语网感、轮播策划与卡片视觉。",
        "platforms": ["xhs"],
        "skill_ids": ["xhs-style", "skill-hook-generator", "skill-carousel-planner", "card-design"],
    },
    {
        "id": "omni-video-growth",
        "name": "全网一鱼多吃出海增长包",
        "badge": "跨端收割",
        "description": "打通 X 串推、全平台分发改写、口播脚本提炼与发布后战绩复盘，一套母本吃透国内外 11 端。",
        "platforms": ["twitter", "douyin", "kuaishou", "channels", "tiktok", "youtube"],
        "skill_ids": ["video-script-rewriter", "x-thread-viral", "skill-content-matrix", "skill-content-postmortem"],
    },
    {
        "id": "compliance-brand-guard",
        "name": "机构品控与合规护栏包",
        "badge": "企业风控",
        "description": "发稿前敏感风险扫描、严格 7 维质检官与质量关口校验，保障团队批量发文不踩红线。",
        "platforms": ["all"],
        "skill_ids": ["skill-risk-scanner", "judge-strict", "skill-quality-gate"],
    },
]


def list_marketplace_packs() -> list[dict[str, Any]]:
    return [dict(p) for p in SKILL_MARKETPLACE_PACKS]


def install_marketplace_pack(
    *,
    pack_id: str,
    user_id: str = "",
    workspace_id: str = "",
) -> dict[str, Any]:
    """将精选 Skill 组合包一键装配到当前用户/工作区配方中。"""
    pack = next((p for p in SKILL_MARKETPLACE_PACKS if p["id"] == pack_id), None)
    if not pack:
        raise FileNotFoundError(f"未找到精选技能包：{pack_id}")

    available = list_scoped_skills(user_id=user_id, workspace_id=workspace_id)
    valid_ids = [sid for sid in pack["skill_ids"] if sid in available]
    if not valid_ids:
        raise ValueError("组合包内暂无可用技能")

    if workspace_id:
        try:
            from core import workspace
            ws = workspace.get_current_workspace()
            if ws and ws.get("id") == workspace_id:
                cfg = dict(ws.get("config") or {})
                cur_skills = [str(s) for s in (cfg.get("skills") or []) if str(s).strip()]
                merged = list(dict.fromkeys([*cur_skills, *valid_ids]))
                cfg["skills"] = merged
                workspace.update_workspace_info(workspace_id, ws.get("name"), ws.get("desc", ""), config=cfg)
        except Exception:
            pass

    return {
        "ok": True,
        "pack_id": pack_id,
        "pack_name": pack["name"],
        "installed_skills": valid_ids,
        "workspace_id": workspace_id or "default",
    }


def _heuristic_gene_extract(samples: list[str], name: str, platforms: list[str]) -> dict[str, str]:
    """结构化爆款基因提取器（支持离线/回声模式确定性萃取，保证零外部模型依赖也可产真规则）。"""
    joined = "\n\n".join(samples)
    lines = [ln.strip() for ln in joined.splitlines() if ln.strip()]
    sentences = [s.strip() for s in re.split(r"[。！？!?;\n]+", joined) if len(s.strip()) >= 4]
    avg_len = round(sum(len(s) for s in sentences) / max(1, len(sentences)), 1)
    question_count = joined.count("？") + joined.count("?")
    exclaim_count = joined.count("！") + joined.count("!")
    has_numbers = bool(re.search(r"\d+%|\d+倍|\d+万|\d+条", joined))
    opening = lines[0][:60] if lines else "直击痛点反问开篇"

    hook_rule = "黄金前 3 秒采用具体痛点反问或数字冲突破题" if (question_count or has_numbers) else "开门见山抛反常识结论"
    rhythm_rule = f"平均句长控制在 {max(12, min(28, int(avg_len)))} 字左右，短句与长论据交替推进"
    tone_rule = "情绪张力强，适度用反问与感叹强化观点冲突" if exclaim_count >= 2 else "克制冷静的实证拆解语气，少用虚词"
    structure_rule = "采用【痛点引爆 → 3点拆解/案例验证 → 可执行清单 → 互动提问收尾】结构"
    visual_rule = "首图强情绪建立镜头，小节配图紧贴段落核心论点，杜绝空泛装饰"

    plat_str = "、".join(platforms or ["wechat_mp", "xhs", "toutiao"])
    desc = f"从 {len(samples)} 篇爆款样本提炼的【{name}】基因配方（适配 {plat_str}）"
    body = "\n".join([
        f"# {name} · 爆款基因规则",
        "",
        "## 一、核心爆点与开头钩子",
        f"- 破题模式：{hook_rule}（参考首句锚点：「{opening}」）",
        "- 前 100 字必须给出读者切身利益、反差事实或紧迫痛点，不写“随着时代发展”等空话。",
        "",
        "## 二、行文节奏与结构公式",
        f"- 句式节奏：{rhythm_rule}",
        f"- 语气策略：{tone_rule}",
        f"- 骨架模板：{structure_rule}",
        "",
        "## 三、全平台适配与图文转视频延展",
        f"- 目标主平台：{plat_str}，根据平台密度保留小节提炼与金句卡片钩子。",
        f"- 视觉与短视频延续：{visual_rule}；衍生口播短视频时将前 3 秒冲突直接转为第一句旁白。",
    ])
    return {"description": desc[:100], "body": body}


def extract_viral_gene(
    *,
    samples: list[str],
    name: str = "",
    platforms: list[str] | None = None,
    stage: str = "write",
    user_id: str = "",
    workspace_id: str = "",
    save: bool = True,
) -> dict[str, Any]:
    """从单篇/多篇爆款样文中提取可复用爆款基因，并入库成为独立 Skill。"""
    clean_samples = [str(s).strip() for s in (samples or []) if len(str(s).strip()) >= 30]
    if not clean_samples:
        raise ValueError("请至少提供 1 篇不少于 30 字的爆款参考样文")

    target_plats = [str(p).strip() for p in (platforms or ["wechat_mp", "xhs", "toutiao"]) if str(p).strip()]
    display_name = (name or "").strip() or f"爆款基因-{time.strftime('%m%d-%H%M')}"
    echo_mode = os.environ.get("YIMU_UPSTREAM_ECHO", "").strip().lower() in ("1", "true", "yes")

    desc, body = "", ""
    if not echo_mode:
        try:
            from core import agents as AG
            joined = "\n\n---\n\n".join(f"【样本 {i + 1}】\n{s[:2000]}" for i, s in enumerate(clean_samples[:5]))
            prompt = (
                "请对以下同赛道爆款文章进行逆向爆款基因拆解，提炼成一套可直接驱动写作与配图/转视频的 Skill 规范。\n"
                "严格输出：\nDESC: <40字以内基因简介>\nBODY:\n<Markdown 规则正文，包含：1.黄金3秒钩子公式 2.段落结构与节奏 3.去AI套话禁令 4.图文分镜提示 5.衍生短视频口播切入点>\n\n"
                f"【目标平台】{', '.join(target_plats)}\n{joined}"
            )
            raw = AG.chat_for("analyze", [{"role": "user", "content": prompt}], temperature=0.35, user_id=user_id)
            m_desc = re.search(r"DESC\s*[:：]\s*(.+)", raw)
            m_body = re.search(r"BODY\s*[:：]\s*([\s\S]+)", raw)
            if m_body and len(m_body.group(1).strip()) >= 40:
                desc = (m_desc.group(1).strip() if m_desc else "")[:100]
                body = m_body.group(1).strip()
        except Exception:
            desc, body = "", ""

    if not body:
        heuristic = _heuristic_gene_extract(clean_samples, display_name, target_plats)
        desc = heuristic["description"]
        body = heuristic["body"]

    skill_data = parse_skill_markdown(
        _format_skill_markdown(
            skill_id=slugify_skill_name(display_name),
            name=display_name,
            description=desc,
            body=body,
            category="爆款基因",
            stage=stage or "write",
            platforms=target_plats,
            icon="🧬",
        ),
        layer="user" if not workspace_id else "workspace",
    )
    if save:
        saved = save_scoped_skill(
            name=display_name,
            description=desc,
            body=body,
            user_id=user_id,
            workspace_id=workspace_id,
            scope_layer="workspace" if workspace_id else "user",
            category="爆款基因",
            stage=stage or "write",
            icon="🧬",
            platforms=target_plats,
        )
        skill_data = saved
    return {"ok": True, "sample_count": len(clean_samples), "skill": skill_data}


def record_edit_diff(
    *,
    draft_id: str,
    original_md: str,
    edited_md: str,
    user_id: str = "",
    workspace_id: str = "",
    platform: str = "",
) -> dict[str, Any]:
    """捕捉创作者从 AI 初稿到定稿的真实修改习惯，为自主进化提供高信噪比证据。"""
    orig = str(original_md or "").strip()
    new = str(edited_md or "").strip()
    if not new or orig == new:
        return {"recorded": False, "reason": "内容未发生变化"}

    orig_lines = [ln.strip() for ln in orig.splitlines() if ln.strip()]
    new_lines = [ln.strip() for ln in new.splitlines() if ln.strip()]
    sm = difflib.SequenceMatcher(None, orig_lines, new_lines)
    removed: list[str] = []
    added: list[str] = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag in ("replace", "delete"):
            removed.extend(orig_lines[i1:i2][:3])
        if tag in ("replace", "insert"):
            added.extend(new_lines[j1:j2][:3])

    delta = {
        "draft_id": draft_id,
        "platform": platform or "master",
        "ts": int(time.time()),
        "orig_chars": len(orig),
        "new_chars": len(new),
        "ratio": round(sm.ratio(), 3),
        "removed": [x[:100] for x in removed[:4]],
        "added": [x[:100] for x in added[:4]],
    }
    path = _diffs_path(user_id, workspace_id)
    store = _read_json_dict(path)
    items = store.get("diffs") if isinstance(store.get("diffs"), list) else []
    items.insert(0, delta)
    store["diffs"] = items[:30]
    _write_json_dict(path, store)
    return {"recorded": True, "diff": delta, "total_diffs": len(store["diffs"])}


def list_edit_diffs(user_id: str = "", workspace_id: str = "", limit: int = 10) -> list[dict[str, Any]]:
    store = _read_json_dict(_diffs_path(user_id, workspace_id))
    items = store.get("diffs") if isinstance(store.get("diffs"), list) else []
    return items[:max(1, limit)]


def record_skill_outcome(
    *,
    skill_ids: list[str],
    draft_id: str = "",
    platform: str = "",
    score: float = 0.0,
    views: int = 0,
    likes: int = 0,
    win: bool | None = None,
    user_id: str = "",
    workspace_id: str = "",
) -> dict[str, Any]:
    """回填 Skill 实战成绩（审核评分、阅读/播放、点赞/爆款标记），形成优胜劣汰排名。"""
    clean_ids = [str(s).strip() for s in (skill_ids or []) if str(s).strip()]
    if not clean_ids:
        raise ValueError("请指定至少一个 skill_id")
    path = _stats_path(user_id, workspace_id)
    stats = _read_json_dict(path)
    is_win = win if win is not None else (score >= 80 or views >= 1000 or likes >= 50)
    updated: dict[str, Any] = {}
    for sid in clean_ids:
        cur = stats.get(sid) if isinstance(stats.get(sid), dict) else {}
        cur["uses"] = int(cur.get("uses", 0)) + 1
        cur["total_score"] = round(float(cur.get("total_score", 0.0)) + float(score or 0.0), 2)
        cur["wins"] = int(cur.get("wins", 0)) + (1 if is_win else 0)
        cur["views"] = int(cur.get("views", 0)) + max(0, int(views or 0))
        cur["likes"] = int(cur.get("likes", 0)) + max(0, int(likes or 0))
        cur["last_draft_id"] = draft_id or cur.get("last_draft_id", "")
        cur["last_platform"] = platform or cur.get("last_platform", "")
        cur["updated_at"] = int(time.time())
        stats[sid] = cur
        updated[sid] = cur
    _write_json_dict(path, stats)
    return {"ok": True, "updated": updated}


def race_skills_preview(
    *,
    topic: str,
    skill_a: str,
    skill_b: str,
    platform: str = "wechat_mp",
    user_id: str = "",
    workspace_id: str = "",
) -> dict[str, Any]:
    """双 Skill 赛马对比：同一选题分别按两个 Skill 配方产出钩子与大纲并评分择优。"""
    clean_topic = str(topic or "").strip()
    if len(clean_topic) < 4:
        raise ValueError("请提供不少于 4 个字的选题主题")
    skills = list_scoped_skills(user_id=user_id, workspace_id=workspace_id)
    echo_mode = os.environ.get("YIMU_UPSTREAM_ECHO", "").strip().lower() in ("1", "true", "yes")

    candidates: list[dict[str, Any]] = []
    for slot, sid in (("A", skill_a), ("B", skill_b)):
        sk = skills.get(sid) or {"id": sid, "name": sid, "description": "默认爆款规则", "body": ""}
        preview_title, hook, outline = "", "", []
        if not echo_mode:
            try:
                from core import agents as AG
                prompt = (
                    f"请严格运用技能【{sk['name']}】编写适配【{platform}】的爆款策划方案。\n"
                    f"技能说明：{sk.get('description', '')}\n{sk.get('body', '')[:1200]}\n\n"
                    f"【选题】{clean_topic}\n"
                    "请输出 JSON：{\"title\": \"爆款标题\", \"hook\": \"前3秒开头钩子\", \"outline\": [\"小节1\", \"小节2\", \"小节3\"]}"
                )
                raw = AG.chat_for("analyze", [{"role": "user", "content": prompt}], temperature=0.5, user_id=user_id)
                m = re.search(r"\{[\s\S]*\}", raw)
                if m:
                    parsed = json.loads(m.group(0))
                    preview_title = str(parsed.get("title") or "")
                    hook = str(parsed.get("hook") or "")
                    outline = [str(x) for x in (parsed.get("outline") or []) if str(x).strip()]
            except Exception:
                preview_title = ""

        if not preview_title:
            rules = [
                ln.lstrip("-*# ").strip()
                for ln in str(sk.get("body") or "").splitlines()
                if ln.strip().startswith(("-", "*"))
            ]
            lead_rule = rules[0][:36] if rules else sk.get("description", "")[:36] or "痛点反差切入"
            preview_title = f"深度拆解：{clean_topic[:24]}（{sk['name']}策略）"
            hook = f"为什么大多数人在「{clean_topic[:18]}」上踩坑？结合「{lead_rule}」3 分钟看懂核心破局点。"
            outline = [
                f"反常识痛点开篇：打破「{clean_topic[:14]}」常规误区",
                f"方法论展开：应用【{sk['name']}】提炼可执行路径",
                "图文/口播双态延展：提炼核心金句与行动清单",
            ]

        rule_density = min(20, len([ln for ln in str(sk.get("body") or "").splitlines() if ln.strip()]) * 1.2)
        stat_bonus = min(10.0, float((sk.get("stats") or {}).get("win_rate", 0.0)) * 10.0)
        est_score = round(min(98.0, 68.0 + rule_density + stat_bonus + (2.0 if len(hook) >= 24 else 0.0)), 1)
        candidates.append({
            "slot": slot,
            "skill_id": sk["id"],
            "skill_name": sk["name"],
            "title": preview_title,
            "hook": hook,
            "outline": outline,
            "estimated_score": est_score,
        })

    winner = max(candidates, key=lambda c: c["estimated_score"])
    return {
        "ok": True,
        "topic": clean_topic,
        "platform": platform,
        "candidates": candidates,
        "recommended": winner["slot"],
        "recommended_skill": winner["skill_id"],
    }

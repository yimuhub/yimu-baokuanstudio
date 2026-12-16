# SPDX-License-Identifier: BUSL-1.1
"""11 平台全链路分发矩阵引擎（6 图文平台 + 5 短视频平台 · V15.11.0）。

定位：
  统一跟踪并编译同一主题草稿在全网核心自媒体阵地的分发状态与同期战绩复盘，
  包括：
  - 图文 6 端：wechat_mp（公众号）、toutiao（头条号）、xhs（小红书）、zhihu（知乎）、weibo（微博）、twitter（X）
  - 视频 5 端：douyin（抖音）、kuaishou（快手）、channels（微信视频号）、tiktok（TikTok）、youtube（YouTube）
"""
from __future__ import annotations

import json
import re
import time
from pathlib import Path
from typing import Any

from core import db

PLATFORM_REGISTRY: list[dict[str, str]] = [
    {"id": "wechat_mp", "name": "微信公众号", "modality": "text_graphic", "region": "cn", "aspect": "article"},
    {"id": "toutiao", "name": "今日头条", "modality": "text_graphic", "region": "cn", "aspect": "article"},
    {"id": "xhs", "name": "小红书", "modality": "text_graphic", "region": "cn", "aspect": "3:4"},
    {"id": "zhihu", "name": "知乎", "modality": "text_graphic", "region": "cn", "aspect": "article"},
    {"id": "weibo", "name": "微博", "modality": "text_graphic", "region": "cn", "aspect": "9grid"},
    {"id": "twitter", "name": "X (Twitter)", "modality": "text_graphic", "region": "global", "aspect": "thread"},
    {"id": "douyin", "name": "抖音", "modality": "short_video", "region": "cn", "aspect": "9:16"},
    {"id": "kuaishou", "name": "快手", "modality": "short_video", "region": "cn", "aspect": "9:16"},
    {"id": "channels", "name": "微信视频号", "modality": "short_video", "region": "cn", "aspect": "9:16"},
    {"id": "tiktok", "name": "TikTok", "modality": "short_video", "region": "global", "aspect": "9:16"},
    {"id": "youtube", "name": "YouTube", "modality": "short_video", "region": "global", "aspect": "16:9"},
]

PLATFORM_IDS = {p["id"] for p in PLATFORM_REGISTRY}


def _dist_file(draft_id: str) -> Path:
    return db.draft_dir(draft_id) / "distribution.json"


def _load_dist(draft_id: str) -> dict[str, Any]:
    fp = _dist_file(draft_id)
    if not fp.exists():
        return {}
    try:
        data = json.loads(fp.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _save_dist(draft_id: str, data: dict[str, Any]) -> None:
    fp = _dist_file(draft_id)
    fp.parent.mkdir(parents=True, exist_ok=True)
    fp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def _detect_local_artifacts(draft: dict[str, Any], ddir: Path, pid: str) -> dict[str, Any]:
    """扫描草稿目录下某平台已经备妥的本地成品文件与文案资产。"""
    has_body = bool((draft.get("body_md") or "").strip())
    imgs = (sorted((ddir / "img").glob("*")) if (ddir / "img").exists() else []) + (
        sorted((ddir / "imgs").glob("*")) if (ddir / "imgs").exists() else []
    )
    cards = sorted(ddir.glob("card-*.png")) + (sorted((ddir / "cards").glob("*.png")) if (ddir / "cards").exists() else [])

    if pid == "wechat_mp":
        ready = (ddir / "wechat.html").exists() or has_body
        return {"artifact_ready": ready, "artifact_path": str(ddir / "wechat.html") if (ddir / "wechat.html").exists() else ""}
    if pid == "toutiao":
        ready = (ddir / "toutiao.html").exists() or (ddir / "toutiao.md").exists() or has_body
        return {"artifact_ready": ready, "artifact_path": str(ddir / "toutiao.md") if (ddir / "toutiao.md").exists() else ""}
    if pid == "xhs":
        ready = bool(cards) or (ddir / "xhs.md").exists()
        return {"artifact_ready": ready, "artifact_path": str(cards[0]) if cards else "", "cards_count": len(cards)}
    if pid in ("zhihu", "weibo", "twitter"):
        variant_md = ddir / f"{pid}.md"
        variant_html = ddir / f"{pid}.html"
        ready = variant_md.exists() or variant_html.exists() or has_body
        return {"artifact_ready": ready, "artifact_path": str(variant_md if variant_md.exists() else (variant_html if variant_html.exists() else ""))}

    # 短视频平台：检查 videos/<platform>-*/*.mp4
    vroot = ddir / "videos"
    mp4s: list[Path] = []
    if vroot.exists():
        for sub in sorted(vroot.glob(f"{pid}-*"), reverse=True):
            mp4s.extend(sorted(sub.glob("*.mp4")))
    return {
        "artifact_ready": bool(mp4s),
        "artifact_path": str(mp4s[0]) if mp4s else "",
        "visual_seed_count": len(imgs) + len(cards),
    }


def get_distribution_matrix(draft_id: str) -> dict[str, Any]:
    """返回指定草稿在 11 大全网平台的完整分发矩阵状态。"""
    draft = db.get_draft(draft_id)
    if not draft:
        raise FileNotFoundError(f"草稿不存在: {draft_id}")
    ddir = db.draft_dir(draft_id)
    saved = _load_dist(draft_id)
    rows: list[dict[str, Any]] = []
    ready_count = 0
    published_count = 0
    for spec in PLATFORM_REGISTRY:
        pid = spec["id"]
        det = _detect_local_artifacts(draft, ddir, pid)
        rec = saved.get(pid) if isinstance(saved.get(pid), dict) else {}
        status = rec.get("status") or ("ready" if det["artifact_ready"] else "not_started")
        if status in ("ready", "queued", "drafted", "published"):
            ready_count += 1
        if status == "published":
            published_count += 1
        rows.append({
            **spec,
            "status": status,
            "artifact_ready": det["artifact_ready"],
            "artifact_path": rec.get("artifact_path") or det.get("artifact_path") or "",
            "published_url": rec.get("published_url") or "",
            "views": int(rec.get("views") or 0),
            "likes": int(rec.get("likes") or 0),
            "note": rec.get("note") or "",
            "updated_at": int(rec.get("updated_at") or 0),
        })
    return {
        "ok": True,
        "draft_id": draft_id,
        "title": draft.get("title") or "",
        "total_platforms": len(rows),
        "ready_count": ready_count,
        "published_count": published_count,
        "platforms": rows,
    }


def prepare_platform_bundle(draft_id: str, platform: str) -> dict[str, Any]:
    """生成标准化跨平台分发数据包（可直接供本地浏览器伴侣、剪贴板或草稿API使用）。"""
    if platform not in PLATFORM_IDS:
        raise ValueError(f"不支持的平台: {platform}")
    draft = db.get_draft(draft_id)
    if not draft:
        raise FileNotFoundError(f"草稿不存在: {draft_id}")

    title = str(draft.get("title") or "")
    body_md = str(draft.get("body_md") or "")
    ddir = db.draft_dir(draft_id)

    from core import content_guard
    guard_res = content_guard.pre_publish_check(body_md, title)

    spec = next(p for p in PLATFORM_REGISTRY if p["id"] == platform)
    plain_text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", body_md).strip()
    rendered_html = ""
    if spec["modality"] == "text_graphic":
        if platform == "twitter":
            from adapters.twitter import clean_twitter_text
            plain_text = clean_twitter_text(body_md)
        elif platform == "zhihu":
            from adapters.zhihu import render_preview as _zh_render
            rendered_html = _zh_render(body_md, title, draft_id=draft_id)
        elif platform == "weibo":
            from adapters.weibo import render_preview as _wb_render
            rendered_html = _wb_render(body_md, title, draft_id=draft_id)
        elif platform == "toutiao":
            from adapters.toutiao import render_preview as _tt_render
            rendered_html = _tt_render(body_md, title, draft_id=draft_id)
        else:
            from adapters.wechat_mp import render_preview as _wx_render
            rendered_html = _wx_render(body_md, title, draft_id=draft_id)

    det = _detect_local_artifacts(draft, ddir, platform)
    return {
        "ok": True,
        "draft_id": draft_id,
        **spec,
        "title": title,
        "body_markdown": body_md,
        "plain_text": plain_text,
        "html": rendered_html,
        "artifact_ready": det["artifact_ready"],
        "artifact_path": det.get("artifact_path") or "",
        "compliance": guard_res.to_dict(),
    }


def record_platform_dispatch(
    *,
    draft_id: str,
    platform: str,
    status: str = "published",
    published_url: str = "",
    artifact_path: str = "",
    views: int = 0,
    likes: int = 0,
    note: str = "",
    skill_ids: list[str] | None = None,
    user_id: str = "",
    workspace_id: str = "",
) -> dict[str, Any]:
    """登记某平台发布进度或发布后真实战绩，并自动反哺 Skill 战绩统计。"""
    if platform not in PLATFORM_IDS:
        raise ValueError(f"不支持的平台: {platform}")
    data = _load_dist(draft_id)
    prev = data.get(platform) if isinstance(data.get(platform), dict) else {}
    data[platform] = {
        "status": status or prev.get("status") or "ready",
        "published_url": published_url or prev.get("published_url") or "",
        "artifact_path": artifact_path or prev.get("artifact_path") or "",
        "views": int(views if views else prev.get("views") or 0),
        "likes": int(likes if likes else prev.get("likes") or 0),
        "note": note or prev.get("note") or "",
        "updated_at": int(time.time()),
    }
    _save_dist(draft_id, data)

    if (views or likes) and skill_ids:
        try:
            from core import skill_hub
            skill_hub.record_skill_outcome(
                skill_ids=skill_ids,
                draft_id=draft_id,
                platform=platform,
                views=int(views),
                likes=int(likes),
                user_id=user_id,
                workspace_id=workspace_id,
            )
        except Exception:
            pass

    return {"ok": True, "draft_id": draft_id, "platform": platform, "record": data[platform]}

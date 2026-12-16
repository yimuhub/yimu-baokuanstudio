# SPDX-License-Identifier: BUSL-1.1
"""创作者习惯自主进化与自学习系统 (Habit-to-Skill Autonomous Learner · V15.11.0 多租户闭环版)。

能力：
1. 隔离存储：按 user_id / workspace_id 持久化专属 `evolving-habit.md` 与版本快照 `habit_versions.json`；
   无参调用保持向后兼容（落于当前默认工作区/用户）。
2. 双信号自进化：同时读取「近期历史成稿」与「AI 初稿 → 人工修改 Diff」，总结创作者真实偏好的钩子/句式/禁忌。
3. 版本历史与回滚：每次进化保存上一版快照，支持随时查看演进历史与一键回滚。
"""
from __future__ import annotations

import datetime
import json
import logging
import os
import re
from pathlib import Path
from typing import Any

from core import db, llm

logger = logging.getLogger(__name__)

HABIT_SKILL_PATH = Path(__file__).resolve().parent.parent / "skills" / "agents" / "user-evolving-habit.md"

DEFAULT_HABIT_TEMPLATE = """---
name: user-evolving-habit
description: 创作者专属自主进化习惯（根据历史定稿习惯、改稿差异与实战反馈自动提炼）
category: 自主进化
scope: writing
icon: 🧠
---
创作者专属笔触与习惯规范（当前为初始基线，随使用自动进化）：
- 表达风格：清爽精炼，避免空话套话
- 段落节奏：段落保持 3-4 行，适度留白与呼吸感
- 视觉重点：核心观点自然加粗，避免过度堆砌
- 情绪基调：真诚、专业、有穿透力
"""

EVOLVE_PROMPT = """你是一名资深文本风格逆向分析专家与 Prompt 架构师。
以下是创作者近期多篇定稿样本与人工改稿差异摘要：

{samples_text}

{diff_summary}

请对该创作者的独特写作习惯、语言风格、删改倾向与排版偏好进行深度逆向提炼，输出 5-7 条精准、具体、可被大模型执行的【创作笔触军规】：
1. 破题方式与 Hook 习惯（如何开篇、如何制造悬念/痛点）
2. 句式与段落节奏（长短句比例、断句习惯、段落行数）
3. 用词禁忌与口癖（创作者高频删掉的 AI 套话，与高频保留的口吻）
4. 论证结构与逻辑展开习惯（对比、清单、故事化切入）
5. 结尾与多平台转化习惯（总结方式、互动提问、转视频钩子）

请严格按以下 Markdown 输出（包含 frontmatter 元数据）：
---
name: user-evolving-habit
description: 创作者专属自主进化习惯（已学习 {evolved_time}）
category: 自主进化
scope: writing
icon: 🧠
---
创作者专属进化笔触与习惯军规（已通过历史稿件与改稿差异自主进化）：
- [规则 1] ...
"""


def _safe_id(raw: str, fallback: str = "local-default") -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9._-]", "_", str(raw or "").strip())
    return cleaned.strip("._") or fallback


def _habit_dir(user_id: str = "", workspace_id: str = "") -> Path:
    if workspace_id:
        wid = _safe_id(workspace_id, "ws-default")
        p = (db.DATA / "workspaces" / wid).resolve()
    elif user_id:
        uid = _safe_id(user_id, "local-default")
        p = (db.DATA / "users" / uid).resolve()
    else:
        return (db.DATA / "habit_default").resolve()
    p.mkdir(parents=True, exist_ok=True)
    return p


def _habit_path(user_id: str = "", workspace_id: str = "") -> Path:
    if not user_id and not workspace_id:
        return (_habit_dir() / "user-evolving-habit.md")
    skills_sub = _habit_dir(user_id, workspace_id) / "skills"
    skills_sub.mkdir(parents=True, exist_ok=True)
    return skills_sub / "user-evolving-habit.md"


def _versions_path(user_id: str = "", workspace_id: str = "") -> Path:
    return _habit_dir(user_id, workspace_id) / "habit_versions.json"


def _read_versions(user_id: str = "", workspace_id: str = "") -> list[dict[str, Any]]:
    vp = _versions_path(user_id, workspace_id)
    if not vp.exists():
        return []
    try:
        data = json.loads(vp.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []


def _append_version(content: str, reason: str, user_id: str = "", workspace_id: str = "") -> dict[str, Any]:
    versions = _read_versions(user_id, workspace_id)
    ver_num = (int(versions[0].get("version", 0)) if versions else 0) + 1
    entry = {
        "version": ver_num,
        "reason": reason,
        "created_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "content": content,
    }
    versions.insert(0, entry)
    _versions_path(user_id, workspace_id).write_text(
        json.dumps(versions[:20], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return entry


def ensure_habit_skill_exists(user_id: str = "", workspace_id: str = ""):
    """确保隔离作用域下的习惯技能文件存在。"""
    target = _habit_path(user_id, workspace_id)
    if not target.exists():
        target.parent.mkdir(parents=True, exist_ok=True)
        seed = HABIT_SKILL_PATH.read_text(encoding="utf-8") if HABIT_SKILL_PATH.exists() else DEFAULT_HABIT_TEMPLATE
        target.write_text(seed, encoding="utf-8")


def get_habit_status(user_id: str = "", workspace_id: str = "") -> dict:
    """获取当前创作者/工作区习惯技能状态与演进版本计数。"""
    ensure_habit_skill_exists(user_id, workspace_id)
    target = _habit_path(user_id, workspace_id)
    try:
        content = target.read_text(encoding="utf-8")
        lines = content.strip().split("\n")
        rules = [
            line.strip().lstrip("-* ").strip()
            for line in lines
            if line.strip().startswith(("- ", "* ")) and line.strip().lstrip("-* ").strip()
        ]
        mtime = datetime.datetime.fromtimestamp(target.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S")
        versions = _read_versions(user_id, workspace_id)
        return {
            "exists": True,
            "is_default": "当前为初始基线" in content,
            "last_updated": mtime,
            "rules_count": len(rules),
            "rules": rules,
            "versions_count": len(versions),
            "current_version": versions[0].get("version", 0) if versions else 0,
            "scope": "workspace" if workspace_id else ("user" if user_id else "default"),
            "raw_content": content,
        }
    except Exception as e:
        logger.error("Failed to read habit skill: %s", e)
        return {"exists": False, "error": str(e)}


def list_habit_versions(user_id: str = "", workspace_id: str = "") -> list[dict[str, Any]]:
    versions = _read_versions(user_id, workspace_id)
    return [
        {
            "version": v.get("version"),
            "reason": v.get("reason", ""),
            "created_at": v.get("created_at", ""),
            "preview": (v.get("content") or "")[:180],
        }
        for v in versions
    ]


def rollback_habit_version(version: int, user_id: str = "", workspace_id: str = "") -> dict[str, Any]:
    versions = _read_versions(user_id, workspace_id)
    match = next((v for v in versions if int(v.get("version", -1)) == int(version)), None)
    if not match:
        return {"success": False, "message": f"未找到第 {version} 版习惯快照"}
    target = _habit_path(user_id, workspace_id)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(str(match.get("content") or DEFAULT_HABIT_TEMPLATE), encoding="utf-8")
    return {
        "success": True,
        "message": f"已回滚至第 {version} 版进化习惯",
        "status": get_habit_status(user_id, workspace_id),
    }


def _heuristic_evolve(
    samples: list[dict[str, str]],
    diffs: list[dict[str, Any]],
    now_str: str,
) -> str:
    """结合草稿特征与人工修改 Diff，生成确定性高质量习惯规则（支持离线/回声闭环）。"""
    all_bodies = "\n".join(s["body"] for s in samples)
    sentences = [x.strip() for x in re.split(r"[。！？!?;\n]+", all_bodies) if len(x.strip()) >= 4]
    avg_len = round(sum(len(x) for x in sentences) / max(1, len(sentences)), 1)
    q_cnt = all_bodies.count("？") + all_bodies.count("?")

    rules = [
        f"[句式节奏] 平均句长保持在 {max(12, min(26, int(avg_len)))} 字附近，段落控制在 3-4 行内保持呼吸感。",
        "[破题钩子] 优先使用痛点反问或具体反差数据开场，禁止“近年来/随着”等平铺式引入。"
        if q_cnt >= 1
        else "[破题钩子] 前 100 字直给核心判断与现实案例锚点。",
        f"[样本锚定] 综合最近 {len(samples)} 篇定稿样本提炼核心叙事顺序：观点亮剑 → 实证拆解 → 行动清单。",
    ]
    if diffs:
        removed_sample = next((r for d in diffs for r in d.get("removed", []) if r), "")
        added_sample = next((a for d in diffs for a in d.get("added", []) if a), "")
        if removed_sample:
            rules.append(f"[改稿避坑] 历史人工修改曾删去类似表述：「{removed_sample[:28]}」，后续生成主动规避空泛套话。")
        if added_sample:
            rules.append(f"[人工偏好] 创作者倾向补充具体场景/口语强化（参考改写：「{added_sample[:28]}」）。")
    else:
        rules.append("[排版与转视频] 小节标题保持 10~18 字强信息密度，方便同步编译公众号与提取短视频口播钩子。")

    bullets = "\n".join(f"- {r}" for r in rules)
    return (
        "---\n"
        "name: user-evolving-habit\n"
        f"description: 创作者专属自主进化习惯（已学习 {now_str}）\n"
        "category: 自主进化\n"
        "scope: writing\n"
        "icon: 🧠\n"
        "---\n"
        "创作者专属进化笔触与习惯军规（已通过历史稿件与改稿差异自主进化）：\n"
        f"{bullets}\n"
    )


def evolve_from_drafts(limit: int = 5, user_id: str = "", workspace_id: str = "") -> dict:
    """结合近期定稿与改稿 Diff 进行自主进化，并保留版本快照。"""
    ensure_habit_skill_exists(user_id, workspace_id)
    target = _habit_path(user_id, workspace_id)
    all_drafts = db.list_drafts(user_id=user_id, is_admin=(not bool(user_id))) if hasattr(db, "list_drafts") else []
    drafts = all_drafts[:limit] if all_drafts else []

    samples: list[dict[str, str]] = []
    for d in drafts:
        title = str(d.get("title") or "")
        body = str(d.get("body_md") or "")
        if len(body) >= 60:
            samples.append({"title": title, "body": body[:800]})

    diffs: list[dict[str, Any]] = []
    try:
        from core import skill_hub
        diffs = skill_hub.list_edit_diffs(user_id=user_id, workspace_id=workspace_id, limit=6)
    except Exception:
        diffs = []

    if not samples and not diffs:
        return {"success": False, "message": "暂无足够草稿或改稿记录供学习（至少需 1 篇 60 字以上草稿或改稿差异）"}

    samples_text = "\n---\n".join(
        f"【样本 {idx} 标题：{s['title']}】\n{s['body']}"
        for idx, s in enumerate(samples, 1)
    ) or "（暂无定稿全文样本，主要依据人工改稿差异提取）"

    diff_lines = []
    for d in diffs[:4]:
        if d.get("removed"):
            diff_lines.append(f"- 人工删减: {' / '.join(d['removed'][:2])}")
        if d.get("added"):
            diff_lines.append(f"- 人工补充: {' / '.join(d['added'][:2])}")
    diff_summary = ("【人工改稿 Diff 信号】\n" + "\n".join(diff_lines)) if diff_lines else ""

    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    echo_mode = os.environ.get("YIMU_UPSTREAM_ECHO", "").strip().lower() in ("1", "true", "yes")
    full_content = ""

    if not echo_mode:
        prompt = EVOLVE_PROMPT.format(samples_text=samples_text, diff_summary=diff_summary, evolved_time=now_str)
        try:
            evolved_md = llm.call(
                prompt=prompt,
                system="你是一名专业的内容风格提炼分析大师。严格按要求格式输出 Markdown 文件内容。",
                temperature=0.4,
            )
            if "---" in evolved_md and "user-evolving-habit" in evolved_md:
                full_content = evolved_md.strip() + "\n"
            elif evolved_md and len(evolved_md.strip()) >= 30:
                full_content = (
                    "---\n"
                    "name: user-evolving-habit\n"
                    f"description: 创作者专属自主进化习惯（已学习 {now_str}）\n"
                    "category: 自主进化\n"
                    "scope: writing\n"
                    "icon: 🧠\n"
                    "---\n"
                    f"创作者专属进化笔触与习惯军规：\n{evolved_md.strip()}\n"
                )
        except Exception as e:
            logger.warning("LLM habit evolution unavailable, switching to structural summary: %s", e)

    if not full_content:
        full_content = _heuristic_evolve(samples, diffs, now_str)

    # 先归档旧版，再写入新版，确保可随时回滚
    if target.exists():
        old = target.read_text(encoding="utf-8")
        if not _read_versions(user_id, workspace_id):
            _append_version(old, "初始基线", user_id=user_id, workspace_id=workspace_id)

    target.write_text(full_content, encoding="utf-8")
    ver = _append_version(
        full_content,
        f"综合 {len(samples)} 篇草稿 + {len(diffs)} 条改稿差异进化",
        user_id=user_id,
        workspace_id=workspace_id,
    )
    return {
        "success": True,
        "message": f"习惯技能已进化至第 {ver['version']} 版",
        "version": ver["version"],
        "diff_signals": len(diffs),
        "status": get_habit_status(user_id, workspace_id),
    }


def reset_habit_skill(user_id: str = "", workspace_id: str = "") -> dict:
    """重置当前作用域习惯为初始基线（同时保留重置前版本以便找回）。"""
    target = _habit_path(user_id, workspace_id)
    try:
        if target.exists():
            _append_version(target.read_text(encoding="utf-8"), "重置前自动备份", user_id=user_id, workspace_id=workspace_id)
        target.write_text(DEFAULT_HABIT_TEMPLATE, encoding="utf-8")
        return {"success": True, "message": "已重置为初始基线习惯", "status": get_habit_status(user_id, workspace_id)}
    except Exception as e:
        return {"success": False, "message": str(e)}

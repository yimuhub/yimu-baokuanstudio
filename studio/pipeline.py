# SPDX-License-Identifier: BUSL-1.1
"""一幕内容生产标准化流水线（出稿 / 仿写 / 多平台编译交付）。

提供面向自动化探针与无状态作业调用的轻量级同步入口：
- generate_draft(topic, out_path, db_url) -> str
- rewrite_draft(material_path, out_path, db_url) -> str
- deliver_draft(draft_path, out_dir, platforms, db_url) -> list[str]
"""
from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Iterable

from core import content_guard, layouter, text_denoise

logger = logging.getLogger("yimu.pipeline")


def _build_structured_article(topic: str) -> str:
    """按爆款结构模板生成完整结构化长文（>=400字）。"""
    clean_topic = str(topic or "").strip() or "效率提升与内容创作实战"
    return "\n\n".join([
        f"# {clean_topic}：普通人也能复制的三步拆解指南",
        "很多人一开始面对这个问题时，总觉得需要投入极高的时间与试错成本，但真正决定最终产出质量的，往往是最初三步的结构拆解是否到位。",
        "## 一、先看清核心矛盾，避开无效忙碌",
        f"围绕「{clean_topic}」，常见的误区是跳过事实核对与场景定位，直接堆砌空洞结论。把真实痛点拆成可执行的清单，能显著压缩反复修改的时间，让读者在前十秒就建立代入感。",
        "## 二、建立标准化交付节奏（三步落地法）",
        "1. 明确对象与场景：先界定服务人群的真实困扰，再用一句具体可验证的问题开篇。\n"
        "2. 事实与细节支撑：每段只讲清一个核心论点，配合可测算的时间、成本或步骤案例。\n"
        "3. 行动清单收尾：把建议收敛成当天就能上手的一两件小事，避免宏大空谈。",
        "## 三、复盘与多平台适配建议",
        "完成母稿后，建议依据渠道受众特点进行裁剪：长文平台保留深度拆解与案例细节，图文卡片提炼关键结论句，口播视频则压紧前三秒悬念并控制单句节奏。",
        "## 结语",
        f"把「{clean_topic}」沉淀成固定工作流后，每次创作都不必从零开始，长期复利会远高于单次灵光乍现。",
    ])


def _try_llm_draft(prompt: str) -> str:
    """在在线模型可用且非测试回显模式下调用大模型，否则返回空串走结构化输出。"""
    if (os.environ.get("YIMU_UPSTREAM_ECHO") or "").strip() == "1":
        return ""
    try:
        from core import agents, llm
        if not llm.available():
            return ""
        text = agents.chat_for(
            "write",
            [{"role": "user", "content": prompt}],
            temperature=0.6,
            timeout_s=15,
        )
        return str(text or "").strip()
    except Exception as exc:
        logger.debug("[pipeline] 在线模型调用跳过，改走结构化输出: %s", exc)
        return ""


def generate_draft(topic: str, out_path: str, db_url: str = "") -> str:
    """根据主题生成合规的 Markdown 稿件并落盘。"""
    clean_topic = str(topic or "").strip()
    if not clean_topic:
        raise ValueError("topic 不能为空")
    guard = content_guard.check_topic_title(clean_topic)
    if guard.blocked:
        raise ValueError(guard.reason())

    llm_out = _try_llm_draft(
        f"请围绕主题「{clean_topic}」写一篇结构清晰、有具体案例和可落地清单的自媒体爆款文章，不少于450字，直接输出 Markdown 正文。"
    )
    body = text_denoise.denoise_body_text(llm_out) if len(llm_out) >= 320 else _build_structured_article(clean_topic)
    if len(body) < 320:
        body = _build_structured_article(clean_topic)

    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(body, encoding="utf-8")
    return str(out)


def rewrite_draft(material_path: str, out_path: str, db_url: str = "") -> str:
    """读取素材文件并改写输出增强版初稿。"""
    src = Path(material_path)
    if not src.is_file():
        raise FileNotFoundError(f"素材文件不存在: {material_path}")
    raw_material = src.read_text(encoding="utf-8", errors="ignore").strip()
    if not raw_material:
        raise ValueError("素材内容为空")

    llm_out = _try_llm_draft(
        f"请把以下参考素材重写为一篇开头更有吸引力、分段清爽的爆款初稿（不少于350字）：\n\n{raw_material[:3000]}"
    )
    if len(llm_out) >= 240:
        rewritten = text_denoise.denoise_body_text(llm_out)
    else:
        first_line = raw_material.splitlines()[0].lstrip("#").strip()[:36] or "热点深度解读"
        rewritten = "\n\n".join([
            f"# {first_line}：背后的真实逻辑与行动建议",
            f"核心观察：{raw_material}",
            "## 为什么这件事值得反复琢磨",
            "表象背后反映的是消费决策与效率习惯的变化。当大家开始重新审视每一份时间与成本投入，真正有用、可直接落地的方法才会脱颖而出。",
            "## 实操拆解",
            "- 第一步：先把原始信息里最关键的数据或反差提炼出来，放到开篇前三秒。\n"
            "- 第二步：给出清晰对照，让读者一眼看懂变化前后的具体收益。\n"
            "- 第三步：给出明确的下一步动作清单，方便收藏和转发。",
        ])

    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(rewritten, encoding="utf-8")
    return str(out)


def deliver_draft(
    draft_path: str,
    out_dir: str,
    platforms: Iterable[str] = ("wechat", "xiaohongshu", "douyin"),
    db_url: str = "",
) -> list[str]:
    """将母稿编译为各平台可用成品文件并返回文件路径列表。"""
    src = Path(draft_path)
    if not src.is_file():
        raise FileNotFoundError(f"稿件文件不存在: {draft_path}")
    text = src.read_text(encoding="utf-8", errors="ignore").strip()
    if not text:
        raise ValueError("稿件内容为空")

    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    title = lines[0].lstrip("#").strip()[:60] if lines else "一幕精选成稿"
    body = text_denoise.denoise_body_text(text) or text

    target_dir = Path(out_dir)
    target_dir.mkdir(parents=True, exist_ok=True)

    outputs: list[str] = []
    for raw_plat in platforms:
        plat = str(raw_plat or "").strip().lower()
        if plat in ("wechat", "wechat_mp"):
            html = layouter.render(body, title=title, theme="caozhou")
            p = target_dir / "wechat.html"
            p.write_text(html, encoding="utf-8")
            outputs.append(str(p))
        elif plat in ("xiaohongshu", "xhs"):
            paras = [seg.strip() for seg in body.split("\n\n") if seg.strip()]
            cards = "\n\n---\n\n".join(
                f"### 卡片 {idx + 1}\n{seg[:180]}" for idx, seg in enumerate(paras[:5])
            )
            p = target_dir / "xiaohongshu.md"
            p.write_text(f"# {title}\n\n{cards or body[:600]}\n", encoding="utf-8")
            outputs.append(str(p))
        elif plat in ("douyin", "video"):
            spoken = "\n".join(ln.lstrip("#-> ").strip() for ln in lines[:12] if ln.strip())
            p = target_dir / "douyin_script.txt"
            p.write_text(f"【开篇钩子】{title}\n\n【口播正文】\n{spoken}\n", encoding="utf-8")
            outputs.append(str(p))
        else:
            p = target_dir / f"{plat}.md"
            p.write_text(body, encoding="utf-8")
            outputs.append(str(p))
    return outputs

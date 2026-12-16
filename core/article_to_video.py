# SPDX-License-Identifier: BUSL-1.1
"""同源图文转短视频引擎（一鱼多吃放大器 · V15.11.0）。

定位：
  在已有爆款图文草稿之上，零额外重型生图成本复用草稿配图、封面与小红书卡片，
  自动压缩提炼口播脚本并合成为适配抖音、快手、微信视频号、TikTok 与 YouTube
  的高完成度短视频（含 9:16 竖屏 / 16:9 横屏双版及中英文脚本适配）。
"""
from __future__ import annotations

import os
import re
import time
from pathlib import Path
from typing import Any

from core import db

VIDEO_PLATFORM_SPECS: dict[str, dict[str, Any]] = {
    "douyin": {
        "id": "douyin",
        "name": "抖音",
        "aspect": "9:16",
        "subtitle_position": "bottom",
        "default_lang": "zh",
        "default_voice": "zh-CN-XiaoxiaoNeural",
        "max_title_len": 30,
        "region": "cn",
    },
    "kuaishou": {
        "id": "kuaishou",
        "name": "快手",
        "aspect": "9:16",
        "subtitle_position": "bottom",
        "default_lang": "zh",
        "default_voice": "zh-CN-YunxiNeural",
        "max_title_len": 30,
        "region": "cn",
    },
    "channels": {
        "id": "channels",
        "name": "微信视频号",
        "aspect": "9:16",
        "subtitle_position": "bottom",
        "default_lang": "zh",
        "default_voice": "zh-CN-XiaoxiaoNeural",
        "max_title_len": 40,
        "region": "cn",
    },
    "tiktok": {
        "id": "tiktok",
        "name": "TikTok",
        "aspect": "9:16",
        "subtitle_position": "bottom",
        "default_lang": "en",
        "default_voice": "en-US-JennyNeural",
        "max_title_len": 80,
        "region": "global",
    },
    "youtube": {
        "id": "youtube",
        "name": "YouTube",
        "aspect": "16:9",
        "subtitle_position": "bottom",
        "default_lang": "en",
        "default_voice": "en-US-GuyNeural",
        "max_title_len": 90,
        "region": "global",
    },
}


def extract_draft_visuals(draft_id: str, max_items: int = 6) -> list[Path]:
    """收集草稿目录中已产出的封面、插图与小红书卡片，直接用于图文转短视频复用。"""
    ddir = db.draft_dir(draft_id)
    found: list[Path] = []
    exts = (".png", ".jpg", ".jpeg", ".webp")
    for sub_name in ("img", "imgs", "cards"):
        sub = ddir / sub_name
        if not sub.exists():
            continue
        for f in sorted(sub.iterdir()):
            if f.is_file() and f.suffix.lower() in exts and f.stat().st_size > 200:
                found.append(f)
    for f in sorted(ddir.glob("card-*.png")):
        if f.is_file() and f.stat().st_size > 200 and f not in found:
            found.append(f)
    return found[:max(1, int(max_items or 6))]


def _extract_hashtags(title: str, body: str, lang: str = "zh") -> list[str]:
    inline = re.findall(r"#([\u4e00-\u9fffa-zA-Z0-9_]{2,20})", body or "")
    if inline:
        seen: list[str] = []
        for t in inline:
            if t not in seen:
                seen.append(t)
        return seen[:5]
    if lang == "en":
        return ["CreatorGrowth", "ContentStrategy", "ViralInsights"]
    return ["爆款拆解", "自媒体干货", "深度观察"]


def _compress_to_spoken_script(title: str, body_md: str, lang: str = "zh", style: str = "avatar", max_chars: int = 260) -> str:
    """将长图文压缩为高信息密度、前 3 秒强钩子的口播短视频文案（支持中英文与离线保底）。"""
    clean_body = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", body_md or "")
    clean_body = re.sub(r"[#>*`\-]+", " ", clean_body)
    clean_body = re.sub(r"\s+", " ", clean_body).strip()

    echo_mode = os.environ.get("YIMU_UPSTREAM_ECHO", "").strip().lower() in ("1", "true", "yes")
    if not echo_mode and len(clean_body) >= 40:
        try:
            from core import agents as AG
            if lang == "en":
                prompt = (
                    "Convert this viral Chinese/English article into a punchy 45-60s spoken English short-video script "
                    "(hook in first 3 seconds, 3 concise key points, strong CTA at end). Output spoken script only.\n\n"
                    f"Title: {title}\nArticle: {clean_body[:2500]}"
                )
            else:
                prompt = (
                    f"请把下面这篇文章改写为适合抖音/快手/视频号的高完播【{style}口播短视频脚本】（约 160~260 字）：\n"
                    "1. 第一句必须是 3 秒反常识痛点钩子；2. 中间浓缩 2~3 个硬核要点；3. 结尾引导点赞收藏评论。直接输出口播正文。\n\n"
                    f"【原题】{title}\n【原文】{clean_body[:2500]}"
                )
            res = AG.chat_for("write", [{"role": "user", "content": prompt}], temperature=0.4)
            if res and len(res.strip()) >= 40:
                return res.strip()
        except Exception:
            pass

    # 离线确定性压缩：抓核心标题 + 首尾与高信息句子
    sents = [s.strip() for s in re.split(r"[。！？!?.\n]+", clean_body) if len(s.strip()) >= 8]
    if lang == "en":
        summary_bits = ". ".join(sents[:3])[:220]
        return (
            f"Stop scrolling — here is the key takeaway behind {title[:60]}. "
            f"{summary_bits or clean_body[:180]}. "
            "Save this insight and share your thoughts in the comments."
        )
    picked: list[str] = []
    acc = 0
    for s in sents:
        if acc + len(s) > max_chars and picked:
            break
        picked.append(s)
        acc += len(s)
    core_txt = "。".join(picked) if picked else clean_body[:max_chars]
    return f"很多人其实忽略了这件事：{title[:28]}。{core_txt}。觉得有启发记得点赞收藏，评论区聊聊你的看法。"


def build_article_video_plan(
    draft_id: str,
    *,
    platform: str = "douyin",
    style: str = "avatar",
    lang: str = "",
    aspect: str = "",
    seconds: int = 20,
) -> dict[str, Any]:
    """根据已完稿图文生成【图文转短视频】可执行方案（含脚本、分图资产清单与平台参数）。"""
    draft = db.get_draft(draft_id)
    if not draft:
        raise FileNotFoundError(f"草稿不存在: {draft_id}")

    spec = VIDEO_PLATFORM_SPECS.get(platform, VIDEO_PLATFORM_SPECS["douyin"])
    use_lang = (lang or spec["default_lang"]).strip().lower()
    use_aspect = aspect if aspect in ("9:16", "16:9") else spec["aspect"]
    title = str(draft.get("title") or "爆款解读")
    body = str(draft.get("body_md") or "")

    script = _compress_to_spoken_script(title, body, lang=use_lang, style=style)
    visuals = extract_draft_visuals(draft_id)
    tags = _extract_hashtags(title, body, lang=use_lang)

    return {
        "draft_id": draft_id,
        "platform": spec["id"],
        "platform_name": spec["name"],
        "aspect": use_aspect,
        "lang": use_lang,
        "voice": spec["default_voice"],
        "subtitle_position": spec["subtitle_position"],
        "seconds": seconds,
        "title": title[:spec["max_title_len"]],
        "script": script,
        "hashtags": tags,
        "visual_assets": [str(p) for p in visuals],
        "visual_count": len(visuals),
        "reused_draft_assets": bool(visuals),
    }


def convert_article_to_video(
    draft_id: str,
    *,
    platform: str = "douyin",
    style: str = "avatar",
    lang: str = "",
    aspect: str = "",
    seconds: int = 12,
    max_visuals: int = 4,
    bgm_volume: float = 0.18,
    text_fore_color: str = "#FFFFFF",
    subtitle_enabled: bool = True,
    emit=None,
) -> dict[str, Any]:
    """一键把图文草稿合成为适配抖音/快手/视频号/TikTok/YouTube 的短视频 MP4 并登记分发态。"""
    plan = build_article_video_plan(
        draft_id,
        platform=platform,
        style=style,
        lang=lang,
        aspect=aspect,
        seconds=seconds,
    )
    ddir = db.draft_dir(draft_id)
    out_dir = ddir / "videos" / f"{plan['platform']}-{int(time.time())}"
    out_dir.mkdir(parents=True, exist_ok=True)

    visual_paths = [Path(p) for p in plan["visual_assets"][:max(1, int(max_visuals or 4))]]
    from core import video_native

    # 测试或离线探针环境支持免外网快速配音回退：若 TTS 无输出，video_native 自动生成合规无声快播 MP4
    res = video_native.make_video_native(
        script=plan["script"],
        title=plan["title"],
        seconds=max(5, int(seconds or 12)),
        aspect=plan["aspect"],
        voice=plan["voice"],
        work_dir=out_dir,
        emit=emit,
        subtitle_enabled=subtitle_enabled,
        material_mode="custom_images",
        custom_images=visual_paths,
        bgm_volume=bgm_volume,
        subtitle_position=plan["subtitle_position"],
        text_fore_color=text_fore_color,
    )

    try:
        from core import distribution
        distribution.record_platform_dispatch(
            draft_id=draft_id,
            platform=plan["platform"],
            status="ready",
            artifact_path=res.get("mp4", ""),
            note=f"已由图文生成 {plan['aspect']} 短视频（复用 {plan['visual_count']} 张草稿配图）",
        )
    except Exception:
        pass

    return {
        "ok": True,
        **plan,
        **res,
    }

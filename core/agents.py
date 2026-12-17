"""阶段化 Agent 体系：每个阶段独立模型 + 独立技能 + 独立指令。

阶段：collect 采集 / analyze 拆解 / write 写作 / image 配图 / layout 排版 / review 评审
技能库：skills/agents/*.md（frontmatter: name/description，正文=注入 prompt 的技能文本）
配置：config.yaml agents.{stage} = {model, skills: [name], instruction}
"""
from __future__ import annotations
from pathlib import Path

import yaml

BASE = Path(__file__).resolve().parent.parent
SKILLS_DIR = BASE / "skills" / "agents"

CONTENT_STAGES = {
    "collect": "采集 Agent（热榜/搜索数据获取）",
    "analyze": "拆解 Agent（爆款结构分析）",
    "write": "写作 Agent（成稿/仿写/重写）",
    "image": "配图 Agent（生图提示词与模型）",
    "layout": "排版 Agent（主题化渲染）",
    "review": "评审 Agent（多维打分）",
}

DRAMA_STAGES = {
    "director": "🎬 导演 Agent（剧本分析/节拍掌控/戏剧冲突）",
    "character_designer": "🎨 角色设计师 Agent（人物一致性/四视图设计）",
    "storyboard_artist": "📐 分镜师 Agent（景别机位/影视镜头解构）",
    "cinematographer": "🎥 摄影与动效 Agent（光影提示词/运镜动态）",
    "sound_designer": "🎧 声音总监 Agent（配音角色/BGM与情绪混音）",
}

AD_STAGES = {
    "ad_creative": "📢 广告创意分析 Agent（卖点提炼/广告脚本/竞品拆解/成片评估）",
    "ad_video": "🎬 广告视频生成 Agent（视频大模型/分镜转视频/运镜控制）",
}

STAGES = {**CONTENT_STAGES, **DRAMA_STAGES, **AD_STAGES}

STAGE_DEFAULT_SKILLS = {
    "image": ["storyboard-visual-grammar", "cinematic-optics-lighting"],
    "director": ["director-beat-sheet"],
    "character_designer": ["character-turnaround-sheet"],
    "storyboard_artist": ["storyboard-visual-grammar"],
    "cinematographer": ["cinematic-optics-lighting"],
    "sound_designer": ["sound-director-scoring"],
    "ad_creative": ["ad-video-creative", "ad-reverse-engineer",
                    "ad-creative-evaluator", "ad-category-playbook"],
    "ad_video": ["ad-video-prompt-craft"],
}


def load_config() -> dict:
    from core.llm import load_config as _llm_load_config
    return _llm_load_config()


def agents_cfg() -> dict:
    cfg = load_config().get("agents", {})
    out = {}
    for stage in STAGES:
        a = cfg.get(stage, {}) or {}
        def_skills = STAGE_DEFAULT_SKILLS.get(stage, [])
        skills = a.get("skills")
        if skills is None:
            skills = def_skills
        out[stage] = {
            "model": a.get("model", ""),
            "skills": skills,
            "instruction": a.get("instruction", "")
        }
    return out


def list_skills() -> dict:
    """读取所有技能文件及其 frontmatter 元数据：{id: {"name","description","category","scope","icon","body"}}

    ⭐ 性能：结果按目录 mtime 缓存，技能文件增删改时自动失效。
    技能库页面/Copilot/改写链高频调用此函数，缓存后单次调用从 ~50ms 降至 <1ms。
    """
    global _skills_cache
    try:
        if SKILLS_DIR.exists():
            files = list(SKILLS_DIR.glob("*.md"))
            dir_mtime = SKILLS_DIR.stat().st_mtime
            max_file_mtime = max((f.stat().st_mtime for f in files), default=0)
            cache_key = (dir_mtime, len(files), max_file_mtime)
        else:
            cache_key = (0, 0, 0)
    except OSError:
        cache_key = None
    if cache_key is not None and _skills_cache.get("key") == cache_key:
        return _skills_cache["data"]
    out = _read_skills_from_disk()
    if cache_key is not None:
        _skills_cache = {"key": cache_key, "data": out}
    return out


_skills_cache: dict = {}


def _read_skills_from_disk() -> dict:
    """从磁盘读取所有技能文件（list_skills 的实际 IO 部分）。"""
    out = {}
    if SKILLS_DIR.exists():
        for f in sorted(SKILLS_DIR.glob("*.md")):
            text = f.read_text(encoding="utf-8")
            name, desc, body = f.stem, "", text
            category = "通用技能"
            scope = "writing"
            icon = "⚡"
            if text.startswith("---"):
                try:
                    _, fm, body = text.split("---", 2)
                    meta = yaml.safe_load(fm) or {}
                    name = meta.get("name", f.stem)
                    desc = meta.get("description", "")
                    category = meta.get("category", "通用技能")
                    scope = meta.get("scope", "writing")
                    icon = meta.get("icon", "⚡")
                except Exception:
                    pass
            out[f.stem] = {
                "id": f.stem,
                "name": name,
                "description": desc,
                "category": category,
                "scope": scope,
                "icon": icon,
                "body": body.strip()
            }
    return out


def get_catalog_skills() -> list[dict]:
    return get_catalog_skills_for()


def list_skills_for(user_id: str = "", workspace_id: str = "") -> dict:
    """按用户 + 工作区三层隔离读取可用技能库；无指定时保持与全局 list_skills 一致。"""
    if not user_id and not workspace_id:
        return list_skills()
    try:
        from core import skill_hub
        return skill_hub.list_scoped_skills(user_id=user_id, workspace_id=workspace_id)
    except Exception:
        return list_skills()


def get_catalog_skills_for(
    user_id: str = "",
    workspace_id: str = "",
    category: str = "",
    platform: str = "",
) -> list[dict]:
    """返回规范化的技能库目录列表，支持按用户/工作区隔离及分类/平台筛选。"""
    raw = list_skills_for(user_id=user_id, workspace_id=workspace_id)
    icons = {
        "title-forge": "✍️",
        "de-ai": "🧠",
        "viral-copy": "🚀",
        "viral-formulas": "📈",
        "xhs-style": "📕",
        "colloquial": "🗣️",
        "x-thread-viral": "𝕏",
        "visual-hierarchy-layout": "📐",
        "contrarian-insight": "💡",
        "user-evolving-habit": "🧠",
        "storyboard-visual-grammar": "🎬",
        "cinematic-optics-lighting": "🎭",
        "sound-director-scoring": "🎧",
        "judge-strict": "⚖️",
        "heritage-narrative": "🏮",
        "query-expand": "🔍",
        "pro-writing": "📝",
        "pro-layout": "📰",
        "character-turnaround-sheet": "📐",
        "director-beat-sheet": "🎞️",
        "王家卫式独白": "🎭",
    }
    categories = {
        "title-forge": "爆款转化",
        "viral-copy": "爆款转化",
        "viral-formulas": "爆款转化",
        "x-thread-viral": "平台特色",
        "xhs-style": "平台特色",
        "de-ai": "文风调优",
        "colloquial": "文风调优",
        "contrarian-insight": "认知穿透",
        "user-evolving-habit": "自主进化",
        "pro-writing": "深度长文",
        "pro-layout": "排版美学",
        "visual-hierarchy-layout": "排版美学",
        "storyboard-visual-grammar": "短剧影音",
        "cinematic-optics-lighting": "短剧影音",
        "sound-director-scoring": "短剧影音",
        "character-turnaround-sheet": "短剧影音",
        "director-beat-sheet": "短剧影音",
        "heritage-narrative": "特色母语",
        "judge-strict": "品控质检",
        "query-expand": "全网溯源",
        "王家卫式独白": "文风调优",
    }
    scopes = {
        "title-forge": "writing",
        "de-ai": "writing",
        "viral-copy": "writing",
        "viral-formulas": "writing",
        "xhs-style": "writing",
        "x-thread-viral": "writing",
        "colloquial": "writing",
        "contrarian-insight": "writing",
        "user-evolving-habit": "writing",
        "pro-writing": "writing",
        "pro-layout": "writing",
        "visual-hierarchy-layout": "writing",
        "heritage-narrative": "writing",
        "judge-strict": "writing",
        "query-expand": "writing",
        "王家卫式独白": "both",
        "storyboard-visual-grammar": "video",
        "cinematic-optics-lighting": "video",
        "sound-director-scoring": "video",
        "character-turnaround-sheet": "video",
        "director-beat-sheet": "video",
    }
    result = []
    for k, v in raw.items():
        cat = v.get("category") if v.get("category") not in ("", None, "通用技能") else categories.get(k, "通用技能")
        sc = v.get("scope") if v.get("scope") else scopes.get(k, "writing")
        ic = v.get("icon") if v.get("icon") not in ("", None, "⚡") else icons.get(k, "⚡")
        plats = v.get("platforms") or ["all"]
        if category and cat != category:
            continue
        if platform and "all" not in plats and platform not in plats:
            continue
        result.append({
            "id": k,
            "name": v.get("name") or k,
            "description": v.get("description") or "",
            "icon": ic,
            "category": cat,
            "scope": sc,
            "layer": v.get("layer", "official"),
            "readonly": bool(v.get("readonly", True)),
            "protected": bool(v.get("protected", False)),
            "platforms": plats,
            "stats": v.get("stats") or {},
        })
    return result


def skills_for(stage: str) -> list[str]:
    return agents_cfg().get(stage, {}).get("skills", [])


ROUTING_STAGE_MAP = {
    "write": "writer",
    "analyze": "analyzer",
    "review": "critic",
    "director": "drama",
    "character_designer": "drama",
    "storyboard_artist": "drama",
    "cinematographer": "drama",
    "sound_designer": "drama",
    "image": "image",
    "video": "video",
}


def model_for(stage: str, default: str = "") -> str:
    """获取指定阶段生效的模型ID。"""
    cfg = load_config()
    a_model = cfg.get("agents", {}).get(stage, {}).get("model", "").strip()
    if a_model:
        return a_model

    routing_key = ROUTING_STAGE_MAP.get(stage)
    if routing_key:
        r_model = cfg.get("gateway", {}).get("agent_routing", {}).get(routing_key, "").strip()
        if r_model:
            return r_model

    if default:
        return default

    gw_model = cfg.get("gateway", {}).get("model", "").strip()
    if gw_model:
        return gw_model

    # V15.9.7：主通道没有文字模型时，跟随文字能力线（跨通道自动挑选）；
    # 全部通道都没有文字模型时返回空——由 llm.chat 给出「未配置」人话提示，
    # 不再硬编码 deepseek-chat（出厂预设不该从代码里冒出来）。
    try:
        from core.llm import resolve_capability_default
        cap = resolve_capability_default("text")
        if cap.get("model_tag"):
            # 用 model_tag（跨通道时带 通道/模型 前缀），解析器据此切到正确端点
            return str(cap["model_tag"])
    except Exception:
        pass
    return ""


def compose_system(
    stage: str,
    base_prompt: str,
    *,
    user_id: str = "",
    workspace_id: str = "",
    extra_skills: list[str] | None = None,
) -> str:
    """base + 隔离技能库（官方/工作区/个人） + 阶段自定义指令 + 工作区6维数字人设画像。"""
    uid = user_id or (_resolve_context_user_id() or "")
    wid = workspace_id
    ws_skills: list[str] = []
    if not wid:
        try:
            from core import workspace
            cur_ws = workspace.get_current_workspace()
            wid = str(cur_ws.get("id") or "")
            if stage == "write":
                ws_cfg = cur_ws.get("config") or {}
                if isinstance(ws_cfg.get("skills"), list):
                    ws_skills = [str(x) for x in ws_cfg["skills"] if str(x).strip()]
        except Exception:
            wid = ""
    skill_lib = list_skills_for(user_id=uid, workspace_id=wid)
    chosen: list[str] = []
    for s_name in list(skills_for(stage)) + ws_skills + list(extra_skills or []):
        if s_name and s_name not in chosen:
            chosen.append(s_name)
    parts = [base_prompt] if base_prompt else []
    for name in chosen:
        sk = skill_lib.get(name)
        if sk:
            parts.append(f"【技能·{sk['name']}】{sk['description']}\n{sk['body']}")
    inst = agents_cfg().get(stage, {}).get("instruction", "")
    if inst:
        parts.append(f"【本阶段特别要求】{inst}")
    # ⭐ V9.4.0：在核心内容生成与剧本创作阶段自动贯通当前工作区 6 维数字画像
    if stage in ("write", "director", "ad_creative"):
        try:
            from core import workspace
            prof_prompt = workspace.build_profile_system_prompt()
            if prof_prompt:
                parts.append(prof_prompt.strip())
        except Exception:
            pass
    return "\n\n".join(parts)


def _resolve_context_user_id() -> str | None:
    """从当前请求上下文自动提取 user_id，防止调用点漏传导致 BYOK 与免费额度失效。"""
    try:
        from web import admin as _web_admin
        u = _web_admin._CURRENT_USER.get()
        if isinstance(u, dict) and u.get("id"):
            return str(u["id"])
    except Exception:
        pass
    return None


def chat_for(stage: str, messages: list[dict], fallback_model: str = "", **kw) -> str:
    """按阶段的模型与技能调用 LLM，自动感知跨供应商与平滑回退，并自动透传 user_id。"""
    from core import llm
    if not kw.get("user_id"):
        ctx_uid = _resolve_context_user_id()
        if ctx_uid:
            kw["user_id"] = ctx_uid
    sys = compose_system(stage, "")
    msgs = list(messages)
    if sys:
        if msgs and msgs[0].get("role") == "system":
            msgs[0] = {"role": "system", "content": msgs[0]["content"] + "\n\n" + sys}
        else:
            msgs = [{"role": "system", "content": sys}] + msgs
    target_m = model_for(stage, fallback_model)
    return llm.chat(msgs, model=target_m, stage=stage, **kw)

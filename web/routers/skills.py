# SPDX-License-Identifier: BUSL-1.1
"""技能库 / Agent / 习惯进化 / 名家音色 / IP 角色 / 工作区路由(R11 巨石拆分,自 web/admin.py 整体迁出)。

⭐ 拆分约定:
- `_a` 指向 web.admin 模块对象,凡引用 admin 模块级 helper/常量一律走 `_a.X`
  (晚绑定:测试对 web_admin.* 的 monkeypatch 继续生效);
- 族内路由保持与拆分前完全一致的注册顺序;
- admin.py 底部统一 include 本 router。"""
from __future__ import annotations

import asyncio  # noqa: F401
import base64  # noqa: F401
import hashlib  # noqa: F401
import json  # noqa: F401
import re  # noqa: F401
import time  # noqa: F401
import uuid  # noqa: F401
from pathlib import Path  # noqa: F401
from fastapi import APIRouter, HTTPException, Request  # noqa: E402
from fastapi.responses import (FileResponse, HTMLResponse,  # noqa: E402,F401
                               JSONResponse, Response, StreamingResponse)

from web import admin as _a  # noqa: E402  (循环安全:admin 底部才 include 本模块)
from core.blocking import run_blocking  # noqa: E402,F811  (受界阻塞池)

from web.draft_guard import DraftOwnerRoute  # noqa: E402  稳定类身份
router = APIRouter(route_class=DraftOwnerRoute)  # {did} 归属校验路由类

from core import db, orchestrator  # noqa: E402,F811
from fastapi import HTTPException, Request  # noqa: E402,F811
from fastapi.responses import FileResponse  # noqa: E402,F811

def _active_workspace_id() -> str:
    try:
        from core import workspace
        return str((workspace.get_current_workspace() or {}).get('id') or '')
    except Exception:
        return ''


@router.get('/api/skills/all')
def skills_all(request: Request):
    u = _a.guard(request)
    from core import agents as AG
    from core import skill_hub
    uid = _a._current_user_id(u)
    wid = str(request.query_params.get('workspace_id') or _active_workspace_id())
    sk = skill_hub.list_scoped_skills(user_id=uid, workspace_id=wid)
    usage = {}
    for stage, a in AG.agents_cfg().items():
        for name in a.get('skills', []):
            usage.setdefault(name, []).append(stage)
    refs = {}
    rd = _a.BASE / 'skills' / 'refs'
    if rd.exists():
        for lib in sorted(rd.iterdir()):
            if lib.is_dir():
                refs[lib.name] = sorted((f.name for f in lib.rglob('*.md')))
    return {'skills': sk, 'usage': usage, 'stages': AG.STAGES, 'refs': refs, 'workspace_id': wid}

@router.get('/api/agents/config')
def agents_config(request: Request):
    """获取所有 13 个 Agent 与 岗位阶段配置信息"""
    u = _a.guard(request)
    from core import agents as AG
    uid = _a._current_user_id(u)
    wid = _active_workspace_id()
    return {'ok': True, 'stages': AG.STAGES, 'agents': AG.agents_cfg(), 'skills': {k: v['description'] for k, v in AG.list_skills_for(user_id=uid, workspace_id=wid).items()}}

@router.post('/api/skills/save')
async def skills_save(request: Request):
    u = _a.guard(request)
    from core import skill_hub
    body = await request.json()
    name = (body.get('name') or '').strip()
    desc = (body.get('description') or '').strip()
    text = (body.get('body') or '').strip()
    uid = _a._current_user_id(u)
    wid = str(body.get('workspace_id') or _active_workspace_id())
    scope_layer = str(body.get('layer') or 'user').strip()
    try:
        saved = skill_hub.save_scoped_skill(
            name=name,
            description=desc,
            body=text,
            user_id=uid,
            workspace_id=wid,
            scope_layer=scope_layer,
            category=str(body.get('category') or '个人技能'),
            stage=str(body.get('stage') or 'write'),
            scope=str(body.get('scope') or 'writing'),
            platforms=body.get('platforms') if isinstance(body.get('platforms'), list) else None,
            is_admin=_a._is_admin_user(u),
        )
    except ValueError as e:
        raise HTTPException(400, str(e))
    return {'ok': True, 'name': saved['id'], 'skill': saved}

@router.post('/api/skills/delete')
async def skills_delete(request: Request):
    u = _a.guard(request)
    from core import skill_hub
    body = await request.json()
    name = (body.get('name') or body.get('id') or '').strip()
    uid = _a._current_user_id(u)
    wid = str(body.get('workspace_id') or _active_workspace_id())
    try:
        res = skill_hub.delete_scoped_skill(
            skill_id=name,
            user_id=uid,
            workspace_id=wid,
            is_admin=_a._is_admin_user(u),
        )
    except PermissionError as e:
        raise HTTPException(403, str(e))
    except FileNotFoundError as e:
        raise HTTPException(404, str(e))
    except ValueError as e:
        raise HTTPException(400, str(e))
    return res

@router.post('/api/skills/distill')
async def skills_distill(request: Request):
    """蒸馏：贴入爆款文章/名人文风 → AI 提炼成结构化技能文件（落入创作者私有隔离空间）。"""
    u = _a.guard(request)
    body = await request.json()
    name_raw = (body.get('name') or '').strip()
    text = (body.get('text') or '').strip()
    if not text or len(text) < 50:
        raise HTTPException(400, '请贴入至少 50 字的文章/语录')
    uid = _a._current_user_id(u)
    wid = str(body.get('workspace_id') or _active_workspace_id())
    jid = f'dist-{uuid.uuid4().hex[:8]}'

    def _run():
        try:
            from core import skill_hub
            res = skill_hub.extract_viral_gene(
                samples=[text],
                name=name_raw or f'文风蒸馏-{jid[:6]}',
                user_id=uid,
                workspace_id=wid,
                save=True,
            )
            sk = res['skill']
            _a.update_async_job(jid, status='done', step='文风蒸馏完成并已入库！', progress=100, result={'slug': sk['id'], 'desc': sk['description']})
        except Exception as e:
            _a.update_async_job(jid, status='failed', error=str(e)[:300], step='蒸馏失败')
    return _a.spawn_user_job(u, f'名家文风语料蒸馏: {name_raw[:14]}', _run, jid=jid,
                             task_type='voice_distill', params={'name': name_raw},
                             initial_step='AI 蒸馏风格规则与写作指纹中…')

@router.get('/api/skills/catalog')
def skills_catalog_filtered(request: Request):
    """按分类、平台或作用域筛选三层隔离 Skill 目录（附带实战胜率统计）。"""
    u = _a.guard(request)
    from core import agents as AG
    uid = _a._current_user_id(u)
    wid = str(request.query_params.get('workspace_id') or _active_workspace_id())
    category = str(request.query_params.get('category') or '').strip()
    platform = str(request.query_params.get('platform') or '').strip()
    items = AG.get_catalog_skills_for(user_id=uid, workspace_id=wid, category=category, platform=platform)
    return {'ok': True, 'skills': items, 'total': len(items), 'workspace_id': wid}

@router.post('/api/skills/import')
async def skills_import(request: Request):
    """导入外部 Skill 文件（.md / .json / .zip）。"""
    u = _a.guard(request)
    from core import skill_hub
    body = await request.json()
    try:
        res = skill_hub.import_skill_package(
            filename=str(body.get('filename') or 'imported.md'),
            content_text=str(body.get('content') or body.get('text') or ''),
            content_base64=str(body.get('content_base64') or ''),
            user_id=_a._current_user_id(u),
            workspace_id=str(body.get('workspace_id') or _active_workspace_id()),
            scope_layer=str(body.get('layer') or 'user'),
            is_admin=_a._is_admin_user(u),
        )
    except ValueError as e:
        raise HTTPException(400, str(e))
    return res

@router.get('/api/skills/export/{name}')
def skills_export(name: str, request: Request, fmt: str='md'):
    """导出指定技能为可分享 .md / .json / 受保护 .yimu-skill。"""
    u = _a.guard(request)
    from core import skill_hub
    try:
        return skill_hub.export_skill_package(
            name,
            fmt=fmt,
            user_id=_a._current_user_id(u),
            workspace_id=str(request.query_params.get('workspace_id') or _active_workspace_id()),
            is_admin=_a._is_admin_user(u),
        )
    except PermissionError as e:
        raise HTTPException(403, str(e))
    except FileNotFoundError as e:
        raise HTTPException(404, str(e))

@router.get('/api/skills/marketplace')
def skills_marketplace(request: Request):
    """获取精选场景 Skill 组合包市场目录。"""
    _a.guard(request)
    from core import skill_hub
    return {'ok': True, 'packs': skill_hub.list_marketplace_packs()}

@router.post('/api/skills/marketplace/install')
async def skills_marketplace_install(request: Request):
    """一键装配精选 Skill 组合包到当前工作区。"""
    u = _a.guard(request)
    from core import skill_hub
    body = await request.json()
    try:
        return skill_hub.install_marketplace_pack(
            pack_id=str(body.get('pack_id') or ''),
            user_id=_a._current_user_id(u),
            workspace_id=str(body.get('workspace_id') or _active_workspace_id()),
        )
    except FileNotFoundError as e:
        raise HTTPException(404, str(e))
    except ValueError as e:
        raise HTTPException(400, str(e))

@router.post('/api/skills/extract_gene')
async def skills_extract_gene(request: Request):
    """爆款基因提取：输入 1~10 篇同赛道爆款范文，生成专属复合 Skill 入库。"""
    u = _a.guard(request)
    from core import skill_hub
    body = await request.json()
    samples = body.get('samples')
    if not isinstance(samples, list):
        single = str(body.get('text') or body.get('content') or '').strip()
        samples = [single] if single else []
    try:
        return skill_hub.extract_viral_gene(
            samples=samples,
            name=str(body.get('name') or ''),
            platforms=body.get('platforms') if isinstance(body.get('platforms'), list) else None,
            stage=str(body.get('stage') or 'write'),
            user_id=_a._current_user_id(u),
            workspace_id=str(body.get('workspace_id') or _active_workspace_id()),
            save=bool(body.get('save', True)),
        )
    except ValueError as e:
        raise HTTPException(400, str(e))

@router.post('/api/skills/race')
async def skills_race(request: Request):
    """双 Skill 赛马对比：同一选题对比两套 Skill 配方的标题钩子与大纲评分。"""
    u = _a.guard(request)
    from core import skill_hub
    body = await request.json()
    try:
        return skill_hub.race_skills_preview(
            topic=str(body.get('topic') or ''),
            skill_a=str(body.get('skill_a') or 'viral-formulas'),
            skill_b=str(body.get('skill_b') or 'user-evolving-habit'),
            platform=str(body.get('platform') or 'wechat_mp'),
            user_id=_a._current_user_id(u),
            workspace_id=str(body.get('workspace_id') or _active_workspace_id()),
        )
    except ValueError as e:
        raise HTTPException(400, str(e))

@router.post('/api/skills/feedback')
async def skills_feedback(request: Request):
    """回填发布战绩/评分，统计 Skill 实战胜率。"""
    u = _a.guard(request)
    from core import skill_hub
    body = await request.json()
    skill_ids = body.get('skill_ids') if isinstance(body.get('skill_ids'), list) else []
    try:
        return skill_hub.record_skill_outcome(
            skill_ids=skill_ids,
            draft_id=str(body.get('draft_id') or ''),
            platform=str(body.get('platform') or ''),
            score=float(body.get('score') or 0.0),
            views=int(body.get('views') or 0),
            likes=int(body.get('likes') or 0),
            win=body.get('win'),
            user_id=_a._current_user_id(u),
            workspace_id=str(body.get('workspace_id') or _active_workspace_id()),
        )
    except ValueError as e:
        raise HTTPException(400, str(e))

@router.get('/api/skills/ref')
def skills_ref(request: Request, path: str=''):
    _a.guard(request)
    base = (_a.BASE / 'skills' / 'refs').resolve()
    f = (base / path).resolve()
    # 字符串前缀判定会放过 skills/refs_other/x.md（同前缀的兄弟目录），
    # 改为按路径组件判断，详见 core/pathsafe.py。
    from core.pathsafe import is_within
    if not is_within(f, base) or not f.exists() or f.suffix != '.md':
        raise HTTPException(404, '文件不存在')
    return FileResponse(f)

@router.get('/api/habit/status')
def habit_status(request: Request):
    """获取当前创作者自主进化习惯技能的状态与特征规则"""
    u = _a.guard(request)
    from core import habit_learner
    wid = str(request.query_params.get('workspace_id') or _active_workspace_id())
    return habit_learner.get_habit_status(user_id=_a._current_user_id(u), workspace_id=wid)

@router.post('/api/habit/evolve')
async def habit_evolve(request: Request):
    """从近期定稿与改稿差异中提取语言习惯并自主进化技能"""
    u = _a.guard(request)
    body = await request.json() if 'application/json' in (request.headers.get('content-type') or '') else {}
    limit = int(body.get('limit', 5)) if isinstance(body, dict) else 5
    wid = str((body or {}).get('workspace_id') or _active_workspace_id()) if isinstance(body, dict) else _active_workspace_id()
    from core import habit_learner
    return habit_learner.evolve_from_drafts(limit=limit, user_id=_a._current_user_id(u), workspace_id=wid)

@router.post('/api/habit/reset')
def habit_reset(request: Request):
    """重置自主进化习惯为初始基线"""
    u = _a.guard(request)
    from core import habit_learner
    wid = str(request.query_params.get('workspace_id') or _active_workspace_id())
    return habit_learner.reset_habit_skill(user_id=_a._current_user_id(u), workspace_id=wid)

@router.get('/api/habit/versions')
def habit_versions(request: Request):
    """查看自主进化历史版本快照"""
    u = _a.guard(request)
    from core import habit_learner
    wid = str(request.query_params.get('workspace_id') or _active_workspace_id())
    return {'ok': True, 'versions': habit_learner.list_habit_versions(user_id=_a._current_user_id(u), workspace_id=wid)}

@router.post('/api/habit/rollback')
async def habit_rollback(request: Request):
    """回滚自主进化习惯到指定历史版本"""
    u = _a.guard(request)
    body = await request.json()
    from core import habit_learner
    wid = str(body.get('workspace_id') or _active_workspace_id())
    res = habit_learner.rollback_habit_version(int(body.get('version') or 0), user_id=_a._current_user_id(u), workspace_id=wid)
    if not res.get('success'):
        raise HTTPException(404, res.get('message') or '回滚失败')
    return res

@router.get('/api/voices/all')
def voices_all(request: Request):
    _a.guard(request)
    return orchestrator.list_famous_voices()

@router.post('/api/skills/distill_deep')
async def skills_distill_deep(request: Request):
    _a.guard(request)
    body = await request.json()
    content = body.get('content', '')
    distill_type = body.get('distill_type', 'all')
    author_name = body.get('author_name', '')
    _a.require_credits('deep_distill', 1, f'深度逆向蒸馏 [{author_name}]')

    def _run():
        return orchestrator.deep_distill_anything(content, distill_type, author_name)
    try:
        return await run_blocking(_run)
    except Exception as e:
        raise HTTPException(500, f'深度蒸馏失败: {e}')

@router.get('/api/ip_characters')
def list_ip_characters_endpoint(request: Request):
    _a.guard(request)
    return {'characters': db.list_ip_characters()}

@router.post('/api/ip_characters/save')
async def save_ip_character_endpoint(request: Request):
    _a.guard(request)
    body = await request.json()
    res = db.save_ip_character(name=body.get('name', '新角色'), gender=body.get('gender', ''), age_group=body.get('age_group', ''), style=body.get('style', ''), avatar_url=body.get('avatar_url', ''), turnaround_sheet_url=body.get('turnaround_sheet_url', ''), features_en=body.get('features_en', ''), dialogue_tone=body.get('dialogue_tone', ''), cid=body.get('id'))
    return {'ok': True, 'character': res}

@router.post('/api/ip_characters/export_from_drama')
async def export_ip_character_from_drama_endpoint(request: Request):
    _a.guard(request)
    from core import short_drama
    body = await request.json()
    draft_id = body.get('draft_id')
    char_id = body.get('char_id')
    res = short_drama.export_character_to_ip_hub(draft_id, char_id)
    return res

@router.post('/api/ip_characters/bind_to_drama')
async def bind_ip_character_to_drama_endpoint(request: Request):
    _a.guard(request)
    from core import short_drama
    body = await request.json()
    draft_id = body.get('draft_id')
    char_id = body.get('char_id')
    ip_char_id = body.get('ip_char_id')
    res = short_drama.bind_ip_character_to_draft(draft_id, char_id, ip_char_id)
    return res

@router.post('/api/ip_characters/delete')
async def delete_ip_character_endpoint(request: Request):
    _a.guard(request)
    body = await request.json()
    cid = body.get('id')
    ok = db.delete_ip_character(cid)
    return {'ok': ok}

@router.get('/api/workspaces')
def list_workspaces_endpoint(request: Request):
    u = _a.guard(request)
    from core import workspace
    from core.agents import get_catalog_skills_for
    active = workspace.get_current_workspace()
    uid = _a._current_user_id(u)
    wid = str((active or {}).get('id') or '')
    return {'workspaces': workspace.list_all_workspaces(), 'active': active, 'available_skills': get_catalog_skills_for(user_id=uid, workspace_id=wid)}

@router.get('/api/workspaces/skills')
def workspace_skills_endpoint(request: Request):
    u = _a.guard(request)
    from core.agents import get_catalog_skills_for
    uid = _a._current_user_id(u)
    wid = str(request.query_params.get('workspace_id') or _active_workspace_id())
    return {'ok': True, 'skills': get_catalog_skills_for(user_id=uid, workspace_id=wid)}

@router.post('/api/workspaces/switch')
async def switch_workspace_endpoint(request: Request):
    _a.guard(request)
    from core import workspace
    body = await request.json()
    wid = body.get('workspace_id')
    active = workspace.switch_workspace(wid)
    return {'ok': True, 'active': active}

@router.post('/api/workspaces/create')
async def create_workspace_endpoint(request: Request):
    _a.guard(request)
    from core import workspace
    body = await request.json()
    name = body.get('name')
    desc = body.get('desc', '')
    config = body.get('config') or {}
    try:
        res = workspace.create_new_workspace(name, desc, config=config)
        return {'ok': True, 'workspace': res}
    except Exception as e:
        raise HTTPException(400, str(e))

@router.post('/api/workspaces/update')
async def update_workspace_endpoint(request: Request):
    _a.guard(request)
    from core import workspace
    body = await request.json()
    wid = body.get('workspace_id') or body.get('id')
    name = body.get('name')
    desc = body.get('desc', '')
    config = body.get('config')
    try:
        res = workspace.update_workspace_info(wid, name, desc, config=config)
        return {'ok': True, 'workspace': res}
    except Exception as e:
        raise HTTPException(400, str(e))

@router.post('/api/workspaces/delete')
async def delete_workspace_endpoint(request: Request):
    _a.guard(request)
    from core import workspace
    body = await request.json()
    wid = body.get('workspace_id') or body.get('id')
    try:
        res = workspace.delete_workspace_by_id(wid)
        return {'ok': True, **res}
    except Exception as e:
        raise HTTPException(400, str(e))


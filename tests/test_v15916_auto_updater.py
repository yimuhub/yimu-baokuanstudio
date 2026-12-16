# -*- coding: utf-8 -*-
"""v15.9.16 专项单测：自动更新助手（检测 + 管理员一键升级）。

锁定契约：
1. /api/system/check_update 返回 can_upgrade，且仅管理员/所有者为 True；
2. can_upgrade 只是展示信号，不构成授权——升级接口仍由 guard_admin 兜底；
3. 前端引入 auto-updater.js，且模块只通过既有接口升级、带 CSRF、不重复造鉴权；
4. 自动检测只读幂等，不自动执行代码替换。
"""
from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from web.admin import app

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_check_update_exposes_can_upgrade_for_anonymous(monkeypatch):
    """未登录访问检测接口：可公开，但 can_upgrade 必须为 False。"""
    from core import updater
    monkeypatch.setattr(
        updater, 'check_for_updates',
        lambda force=False: {'ok': True, 'has_update': False, 'latest_version': '15.10.0'},
    )
    client = TestClient(app)
    res = client.get('/api/system/check_update?force=true')
    assert res.status_code == 200
    body = res.json()
    assert 'can_upgrade' in body
    assert body['can_upgrade'] is False


def test_check_update_can_upgrade_true_for_admin(monkeypatch):
    """管理员身份：can_upgrade 为 True（loopback 自动管理员）。"""
    from core import updater
    monkeypatch.setattr(
        updater, 'check_for_updates',
        lambda force=False: {'ok': True, 'has_update': True, 'latest_version': '15.10.1'},
    )
    from web import admin as wa

    monkeypatch.setattr(
        wa, 'get_current_user',
        lambda request: {'id': 'u-admin', 'role': 'admin'},
    )
    from web.routers import system as sys_router
    monkeypatch.setattr(sys_router._a, 'get_current_user',
                        lambda request: {'id': 'u-admin', 'role': 'admin'})
    client = TestClient(app)
    res = client.get('/api/system/check_update?force=true')
    assert res.status_code == 200
    assert res.json()['can_upgrade'] is True


def test_upgrade_still_requires_admin_despite_display_flag():
    """can_upgrade 不构成授权：未登录直接调升级接口必须被拒。"""
    client = TestClient(app)
    res = client.post('/api/system/upgrade')
    assert res.status_code in (401, 403)


def test_frontend_wires_auto_updater_module():
    """前端必须引入自动更新模块，且模块走既有接口。"""
    html = (REPO_ROOT / 'web/templates/index.html').read_text(encoding='utf-8')
    assert 'auto-updater.js' in html
    js = (REPO_ROOT / 'web/static/js/auto-updater.js').read_text(encoding='utf-8')
    assert '/api/system/check_update' in js
    assert '/api/system/upgrade' in js
    # 状态变更必须带 CSRF token
    assert 'csrfHeaders' in js
    # 模块只暴露 start/check，升级动作由后端鉴权
    assert 'window.YimuAutoUpdater' in js


def test_auto_updater_does_not_silently_upgrade():
    """自动检测流程只读：模块启动/定时检测里不得直接调用升级。"""
    js = (REPO_ROOT / 'web/static/js/auto-updater.js').read_text(encoding='utf-8')
    # check() 仅请求 check_update；升级只在用户点击时经 startUpgrade 触发
    check_fn = js.split('function check(force)', 1)[1].split('function startUpgrade', 1)[0]
    assert '/api/system/upgrade' not in check_fn
    assert 'startUpgrade' in js

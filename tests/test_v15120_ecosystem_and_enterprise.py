# SPDX-License-Identifier: BUSL-1.1
"""V15.12.0（长汀曲）生态扩展与企业商业交付验收测试：
1. Chrome/Edge 11 平台浏览器同步助手扩展清单与 /api/system/sync_helper 打包下载；
2. 团队/MCN sub_accounts 成员管理与草稿三态审校工作流；
3. 受保护商业 Skill（.yimu-skill HMAC 封装防泄密）与精选 Skill 组合包集市安装；
4. 售后脱敏诊断包（掩码所有密钥）、分布式 Redis 状态适配器与多 Worker 集群编排；
5. 前端 skill-studio.js?v=15.12.0 注入。
"""
from __future__ import annotations

import io
import json
import zipfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from tests.wsb_common import unique_name

REPO_ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture()
def v15120_env(tmp_path, monkeypatch):
    from core import auth as core_auth
    from core import billing as cb
    from core import db as core_db
    from core import imagegen as imagegen_mod
    from core import llm as llm_mod
    from core import orchestrator as orch_mod
    from studio.db import get_engine, init_db
    from studio.membership import capabilities as caps
    from web import admin as web_admin

    test_db = tmp_path / "unified_v15120.db"
    studio_url = f"sqlite:///{test_db}"
    engine = get_engine(studio_url)
    init_db(engine)

    monkeypatch.setattr(core_db, "DB_PATH", test_db)
    monkeypatch.setattr(core_db, "DATA", tmp_path)
    monkeypatch.setattr(core_auth, "DB_PATH", test_db)
    monkeypatch.setattr(cb, "DATA_DIR", tmp_path)
    monkeypatch.setattr(cb, "BILLING_FILE", tmp_path / "billing.json")
    monkeypatch.setenv("YIMU_DB_URL", studio_url)
    monkeypatch.setattr(caps, "_session_factory_cache", {})
    monkeypatch.setattr(web_admin, "_SEEN", {})
    monkeypatch.setenv("YIMU_MULTIUSER", "1")
    monkeypatch.setenv("YIMU_UPSTREAM_ECHO", "1")
    monkeypatch.setattr(llm_mod, "available", lambda *a, **k: False)
    monkeypatch.setattr(imagegen_mod, "generate_and_inject_images", lambda *a, **k: [])
    monkeypatch.setattr(imagegen_mod, "gen_image", lambda *a, **k: False)
    monkeypatch.setattr(orch_mod, "_cfg_theme", lambda: ("spring-fresh", "minimal_ivory"))
    try:
        with TestClient(web_admin.app, raise_server_exceptions=False) as client:
            yield client, tmp_path
    finally:
        engine.dispose()


def _auth_client(client: TestClient, prefix: str) -> tuple[str, dict[str, str]]:
    uname = unique_name(prefix)
    r_reg = client.post("/api/auth/register", json={"username": uname, "password": "StrongPass!2026"})
    assert r_reg.status_code == 200, r_reg.text
    uid = str((r_reg.json().get("user") or {}).get("id") or "")
    csrf = f"csrf-{uid[:8]}"
    client.cookies.set("csrf_token", csrf)
    hdr = {"X-CSRF-Token": csrf}
    client.post("/api/billing/ui/init", headers=hdr)
    return uid, hdr


def test_v15120_browser_extension_and_team_review_and_diag_bundle(v15120_env):
    client, _tmp = v15120_env
    _uid, hdr = _auth_client(client, "team_owner")

    # 1. 验证 Manifest V3 扩展及一键下载 zip
    manifest = json.loads((REPO_ROOT / "extensions" / "yimu-sync-helper" / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["manifest_version"] == 3
    assert any("mp.weixin.qq.com" in h for h in manifest["host_permissions"])
    assert any("studio.youtube.com" in h for h in manifest["host_permissions"])

    r_zip = client.get("/api/system/sync_helper")
    assert r_zip.status_code == 200
    with zipfile.ZipFile(io.BytesIO(r_zip.content)) as zf:
        names = set(zf.namelist())
        assert "yimu-sync-helper/manifest.json" in names
        assert "yimu-sync-helper/popup.js" in names
        assert "yimu-sync-helper/content.js" in names

    # 2. 验证团队子账号管理与草稿三态审校流
    r_mem = client.post("/api/team/members", json={
        "username": "writer_xiao_zhang",
        "role": "writer",
        "daily_credit_limit": 3000,
        "workspace_ids": ["ws-default"],
    }, headers=hdr)
    assert r_mem.status_code == 200
    mid = r_mem.json()["member"]["id"]
    assert len(client.get("/api/team/members").json()["members"]) == 1

    r_new = client.post("/api/drafts/create", json={"title": "团队审校稿", "body_md": "这是一篇等待主编审阅的爆款图文。"}, headers=hdr)
    assert r_new.status_code == 200
    did = (r_new.json().get("draft") or r_new.json())["id"]

    r_sub = client.post(f"/api/drafts/{did}/review/submit", json={"note": "请核查开头钩子"}, headers=hdr)
    assert r_sub.status_code == 200 and r_sub.json()["review"]["status"] == "pending_review"
    assert len(client.get("/api/team/reviews?status=pending_review").json()["reviews"]) == 1

    r_dec = client.post(f"/api/drafts/{did}/review/decision", json={"decision": "approved", "comment": "可以推送公众号"}, headers=hdr)
    assert r_dec.status_code == 200 and r_dec.json()["review"]["status"] == "approved"

    assert client.delete(f"/api/team/members/{mid}", headers=hdr).status_code == 200
    assert len(client.get("/api/team/members").json()["members"]) == 0

    # 3. 售后脱敏诊断包与 Redis 状态/集群配置检查
    r_diag = client.get("/api/ops/diagnostic_bundle")
    assert r_diag.status_code == 200
    diag_data = r_diag.json()
    assert diag_data["version"]["version"] == "15.12.0"
    assert "dist_state" in diag_data["runtime"]

    from core import dist_state
    assert dist_state.set_state("k1", "v1", ttl_sec=30)
    assert dist_state.get_state("k1") == "v1"
    cluster_yml = (REPO_ROOT / "deploy" / "cloud" / "docker-compose.cluster.yml").read_text(encoding="utf-8")
    assert "postgres:16-alpine" in cluster_yml and "redis:7-alpine" in cluster_yml and "--workers" in cluster_yml


def test_v15120_protected_yimu_skill_and_marketplace(v15120_env):
    client_owner, _ = v15120_env
    _uid_a, hdr_a = _auth_client(client_owner, "skill_seller")

    # 1. 创建个人技能并导出受保护签名 .yimu-skill 包
    r_save = client_owner.post("/api/skills/save", json={
        "name": "agency-core-secret",
        "description": "机构私域核心转化脚本公式",
        "body": "## 机密写作流程\n1. 先埋痛点再给对比数据。\n2. 结尾绑定私域福利钩子。",
    }, headers=hdr_a)
    assert r_save.status_code == 200

    r_seal = client_owner.get("/api/skills/export/agency-core-secret?fmt=yimu-skill")
    assert r_seal.status_code == 200
    sealed_json = r_seal.json()["content"]
    assert "机密写作流程" not in sealed_json

    # 篡改签名包必须被拒绝
    tampered = json.loads(sealed_json)
    tampered["signature"] = "0" * 64
    r_tamper = client_owner.post("/api/skills/import", json={
        "filename": "tampered.yimu-skill",
        "content": json.dumps(tampered),
    }, headers=hdr_a)
    assert r_tamper.status_code == 400

    # 2. 切换至普通订阅用户 B 导入该 .yimu-skill 包：可用但禁止明文导出源码（403）
    _uid_b, hdr_b = _auth_client(client_owner, "skill_buyer")
    r_imp = client_owner.post("/api/skills/import", json={
        "filename": "agency.yimu-skill",
        "content": sealed_json,
    }, headers=hdr_b)
    assert r_imp.status_code == 200
    cat_b = client_owner.get("/api/skills/catalog").json()["skills"]
    assert any(x["id"] == "agency-core-secret" and x["protected"] is True for x in cat_b)

    r_leak = client_owner.get("/api/skills/export/agency-core-secret?fmt=md")
    assert r_leak.status_code == 403

    # 3. 验证精选 Skill 组合包集市与一键装配
    r_mkt = client_owner.get("/api/skills/marketplace")
    assert r_mkt.status_code == 200
    packs = r_mkt.json()["packs"]
    assert len(packs) >= 4
    r_inst = client_owner.post("/api/skills/marketplace/install", json={"pack_id": packs[0]["id"]}, headers=hdr_b)
    assert r_inst.status_code == 200 and len(r_inst.json()["installed_skills"]) >= 3

    # 4. 验证首页版本与扩展 JS 同步
    assert "/static/js/skill-studio.js?v=15.12.0" in client_owner.get("/").text

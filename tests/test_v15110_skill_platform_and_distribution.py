# SPDX-License-Identifier: BUSL-1.1
"""V15.11.0（烟雨录）核心功能升级端到端验证：
1. 三层隔离可导入/自进化 Skill 平台（防越权删改官方库、导入导出、基因萃取、双 Skill 赛马、Diff 自进化与版本回滚）；
2. 公众号自动本地配图上传替换 CDN；
3. 同源图文一键转短视频（抖音 9:16 / YouTube 16:9 英文方案 & 复用草稿图合成真实 MP4）；
4. 11 平台全链路分发矩阵、同步包与战绩反馈闭环。
"""
from __future__ import annotations

import base64
import io
import zipfile

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from tests.wsb_common import unique_name


@pytest.fixture()
def v15110_env(tmp_path, monkeypatch):
    from sqlalchemy.orm import sessionmaker
    from core import auth as core_auth
    from core import billing as cb
    from core import db as core_db
    from core import imagegen as imagegen_mod
    from core import llm as llm_mod
    from core import orchestrator as orch_mod
    from studio.db import get_engine, init_db
    from studio.membership import capabilities as caps
    from web import admin as web_admin

    test_db = tmp_path / "unified_v15110.db"
    studio_url = f"sqlite:///{test_db}"
    engine = get_engine(studio_url)
    init_db(engine)
    db_sess = sessionmaker(bind=engine)()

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
        db_sess.close()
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


def test_v15110_skill_hub_isolation_import_gene_race_and_rollback(v15110_env):
    client, _tmp = v15110_env
    _uid_a, hdr_a = _auth_client(client, "skill_a")

    # 1. 普通用户禁止删除内置官方 Skill（返回 403）
    r_del_off = client.post("/api/skills/delete", json={"name": "viral-formulas"}, headers=hdr_a)
    assert r_del_off.status_code == 403

    # 2. 导入外部 .zip Skill 包（用户 A 私有隔离，用户 B 不可见）
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr(
            "creator-secret-hook.md",
            "---\nname: creator-secret-hook\ndescription: A专属破题钩子\nplatforms:\n- wechat_mp\n- xhs\n---\n\n- 前三秒必须抛反常识结论\n",
        )
    b64_zip = base64.b64encode(buf.getvalue()).decode("ascii")
    r_imp = client.post(
        "/api/skills/import",
        json={"filename": "pack.zip", "content_base64": b64_zip},
        headers=hdr_a,
    )
    assert r_imp.status_code == 200 and r_imp.json()["count"] == 1

    cat_a = client.get("/api/skills/catalog").json()["skills"]
    assert any(x["id"] == "creator-secret-hook" and x["layer"] == "user" for x in cat_a)

    # Zip Slip 恶意导入必须拦截
    bad_buf = io.BytesIO()
    with zipfile.ZipFile(bad_buf, "w") as zf:
        zf.writestr("../escape.md", "---\nname: evil\n---\n恶意内容")
    r_bad = client.post(
        "/api/skills/import",
        json={"filename": "bad.zip", "content_base64": base64.b64encode(bad_buf.getvalue()).decode("ascii")},
        headers=hdr_a,
    )
    assert r_bad.status_code == 400

    # 3. 导出技能包
    r_exp = client.get("/api/skills/export/creator-secret-hook?fmt=md")
    assert r_exp.status_code == 200
    assert "前三秒必须抛反常识结论" in r_exp.json()["content"]

    # 4. 爆款基因一键萃取
    r_gene = client.post(
        "/api/skills/extract_gene",
        json={
            "name": "高转化拆解基因",
            "platforms": ["wechat_mp", "douyin"],
            "samples": [
                "为什么 90% 的内容创作者越写越焦虑？因为你只靠灵感硬憋！用结构化爆款基因三步拆解，效率提升 3 倍。你平时也这样吗？评论区聊聊。"
            ],
        },
        headers=hdr_a,
    )
    assert r_gene.status_code == 200
    gene_id = r_gene.json()["skill"]["id"]
    assert gene_id

    # 5. 双 Skill 赛马对比
    r_race = client.post(
        "/api/skills/race",
        json={
            "topic": "普通人如何用 AI 做副业月入过万",
            "skill_a": "viral-formulas",
            "skill_b": gene_id,
            "platform": "wechat_mp",
        },
        headers=hdr_a,
    )
    assert r_race.status_code == 200
    assert len(r_race.json()["candidates"]) == 2
    assert r_race.json()["recommended"] in ("A", "B")

    # 6. 草稿改稿触发 Diff 记录 + 自主进化 + 版本回滚
    r_new = client.post(
        "/api/drafts/create",
        json={
            "title": "自进化测试文章",
            "body_md": "随着时代的发展，内容创作越来越重要，大家需要提升效率，因此建议大家多尝试新工具。",
        },
        headers=hdr_a,
    )
    assert r_new.status_code == 200
    did = (r_new.json().get("draft") or r_new.json())["id"]
    r_body = client.post(
        f"/api/drafts/{did}/body",
        json={
            "body_md": "为什么你写了 100 篇还是 200 阅读？直白点说，AI 套话正在毁掉你的账号。把开头第一句改成反常识痛点，3 秒拉高完读率！",
        },
        headers=hdr_a,
    )
    assert r_body.status_code == 200

    r_evo1 = client.post("/api/habit/evolve", json={"limit": 5}, headers=hdr_a)
    assert r_evo1.status_code == 200 and r_evo1.json()["success"] is True
    assert r_evo1.json()["diff_signals"] >= 1

    r_evo2 = client.post("/api/habit/evolve", json={"limit": 5}, headers=hdr_a)
    assert r_evo2.status_code == 200 and r_evo2.json()["version"] >= 2

    vers = client.get("/api/habit/versions").json()["versions"]
    assert len(vers) >= 2
    r_rb = client.post("/api/habit/rollback", json={"version": vers[-1]["version"]}, headers=hdr_a)
    assert r_rb.status_code == 200 and r_rb.json()["success"] is True

    # 切换至用户 B：确认用户 B 无法看到用户 A 的私有导入 Skill 与提取基因
    _uid_b, _hdr_b = _auth_client(client, "skill_b")
    cat_b = client.get("/api/skills/catalog").json()["skills"]
    assert not any(x["id"] == "creator-secret-hook" for x in cat_b)


def test_v15110_wechat_cdn_upload_and_11_platform_distribution_and_article_to_video(v15110_env, monkeypatch):
    client, _tmp = v15110_env
    _uid, hdr = _auth_client(client, "omni_user")

    r_new = client.post(
        "/api/drafts/create",
        json={
            "title": "爆款图文一鱼多吃：写一篇稿，收割全网十一端",
            "body_md": "![插图](cover.jpg)\n\n第一部分：先写透核心认知冲突，再配高清建立镜头。\n\n第二部分：写完公众号与小红书后，零门槛一键转出抖音与 YouTube 短视频。#爆款方法论 #自媒体",
        },
        headers=hdr,
    )
    assert r_new.status_code == 200
    did = (r_new.json().get("draft") or r_new.json())["id"]

    # 往草稿目录放一张真实 PNG 配图，验证自动复用草稿图文资产 + 微信自动传图替换
    from core import db
    ddir = db.draft_dir(did)
    imgs_dir = ddir / "img"
    imgs_dir.mkdir(parents=True, exist_ok=True)
    img_path = imgs_dir / "cover.png"
    Image.new("RGB", (540, 960), (225, 91, 41)).save(img_path, "PNG")

    # 1. 验证公众号本地图上传替换 CDN URL
    from adapters import wechat_mp
    sample_html = f'<p>正文配图</p><img src="/img/{did}/cover.png" />'
    uploaded_urls = []

    def _fake_upload(local_path: str) -> str:
        uploaded_urls.append(local_path)
        return "https://mmbiz.qpic.cn/mmbiz_png/mocked_cdn_image"

    replaced_html, cnt = wechat_mp._resolve_and_upload_images(sample_html, draft_id=did, uploader=_fake_upload)
    assert cnt == 1
    assert len(uploaded_urls) == 1
    assert "https://mmbiz.qpic.cn/mmbiz_png/mocked_cdn_image" in replaced_html

    # 2. 验证 11 平台分发矩阵接口
    r_mat = client.get(f"/api/drafts/{did}/distribution")
    assert r_mat.status_code == 200
    plats = r_mat.json()["platforms"]
    assert len(plats) == 11
    assert {p["id"] for p in plats} >= {"wechat_mp", "xhs", "twitter", "douyin", "tiktok", "youtube"}

    # 3. 同步包导出（验证海外 X Thread 清洗 + 中文公众号同步包）
    r_sync_x = client.post(f"/api/drafts/{did}/distribution/sync", json={"platform": "twitter"}, headers=hdr)
    assert r_sync_x.status_code == 200
    assert r_sync_x.json()["id"] == "twitter"

    # 4. 同源图文转短视频：先试 YouTube 横屏英文出海方案，再真实合成抖音 9:16 短视频 MP4（复用草稿图）
    r_yt_plan = client.post(
        f"/api/drafts/{did}/article_to_video",
        json={"platform": "youtube", "plan_only": True},
        headers=hdr,
    )
    assert r_yt_plan.status_code == 200
    yt_data = r_yt_plan.json()
    assert yt_data["aspect"] == "16:9" and yt_data["lang"] == "en"
    assert yt_data["reused_draft_assets"] is True and yt_data["visual_count"] >= 1

    from core import video_native
    monkeypatch.setattr(video_native, "_make_tts_audio", lambda *a, **kw: None)
    r_dy_mp4 = client.post(
        f"/api/drafts/{did}/article_to_video",
        json={"platform": "douyin", "seconds": 5, "max_visuals": 1, "subtitle_enabled": False},
        headers=hdr,
    )
    assert r_dy_mp4.status_code == 200
    dy_data = r_dy_mp4.json()
    assert dy_data["material"] == "custom_images"
    assert dy_data["aspect"] == "9:16"
    assert dy_data["size_kb"] > 0

    # 5. 回填发布战绩反哺 Skill 胜率统计
    r_out = client.post(
        f"/api/drafts/{did}/distribution/outcome",
        json={
            "platform": "douyin",
            "status": "published",
            "views": 18500,
            "likes": 920,
            "skill_ids": ["viral-formulas"],
        },
        headers=hdr,
    )
    assert r_out.status_code == 200
    cat_after = client.get("/api/skills/catalog").json()["skills"]
    vf = next(x for x in cat_after if x["id"] == "viral-formulas")
    assert vf["stats"]["views"] >= 18500 and vf["stats"]["likes"] >= 920

    # 6. 验证前端已加载 skill-studio.js 且版本号与单一真源一致
    import version
    html_idx = client.get("/").text
    assert f"/static/js/skill-studio.js?v={version.__version__}" in html_idx

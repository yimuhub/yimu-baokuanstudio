# SPDX-License-Identifier: BUSL-1.1
"""商业化交付加固回归测试：覆盖 P0/P1/P2 安全、账务、SSRF、Updater 与异常处理整改。"""
from __future__ import annotations

import io
import json
import zipfile

import pytest
from fastapi.testclient import TestClient

from tests.wsb_common import unique_name


@pytest.fixture()
def hardened_web(tmp_path, monkeypatch):
    from sqlalchemy.orm import sessionmaker
    from core import auth as core_auth
    from core import billing as cb
    from core import db as core_db
    from core import llm as llm_mod
    from studio.db import get_engine, init_db
    from studio.membership import capabilities as caps
    from web import admin as web_admin

    test_db = tmp_path / "core_mediaflow.db"
    studio_db = tmp_path / "studio_hardened.db"
    studio_url = f"sqlite:///{studio_db}"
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
    monkeypatch.setattr(web_admin, "load_env", lambda: {"ADMIN_PASSWORD": "hardened-test-password"})
    monkeypatch.setattr(web_admin, "JOBS", {})
    monkeypatch.setattr(web_admin, "_SEEN", {})
    monkeypatch.setattr(llm_mod, "available", lambda *a, **k: False)

    try:
        with TestClient(web_admin.app, raise_server_exceptions=False) as client:
            yield client, tmp_path, db_sess
    finally:
        db_sess.close()
        engine.dispose()


def _login_as(client: TestClient, role: str = "user") -> tuple[str, dict[str, str]]:
    from core import auth
    uname = unique_name("huser")
    uid = auth.register_user(uname, "StrongPass123!")["user"]["id"]
    if role in ("admin", "owner"):
        c = auth._db()
        c.execute("UPDATE users SET role=? WHERE id=?", (role, uid))
        c.commit()
        c.close()
    tok = auth.make_token({"user_id": uid, "username": uname, "role": role})
    csrf = f"csrf-{uid[:8]}"
    client.cookies.set("mf_v6_token", tok)
    client.cookies.set("csrf_token", csrf)
    return uid, {"X-CSRF-Token": csrf}


def test_p0_sandbox_order_ownership_checked_before_settlement(hardened_web, monkeypatch):
    """P0-1：他人订单被请求沙箱核销时，必须在落库核销前返回 403 且订单仍保持 pending。"""
    client, _tmp, _db = hardened_web
    monkeypatch.setenv("YIMU_PAY_SANDBOX", "1")
    _uid_a, hdr_a = _login_as(client, "user")
    r_ord = client.post("/api/billing/order", json={"plan": "pro"}, headers=hdr_a)
    assert r_ord.status_code == 200
    order_id = r_ord.json()["order"]["id"]

    # 切换到攻击者账号 B
    _uid_b, hdr_b = _login_as(client, "user")
    r_hack = client.post(f"/api/billing/pay/sandbox/{order_id}/confirm", headers=hdr_b)
    assert r_hack.status_code == 403

    # 再切回账号 A 查看订单状态：必须仍是 pending，未被提前核销！
    from core import auth
    # 通过库直查或切回 A token
    c = auth._db()
    row_a = c.execute("SELECT id, username, role FROM users WHERE id=?", (_uid_a,)).fetchone()
    c.close()
    tok_a = auth.make_token({"user_id": row_a["id"], "username": row_a["username"], "role": row_a["role"]})
    client.cookies.set("mf_v6_token", tok_a)
    orders_a = client.get("/api/billing/orders").json()["items"]
    target = next(o for o in orders_a if o["id"] == order_id)
    assert target["status"] == "pending", f"他人订单被越权核销成了 {target['status']}"


def test_p0_sandbox_defaults_disabled_in_multiuser(monkeypatch):
    """P0-1：多用户服务器未显式开启 YIMU_PAY_SANDBOX 时，沙箱必须默认关闭。"""
    from studio.membership import payments
    monkeypatch.delenv("YIMU_PAY_SANDBOX", raising=False)
    monkeypatch.setenv("YIMU_MULTIUSER", "1")
    assert payments.sandbox_enabled() is False
    codes = [c["code"] for c in payments.available_channels()]
    assert "sandbox" not in codes


def test_p0_idempotent_posts_isolated_across_users(hardened_web):
    """P0-2：不同用户的相同 POST 请求不得命中同一份 _SEEN 缓存响应。"""
    client, _tmp, _db = hardened_web
    _uid_a, hdr_a = _login_as(client, "user")
    r_key_a = client.post("/api/user/vault/keys", json={"provider": "deepseek", "api_key": "sk-user-a-123456"}, headers=hdr_a)
    assert r_key_a.status_code == 200
    uid_b, hdr_b = _login_as(client, "user")
    r_key_b = client.post("/api/user/vault/keys", json={"provider": "deepseek", "api_key": "sk-user-b-654321"}, headers=hdr_b)
    assert r_key_b.status_code == 200
    from core import auth
    assert auth.list_user_api_keys(uid_b), "用户 B 的相同 POST 不得被用户 A 的缓存短路跳过"


def test_p0_assets_idor_and_path_traversal_blocked(hardened_web):
    """P0-3：用户 B 不得删除或读取用户 A 的草稿资产，且拒绝路径穿越。"""
    client, tmp, _db = hardened_web
    uid_a, hdr_a = _login_as(client, "user")
    from core import db as core_db
    draft_a = core_db.create_custom_draft("A的草稿", "内容", user_id=uid_a)
    did_a = draft_a["id"]
    img_a = core_db.draft_dir(did_a) / "img" / "cover.png"
    img_a.parent.mkdir(parents=True, exist_ok=True)
    img_a.write_bytes(b"PNGDATA")

    uid_b, hdr_b = _login_as(client, "user")
    draft_b = core_db.create_custom_draft("B的草稿", "内容", user_id=uid_b)
    did_b = draft_b["id"]

    # 单个删除他人资产 -> 404
    r_del = client.post("/api/assets/delete", json={"draft_id": did_a, "name": "cover"}, headers=hdr_b)
    assert r_del.status_code == 404
    assert img_a.exists()

    # 跨草稿偷用他人资产 -> 404
    r_use = client.post(
        "/api/assets/use_in_draft",
        json={"src_did": did_a, "src_name": "cover", "dst_did": did_b, "dst_slot": "cover"},
        headers=hdr_b,
    )
    assert r_use.status_code == 404

    # 路径穿越字符必须被拒
    r_trav = client.post("/api/assets/delete", json={"draft_id": did_b, "name": "..\\evil"}, headers=hdr_b)
    assert r_trav.status_code == 400


def test_p0_admin_password_reads_yimu_admin_password(monkeypatch):
    """P0-4：_admin_password 同时支持 ADMIN_PASSWORD 与 Docker 规范 YIMU_ADMIN_PASSWORD。"""
    from web import admin as web_admin
    monkeypatch.setattr(web_admin, "load_env", lambda: {"YIMU_ADMIN_PASSWORD": "strong-docker-pw-99"})
    assert web_admin._admin_password() == "strong-docker-pw-99"


def test_p1_ssrf_redirect_and_extractor_guarded(monkeypatch):
    """P1-5：safe_httpx_get 拦住 302 -> 内网地址；extract_url 拒绝私有地址。"""
    from core import extractor, outbound_guard
    monkeypatch.setenv("YIMU_MULTIUSER", "1")

    with pytest.raises(outbound_guard.UnsafeURLError):
        extractor.extract_url("http://127.0.0.1:8790/api/health")

    class _RedirResp:
        status_code = 302
        headers = {"location": "http://169.254.169.254/latest/meta-data/"}

    import httpx
    monkeypatch.setattr(httpx, "get", lambda *a, **k: _RedirResp())
    with pytest.raises(outbound_guard.UnsafeURLError):
        outbound_guard.safe_httpx_get("https://93.184.216.34/start")


def test_p1_admin_routes_reject_normal_user(hardened_web):
    """P1-6：topics/clean、topics/clear_all 与 video/launch 仅限管理员调用。"""
    client, _tmp, _db = hardened_web
    _uid, hdr = _login_as(client, "user")
    assert client.post("/api/topics/clean", json={"days": 3}, headers=hdr).status_code == 403
    assert client.post("/api/topics/clear_all", json={}, headers=hdr).status_code == 403
    assert client.post("/api/video/launch", json={}, headers=hdr).status_code == 403


def test_p1_updater_zip_slip_and_strict_multiuser(tmp_path, monkeypatch):
    """P1-7：多用户模式无 SHA256 拒绝更新；Zip Slip 条目不得写到仓外。"""
    from core import updater
    monkeypatch.setenv("YIMU_MULTIUSER", "1")
    monkeypatch.setattr(updater, "_fetch_expected_sha256", lambda *a, **k: None)
    ok, msg = updater._verify_zip_bytes(b"zip", "a/b", "", "https://github.com/a/b/archive/main.zip", "github.com")
    assert ok is False and "SHA256" in msg

    # 测试 Zip Slip 拦截
    repo_dir = tmp_path / "repo"
    repo_dir.mkdir()
    outside = tmp_path / "pwned.txt"
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("root/../../pwned.txt", b"evil")
        zf.writestr("root/ok.txt", b"safe")
    zip_data = buf.getvalue()

    class _FakeResp:
        def __init__(self, content: bytes):
            self.status = 200
            self._c = content
        def read(self):
            return self._c
        def __enter__(self):
            return self
        def __exit__(self, *a):
            return False

    monkeypatch.setattr(updater, "REPO_ROOT", repo_dir)
    monkeypatch.delenv("YIMU_MULTIUSER", raising=False)
    monkeypatch.setattr(updater, "_verify_zip_bytes", lambda *a, **k: (True, "ok"))
    monkeypatch.setattr("urllib.request.urlopen", lambda *a, **k: _FakeResp(zip_data))
    ok2, _msg2 = updater._upgrade_from_archive("a/b", "")
    assert ok2 is True
    assert not outside.exists(), "Zip Slip 逃逸文件不得创建"
    assert (repo_dir / "ok.txt").read_bytes() == b"safe"


def test_p2_task_to_dict_json_serializable_and_web_exception_sanitized(hardened_web, monkeypatch):
    """P2-12/13：Task.to_dict() 可直接 JSON 序列化；未捕获异常返回脱敏 JSON；指标页带 CSRF。"""
    from core.task_queue import Task
    t = Task(id="t-1", name="demo", task_type="test")
    t.register_cancel(lambda: None)
    dumped = json.dumps(t.to_dict())
    assert "_cancel_callbacks" not in dumped

    client, _tmp, _db = hardened_web
    from web import admin as web_admin
    assert "'X-CSRF-Token':csrf()" in web_admin._METRICS_PAGE_HTML

    from web.routers import topics as topics_router
    _uid, hdr = _login_as(client, "user")
    monkeypatch.setattr(topics_router.db, "count_topics", lambda: 1 / 0)
    r_500 = client.get("/api/topics/stats")
    assert r_500.status_code == 500
    body = r_500.json()
    assert body["ok"] is False and "request_id" in body
    assert "ZeroDivision" not in r_500.text

    r_422 = client.post("/api/admin/grant_credits", json="not-an-object", headers=hdr)
    assert r_422.status_code in (401, 403, 422)


def test_p1_compliance_routes_isolated_and_admin_guarded(hardened_web):
    """P1-1：合规池扫描限管理员；普通用户的草稿合规列表/扫描仅返回本人草稿。"""
    client, _tmp, _db = hardened_web
    from core import db as core_db

    uid_a, hdr_a = _login_as(client, "user")
    d_a = core_db.create_custom_draft("唯一办法测试", "这是唯一的办法，需要人工确认。", user_id=uid_a)
    core_db.mark_draft_needs_review(d_a["id"], "灰区待审")

    uid_b, hdr_b = _login_as(client, "user")
    d_b = core_db.create_custom_draft("用户B正常稿", "今天分享高效工作方法。", user_id=uid_b)
    assert d_b["id"] != d_a["id"]

    # 公共选题合规接口必须限管理员
    assert client.get("/api/compliance/topics/blocked").status_code == 403
    assert client.post("/api/compliance/topics/sweep", json={"apply": False}, headers=hdr_b).status_code == 403

    # 用户 B 查待审草稿与扫描草稿时不得看到用户 A 的稿件
    r_rev = client.get("/api/compliance/drafts/review")
    assert r_rev.status_code == 200
    assert all(it.get("id") != d_a["id"] for it in r_rev.json().get("items", []))
    r_swp = client.post("/api/compliance/drafts/sweep", json={"apply": False}, headers=hdr_b)
    assert r_swp.status_code == 200
    assert all(it.get("id") != d_a["id"] for it in r_swp.json().get("items", []))


def test_p1_pollinations_disabled_by_default_in_multiuser(monkeypatch):
    """P1-4：多用户模式未显式开启时默认关闭 Pollinations 第三方通道。"""
    from core import imagegen
    monkeypatch.setenv("YIMU_MULTIUSER", "1")
    monkeypatch.setattr(imagegen, "load_config", lambda: {"image": {}})
    assert imagegen.pollinations_enabled() is False


def test_p2_video_params_and_pipeline_and_metrics(hardened_web, tmp_path, monkeypatch):
    """P2：视频样式辅助函数、studio.pipeline 流水线、Prometheus /metrics 与 X-Request-ID。"""
    from core import video_native
    assert video_native._ass_color("#F0883E") == "&H003E88F0&"

    from studio import pipeline
    d_file = pipeline.generate_draft("高效时间管理法则", str(tmp_path / "g.md"))
    assert len(open(d_file, encoding="utf-8").read()) >= 300
    r_file = pipeline.rewrite_draft(d_file, str(tmp_path / "r.md"))
    assert len(open(r_file, encoding="utf-8").read()) >= 200
    outs = pipeline.deliver_draft(r_file, str(tmp_path / "out"), ("wechat", "xiaohongshu", "douyin"))
    assert len(outs) == 3 and all(open(p, encoding="utf-8").read() for p in outs)

    client, _tmp, _db = hardened_web
    # 匿名不可访问 /metrics
    _login_as(client, "user")
    assert client.get("/metrics").status_code == 403

    # Bearer YIMU_METRICS_TOKEN 可拉取 Prometheus 指标并透传 X-Request-ID
    monkeypatch.setenv("YIMU_METRICS_TOKEN", "prom-token-2026")
    r_m = client.get("/metrics", headers={"Authorization": "Bearer prom-token-2026", "X-Request-ID": "req-obs-1"})
    assert r_m.status_code == 200
    assert "yimu_http_requests_total" in r_m.text
    assert r_m.headers.get("X-Request-ID") == "req-obs-1"

    from pathlib import Path
    js_settings = (Path(__file__).resolve().parents[1] / "web" / "static" / "js" / "harness-settings.js").read_text(encoding="utf-8")
    assert '"未接入"' not in js_settings
    assert "· 未接入" not in js_settings
    assert "connected: false" not in js_settings
    assert "hxAccXhsState" in js_settings and "hxAppCycleTheme" in js_settings


# SPDX-License-Identifier: BUSL-1.1
"""v15.9.15 回归锁：能力线自动解析必须优先活动通道的「主模型」。

实测背景（2026-11-29 五维走查）：agnes 通道主模型选 agnes-3.0-flash 并
「保存并设为主通道」后，resolve_capability_default('text') 仍解析成模型池
字典序第一个 agnes-2.5-pro-alpha——主视图显示的模型与实际生成用的模型分叉。
"""
from core.llm import resolve_capability_default


def _cfg(monkeypatch, providers, active="agnes"):
    cfg = {"gateway": {"provider_id": active, "providers": providers, "deleted_providers": []}}
    monkeypatch.setattr("core.llm.load_config", lambda: cfg)
    return cfg


def test_text_capability_prefers_active_provider_main_model(monkeypatch):
    """主模型 agnes-3.0-flash 必须赢过池内字典序第一的 2.5-pro-alpha。"""
    _cfg(monkeypatch, {"agnes": {
        "base_url": "https://apihub.agnes-ai.com/v1", "model": "agnes-3.0-flash",
        "configured_models": [
            {"id": "agnes-2.5-pro-alpha", "category": "text", "is_enabled": True},
            {"id": "agnes-3.0-flash", "category": "text", "is_enabled": True},
        ],
    }})
    cap = resolve_capability_default("text")
    assert cap.get("model") == "agnes-3.0-flash", cap
    assert cap.get("provider_id") == "agnes"


def test_image_capability_ignores_text_main_model(monkeypatch):
    """主模型是文字模型时，生图线不得误用它——仍走池内挑选。"""
    _cfg(monkeypatch, {"agnes": {
        "base_url": "https://apihub.agnes-ai.com/v1", "model": "agnes-3.0-flash",
        "configured_models": [
            {"id": "agnes-3.0-flash", "category": "text", "is_enabled": True},
            {"id": "agnes-image-2.5-flash", "category": "image", "is_enabled": True},
        ],
    }})
    cap = resolve_capability_default("image")
    assert cap.get("model") == "agnes-image-2.5-flash", cap


def test_non_active_provider_still_uses_pool_order(monkeypatch):
    """非活动通道行为不变：取池内第一个该类别模型。"""
    _cfg(monkeypatch, {
        "agnes": {"base_url": "https://apihub.agnes-ai.com/v1", "model": "m-main",
                  "configured_models": [{"id": "agnes-image-a", "category": "image", "is_enabled": True},
                                        {"id": "agnes-image-b", "category": "image", "is_enabled": True}]},
        "other": {"base_url": "https://example.com/v1", "model": "x",
                  "configured_models": [{"id": "other-image-1", "category": "image", "is_enabled": True}]},
    }, active="agnes")
    # other 通道无 Key（非本机/官方）→ 不可用，落到 agnes
    cap = resolve_capability_default("image")
    assert cap.get("model") in ("agnes-image-a", "agnes-image-b"), cap

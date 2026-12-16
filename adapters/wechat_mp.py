"""公众号适配器：主题化排版（core/themes 5 套主题）+ AI 配图 + 草稿箱 API。"""
from __future__ import annotations
import re

import httpx

from core.llm import load_env
from core.themes import DEFAULT_THEME
from core.layouter import render as layout_render


def render_preview(body_md: str, title: str, theme: str = DEFAULT_THEME,
                   images: dict | None = None, cover: str | None = None, **kwargs) -> str:
    """微信兼容行内样式 HTML（主题化 + 可插 AI 配图 + 全链路防重复）。"""
    return layout_render(body_md, title=title, theme=theme, images=images, cover=cover, **kwargs)


def _access_token() -> str:
    env = load_env()
    appid, secret = env.get("WECHAT_MP_APPID"), env.get("WECHAT_MP_SECRET")
    if not (appid and secret):
        raise RuntimeError("未配置 WECHAT_MP_APPID/SECRET（.env），请用 manual 模式")
    r = httpx.get("https://api.weixin.qq.com/cgi-bin/token",
                  params={"grant_type": "client_credential", "appid": appid,
                          "secret": secret}, timeout=20)
    data = r.json()
    if "access_token" not in data:
        raise RuntimeError(f"获取 access_token 失败: {data}")
    return data["access_token"]


def _resolve_and_upload_images(html_str: str, draft_id: str = "", uploader=None) -> tuple[str, int]:
    """扫描排版 HTML 中的本地图片路径，上传微信永久图文图片接口并替换为微信 CDN URL。"""
    import re as _re
    from pathlib import Path
    from core import db
    from core.pathsafe import is_within

    upload_fn = uploader or upload_image
    uploaded_cache: dict[str, str] = {}
    replaced_count = 0

    def _local_file_for_src(src: str) -> Path | None:
        s = (src or "").strip()
        if not s or s.startswith(("http://", "https://", "data:")):
            return None
        if s.startswith("/img/") or s.startswith("/card/"):
            parts = s.split("/", 3)
            if len(parts) == 4:
                kind, did, name = parts[1], parts[2], parts[3]
                if draft_id and did != draft_id:
                    return None
                ddir = db.draft_dir(did).resolve()
                candidates = (
                    [ddir / name, ddir / "cards" / name]
                    if kind == "card"
                    else [ddir / "img" / name, ddir / "imgs" / name]
                )
                for sub in candidates:
                    resolved = sub.resolve()
                    if is_within(resolved, ddir) and resolved.is_file():
                        return resolved
        if s.startswith("/static-img/"):
            rel = s[len("/static-img/"):].lstrip("/")
            base = db.DATA.resolve()
            resolved = (base / rel).resolve()
            if is_within(resolved, base) and resolved.is_file():
                return resolved
        return None

    def _sub(match):
        nonlocal replaced_count
        prefix, src, suffix = match.group(1), match.group(2), match.group(3)
        if src in uploaded_cache:
            replaced_count += 1
            return f"{prefix}{uploaded_cache[src]}{suffix}"
        local_p = _local_file_for_src(src)
        if local_p is None:
            return match.group(0)
        try:
            cdn_url = upload_fn(str(local_p))
            if cdn_url:
                uploaded_cache[src] = cdn_url
                replaced_count += 1
                return f"{prefix}{cdn_url}{suffix}"
        except Exception:
            pass
        return match.group(0)

    new_html = _re.sub(r'(<img\b[^>]*?\bsrc=["\'])([^"\']+)(["\'])', _sub, html_str, flags=_re.I)
    return new_html, replaced_count


def push_draft(title: str, body_md: str, theme: str = DEFAULT_THEME, draft_id: str = "", uploader=None) -> dict:
    """进公众号草稿箱，并自动将正文本地配图上传为微信 CDN 外链。成功返回 {"media_id": ...}。"""
    token = _access_token()
    html_str = render_preview(body_md, title, theme=theme, draft_id=draft_id or None)
    html_str, uploaded = _resolve_and_upload_images(html_str, draft_id=draft_id, uploader=uploader)
    r = httpx.post(f"https://api.weixin.qq.com/cgi-bin/draft/add?access_token={token}",
                   json={"articles": [{"title": title[:64], "content": html_str,
                                       "need_open_comment": 1}]}, timeout=30)
    data = r.json()
    if data.get("errcode"):
        raise RuntimeError(f"草稿箱接口报错: {data}")
    return {"media_id": data["media_id"], "uploaded_images": uploaded}


def upload_image(img_path) -> str:
    """上传本地图片到公众号素材库（uploadimg，永久图文内链）。

    需认证号+IP白名单；成功返回微信 CDN url，失败抛异常。
    """
    token = _access_token()
    with open(img_path, "rb") as f:
        r = httpx.post(
            f"https://api.weixin.qq.com/cgi-bin/media/uploadimg?access_token={token}",
            files={"media": (img_path.split("/")[-1], f, "image/png")}, timeout=60)
    data = r.json()
    if data.get("errcode"):
        raise RuntimeError(f"uploadimg 失败: {data}")
    return data["url"]


def clean_title(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()

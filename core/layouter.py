"""排版 Agent：调 themes 渲染公众号 HTML，处理封面图/章节配图嵌入（内置防重复与防连贴守卫）。"""
from __future__ import annotations

import re
from core.themes import (  # noqa: F401  (re-export：web 侧经 layouter.list_themes 等引用)
    md_to_wechat_html,
    list_themes,
    get_theme,
    DEFAULT_THEME,
    WECHAT_THEMES,
)
# 注意：本模块在下面自己实现了一份 _dedupe_wechat_html_images（带「连续相邻 <img>
# 防堆叠」守卫），因此不再从 core.themes 导入同名函数——两者同名会让「到底跑的
# 是哪一份」长期说不清，Lint 也一直是 F811。


def render(body_md: str, title: str = "", theme: str = "caozhou",
           meta: str = "深度原创", images: dict | None = None,
           cover: str | None = None) -> str:
    """body_md + 主题 + 可选章节配图 → 完整可粘贴公众号 HTML（自动去重防堆叠）。"""
    has_inline_md_imgs = bool(body_md and re.search(r"!\[[^\]]*\]\([^)]+\)|<img\b", body_md))
    effective_images = None if has_inline_md_imgs else (dict(images) if images else None)
    eff_cover = None if (has_inline_md_imgs and cover and (cover.split("?")[0].strip() in body_md)) else cover
    html = md_to_wechat_html(body_md, title=title, theme=theme,
                             meta=meta, images=effective_images, cover=eff_cover)
    html = _materialize_images(html)
    if cover and not has_inline_md_imgs:
        norm_cover = cover.split("?")[0].strip()
        if norm_cover not in html:
            html = _inject_cover(html, cover)
    html = _dedupe_wechat_html_images(html)
    return html


def _inject_cover(html: str, cover_url: str) -> str:
    """把封面图塞在第一段（导语）之后，若已存在则不重复注入。"""
    if not cover_url or not html:
        return html
    norm_cover = cover_url.split("?")[0].strip().rstrip("/")
    if not norm_cover or norm_cover in html:
        return _dedupe_wechat_html_images(html)
    img_html = (f"<img src='{cover_url}' "
                f"style='width:100%;border-radius:10px;margin:14px 0 18px;display:block'/>")
    idx = html.find("</p>")
    if idx != -1:
        res = html[:idx + 4] + img_html + html[idx + 4:]
    else:
        res = img_html + html
    return _dedupe_wechat_html_images(res)


def _materialize_images(html: str) -> str:
    """把正文中形如 [配图：xxx] 的占位符替换为柔和提示块（若真有 url 则变 img）。"""
    def repl(m):
        desc = m.group(1).strip()
        if desc.startswith("http://") or desc.startswith("https://") or desc.startswith("/"):
            return (f"<img src='{desc}' style='width:100%;border-radius:8px;"
                    f"margin:14px 0;display:block'/>")
        return ""
    return re.sub(r"\[(?:配图|图|image)[:：]\s*([^\]]+)\]", repl, html)




def _dedupe_wechat_html_images(html: str) -> str:
    """对最终公众号 HTML 中的 <img> 进行 URL 去重与连续相邻 <img> 防堆叠过滤。"""
    if not html or "<img" not in html:
        return html
    seen_srcs = set()
    img_pattern = re.compile(r"(<img\b[^>]*\bsrc=['\"]([^'\"]+)['\"][^>]*/?>)", re.I)
    tokens = img_pattern.split(html)
    out = [tokens[0]]
    last_was_img = False
    i = 1
    while i < len(tokens):
        full_img = tokens[i]
        src = tokens[i + 1]
        after_text = tokens[i + 2] if (i + 2) < len(tokens) else ""
        norm_src = (src or "").split("?")[0].strip().rstrip("/")
        if norm_src and norm_src not in seen_srcs and not last_was_img:
            seen_srcs.add(norm_src)
            out.append(full_img)
            last_was_img = True
        plain_after = re.sub(r"<[^>]+>", "", after_text).strip()
        if len(plain_after) > 0:
            last_was_img = False
        out.append(after_text)
        i += 3
    res = "".join(out)
    return re.sub(r"<p\b[^>]*>\s*</p>", "", res)

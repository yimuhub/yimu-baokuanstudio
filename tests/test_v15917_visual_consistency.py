"""v15.9.17 专项测试：视觉一致性整改 + 单一外壳（harness）收敛。

对应评审报告：review_20261211/视觉一致性评审报告.html
覆盖两类契约：
  1. 设计令牌与组件基线（tokens.css）——防止同类控件再次分叉；
  2. 单外壳收敛——防止 v2 / classic 入口或分支被重新引入。
"""
import json
import re
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
INDEX_HTML = REPO_ROOT / "web" / "templates" / "index.html"
MOBILE_HTML = REPO_ROOT / "web" / "templates" / "mobile.html"
TOKENS_CSS = REPO_ROOT / "web" / "static" / "css" / "tokens.css"
HARNESS_UI = REPO_ROOT / "web" / "static" / "css" / "harness-ui.css"
HARNESS_THREAD = REPO_ROOT / "web" / "static" / "css" / "harness-thread.css"
HARNESS_COLLECT = REPO_ROOT / "web" / "static" / "css" / "harness-collect.css"
HARNESS_CORE = REPO_ROOT / "web" / "static" / "js" / "harness-core.js"
SHELL_JS = REPO_ROOT / "web" / "static" / "js" / "workbench-shell.js"
I18N_JS = REPO_ROOT / "web" / "static" / "js" / "i18n.js"
I18N_DICT = REPO_ROOT / "web" / "static" / "js" / "i18n_dict.json"


@pytest.fixture(scope="module")
def tokens():
    return TOKENS_CSS.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def harness_ui():
    return HARNESS_UI.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def harness_collect():
    return HARNESS_COLLECT.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def html():
    return INDEX_HTML.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def shell_js():
    return SHELL_JS.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def mobile_html():
    return MOBILE_HTML.read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# 一、设计令牌单一真源
# ---------------------------------------------------------------------------


def test_tokens_file_exists_and_linked(html):
    """tokens.css 必须存在且被模板加载。"""
    assert TOKENS_CSS.exists(), "缺少 tokens.css"
    assert "/static/css/tokens.css" in html, "index.html 未加载 tokens.css"


def test_tokens_loaded_after_harness_styles(html):
    """tokens.css 必须加载在 harness 专属样式之后，才能覆盖散落的旧定义。

    这条是 P0-2（下拉箭头被旧规则清掉）的直接防线。
    """
    order = {}
    for name in ("tokens.css", "harness-ui.css", "harness-thread.css",
                 "harness-stage.css", "harness-collect.css", "harness-settings.css"):
        pos = html.find(f"/static/css/{name}")
        assert pos > 0, f"{name} 未被加载"
        order[name] = pos
    assert order["tokens.css"] > order["harness-settings.css"], (
        "tokens.css 必须最后加载，否则其组件基线会被 harness 专属样式覆盖"
    )


def test_tokens_scope_is_harness_only(tokens):
    """令牌必须限定在 harness 作用域，避免与 modern_studio.css 的同名变量冲突。"""
    assert 'body[data-shell="harness"] {' in tokens
    # 不得在 :root 上直接声明同名变量
    root_block = re.search(r"(?m)^:root\s*\{(.*?)\}", tokens, re.S)
    if root_block:
        for var in ("--sz-control", "--r-sm", "--fs-sm", "--accent"):
            assert var not in root_block.group(1), f"{var} 不应声明在 :root 下"


def test_tokens_has_four_size_scales(tokens):
    """尺寸必须按语义阶声明，且每阶只有一个值。"""
    for var in ("--sz-control", "--sz-control-sm", "--sz-control-lg",
                "--sz-menu", "--sz-input", "--sz-input-ml", "--sz-touch"):
        assert var in tokens, f"缺少尺寸令牌 {var}"
    # 圆角只允许四档
    radii = re.findall(r"--r-(?:sm|md|lg|pill):\s*([\d.]+)px", tokens)
    assert len(set(radii)) <= 4, "圆角档位必须收敛为 4 档以内"


def test_tokens_maps_colors_to_hx_source(tokens):
    """颜色不得重新定义第三套色板，必须映射到 harness-ui.css 的 --hx-* 真源。"""
    for alias, source in [("--accent", "--hx-accent"), ("--ink-2", "--hx-ink-2"),
                          ("--danger", "--hx-red"), ("--ok", "--hx-green")]:
        m = re.search(re.escape(alias) + r":\s*var\((--hx-[a-z0-9-]+)\)", tokens)
        assert m, f"{alias} 必须映射到 --hx-* 真源"
        assert m.group(1) == source, f"{alias} 应映射到 {source}，实为 {m.group(1)}"


# ---------------------------------------------------------------------------
# 二、P0 根因修复：字号不再被继承规则击穿
# ---------------------------------------------------------------------------


def test_harness_controls_do_not_inherit_font_size(harness_ui):
    """P0-1 根因：`font: inherit` 的 shorthand 会重置 font-size，
    特异性 (0,1,2) 压过 .btn-sm 的 (0,1,0)，导致按钮字号由祖先继承决定。

    修复后只继承 font-family / font-weight / color，字号由 tokens.css 显式声明。
    """
    m = re.search(
        r'body\[data-shell="harness"\]\s*button,(.*?)\{([^}]*)\}', harness_ui, re.S
    )
    assert m, "未找到 harness 表单控件继承规则"
    decl = m.group(2)
    assert "font: inherit" not in decl, "仍使用 font: inherit shorthand，会击穿字号规范"
    assert "font-size: inherit" not in decl, "不得继承 font-size"
    if "font-family" in decl:
        assert "font-family: inherit" in decl


def test_tokens_defines_explicit_button_font_size(tokens):
    """按钮字号必须由 tokens 显式声明，而不是碰巧继承。"""
    assert re.search(r'body\[data-shell="harness"\]\s*\.btn\s*\{[^}]*font-size:\s*var\(--fs-', tokens, re.S), \
        ".btn 必须显式声明 font-size"


def test_buttons_have_nowrap(tokens, harness_ui):
    """P0-3：按钮文字不得折行（中文竖排后不可读）。"""
    assert "white-space: nowrap" in tokens, "tokens.css 未给按钮加 nowrap"
    assert "white-space: nowrap" in harness_ui, "harness-ui.css 未给 .btn 加 nowrap"


# ---------------------------------------------------------------------------
# 三、P0-2：下拉箭头与统一规格
# ---------------------------------------------------------------------------


def test_every_select_has_arrow(tokens):
    """所有下拉必须有箭头指示器。"""
    m = re.search(r'body\[data-shell="harness"\]\s*select\s*\{([^}]*)\}', tokens, re.S)
    assert m, "未找到 select 基线规则"
    decl = m.group(1)
    assert "background-image" in decl and "--arrow-svg" in decl, "select 未声明箭头背景"
    assert "appearance: none" in decl, "select 必须配合 appearance:none 自绘箭头"


def test_arrow_survives_legacy_background_shorthand(harness_ui, harness_collect):
    """旧规则里的 `background` 简写会连带清掉 background-image（箭头消失的根因）。

    这些规则必须改用 background-color，不得再用简写。
    只检查真正作用于 select 元素的规则块。
    """
    for path, content in [("harness-ui.css", harness_ui), ("harness-collect.css", harness_collect)]:
        # 找出所有选择器里含 select 元素的规则块
        for m in re.finditer(
            r'([^{}]*\bselect\b[^{}]*)\{([^}]*)\}', content, re.S
        ):
            sel, decl = m.group(1), m.group(2)
            # 排除 :not(select) 之类与 select 元素无关的写法
            if ":not(select" in sel.replace(" ", ""):
                continue
            assert not re.search(r"(?<!-)background:\s*[^;]+;", decl), (
                f"{path} 的 select 规则仍用 background 简写，会清掉箭头背景：{sel.strip()[:60]}"
            )
            assert "background-image: none" not in decl, (
                f"{path} 仍显式清空 select 的 background-image，箭头会消失：{sel.strip()[:60]}"
            )


def test_select_height_is_unified(tokens):
    """下拉高度统一为 --sz-input 一档。"""
    m = re.search(r'body\[data-shell="harness"\]\s*select\s*\{([^}]*)\}', tokens, re.S)
    assert "height: var(--sz-input)" in m.group(1)


# ---------------------------------------------------------------------------
# 四、P1：语义与一致性
# ---------------------------------------------------------------------------


def test_ok_button_is_primary_action(harness_ui, tokens):
    """P1-1：.ok 必须是实心主操作，不得降级成中性灰。"""
    m = re.search(r'body\[data-shell="harness"\]\s*\.btn\.ok\s*\{([^}]*)\}', harness_ui)
    assert m, "未找到 .btn.ok 规则"
    decl = m.group(1)
    assert "var(--hx-accent)" in decl or "var(--accent)" in decl, \
        ".ok 必须是 accent 实心主操作，而非中性灰"
    assert "--hx-panel-3" not in decl and "var(--surface-2)" not in decl, \
        ".ok 不得降级为中性灰"


def test_warn_and_danger_are_distinct(tokens):
    """P3-1：警告与危险必须用不同语义色，不得复用同一个红。"""
    assert "--danger" in tokens and "--warn" in tokens
    assert re.search(r"--danger:\s*var\(--hx-red\)", tokens)
    assert re.search(r"--warn:\s*var\(--hx-amber\)", tokens)


def test_semantic_button_aliases_exist(tokens):
    """P3-1：语义化类名体系必须存在（旧类名保留为兼容映射）。"""
    for cls in (".btn--primary", ".btn--ghost", ".btn--danger", ".btn--warn", ".btn--sm"):
        assert cls in tokens, f"缺少语义按钮类 {cls}"


def test_badges_share_one_radius_scale(tokens):
    """P1-2：徽标统一圆角与字号。"""
    m = re.search(r'body\[data-shell="harness"\]\s*\.badge,\s*\n?(.*?)\{([^}]*)\}', tokens, re.S)
    assert m, "未找到徽标基线规则"
    decl = m.group(2)
    assert "border-radius: var(--r-pill)" in decl
    assert "font-size: var(--fs-xs)" in decl


def test_topbar_and_rail_search_share_spec(harness_ui):
    """P1-4：顶栏搜索与侧栏搜索必须同规格。"""
    tb = re.search(r'\.hx-tb-search\s*\{([^}]*)\}', harness_ui)
    rs = re.search(r'\.hx-rail-search\s*\{([^}]*)\}', harness_ui)
    assert tb and rs
    assert "var(--sz-control)" in tb.group(1), "顶栏搜索未用统一高度令牌"
    assert "var(--sz-control)" in rs.group(1), "侧栏搜索未用统一高度令牌"
    assert "var(--r-sm)" in rs.group(1), "侧栏搜索圆角未收敛"


def test_focus_and_disabled_states_defined(tokens):
    """P3-2：焦点可见性与禁用态必须成体系。"""
    assert ":focus-visible" in tokens
    assert "--disabled-opacity" in tokens
    assert ":disabled" in tokens


# ---------------------------------------------------------------------------
# 五、P2：输入框与工具栏
# ---------------------------------------------------------------------------


def test_textareas_have_unified_class():
    """P2-1：口播稿类文本域必须使用统一的 yimu-textarea 类，不再各自写死高度。"""
    html = INDEX_HTML.read_text(encoding="utf-8")
    for tid in ("drama-script-input", "vd-script-input", "au-script-input",
                "aiv-script-input"):
        m = re.search(r'<textarea[^>]*id="' + tid + r'"[^>]*>', html)
        assert m, f"{tid} 不存在"
        tag = m.group(0)
        assert "yimu-textarea" in tag, f"{tid} 未使用统一的 yimu-textarea 类"
        assert not re.search(r"height:\d+px", tag), f"{tid} 仍内联写死高度"


def test_textarea_height_token_defined(tokens):
    """P2-1：多行文本域必须有一档统一高度令牌。"""
    assert "--sz-input-ml" in tokens
    assert "var(--sz-input-ml)" in tokens


def test_mobile_header_buttons_uniform(mobile_html):
    """P2-3：移动端顶栏按钮必须统一高度且文字不折行。"""
    assert ".app-actions .header-btn" in mobile_html
    m = re.search(r"\.app-actions \.header-btn\s*\{([^}]*)\}", mobile_html)
    assert m, "未找到移动端顶栏按钮规则"
    assert "height:" in m.group(1), "移动端顶栏按钮未统一高度"
    assert "white-space: nowrap" in mobile_html, "移动端按钮未禁止折行"


# ---------------------------------------------------------------------------
# 六、单一外壳收敛（v2 / classic 移除）
# ---------------------------------------------------------------------------


def test_shell_style_api_is_single(html):
    """YIMU_SHELL_STYLE 契约保留，但 options 只剩 harness 一项。"""
    m = re.search(r"options:\s*function\s*\(\)\s*\{(.*?)\}", html, re.S)
    assert m, "未找到 SHELL_API.options"
    body = m.group(1)
    assert "harness" in body
    assert "'v2'" not in body and "'classic'" not in body, "options 不得再包含已下线外壳"


def test_shell_set_rejects_other_shells(html):
    """set() 只接受 harness，其余一律忽略。"""
    m = re.search(r"set:\s*function\s*\(style\)\s*\{(.*?)\n\s*\}", html, re.S)
    assert m, "未找到 SHELL_API.set"
    body = m.group(1)
    assert "style !== SHELL" in body, "set 必须拒绝非 harness 的值"


def test_no_shell_switch_entry_in_topbar():
    """顶栏「风格」按钮已移除（只剩一种外壳，无切换目标）。"""
    core = HARNESS_CORE.read_text(encoding="utf-8")
    # 真实的 HTML 片段与事件绑定必须消失；注释里提到类名不算。
    assert 'class="hx-tb-style-btn"' not in core
    assert "id=\"hxTbStyleMenu\"" not in core
    assert not re.search(r"hxTbStyleMenu\s*\)?\s*\.", core)
    ui = HARNESS_UI.read_text(encoding="utf-8")
    assert ".hx-tb-style" not in ui, "风格按钮样式应一并清理"


def test_legacy_urls_are_rewritten_not_rendered(html):
    """旧 URL 参数必须静默改写为规范 URL，而不是渲染旧外壳。"""
    assert "stripLegacyParams" in html
    assert "history.replaceState" in html
    for legacy in ("legacy", "classic", "v2"):
        assert legacy in html, f"旧参数 {legacy} 未登记"
    # 不得再有真正的跳转切换
    assert "location.href = u.toString()" not in html


def test_legacy_storage_keys_cleared(html):
    """旧偏好键必须被清理。"""
    assert "yimu.shell.mode" in html
    assert "removeItem(LS_LEGACY)" in html


def test_shell_js_has_no_v2_branch(shell_js):
    """workbench-shell.js 不得再有 v2 分支。"""
    assert "function isV2Shell" not in shell_js
    assert not re.search(r"isV2Shell\s*\(\s*\)", shell_js.replace("isV2Shell() 已移除", "")
                          .replace("isV2Shell() 判断", ""))
    assert "bindClassicReturn" not in shell_js
    assert "if (!isHarness()) return;" in shell_js


def test_classic_entry_points_removed(html):
    """两处「切回经典版」入口必须已移除。"""
    assert 'id="assetsClassic"' not in html
    assert 'id="shell-classic-pill"' not in html
    # 专注态浮标仍在
    assert 'id="shell-fab"' in html


def test_obsolete_i18n_entries_removed():
    """已无引用的旧外壳词条应清理。"""
    i18n_js = I18N_JS.read_text(encoding="utf-8")
    assert "shell_classic:" not in i18n_js
    assert "shell_new_ui:" not in i18n_js
    d = json.loads(I18N_DICT.read_text(encoding="utf-8"))
    assert "🕰 经典版" not in d
    assert "⚡ 新版工作台" not in d


def test_deprecated_css_is_documented(html):
    """残留的 v2 / classic 选择器必须带废弃说明，指明后续清理路径。"""
    assert "渐进式清理中" in html or "零成本残留" in html


def test_data_shell_only_harness_at_runtime():
    """契约：运行时 data-shell 只能是 harness。

    这条是今后升级的护栏——若有人重新引入第二套外壳，此断言会失败。
    """
    html = INDEX_HTML.read_text(encoding="utf-8")
    body_idx = html.find("<body>")
    head_seg = html[body_idx: body_idx + 2800]
    assert "var SHELL = 'harness'" in head_seg
    # 不得存在按 SHELL_KEYS 之类的多态分支
    assert "SHELL_KEYS" not in head_seg

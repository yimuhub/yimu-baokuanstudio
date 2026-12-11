# -*- coding: utf-8 -*-
"""v15.9.17 专项单测：全量仿真人走查问题的修复锁定。

对应走查报告 review_20261211/走查报告.html 的 6 个可修复问题：
1. P0 Copilot 空输入点发送无反馈；
2. P1 ≤768px 极简模式署名条被裁切；
3. P1 编辑器正文裸露 Markdown 图片标记（工作台 + 极简画布）；
4. P2 主题按钮首次点击无视觉变化；
5. P2 影音工坊口播稿默认预选图文草稿；
6. P3 发布文案「多端发布」与「多平台发布」混用。

这些多为前端契约，以静态断言锁定关键实现点，防止回归。
"""
from __future__ import annotations

import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
INDEX = (REPO_ROOT / 'web' / 'templates' / 'index.html').read_text(encoding='utf-8')
MOBILE = (REPO_ROOT / 'web' / 'templates' / 'mobile.html').read_text(encoding='utf-8')
CORE_JS = (REPO_ROOT / 'web' / 'static' / 'js' / 'harness-core.js').read_text(encoding='utf-8')
IMG_JS = (REPO_ROOT / 'web' / 'static' / 'js' / 'lite-canvas-images.js').read_text(encoding='utf-8')
I18N_JS = (REPO_ROOT / 'web' / 'static' / 'js' / 'i18n.js').read_text(encoding='utf-8')
DICT = json.loads((REPO_ROOT / 'web' / 'static' / 'js' / 'i18n_dict.json').read_text(encoding='utf-8'))


def test_p0_empty_copilot_send_has_feedback():
    """空输入发送必须给提示与抖动，不能静默 return。"""
    assert 'function nudgeEmptyCopilotInput' in INDEX
    assert "if (!msg) { nudgeEmptyCopilotInput(input); return; }" in INDEX
    assert 'cb-input-nudge' in INDEX
    assert 'copilot_empty_hint' in INDEX


def test_p0_empty_mobile_send_has_feedback():
    """移动端空输入发送同样要有提示。"""
    assert 'mobile_empty_hint' in MOBILE
    assert 'm-input-nudge' in MOBILE
    assert 'classList.add(\'m-input-nudge\')' in MOBILE


def test_p1_narrow_screen_stacks_lite_columns():
    """≤768px 断点把极简双栏堆叠，署名条随右栏进入视口。"""
    assert '@media (max-width: 768px)' in INDEX
    assert 'body[data-shell="classic"] #p-lite-mode' in INDEX
    assert 'flex-direction: column !important' in INDEX
    assert '#p-lite-mode > .lite-col-right' in INDEX


def test_p1_editor_renders_image_thumbnails():
    """工作台与极简画布两处编辑器都走缩略图渲染 + 无损序列化。"""
    # 独立模块提供渲染与序列化
    assert 'function render' in IMG_JS
    assert 'function serialize' in IMG_JS
    assert 'cb-img-chip' in IMG_JS
    assert 'data-md' in IMG_JS
    # 工作台 textarea 之上叠加图文视图
    assert 'id="wb-editor-readable"' in INDEX
    assert 'function toggleWbEditorView' in INDEX
    assert 'function refreshWbReadable' in INDEX
    assert 'renderReadable' in INDEX
    # 极简画布两处渲染点改用模块
    assert 'window.YimuCanvasImages.render(' in INDEX
    # 存盘走无损序列化
    assert 'window.YimuCanvasImages.serialize(contentBox)' in INDEX
    # 模块已引入
    assert 'lite-canvas-images.js' in INDEX


def test_p2_theme_toggle_shows_current_mode():
    """主题按钮点击后用 toast 明确当前模式。"""
    assert 'theme_switched' in CORE_JS
    assert 'nameMap' in CORE_JS
    assert 'WIN.toast' in CORE_JS
    # theme_switched 是 i18n.js 短 key（供 window.t 使用，不在短语字典里）
    assert 'theme_switched:' in I18N_JS


def test_p2_voiceover_default_not_preselected():
    """影音工坊口播稿下拉默认不预选最近图文草稿。"""
    assert '请选择草稿或粘贴口播稿' in INDEX
    assert "$('drama-draft-sel').value = hadSelection || ''" in INDEX
    assert '请选择草稿或粘贴口播稿' in DICT


def test_p3_publish_wording_unified():
    """发布文案统一为「多平台发布」。"""
    assert '多平台发布' in INDEX
    assert '多端发布' not in INDEX
    assert '📢 多平台发布' in DICT

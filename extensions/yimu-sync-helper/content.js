(function () {
  'use strict';
  if (window.__YIMU_SYNC_HELPER_READY) return;
  window.__YIMU_SYNC_HELPER_READY = true;

  function setInputValue(el, val) {
    if (!el) return false;
    el.focus();
    el.value = val || '';
    el.dispatchEvent(new Event('input', { bubbles: true }));
    el.dispatchEvent(new Event('change', { bubbles: true }));
    return true;
  }

  function showBanner(msg) {
    var old = document.getElementById('yimu-sync-toast');
    if (old) old.remove();
    var div = document.createElement('div');
    div.id = 'yimu-sync-toast';
    div.textContent = msg;
    div.style.cssText = 'position:fixed;top:16px;right:16px;z-index:999999;background:#1f2329;color:#fff;padding:10px 14px;border-radius:8px;font-size:13px;box-shadow:0 6px 24px rgba(0,0,0,.22);';
    document.body.appendChild(div);
    setTimeout(function () { if (div.parentNode) div.remove(); }, 4000);
  }

  chrome.runtime.onMessage.addListener(function (msg, _sender, sendResponse) {
    if (!msg || msg.type !== 'YIMU_FILL_DRAFT') return;
    var bundle = msg.bundle || {};
    var title = bundle.title || '';
    var text = bundle.plain_text || bundle.body_markdown || '';

    var titleSelectors = [
      'input[placeholder*="标题"]',
      'textarea[placeholder*="标题"]',
      '#title',
      'input[name="title"]'
    ];
    for (var i = 0; i < titleSelectors.length; i++) {
      var tel = document.querySelector(titleSelectors[i]);
      if (tel && setInputValue(tel, title)) break;
    }

    var bodyEl = document.querySelector('[contenteditable="true"], textarea[placeholder*="正文"], textarea[placeholder*="描述"], textarea[data-testid="tweetTextarea_0"]');
    if (bodyEl) {
      if (bodyEl.isContentEditable) {
        bodyEl.focus();
        bodyEl.innerText = text;
        bodyEl.dispatchEvent(new Event('input', { bubbles: true }));
      } else {
        setInputValue(bodyEl, text);
      }
    }

    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText((title ? title + '\n\n' : '') + text).catch(function () {});
    }
    showBanner('一幕同步助手：已填入「' + (title || '草稿').slice(0, 20) + '」并复制到剪贴板');
    sendResponse({ ok: true });
  });
})();

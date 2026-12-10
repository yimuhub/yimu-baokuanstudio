/* SPDX-License-Identifier: BUSL-1.1
 * 一幕·YIMU · 自动更新助手（v15.9.16）
 *
 * 职责：启动后自动检查 GitHub 新版本，发现新版时给出一条不打断创作的提示，
 * 管理员可一键完成升级；普通用户只看到「有新版本」的提醒，不暴露升级入口。
 *
 * 设计取舍：
 * - 检测只读、幂等；升级动作仍由后端 /api/system/upgrade 的 guard_admin 独立鉴权，
 *   本模块的 can_upgrade 仅决定是否展示入口，不构成授权。
 * - 不重复造轮子：既有 checkSystemUpdate()/performSystemUpgrade() 保留给手动入口，
 *   本模块独立走接口并自管提示条，避免改动历史函数影响既有测试。
 * - 同一版本不反复打扰：已忽略的版本记在 localStorage，用户可随时手动检查。
 */
(function () {
  'use strict';

  var CHECK_INTERVAL_MS = 30 * 60 * 1000;   // 每 30 分钟后台复查
  var START_DELAY_MS = 1800;                // 启动稍作延迟，避开首屏加载高峰
  var DISMISS_KEY = 'yimu_auto_update_dismissed';
  var BANNER_ID = 'yimu-auto-update-banner';

  function q(id) { return document.getElementById(id); }

  function lang() {
    return (document.documentElement.getAttribute('lang') || '').indexOf('en') === 0 ? 'en' : 'zh';
  }

  function L(zh, en) { return lang() === 'en' ? en : zh; }

  /* 与全站一致：把中文文案交给 i18n 运行时做短语翻译，避免英文模式残留中文。 */
  function localize(node) {
    try {
      if (window.I18N && typeof window.I18N.translateNode === 'function') {
        window.I18N.translateNode(node);
      }
    } catch (e) { /* 翻译组件缺席时保留中文，不影响功能 */ }
  }

  function dismissedVersion() {
    try { return localStorage.getItem(DISMISS_KEY) || ''; } catch (e) { return ''; }
  }

  function rememberDismiss(version) {
    try { localStorage.setItem(DISMISS_KEY, String(version || '')); } catch (e) { /* 隐私模式忽略 */ }
  }

  function removeBanner() {
    var old = q(BANNER_ID);
    if (old && old.parentNode) old.parentNode.removeChild(old);
  }

  function versionLabel(v) {
    var s = String(v || '').trim();
    return s.charAt(0).toLowerCase() === 'v' ? s : ('V' + s);
  }

  function showBanner(info) {
    if (!info || !info.has_update) return;
    var ver = versionLabel(info.latest_version || info.latest_commit || '');
    if (dismissedVersion() === ver) return;   // 用户已忽略该版本，不再打扰
    removeBanner();

    var banner = document.createElement('div');
    banner.id = BANNER_ID;
    banner.setAttribute('role', 'status');
    banner.className = 'yimu-update-banner';
    banner.style.cssText =
      'position:fixed;right:20px;bottom:20px;z-index:9999;max-width:360px;' +
      'padding:14px 16px;border-radius:12px;border:1px solid rgba(240,136,62,.42);' +
      'background:rgba(28,29,32,.96);color:#f0eee9;box-shadow:0 10px 34px rgba(0,0,0,.42);' +
      'font-size:12.5px;line-height:1.6;backdrop-filter:blur(10px);';

    var title = document.createElement('div');
    title.style.cssText = 'font-weight:700;font-size:13px;margin-bottom:4px;';
    title.textContent = L('发现新版本 ' + ver, 'New version ' + ver + ' available');
    banner.appendChild(title);

    var note = document.createElement('div');
    note.style.cssText = 'color:#a9a9a2;font-size:11.5px;margin-bottom:10px;word-break:break-word;';
    var msg = String(info.commit_message || '').trim();
    note.textContent = msg ? msg : L('已在 GitHub 发布更新，可一键同步最新代码。', 'An update is available on GitHub. Sync in one click.');
    banner.appendChild(note);

    var actions = document.createElement('div');
    actions.style.cssText = 'display:flex;align-items:center;gap:8px;justify-content:flex-end;';

    var later = document.createElement('button');
    later.type = 'button';
    later.textContent = L('稍后提醒', 'Later');
    later.style.cssText = 'height:28px;padding:0 10px;border-radius:7px;border:1px solid rgba(255,255,255,.18);background:transparent;color:#c9c9c2;cursor:pointer;font-size:11.5px;';
    later.addEventListener('click', function () {
      rememberDismiss(ver);
      removeBanner();
    });
    actions.appendChild(later);

    if (info.can_upgrade) {
      var go = document.createElement('button');
      go.type = 'button';
      go.textContent = L('一键升级', 'Upgrade now');
      go.style.cssText = 'height:28px;padding:0 12px;border-radius:7px;border:1px solid #f0883e;background:#f0883e;color:#1a1a1a;font-weight:700;cursor:pointer;font-size:11.5px;';
      go.addEventListener('click', function () { startUpgrade(go); });
      actions.appendChild(go);
    } else {
      var tip = document.createElement('span');
      tip.style.cssText = 'color:#7f7f78;font-size:11px;';
      tip.textContent = L('请联系管理员升级', 'Ask an administrator to upgrade');
      actions.appendChild(tip);
    }

    banner.appendChild(actions);
    localize(banner);
    document.body.appendChild(banner);
    /* i18n 的 MutationObserver 会在微任务里翻译新节点；对英文模式再补一次即时翻译，
       避免横幅先闪一下中文。 */
    if (lang() === 'en') setTimeout(function () { localize(banner); }, 0);
  }

  function request(path, opts) {
    var p = (opts && opts.method) ? opts.method : 'GET';
    var headers = { 'Accept': 'application/json' };
    /* 状态变更请求必须带 CSRF token（Double Submit Cookie），沿用全站 csrfHeaders()。 */
    if (p !== 'GET' && typeof window.csrfHeaders === 'function') {
      var extra = window.csrfHeaders();
      for (var k in extra) {
        if (Object.prototype.hasOwnProperty.call(extra, k)) headers[k] = extra[k];
      }
    }
    return fetch(path, { method: p, credentials: 'same-origin', headers: headers })
      .then(function (r) {
        if (!r.ok) throw new Error('HTTP ' + r.status);
        return r.json();
      });
  }

  function check(force) {
    return request('/api/system/check_update?force=' + (force ? 'true' : 'false'))
      .then(function (res) {
        if (res && res.ok) showBanner(res);
        return res;
      })
      .catch(function () { return null; });   // 离线 / 网络异常静默，绝不打扰用户
  }

  function startUpgrade(btn) {
    if (!btn || btn.disabled) return;
    btn.disabled = true;
    btn.textContent = L('正在升级…', 'Upgrading…');
    return request('/api/system/upgrade', { method: 'POST' })
      .then(function (res) {
        if (res && res.ok) {
          rememberDismiss('');
          try { toast(L('升级成功，正在刷新页面…', 'Upgrade complete, refreshing…'), 3000); } catch (e) { /* toast 缺席忽略 */ }
          setTimeout(function () { location.reload(); }, 1600);
        } else {
          btn.disabled = false;
          btn.textContent = L('一键升级', 'Upgrade now');
          try { toast(L('升级未成功，请稍后重试或联系管理员。', 'Upgrade did not finish. Please retry later.'), 5000); } catch (e) { /* 忽略 */ }
        }
      })
      .catch(function () {
        btn.disabled = false;
        btn.textContent = L('一键升级', 'Upgrade now');
        try { toast(L('升级请求异常，请检查网络后重试。', 'Upgrade request failed. Check your connection.'), 5000); } catch (e) { /* 忽略 */ }
      });
  }

  function start() {
    setTimeout(function () { check(false); }, START_DELAY_MS);
    setInterval(function () {
      if (document.visibilityState === 'visible') check(false);
    }, CHECK_INTERVAL_MS);
  }

  window.YimuAutoUpdater = { start: start, check: check };

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', start);
  } else {
    start();
  }
})();

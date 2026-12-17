(function () {
  'use strict';

  var HOST_MAP = [
    { match: 'mp.weixin.qq.com', id: 'wechat_mp', label: '微信公众号 (wechat_mp)' },
    { match: 'mp.toutiao.com', id: 'toutiao', label: '今日头条 (toutiao)' },
    { match: 'creator.xiaohongshu.com', id: 'xhs', label: '小红书创作平台 (xhs)' },
    { match: 'zhuanlan.zhihu.com', id: 'zhihu', label: '知乎专栏 (zhihu)' },
    { match: 'weibo.com', id: 'weibo', label: '微博 (weibo)' },
    { match: 'x.com', id: 'twitter', label: 'X / Twitter (twitter)' },
    { match: 'creator.douyin.com', id: 'douyin', label: '抖音创作服务平台 (douyin)' },
    { match: 'cp.kuaishou.com', id: 'kuaishou', label: '快手创作者平台 (kuaishou)' },
    { match: 'channels.weixin.qq.com', id: 'channels', label: '微信视频号助手 (channels)' },
    { match: 'tiktok.com', id: 'tiktok', label: 'TikTok Studio (tiktok)' },
    { match: 'studio.youtube.com', id: 'youtube', label: 'YouTube Studio (youtube)' }
  ];

  var baseInput = document.getElementById('baseUrl');
  var platInput = document.getElementById('platformId');
  var draftSel = document.getElementById('draftSelect');
  var loadBtn = document.getElementById('loadBtn');
  var syncBtn = document.getElementById('syncBtn');
  var statusBox = document.getElementById('statusBox');

  var detectedPlatform = 'wechat_mp';
  var activeTabId = null;

  function setStatus(msg) {
    statusBox.textContent = msg;
  }

  function cleanBase() {
    return String(baseInput.value || 'http://127.0.0.1:8790').replace(/\/+$/, '');
  }

  chrome.storage.local.get(['yimu_base_url'], function (res) {
    if (res && res.yimu_base_url) baseInput.value = res.yimu_base_url;
  });

  chrome.tabs.query({ active: true, currentWindow: true }, function (tabs) {
    var tab = tabs && tabs[0];
    if (!tab) return;
    activeTabId = tab.id;
    var url = tab.url || '';
    var matched = HOST_MAP.find(function (item) { return url.indexOf(item.match) !== -1; });
    if (matched) {
      detectedPlatform = matched.id;
      platInput.value = matched.label;
    } else {
      platInput.value = '通用剪贴板模式（当前页非固定创作后台）';
    }
  });

  loadBtn.addEventListener('click', function () {
    var base = cleanBase();
    chrome.storage.local.set({ yimu_base_url: base });
    setStatus('正在拉取一幕草稿列表…');
    fetch(base + '/api/drafts?limit=30', { credentials: 'include' })
      .then(function (r) {
        if (!r.ok) throw new Error('HTTP ' + r.status + '（请确认已在浏览器登录一幕工作台）');
        return r.json();
      })
      .then(function (data) {
        var list = data.drafts || [];
        draftSel.innerHTML = '';
        list.forEach(function (d) {
          var opt = document.createElement('option');
          opt.value = d.id;
          opt.textContent = (d.title || '未命名草稿') + ' [' + d.id + ']';
          draftSel.appendChild(opt);
        });
        setStatus('已拉取 ' + list.length + ' 篇草稿，请选择后点击“一键填入当前页面”。');
      })
      .catch(function (err) {
        setStatus('拉取失败：' + err.message);
      });
  });

  syncBtn.addEventListener('click', function () {
    var base = cleanBase();
    var did = draftSel.value;
    if (!did) {
      setStatus('请先拉取并选择一篇草稿');
      return;
    }
    setStatus('正在向一幕请求同步数据包…');
    fetch(base + '/api/drafts/' + encodeURIComponent(did) + '/distribution/sync', {
      method: 'POST',
      credentials: 'include',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ platform: detectedPlatform })
    })
      .then(function (r) {
        if (!r.ok) throw new Error('HTTP ' + r.status);
        return r.json();
      })
      .then(function (bundle) {
        if (!activeTabId) return bundle;
        return chrome.scripting.executeScript({
          target: { tabId: activeTabId },
          files: ['content.js']
        }).then(function () {
          return chrome.tabs.sendMessage(activeTabId, {
            type: 'YIMU_FILL_DRAFT',
            platform: detectedPlatform,
            bundle: bundle
          });
        }).then(function () { return bundle; });
      })
      .then(function (bundle) {
        setStatus('已填入「' + (bundle.title || did) + '」至 ' + detectedPlatform + '，请在页面确认封面与排期后发布！');
      })
      .catch(function (err) {
        setStatus('同步失败：' + err.message);
      });
  });
})();

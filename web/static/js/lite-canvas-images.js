/**
 * 内容工作台正文编辑器：把正文里的图片 markdown 标记显示成缩略图。
 *
 * 编辑区必须同时满足两件事：
 * 1. 用户看到的是缩略图，而不是 ![封面](/img/...) 这类原始标记；
 * 2. 存盘时把缩略图还原成原始标记，保证正文数据零损往返。
 *
 * 每个缩略图是一个不可编辑的内联卡片，原始标记保存在 data-md 上；
 * 序列化时逐节点读取，文本节点原样输出，卡片输出 data-md。
 */
(function () {
  'use strict';
  var WIN = window;

  function esc(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  // 图片地址只接受站点内图片路径与常规网络图片，其它写法保留为普通文本
  function safeUrl(url) {
    var u = String(url || '');
    if (/^\/img\//.test(u) || /^\/card\//.test(u) || /^\/static-img\//.test(u)) return u;
    if (/^https?:\/\//i.test(u) || /^data:image\//i.test(u)) return u;
    return null;
  }

  var IMG_RE = /!\[([^\]]*)\]\(([^)\s]+)\)/g;

  // markdown 文本 -> 带缩略图片卡片的 HTML（保留换行，编辑区用 pre-wrap 显示）
  function render(mdText) {
    var text = String(mdText == null ? '' : mdText);
    var html = '';
    var last = 0;
    var m;
    IMG_RE.lastIndex = 0;
    while ((m = IMG_RE.exec(text)) !== null) {
      var url = safeUrl(m[2]);
      if (!url) continue;
      html += esc(text.slice(last, m.index));
      var alt = m[1] || '配图';
      html += '<span class="cb-img-chip" contenteditable="false" data-md="' + esc(m[0]) + '">' +
        '<img src="' + esc(url) + '" alt="' + esc(alt) + '" loading="lazy">' +
        '<span class="cb-img-tag">' + esc(alt) + '</span>' +
        '</span>';
      last = m.index + m[0].length;
    }
    html += esc(text.slice(last));
    return html;
  }

  // 编辑区 DOM -> markdown 文本（无损还原，供 saveLiteCanvasEdits 存盘）
  function serialize(container) {
    if (!container) return '';
    var out = '';
    function walk(node) {
      if (node.nodeType === 3) { out += node.nodeValue; return; }
      if (node.nodeType !== 1) return;
      if (node.classList && node.classList.contains('cb-img-chip')) {
        out += node.getAttribute('data-md') || '';
        return;
      }
      var tag = node.tagName.toLowerCase();
      if (tag === 'br') { out += '\n'; return; }
      var block = /^(div|p|h[1-6]|li|ul|ol|blockquote|section|pre)$/.test(tag);
      if (block && out && !/\n$/.test(out)) out += '\n';
      for (var i = 0; i < node.childNodes.length; i++) walk(node.childNodes[i]);
      if (block && !/\n$/.test(out)) out += '\n';
    }
    for (var i = 0; i < container.childNodes.length; i++) walk(container.childNodes[i]);
    return out;
  }

  // 把 markdown 渲染成适合阅读视图的 HTML：图片显示为可点开放大的缩略图，
  // 其余文本逐段转义并保留换行。仅用于展示，数据源始终是 textarea。
  function renderReadable(mdText) {
    var text = String(mdText == null ? '' : mdText);
    var html = '';
    var last = 0;
    var m;
    IMG_RE.lastIndex = 0;
    while ((m = IMG_RE.exec(text)) !== null) {
      var url = safeUrl(m[2]);
      if (!url) continue;
      html += '<p>' + esc(text.slice(last, m.index)).replace(/\n{2,}/g, '</p><p>').replace(/\n/g, '<br>') + '</p>';
      var alt = m[1] || '配图';
      var open = ' onclick="window.YimuCanvasImages.openImage(\'' + esc(url).replace(/'/g, '\\\'') + '\')"';
      html += '<p class="cb-read-img"><img src="' + esc(url) + '" alt="' + esc(alt) + '"' + open + '><span>' + esc(alt) + '</span></p>';
      last = m.index + m[0].length;
    }
    html += '<p>' + esc(text.slice(last)).replace(/\n{2,}/g, '</p><p>').replace(/\n/g, '<br>') + '</p>';
    return html;
  }

  function openImage(url) {
    if (typeof WIN.openImageLightbox === 'function') {
      WIN.openImageLightbox(url, '正文配图');
    } else {
      WIN.open(url, '_blank');
    }
  }

  WIN.YimuCanvasImages = {
    render: render,
    serialize: serialize,
    renderReadable: renderReadable,
    openImage: openImage
  };
})();

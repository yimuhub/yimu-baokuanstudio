/* SPDX-License-Identifier: BUSL-1.1 */
/* ==========================================================================
   Harness · 采集工作台（D 模块）
   --------------------------------------------------------------------------
   职责边界（严格）：
     1. 左栏采集上下文：真实 /api/status.topics 列表 + 真实状态筛选；
     2. 中栏：把真实 #p-inspire 面板重排进采集工作区，保留全部真实按钮
        与 onclick 链路，不复制业务逻辑；
     3. 右栏：注册「采集分析」页签，展示选中话题的真实字段；原型有、
        系统没有的拆解 / 素材能力只给「未接入」空态，不伪造数据。
   只在 body[data-shell="harness"] 下工作；classic / v2 零影响。
   ========================================================================== */
(function () {
  "use strict";

  var DOC = document;
  var WIN = window;

  function shellOk() {
    return DOC.body && DOC.body.getAttribute("data-shell") === "harness";
  }
  if (!shellOk()) return;

  /* ------------------------------ 本地工具 ------------------------------ */
  /* v15.9.14：esc/trim 收敛到 HX 公共实现（行为一致），本地仅保留兜底。 */
  function esc(s) {
    if (WIN.HX && typeof WIN.HX.esc === "function") {
      var h = WIN.HX.esc(s);
      if (h != null) return h;
    }
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function trim(s, n) {
    if (WIN.HX && typeof WIN.HX.trim === "function") return WIN.HX.trim(s, n);
    s = String(s == null ? "" : s);
    return s.length > n ? s.slice(0, n - 1) + "…" : s;
  }
  function byId(id) { return DOC.getElementById(id); }
  function tryFn(fn) { try { fn(); } catch (e) { /* 模块异常不阻断业务 */ } }

  /* 图标：优先走 core 注入的 HX.ico；本地保留一份精简路径兜底。
     v15.9.14：只保留本模块 ico() 实际引用的 6 枚（globe/lock/check/bolt/user/
     image/clock/x 为从未命中的死路径）。 */
  var ICON_PATHS = {
    panel: '<rect x="3.5" y="4.5" width="17" height="15" rx="2"/><path d="M14.5 4.5v15"/>',
    sparkles: '<path d="M12 3.5l1.9 4.9 4.9 1.9-4.9 1.9L12 17.1l-1.9-4.9L5.2 10.3l4.9-1.9z"/>',
    refresh: '<path d="M20 12a8 8 0 11-2.3-5.6M20 4.5v5h-5"/>',
    layers: '<path d="M12 3l8.5 4.5L12 12 3.5 7.5z"/><path d="M3.5 12L12 16.5 20.5 12M3.5 16.5L12 21l8.5-4.5"/>',
    arrow: '<path d="M5 12h14M13 6l6 6-6 6"/>',
    doc: '<path d="M6.5 3.5h7l4.5 4.5v13h-11.5z"/><path d="M13.5 3.5V8h4.5M9 12.5h6M9 16h4"/>'
  };
  function ico(name, cls) {
    if (WIN.HX && typeof WIN.HX.ico === "function") {
      var h = WIN.HX.ico(name, cls || "hx-ico");
      if (h) return h;
    }
    var d = ICON_PATHS[name] || ICON_PATHS.doc;
    return '<svg class="' + (cls || "hx-ico") + '" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">' + d + "</svg>";
  }

  /* --------------------------- 真实话题字段映射 -------------------------- */
  var SRC_MAP = {
    weibo: ["微博热搜", "hx-thumb-wb"],
    douyin: ["抖音热榜", "hx-thumb-dy"],
    toutiao: ["今日头条", "hx-thumb-tt"],
    baidu: ["百度热搜", "hx-thumb-bd"],
    xhs: ["小红书", "hx-thumb-xhs"],
    wechat_mp: ["公众号", "hx-thumb-wx"],
    dailyhotapi: ["综合热榜", "hx-thumb-zg"],
    manual: ["人工录入", "hx-thumb-zg"],
    custom: ["人工录入", "hx-thumb-zg"],
    paste: ["粘贴文案", "hx-thumb-zg"]
  };
  function sourceLabel(src) {
    var m = SRC_MAP[src];
    return m ? m[0] : (src ? String(src) : "未知来源");
  }
  function thumbClass(src) {
    var m = SRC_MAP[src];
    return m ? m[1] : "hx-thumb-zg";
  }
  var STATUS_LABEL = {
    pending: "待拆解",
    preview: "待审",
    approved: "已通过",
    drafted: "已成稿",
    published: "已发布",
    rejected: "已拒绝",
    blocked: "已拦截"
  };
  function statusLabel(st) { return STATUS_LABEL[st] || st || "未知"; }
  function statusKind(st) {
    if (st === "drafted" || st === "published" || st === "approved") return "done";
    if (st === "blocked" || st === "rejected") return "off";
    return "wait";
  }

  /* --------------------------- 正文可读性清洗 / 判定 ----------------------- */
  /* 采集入库的 content 多为反爬 JS / 访客系统噪声；详情页只把清洗后仍成段可读
     的文本当「原文快照」展示，噪声一律转为实时检索参考，绝不包装成正文。 */
  var JS_LINE_RE = /(var\s|function\s|window\.|document\.|Date\.now|PerformanceObserver|getAttribute|addEventListener|_\$jsvm|__sam|use_fp|navigator\.|location\.|cookie|typeof\s|prototype|undefined|=>|\/\/|\/\*|\*\/|;\s*$|\{|\}|\(function|script|startTime|performance\.|createElement|return\s|this\.l\s*=)/i;
  var TAG_RE = /<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>|<[^>]+>/g;

  function cleanSnapshot(raw) {
    var c = String(raw == null ? "" : raw).replace(TAG_RE, " ");
    var lines = c.split(/\r?\n/).map(function (s) { return s.trim(); }).filter(Boolean);
    lines = lines.filter(function (ln) { return !JS_LINE_RE.test(ln); });
    return lines.join("\n");
  }

  /* 返回 {ok, text, ratio, jsHits}；阈值：清洗后 >=60 字、中文占可见字符 >=55%、
     原始 JS 关键词命中 <=3，才算可读正文。 */
  function snapshotReadable(raw) {
    var text = cleanSnapshot(raw);
    var cjk = (text.match(/[\u4e00-\u9fff]/g) || []).length;
    var vis = (text.match(/[\u4e00-\u9fffA-Za-z0-9]/g) || []).length;
    var ratio = vis ? cjk / vis : 0;
    var jsHits = (String(raw == null ? "" : raw).match(JS_LINE_RE) || []).length;
    var ok = text.length >= 60 && ratio >= 0.55 && jsHits <= 3;
    return { ok: ok, text: text, ratio: ratio, jsHits: jsHits };
  }

  /* 提取结果正文：按行切块，剥掉导航项目符号 / 标签云 / 页脚版权行；不删改长段正文。 */
  var FOOTER_RE = /许可证|版权所有|举报电话|举报邮箱|服务邮箱|Copyright|All Rights|经营许可证|报社概况|推送权威|正能量/;
  function isNavLine(s) {
    var dots = (s.match(/·/g) || []).length;
    var punct = (s.match(/[，。！？；:,!?]/g) || []).length;
    if (dots >= 2) return true;                    // 多词条菜单，如「要闻经济 · 科技社会 · …」
    if (s.indexOf("|") >= 0) return true;           // 页脚竖线分隔导航
    if (punct === 0) return true;                  // 无句读的项目符号 / 标签云 / 短标题片段
    if (/^\d+\s*[^\d]/.test(s)) return true;       // 热门排行编号条目
    if (s.length <= 20) return true;
    return false;
  }
  function splitProse(content) {
    return String(content == null ? "" : content)
      .split(/\n{2,}|\n/)
      .map(function (s) { return s.trim(); })
      .filter(function (raw) {
        if (/^#{1,4}\s/.test(raw)) return false;   // 标题行由结果标题单独展示
        var s = raw.replace(/^-\s*/, "");
        return s.length >= 8 && !isNavLine(s) && !FOOTER_RE.test(s);
      })
      .map(function (s) { return s.replace(/^-\s*/, ""); });
  }

  var FILTERS = [
    { key: "all", label: "全部", match: function () { return true; } },
    { key: "pending", label: "待拆解", match: function (t) { return t.status === "pending" || t.status === "preview"; } },
    { key: "archived", label: "已入库", match: function (t) { return t.status === "drafted" || t.status === "published" || t.status === "approved"; } }
  ];

  /* 中栏真实面板 #p-inspire 的 6 个二级入口；选中态跟随真实 switchSubTab，
     这里只做读取与中栏标题/面包屑同步，不重复实现切换逻辑。 */
  var INSPIRE_TABS = [
    { sp: "sp-oneshot", label: "一句话成爆款" },
    { sp: "sp-extract", label: "万能爆款链接采集" },
    { sp: "sp-hot", label: "实时热榜抓取" },
    { sp: "sp-search", label: "爆款搜索仿写" },
    { sp: "sp-paste", label: "粘贴文案改编" },
    { sp: "sp-batch", label: "批量矩阵生产" }
  ];
  function inspireMeta(sp) {
    for (var i = 0; i < INSPIRE_TABS.length; i++) {
      if (INSPIRE_TABS[i].sp === sp) return INSPIRE_TABS[i];
    }
    return INSPIRE_TABS[0];
  }

  function topicsOf(ctx) {
    var use = ctx || state.lastCtx || {};
    var status = use.status || (WIN.HX && WIN.HX.state && WIN.HX.state.status) || {};
    return status.topics || [];
  }
  function pickTopic(ctx) {
    var list = topicsOf(ctx);
    var id = WIN.HX && WIN.HX.state ? WIN.HX.state.topicId : null;
    if (id) {
      for (var i = 0; i < list.length; i++) { if (String(list[i].id) === String(id)) return list[i]; }
    }
    /* v15.9.14：core 的 ctx.topic 是 topicId 字符串（不是对象），按 id 回列表解析；
       原实现把它当对象透传，会让下游拿到字符串并发出 keyword=undefined 的检索。 */
    if (ctx && ctx.topic) {
      var cid = String(ctx.topic);
      for (var j = 0; j < list.length; j++) { if (String(list[j].id) === cid) return list[j]; }
    }
    return list[0] || null;
  }

  /* 读取真实面板当前选中的二级页签（.sub-tab.on），兜底第一个。 */
  function readActiveSp() {
    var p = panelEl();
    var on = p && p.querySelector(".sub-tab.on");
    var sp = on ? on.getAttribute("data-sp") : null;
    return inspireMeta(sp).sp;
  }

  /* 二级切换后回读真实面板状态，同步中栏标题与面包屑；不改动面板内部。 */
  function syncActiveSp() {
    state.activeSp = readActiveSp();
    renderThreadHead();
  }

  /* ------------------------------ 模块状态 ------------------------------ */
  var state = {
    filter: "all",
    mounted: false,
    lastCtx: null,
    activeSp: "sp-oneshot",
    panelHome: null,
    panelEl: null,
    bodyRoot: null,
    railSlot: null,
    railList: null,
    railFilterBar: null,
    threadHead: null,
    threadBody: null,
    stagePane: null,
    stageTopic: null,
    _drawStage: null,
    detailPane: null,
    detailBody: null,
    detailReq: 0,
    detail: {
      topicId: null,
      phase: null,            // snapshot | search-loading | search-ok | search-empty | search-error | extract-loading | extract-ok | extract-error
      items: [],
      latencyMs: null,
      error: "",
      extract: null,
      snapshotText: "",
      snapshotChecked: false  // v15.9.14：可读性判定每话题只跑一次，避免 state 事件反复全文正则
    }
  };

  /* --------------------------- 真实面板挂载/归还 -------------------------- */
  function panelEl() {
    if (!state.panelEl) state.panelEl = byId("p-inspire");
    return state.panelEl;
  }

  /* 自有根节点：#hxThreadBody 被别的模块 innerHTML 清空后，下次进入可重建。 */
  function ensureBodyRoot() {
    var slot = byId("hxThreadBody");
    if (slot) state.threadBody = slot;
    if (!state.threadBody) return null;
    if (state.bodyRoot && state.bodyRoot.parentNode === state.threadBody) return state.bodyRoot;
    var root = DOC.createElement("div");
    root.className = "hx-collect-body";
    root.setAttribute("data-owner", "collect");
    state.threadBody.appendChild(root);
    state.bodyRoot = root;
    return root;
  }

  function activatePanel(p) {
    tryFn(function () {
      DOC.querySelectorAll(".panel").forEach(function (x) { x.classList.remove("on"); });
      p.classList.add("on");
    });
  }

  /* 幂等重挂：面板已在自有容器内则跳过；脱落到 fragment / 被移走 / 根节点被
     清空时，用缓存引用重新 append 回容器。不 clone、不重复 append。 */
  function remountPanel() {
    var p = panelEl();
    var root = ensureBodyRoot();
    if (!p || !root) return;
    if (!state.panelHome) state.panelHome = { parent: p.parentElement, next: p.nextSibling };
    if (p.parentElement !== root) root.appendChild(p);
    p.classList.add("hx-collect-panel");
    activatePanel(p);
    state.activeSp = readActiveSp();
  }

  function unmountPanel() {
    var p = panelEl();
    if (!p) return;
    var home = state.panelHome;
    p.classList.remove("on");
    p.style.display = "";
    if (home && home.parent) {
      if (home.next && home.next.parentNode === home.parent) {
        home.parent.insertBefore(p, home.next);
      } else {
        home.parent.appendChild(p);
      }
    }
  }

  /* ------------------------------ 左栏上下文 ----------------------------- */
  function buildRail(slot) {
    state.railSlot = slot;
    slot.innerHTML =
      '<div class="hx-col-ctx">' +
      '  <div class="hx-col-head"><span>采集记录</span></div>' +
      '  <div class="hx-col-filter" role="tablist" aria-label="采集状态筛选"></div>' +
      '  <div class="hx-col-list"></div>' +
      "</div>";
    state.railFilterBar = slot.querySelector(".hx-col-filter");
    state.railList = slot.querySelector(".hx-col-list");

    state.railFilterBar.addEventListener("click", function (ev) {
      var b = ev.target.closest ? ev.target.closest("[data-hx-filter]") : null;
      if (!b) return;
      state.filter = b.getAttribute("data-hx-filter");
      renderRail();
    });
    state.railList.addEventListener("click", function (ev) {
      var row = ev.target.closest ? ev.target.closest("[data-hx-topic]") : null;
      if (!row) return;
      var id = row.getAttribute("data-hx-topic");
      if (WIN.HX && WIN.HX.state) WIN.HX.state.topicId = id;
      state.stageTopic = null;
      renderRail();
      /* 点击条目这一次强制落到「详情」页签；页签本身仍按工作区分键记忆。 */
      if (WIN.HX && typeof WIN.HX.setStageTab === "function") {
        try { WIN.HX.setStageTab("detail"); } catch (e) { /* 不阻断选中 */ }
      }
      refreshStage();
    });
  }

  function renderRail(ctx) {
    var rail = byId("hxRailCtx");
    if (rail) state.railSlot = rail;
    if (state.railSlot && (!state.railList || state.railList.parentNode !== state.railSlot)) {
      buildRail(state.railSlot);
    }
    if (!state.railList) return;
    state.lastCtx = ctx || state.lastCtx;
    var all = topicsOf(state.lastCtx);
    var counts = { all: all.length, pending: 0, archived: 0 };
    FILTERS.forEach(function (f) {
      if (f.key !== "all") counts[f.key] = all.filter(f.match).length;
    });
    var activeId = WIN.HX && WIN.HX.state ? WIN.HX.state.topicId : null;

    var chips = FILTERS.map(function (f) {
      var on = state.filter === f.key ? " is-active" : "";
      return '<button type="button" class="hx-col-chip' + on + '" data-hx-filter="' + f.key + '">' +
        esc(f.label) + " <b>" + (counts[f.key] || 0) + "</b></button>";
    }).join("");
    state.railFilterBar.innerHTML = chips;

    var f = FILTERS.filter(function (x) { return x.key === state.filter; })[0] || FILTERS[0];
    var list = all.filter(f.match).slice(0, 500);

    if (!list.length) {
      state.railList.innerHTML = '<div class="hx-col-empty">当前筛选条件下暂无采集记录，可在中栏抓取热榜或粘贴链接。</div>';
      return;
    }

    var html = list.map(function (t) {
      var on = String(t.id) === String(activeId) ? " is-active" : "";
      var meta = sourceLabel(t.source) + " · " + esc(statusLabel(t.status));
      if (t.matched) meta += " · 命中关键词";
      var reason = trim(t.reason || "", 16);
      if (reason) meta += " · " + esc(reason);
      return '<button type="button" class="hx-col-row' + on + '" data-hx-topic="' + esc(t.id) + '">' +
        '<span class="hx-col-thumb ' + thumbClass(t.source) + '">' + esc(trim(sourceLabel(t.source), 4)) + "</span>" +
        '<span class="hx-col-main">' +
          '<span class="hx-col-title">' + esc(trim(t.title || "未命名选题", 22)) + "</span>" +
          '<span class="hx-col-meta">' + meta + "</span>" +
        "</span>" +
        '<span class="hx-col-more">' + ico("arrow") + "</span>" +
      "</button>";
    }).join("");
    state.railList.innerHTML = html;
  }

  /* ------------------------------ 中栏工作台 ----------------------------- */
  function renderThreadHead(ctx) {
    var head = byId("hxThreadHead");
    if (head) state.threadHead = head;
    if (!state.threadHead) return;
    state.lastCtx = ctx || state.lastCtx;
    var all = topicsOf(state.lastCtx);
    var meta = inspireMeta(state.activeSp);
    var canStage = WIN.HX && (typeof WIN.HX.openStage === "function" || typeof WIN.HX.closeStage === "function");
    var toggleStage = canStage
      ? '<button type="button" class="hx-icon-btn" data-tip="展开 / 收起分析" data-hx-act="stage">' + ico("panel") + "</button>"
      : "";
    state.threadHead.innerHTML =
      '<div class="hx-thread-head">' +
        '<div class="hx-thread-title">' +
          '<div class="hx-crumb">采集工作台 <svg class="hx-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M9 6l6 6-6 6"/></svg> ' + esc(meta.label) + "</div>" +
          '<div class="hx-title-line"><h1>' + esc(meta.label) + "</h1>" +
          '<span class="hx-state-pill static">在库 ' + all.length + " 条</span></div>" +
        "</div>" +
        '<div class="hx-thread-actions">' + toggleStage + "</div>" +
      "</div>";

    var stageBtn = state.threadHead.querySelector("[data-hx-act='stage']");
    if (stageBtn) {
      stageBtn.onclick = function () {
        tryFn(function () {
          var open = !(WIN.HX.state && WIN.HX.state.stageOpen);
          if (open && typeof WIN.HX.openStage === "function") WIN.HX.openStage();
          if (!open && typeof WIN.HX.closeStage === "function") WIN.HX.closeStage();
        });
      };
    }
  }

  function buildThreadHead(el, ctx) {
    state.threadHead = el;
    renderThreadHead(ctx);
  }

  function buildThreadBody(el, ctx) {
    state.threadBody = el;
    remountPanel();
    syncActiveSp();
  }

  /* ------------------------------ 右栏：采集分析 -------------------------- */
  function renderSourcePane(t) {
    if (!t) {
      return '<div class="hx-analysis-empty"><div class="hx-analysis-empty-ico">' + ico("doc") + "</div>" +
        "<b>暂未选中话题</b><span>在左栏点击一条采集记录，这里展示原文与拆解摘要。</span></div>";
    }
    /* v15.9.14：分析页签「原文」与详情页签执行同一可读性门槛——原来直接展示
       trim(content,600) 原始 content，反爬 JS 噪声会被当「原文」包装出来，
       违背本模块「噪声一律转为检索参考」的自定规则。 */
    var snap = snapshotReadable(t.content);
    var body = snap.ok ? trim(snap.text, 600) : "";
    var bodyHtml = body
      ? '<div class="hx-source-text"><p>' + esc(body).replace(/\n/g, "</p><p>") + "</p></div>"
      : (String(t.content || "").trim()
        ? '<div class="hx-analysis-empty"><b>原文快照不可读</b><span>抓取内容为反爬噪声，不包装成正文展示；可在中栏「详情」页签实时检索或粘贴链接提取。</span></div>'
        : '<div class="hx-analysis-empty"><b>原文快照尚未入库</b><span>该话题仅保存了标题与抓取摘要，正文需要在中栏完成链接提取后回看。</span></div>');
    var reason = t.reason ? esc(trim(t.reason, 60)) : "暂无热度 / 排名信息";
    var matchedTag = t.matched ? '<span class="hx-source-tag">命中关键词</span>' : "";
    return (
      '<div class="hx-source-head">' +
        '<div class="hx-source-badges"><span class="hx-source-logo ' + thumbClass(t.source) + '">' + esc(sourceLabel(t.source)) + "</span>" +
        '<span class="hx-source-type">' + esc(statusLabel(t.status)) + "</span>" + matchedTag + "</div>" +
        '<h2 class="hx-source-title">' + esc(trim(t.title || "未命名选题", 60)) + "</h2>" +
        '<div class="hx-source-byline"><span class="hx-source-avatar">' + esc(trim(sourceLabel(t.source), 1)) + "</span>" +
        "<div><b>" + reason + "</b><span>来源：" + esc(sourceLabel(t.source)) + "</span></div></div>" +
      "</div>" + bodyHtml +
      '<div class="hx-source-stats"><span><b>' + esc(statusLabel(t.status)) + "</b>状态</span>" +
      "<span><b>" + (t.matched ? "命中" : "未命中") + "</b>关键词</span></div>"
    );
  }

  function renderGenePane() {
    return '<div class="hx-analysis-empty"><div class="hx-analysis-empty-ico">' + ico("sparkles") + "</div>" +
      "<b>爆款基因拆解 · 未接入</b><span>当前话题尚未生成结构化基因分析（钩子 / 结构 / 情绪触发）。拆解任务完成后，这里会展示真实拆解结果。</span></div>";
  }

  function renderMediaPane() {
    return '<div class="hx-analysis-empty"><div class="hx-analysis-empty-ico">' + ico("layers") + "</div>" +
      "<b>提取素材 · 未接入</b><span>封面原图、正文文件与互动数据清单待采集入库后生成，当前不虚构素材内容。</span></div>";
  }

  /* ------------------------------ 右栏：详情页签 -------------------------- */

  function fmtTimeSafe(v) {
    if (WIN.HX && typeof WIN.HX.fmtTime === "function") return WIN.HX.fmtTime(v);
    return String(v || "");
  }

  function metaGridHtml(t) {
    var score = typeof t.freshness_score === "number" && t.freshness_score > 0
      ? t.freshness_score.toFixed(1) : "—";
    var cells = [
      ["来源", esc(sourceLabel(t.source))],
      ["热榜位次", esc(t.reason || "暂无")],
      ["关键词", t.matched ? "命中" : "未命中"],
      ["采集时间", esc(fmtTimeSafe(t.created_at) || "未知")],
      ["状态", esc(statusLabel(t.status))],
      ["热度分", esc(score)]
    ];
    return '<div class="hx-dt-meta">' + cells.map(function (c) {
      return '<div class="hx-dt-meta-cell"><b>' + c[1] + "</b><span>" + c[0] + "</span></div>";
    }).join("") + "</div>";
  }

  function detailHeadHtml(t) {
    var matchedTag = t.matched ? '<span class="hx-source-tag">命中关键词</span>' : "";
    return (
      '<header class="hx-dt-head">' +
        '<div class="hx-source-badges"><span class="hx-source-logo ' + thumbClass(t.source) + '">' + esc(sourceLabel(t.source)) + "</span>" +
        '<span class="hx-source-type">' + esc(statusLabel(t.status)) + "</span>" + matchedTag + "</div>" +
        '<h2 class="hx-dt-title">' + esc(trim(t.title || "未命名选题", 60)) + "</h2>" +
        metaGridHtml(t) +
      "</header>"
    );
  }

  function proseHtml(text) {
    var paras = splitProse(text);
    if (!paras.length) return "";
    return '<div class="hx-dt-prose">' + paras.map(function (p) {
      return "<p>" + esc(p) + "</p>";
    }).join("") + "</div>";
  }

  function extractFormHtml(phase, msg) {
    var busy = phase === "extract-loading";
    var msgCls = phase === "extract-error" ? "is-err" : "";
    return (
      '<section class="hx-dt-extract" data-hx-extract>' +
        '<div class="hx-dt-extract-head">' + ico("doc") + "<span>粘贴原文链接提取</span></div>" +
        '<p class="hx-dt-extract-hint">快照与检索摘要都不是正文时，可粘贴一条真实文章链接，由本机提取器读取网页正文。</p>' +
        '<div class="hx-dt-extract-row">' +
          '<input type="url" class="hx-dt-extract-input" placeholder="https:// 开头的真实文章链接" ' + (busy ? "disabled" : "") + " />" +
          '<button type="button" class="hx-dt-extract-btn" data-hx-act="extract"' + (busy ? " disabled" : "") + ">" + (busy ? "提取中…" : "提取正文") + "</button>" +
        "</div>" +
        '<div class="hx-dt-extract-msg ' + msgCls + '">' + esc(msg || "") + "</div>" +
      "</section>"
    );
  }

  function searchItemHtml(it) {
    var title = String(it.title || "").trim();
    var author = String(it.author || "").trim();
    var date = String(it.date || "").trim();
    var snippet = String(it.snippet || "").trim();
    /* 上游摘要常把标题 / 作者 / 日期行重复带进 snippet；顶部行已展示，去重避免重复。 */
    var snipLines = snippet.split(/\n/).map(function (s) { return s.trim(); }).filter(function (ln) {
      if (!ln) return false;
      if (title && ln === title) return false;
      if (author && ln === author) return false;
      if (date && ln === date) return false;
      return true;
    });
    snippet = snipLines.join(" ");
    var top = '<div class="hx-dt-item-top"><span class="hx-dt-item-src">今日头条</span>';
    if (author) top += '<span class="hx-dt-item-author">' + esc(author) + "</span>";
    if (date) top += '<span class="hx-dt-item-date">' + esc(date) + "</span>";
    top += "</div>";
    var body = "";
    if (title) body += '<h3 class="hx-dt-item-title">' + esc(trim(title, 60)) + "</h3>";
    if (snippet) body += '<p class="hx-dt-item-snippet">' + esc(trim(snippet, 260)) + "</p>";
    if (!title && !snippet) return "";
    return '<article class="hx-dt-item">' + top + body + "</article>";
  }

  function searchBlockHtml(t, items, ms, error, loading) {
    if (loading) {
      return '<section class="hx-dt-section"><div class="hx-dt-notice is-warn">原文快照未入库，以下为实时检索到的参考摘要</div>' +
        '<div class="hx-dt-loading">' + ico("refresh") + "<span>正在检索今日头条参考摘要，约需 10–15 秒…</span></div></section>";
    }
    if (error) {
      return '<section class="hx-dt-section"><div class="hx-dt-notice is-warn">原文快照未入库，以下为实时检索到的参考摘要</div>' +
        '<div class="hx-analysis-empty"><b>实时检索暂不可用</b><span>' + esc(error) + " 可在下方粘贴真实链接提取正文。</span></div></section>";
    }
    if (!items.length) {
      return '<section class="hx-dt-section"><div class="hx-dt-notice is-warn">原文快照未入库，以下为实时检索到的参考摘要</div>' +
        '<div class="hx-analysis-empty"><b>实时检索未返回可读结果</b><span>该标题在今日头条暂未检索到摘要，可在下方粘贴真实链接提取正文。</span></div></section>';
    }
    var meta = ms != null ? " · 耗时 " + ms + " ms" : "";
    return (
      '<section class="hx-dt-section">' +
        '<div class="hx-dt-notice is-warn">原文快照未入库，以下为实时检索到的参考摘要（今日头条）' +
        '<span class="hx-dt-notice-sub">检索词：' + esc(trim(t.title || "", 40)) + meta + "</span></div>" +
        '<div class="hx-dt-items">' + items.map(searchItemHtml).join("") + "</div>" +
      "</section>"
    );
  }

  function extractResultHtml(ex) {
    if (!ex) return "";
    var paras = splitProse(ex.content);
    return (
      '<section class="hx-dt-extract-result">' +
        '<div class="hx-dt-item-top"><span class="hx-dt-item-src">链接提取</span>' +
        (ex.author ? '<span class="hx-dt-item-author">' + esc(ex.author) + "</span>" : "") +
        '<span class="hx-dt-item-date">' + esc(fmtTimeSafe(ex.fetchedAt) || "") + "</span></div>" +
        '<h3 class="hx-dt-item-title">' + esc(trim(ex.title || "提取正文", 60)) + "</h3>" +
        (ex.url ? '<div class="hx-dt-extract-url">' + esc(ex.url) + "</div>" : "") +
        '<div class="hx-dt-prose">' + paras.map(function (p) { return "<p>" + esc(p) + "</p>"; }).join("") + "</div>" +
      "</section>"
    );
  }

  function buildDetail(pane) {
    state.detailPane = pane;
    pane.innerHTML = '<div class="hx-dt" data-owner="collect"><div class="hx-dt-scroll"></div></div>';
    state.detailBody = pane.querySelector(".hx-dt-scroll");
  }

  /* v15.9.14：详情结果按话题缓存（FIFO，上限 8 条）——左栏 A→B→A 来回点
     不再丢弃 A 的已完成结果并重放同一检索（/api/search 单次 10-15s）。
     loading 态不入缓存；缓存恢复后走 preserved 分支直接渲染。 */
  var DETAIL_CACHE_MAX = 8;
  var detailCache = {};
  function stashDetail(topicId) {
    var d = state.detail;
    if (!topicId) return;
    if (!d.phase || d.phase === "search-loading" || d.phase === "extract-loading") return;
    var keys = Object.keys(detailCache);
    if (keys.length >= DETAIL_CACHE_MAX && !detailCache[topicId]) delete detailCache[keys[0]];
    detailCache[topicId] = {
      phase: d.phase, items: d.items, latencyMs: d.latencyMs, error: d.error,
      extract: d.extract, snapshotText: d.snapshotText, snapshotChecked: d.snapshotChecked
    };
  }

  function resetDetailTopic(t) {
    var d = state.detail;
    stashDetail(d.topicId);
    var cached = t ? detailCache[String(t.id)] : null;
    d.topicId = t ? String(t.id) : null;
    d.snapshotChecked = false;
    if (cached) {
      d.phase = cached.phase;
      d.items = cached.items;
      d.latencyMs = cached.latencyMs;
      d.error = cached.error;
      d.extract = cached.extract;
      d.snapshotText = cached.snapshotText;
      d.snapshotChecked = cached.snapshotChecked;
    } else {
      d.phase = null;
      d.items = [];
      d.latencyMs = null;
      d.error = "";
      d.extract = null;
      d.snapshotText = "";
    }
  }

  function renderDetail(t) {
    var body = state.detailBody;
    if (!body) return;
    var d = state.detail;

    if (!t) {
      var idleMain = d.extract ? extractResultHtml(d.extract) : "";
      body.innerHTML =
        '<div class="hx-analysis-empty"><div class="hx-analysis-empty-ico">' + ico("doc") + "</div>" +
        "<b>暂未选择采集记录</b><span>在左栏点击一条采集记录，这里展示原文快照、实时检索参考与链接提取结果。</span></div>" +
        idleMain + extractFormHtml(d.phase, d.phase === "extract-error" ? d.error : "");
      bindExtract(body, null);
      return;
    }

    var head = detailHeadHtml(t);
    var main = "";

    if (d.phase === "snapshot") {
      main =
        '<section class="hx-dt-section"><div class="hx-dt-notice">' + ico("doc") +
        "<span>原文快照 · 抓取时间 " + esc(fmtTimeSafe(t.created_at) || "未知") + "</span></div>" +
        proseHtml(d.snapshotText) + "</section>";
    } else if (d.phase === "extract-ok" && d.extract) {
      main = searchBlockHtml(t, d.items, d.latencyMs, "", false) + extractResultHtml(d.extract);
    } else if (d.phase === "extract-loading") {
      main = searchBlockHtml(t, d.items, d.latencyMs, "", false) +
        '<div class="hx-dt-loading">' + ico("refresh") + "<span>正在提取链接正文…</span></div>";
    } else if (d.phase === "extract-error") {
      main = searchBlockHtml(t, d.items, d.latencyMs, "", false);
    } else {
      main = searchBlockHtml(t, d.items, d.latencyMs, d.error, d.phase === "search-loading");
    }

    var extractMsg = d.phase === "extract-error" ? d.error : "";
    body.innerHTML = head + main + extractFormHtml(d.phase, extractMsg);
    bindExtract(body, t);
  }

  function bindExtract(root, t) {
    var input = root.querySelector(".hx-dt-extract-input");
    var btn = root.querySelector("[data-hx-act='extract']");
    if (!btn) return;
    btn.onclick = function () { submitExtract(input && input.value, t); };
    if (input) input.addEventListener("keydown", function (ev) {
      if (ev.key === "Enter") { ev.preventDefault(); submitExtract(input.value, t); }
    });
  }

  function runDetailSearch(t) {
    var d = state.detail;
    var req = ++state.detailReq;
    var t0 = Date.now();
    d.phase = "search-loading";
    renderDetail(t);
    /* v15.9.14：无标题不发空关键词检索——曾因 ctx.topic 类型混淆把字符串 id
       当对象用，发出 keyword="" 的检索并在右侧渲染「未知来源/未命名选题」垃圾态。 */
    var kw = String((t && t.title) || "").trim();
    if (!kw) {
      d.phase = "search-error";
      d.error = "该话题暂无标题关键词，无法发起实时检索；可粘贴原文链接提取正文";
      renderDetail(t);
      return;
    }
    WIN.HX.api("/api/search", {
      method: "POST",
      body: JSON.stringify({ keyword: t.title || "", sources: ["toutiao"], limit: 8, expand: false })
    }).then(function (res) {
      if (req !== state.detailReq) return;
      if (!t || String(d.topicId) !== String(t.id)) return;
      d.latencyMs = Date.now() - t0;
      var block = res && res.toutiao;
      var items = (block && block.items) || [];
      if (!res) {
        d.phase = "search-error";
        d.error = "检索请求失败，请稍后重试";
      } else if (!items.length) {
        d.phase = "search-empty";
        d.error = "";
      } else {
        d.phase = "search-ok";
        d.items = items;
      }
      renderDetail(t);
    });
  }

  function submitExtract(rawUrl, t) {
    var d = state.detail;
    var url = String(rawUrl || "").trim();
    if (!/^https?:\/\//i.test(url)) {
      d.phase = "extract-error";
      d.error = "请粘贴以 http:// 或 https:// 开头的真实链接";
      renderDetail(t);
      return;
    }
    var req = ++state.detailReq;
    d.phase = "extract-loading";
    d.error = "";
    renderDetail(t);
    WIN.HX.api("/api/extract", { method: "POST", body: JSON.stringify({ url: url }) })
      .then(function (res) {
        if (req !== state.detailReq) return;
        var content = res && String(res.content || res.text || "").trim();
        if (!res || !res.ok || !content) {
          d.phase = "extract-error";
          d.error = (res && res.detail) ? String(res.detail) : "提取失败：该链接未返回可读正文，请换一条文章链接重试";
          renderDetail(t);
          return;
        }
        d.extract = {
          url: res.url || url,
          title: res.title || (t && t.title) || "提取正文",
          author: res.author || "",
          content: content,
          fetchedAt: Date.now()
        };
        d.phase = "extract-ok";
        renderDetail(t);
      });
  }

  function refreshDetail(ctx) {
    if (!state.detailBody) return;
    state.lastCtx = ctx || state.lastCtx;
    /* 详情页只认真实选中的条目；未点击时给诚实空态，不默认替用户挑第一条去检索。 */
    var list = topicsOf(state.lastCtx);
    var id = WIN.HX && WIN.HX.state ? WIN.HX.state.topicId : null;
    var t = null;
    if (id) {
      for (var i = 0; i < list.length; i++) { if (String(list[i].id) === String(id)) { t = list[i]; break; } }
    }
    /* v15.9.14：ctx.topic 是 topicId 字符串，按 id 回列表解析（原来当对象透传）。 */
    if (!t && ctx && ctx.topic) {
      var cid = String(ctx.topic);
      for (var j = 0; j < list.length; j++) { if (String(list[j].id) === cid) { t = list[j]; break; } }
    }
    var d = state.detail;
    if (!t) { resetDetailTopic(null); renderDetail(null); return; }
    if (d.topicId !== String(t.id)) resetDetailTopic(t);

    /* v15.9.14：snapshotReadable（几十 KB 反爬 JS 的全文正则清洗）移到 phase 守卫
       之后、并按话题只判定一次——原实现每个 state 事件都先重跑一遍再判相位。 */
    if (d.phase === "snapshot") { renderDetail(t); return; }
    var preserved = d.phase === "search-ok" || d.phase === "search-empty" || d.phase === "search-error" ||
      d.phase === "extract-ok" || d.phase === "extract-loading" || d.phase === "extract-error";
    if (preserved && d.snapshotChecked) { renderDetail(t); return; }
    var snap = snapshotReadable(t.content);
    d.snapshotChecked = true;
    if (snap.ok) {
      d.phase = "snapshot";
      d.snapshotText = snap.text;
      renderDetail(t);
      return;
    }
    /* content 不可用：保留已完成的检索 / 提取结果，否则发起实时检索。 */
    if (preserved) { renderDetail(t); return; }
    runDetailSearch(t);
  }

  function buildStage(pane) {
    state.stagePane = pane;
    pane.innerHTML =
      '<div class="hx-analysis-tabs" role="tablist">' +
        '<button type="button" class="hx-analysis-tab is-active" data-hx-pane="source">原文</button>' +
        '<button type="button" class="hx-analysis-tab" data-hx-pane="gene">爆款基因</button>' +
        '<button type="button" class="hx-analysis-tab" data-hx-pane="media">素材</button>' +
      "</div>" +
      '<div class="hx-analysis-body"></div>';

    var body = pane.querySelector(".hx-analysis-body");
    var tabs = pane.querySelectorAll(".hx-analysis-tab");
    var current = "source";

    function draw() {
      tabs.forEach(function (b) { b.classList.toggle("is-active", b.getAttribute("data-hx-pane") === current); });
      var t = state.stageTopic;
      if (current === "source") body.innerHTML = renderSourcePane(t);
      else if (current === "gene") body.innerHTML = renderGenePane();
      else body.innerHTML = renderMediaPane();
    }
    pane.querySelector(".hx-analysis-tabs").addEventListener("click", function (ev) {
      var b = ev.target.closest ? ev.target.closest("[data-hx-pane]") : null;
      if (!b) return;
      current = b.getAttribute("data-hx-pane");
      draw();
    });
    state._drawStage = draw;
    draw();
  }

  function refreshStage(ctx) {
    if (!state.stagePane) return;
    state.lastCtx = ctx || state.lastCtx;
    state.stageTopic = pickTopic(state.lastCtx);
    if (typeof state._drawStage === "function") state._drawStage();
    refreshDetail(ctx);
  }

  /* ------------------------------ 生命周期 ------------------------------ */
  function mountAll() {
    if (!state.mounted) state.mounted = true;
    remountPanel();
  }
  function cleanup() {
    if (!state.mounted) return;
    state.mounted = false;
    unmountPanel();
    /* 只移除自己创建的根节点，不清空整个插槽。 */
    if (state.bodyRoot && state.bodyRoot.parentNode) {
      state.bodyRoot.parentNode.removeChild(state.bodyRoot);
    }
    state.bodyRoot = null;
  }

  function register() {
    if (!WIN.HX) return;

    if (typeof WIN.HX.registerRailCtx === "function") {
      WIN.HX.registerRailCtx("collect", function (slot, ctx) {
        buildRail(slot);
        renderRail(ctx);
      });
    }

    if (typeof WIN.HX.registerThread === "function") {
      WIN.HX.registerThread("collect", {
        head: function (el, ctx) { buildThreadHead(el, ctx); },
        body: function (el, ctx) { buildThreadBody(el, ctx); },
        refresh: function (ctx) {
          renderRail(ctx);
          renderThreadHead(ctx);
          refreshStage(ctx);
        }
      });
    }

    if (typeof WIN.HX.registerStageTab === "function") {
      /* 采集工作区默认页签「详情」：选中条目后强制落此页签；页签记忆仍按工作区分键，
         由 stage 模块读写 yimu.hx.stageTab.collect。 */
      try {
        var MEM_KEY = "yimu.hx.stageTab.collect";
        var mem = WIN.localStorage.getItem(MEM_KEY);
        if (["detail", "analysis"].indexOf(mem) < 0) WIN.localStorage.setItem(MEM_KEY, "detail");
      } catch (e) { /* 隐私模式忽略 */ }

      WIN.HX.registerStageTab("collect", {
        key: "detail",
        title: "详情",
        count: function (ctx) { return topicsOf(ctx || {}).length; },
        mount: function (pane, ctx) { buildDetail(pane); refreshDetail(ctx); },
        refresh: function (pane, ctx) { state.detailPane = pane; if (!state.detailBody) buildDetail(pane); refreshDetail(ctx); }
      });
      WIN.HX.registerStageTab("collect", {
        key: "analysis",
        title: "采集分析",
        count: function (ctx) { return topicsOf(ctx || {}).length; },
        mount: function (pane, ctx) { buildStage(pane); refreshStage(ctx); },
        refresh: function (pane, ctx) { state.stagePane = pane; refreshStage(ctx); }
      });
    }

    if (typeof WIN.HX.on === "function") {
      WIN.HX.on("workspace", function (ctx) {
        var ws = ctx && ctx.state && ctx.state.workspace;
        if (ws === "collect") { mountAll(ctx); } else { cleanup(); }
      });
      WIN.HX.on("state", function (ctx) {
        if (ctx && ctx.state && ctx.state.workspace !== "collect") return;
        remountPanel();
        state.activeSp = readActiveSp();
        renderRail(ctx);
        renderThreadHead(ctx);
        refreshStage(ctx);
      });
      WIN.HX.on("drafts", function (ctx) {
        if (ctx && ctx.state && ctx.state.workspace !== "collect") return;
        remountPanel();
        refreshStage(ctx);
      });
    }

    /* 真实面板内二级页签点击后（既有 onclick 已切换视图），回读选中态同步中栏。 */
    DOC.addEventListener("click", function (ev) {
      var tab = ev.target && ev.target.closest ? ev.target.closest("#p-inspire .sub-tab") : null;
      if (!tab) return;
      tryFn(function () { syncActiveSp(); });
    });
  }

  /* core 在 DOMContentLoaded 才 boot；注册本身提前完成。HX 若稍后就绪，短轮询兜底。 */
  if (WIN.HX) {
    register();
  } else {
    var tries = 0;
    var timer = setInterval(function () {
      tries += 1;
      if (WIN.HX) { clearInterval(timer); register(); }
      else if (tries > 40) { clearInterval(timer); }
    }, 50);
  }
})();

/* SPDX-License-Identifier: BUSL-1.1 */
/* ==========================================================================
   V15.11.0 → V15.12.0 核心升级工作台插件：
   1. 爆款基因 × 可进化 Skill 工坊（官方底座 / 精选配方包 / 受保护 .yimu-skill / 基因萃取 / 赛马 / 进化回滚）
   2. 一鱼多吃 × 11 平台分发矩阵（6 图文端 + 5 视频端 + 浏览器同步助手包 + 一键图文转短视频 + 团队审校 + 售后诊断包）
   纯 ES5 + IIFE，无构建步骤，依赖 HX.registerStageTab（Harness 单一外壳）。
   ========================================================================== */
(function () {
  'use strict';

  var DOC = document;
  var WIN = window;
  if (!DOC.body || DOC.body.getAttribute('data-shell') !== 'harness') return;

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  function toast(msg) {
    if (WIN.HX && typeof WIN.HX.toast === 'function') {
      try { WIN.HX.toast(msg); return; } catch (e) {}
    }
    if (typeof WIN.toast === 'function') {
      try { WIN.toast(msg); return; } catch (e) {}
    }
  }

  function apiJson(path, opts) {
    var o = opts || {};
    var headers = o.headers || {};
    if (o.body && !headers['Content-Type']) headers['Content-Type'] = 'application/json';
    return fetch(path, {
      method: o.method || 'GET',
      credentials: 'same-origin',
      headers: headers,
      body: o.body
    }).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (data) {
        if (!r.ok) {
          var err = new Error((data && (data.detail || data.message)) || ('HTTP ' + r.status));
          throw err;
        }
        return data;
      });
    });
  }

  function ensureStyles() {
    if (DOC.getElementById('ym-skill-studio-css')) return;
    var st = DOC.createElement('style');
    st.id = 'ym-skill-studio-css';
    st.textContent =
      '.ym-box{padding:12px;display:flex;flex-direction:column;gap:12px;font-size:13px;color:var(--hx-ink-1,#1f2329);}' +
      '.ym-card{border:1px solid var(--hx-line,rgba(0,0,0,.08));border-radius:10px;padding:12px;background:var(--hx-surface,#fff);display:flex;flex-direction:column;gap:8px;}' +
      '.ym-head{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;}' +
      '.ym-title{font-weight:700;font-size:13.5px;display:flex;align-items:center;gap:6px;}' +
      '.ym-sub{font-size:12px;color:var(--hx-ink-3,#8a9099);}' +
      '.ym-row{display:flex;align-items:center;gap:8px;flex-wrap:wrap;}' +
      '.ym-btn{padding:5px 10px;border-radius:7px;border:1px solid var(--hx-line,rgba(0,0,0,.12));background:var(--hx-surface-2,#f7f8fa);cursor:pointer;font-size:12px;white-space:nowrap;text-decoration:none;color:inherit;}' +
      '.ym-btn.primary{background:var(--hx-accent,#e15b29);color:#fff;border-color:transparent;}' +
      '.ym-input,.ym-textarea,.ym-select{width:100%;box-sizing:border-box;border:1px solid var(--hx-line,rgba(0,0,0,.14));border-radius:7px;padding:6px 8px;font-size:12.5px;background:var(--hx-surface,#fff);color:inherit;}' +
      '.ym-textarea{min-height:74px;resize:vertical;}' +
      '.ym-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:8px;}' +
      '.ym-skill-item{border:1px solid var(--hx-line,rgba(0,0,0,.08));border-radius:8px;padding:9px;display:flex;flex-direction:column;gap:5px;background:var(--hx-surface-2,#fafbfc);}' +
      '.ym-tag{display:inline-block;padding:1px 6px;border-radius:99px;font-size:11px;background:rgba(225,91,41,.1);color:var(--hx-accent,#e15b29);}' +
      '.ym-tag.ok{background:rgba(34,197,94,.12);color:#15803d;}' +
      '.ym-tag.muted{background:rgba(100,116,139,.12);color:#475569;}' +
      '.ym-pre{white-space:pre-wrap;word-break:break-word;background:var(--hx-surface-2,#f6f7f9);padding:8px;border-radius:6px;font-size:12px;max-height:180px;overflow:auto;}';
    DOC.head.appendChild(st);
  }

  /* ------------------------------------------------------------------ */
  /* Tab 1: Skill 技能工坊（含精选集市 + 受保护配方）                     */
  /* ------------------------------------------------------------------ */
  var skillState = { filterLayer: 'all', filterPlat: '', keyword: '', items: [], packs: [], habit: null, versions: [] };

  function renderSkillHub(pane) {
    ensureStyles();
    pane.innerHTML =
      '<div class="ym-box">' +
      '  <div class="ym-card">' +
      '    <div class="ym-head">' +
      '      <span class="ym-title">🧠 爆款基因 × 可进化 Skill 平台</span>' +
      '      <div class="ym-row">' +
      '        <button type="button" class="ym-btn" data-act="refresh-skills">刷新库</button>' +
      '        <label class="ym-btn primary" style="cursor:pointer;">导入 Skill (.md/.json/.zip/.yimu-skill)<input type="file" accept=".md,.txt,.json,.zip,.yimu-skill" style="display:none;" data-act="import-file" /></label>' +
      '      </div>' +
      '    </div>' +
      '    <div class="ym-sub">三层资产隔离：官方只读爆款底座 · 工作区配方 · 创作者私有进化 Skill · 受保护 .yimu-skill 商业封装。</div>' +
      '    <div class="ym-row">' +
      '      <select class="ym-select" style="width:auto;" data-act="filter-layer">' +
      '        <option value="all">全部来源层</option><option value="user">个人私有</option><option value="workspace">工作区</option><option value="official">官方底座</option>' +
      '      </select>' +
      '      <select class="ym-select" style="width:auto;" data-act="filter-plat">' +
      '        <option value="">全部适配平台</option><option value="wechat_mp">公众号</option><option value="xhs">小红书</option><option value="toutiao">头条号</option><option value="twitter">X</option><option value="douyin">抖音</option><option value="youtube">YouTube</option>' +
      '      </select>' +
      '      <input type="text" class="ym-input" style="flex:1;min-width:140px;" placeholder="搜索技能名 / 规则关键词…" data-act="search-skill" value="' + esc(skillState.keyword) + '" />' +
      '    </div>' +
      '    <div data-slot="skill-grid" class="ym-grid"><div class="ym-sub">加载中…</div></div>' +
      '  </div>' +
      '  <div class="ym-card">' +
      '    <div class="ym-head"><span class="ym-title">🛍️ 精选场景 Skill 配方集市（一键装配到工作区）</span></div>' +
      '    <div data-slot="market-grid" class="ym-grid"><div class="ym-sub">加载配方包中…</div></div>' +
      '  </div>' +
      '  <div class="ym-card">' +
      '    <div class="ym-head"><span class="ym-title">🧬 一键爆款基因萃取（输入范文提炼专属 Skill）</span></div>' +
      '    <input type="text" class="ym-input" placeholder="新技能名称，例如：我的36氪拆解体 / 小红书种草口吻" data-slot="gene-name" />' +
      '    <textarea class="ym-textarea" placeholder="贴入 1~3 篇爆款范文全文或核心段落（≥30字），自动萃取钩子、结构与节奏军规…" data-slot="gene-samples"></textarea>' +
      '    <div class="ym-row"><button type="button" class="ym-btn primary" data-act="extract-gene">提炼并写入我的 Skill 库</button></div>' +
      '  </div>' +
      '  <div class="ym-card">' +
      '    <div class="ym-head"><span class="ym-title">🐎 双 Skill 赛马对比 & 自主进化历史</span>' +
      '      <button type="button" class="ym-btn" data-act="evolve-habit">立即总结定稿+改稿进化</button>' +
      '    </div>' +
      '    <div class="ym-row">' +
      '      <input type="text" class="ym-input" style="flex:2;" placeholder="输入测试选题进行双 Skill 钩子赛马…" data-slot="race-topic" />' +
      '      <input type="text" class="ym-input" style="flex:1;" value="viral-formulas" data-slot="race-a" />' +
      '      <input type="text" class="ym-input" style="flex:1;" value="user-evolving-habit" data-slot="race-b" />' +
      '      <button type="button" class="ym-btn primary" data-act="run-race">开始赛马</button>' +
      '    </div>' +
      '    <div data-slot="race-out"></div>' +
      '    <div data-slot="habit-box" class="ym-sub">读取进化状态中…</div>' +
      '  </div>' +
      '</div>';

    bindSkillEvents(pane);
    loadSkillData(pane);
  }

  function paintSkillGrid(pane) {
    var grid = pane.querySelector('[data-slot="skill-grid"]');
    if (!grid) return;
    var q = skillState.keyword.toLowerCase();
    var list = skillState.items.filter(function (it) {
      if (skillState.filterLayer !== 'all' && it.layer !== skillState.filterLayer) return false;
      if (q && (it.name + ' ' + it.description + ' ' + it.category).toLowerCase().indexOf(q) === -1) return false;
      return true;
    });
    if (!list.length) {
      grid.innerHTML = '<div class="ym-sub">当前筛选条件下暂无 Skill，可点击上方导入或萃取爆款基因。</div>';
      return;
    }
    grid.innerHTML = list.slice(0, 24).map(function (it) {
      var layerText = it.protected ? '🔒 受保护' : (it.layer === 'user' ? '个人私有' : (it.layer === 'workspace' ? '工作区' : '官方只读'));
      var cls = it.layer === 'user' ? 'ym-tag ok' : (it.layer === 'workspace' ? 'ym-tag' : 'ym-tag muted');
      var st = it.stats || {};
      var statLine = st.uses ? (' · 用' + st.uses + '次/胜率' + Math.round((st.win_rate || 0) * 100) + '%') : '';
      var delBtn = it.readonly ? '' : '<button type="button" class="ym-btn" data-del-skill="' + esc(it.id) + '">删除</button>';
      return (
        '<div class="ym-skill-item">' +
        '  <div class="ym-head"><strong>' + esc(it.icon || '⚡') + ' ' + esc(it.name) + '</strong><span class="' + cls + '">' + layerText + '</span></div>' +
        '  <div class="ym-sub">' + esc((it.description || it.category || '').slice(0, 72)) + esc(statLine) + '</div>' +
        '  <div class="ym-row">' +
        '    <button type="button" class="ym-btn" data-exp-skill="' + esc(it.id) + '">导出</button>' +
        '    <button type="button" class="ym-btn" data-seal-skill="' + esc(it.id) + '">加密包</button>' + delBtn +
        '  </div>' +
        '</div>'
      );
    }).join('');
  }

  function paintMarketGrid(pane) {
    var mg = pane.querySelector('[data-slot="market-grid"]');
    if (!mg) return;
    if (!skillState.packs.length) {
      mg.innerHTML = '<div class="ym-sub">暂无可用精选配方包</div>';
      return;
    }
    mg.innerHTML = skillState.packs.map(function (p) {
      return (
        '<div class="ym-skill-item">' +
        '  <div class="ym-head"><strong>' + esc(p.name) + '</strong><span class="ym-tag">' + esc(p.badge || '精选') + '</span></div>' +
        '  <div class="ym-sub">' + esc(p.description) + '</div>' +
        '  <div class="ym-row"><button type="button" class="ym-btn primary" data-install-pack="' + esc(p.id) + '">一键装配 (' + esc((p.skill_ids || []).length) + '个)</button></div>' +
        '</div>'
      );
    }).join('');
  }

  function paintHabitBox(pane) {
    var box = pane.querySelector('[data-slot="habit-box"]');
    if (!box || !skillState.habit) return;
    var h = skillState.habit;
    var vers = skillState.versions || [];
    var verHtml = vers.slice(0, 3).map(function (v) {
      return '<button type="button" class="ym-btn" data-rollback="' + esc(v.version) + '">回滚 v' + esc(v.version) + '</button>';
    }).join(' ');
    box.innerHTML =
      '<div><b>当前习惯版本：</b>v' + esc(h.current_version || 0) + '（' + esc(h.rules_count || 0) + ' 条规则 · ' + esc(h.last_updated || '-') + '）</div>' +
      (verHtml ? '<div class="ym-row" style="margin-top:6px;">' + verHtml + '</div>' : '');
  }

  function loadSkillData(pane) {
    var plat = skillState.filterPlat ? '&platform=' + encodeURIComponent(skillState.filterPlat) : '';
    apiJson('/api/skills/catalog?_' + Date.now() + plat).then(function (res) {
      skillState.items = (res && res.skills) || [];
      paintSkillGrid(pane);
    }).catch(function () {});
    apiJson('/api/skills/marketplace').then(function (res) {
      skillState.packs = (res && res.packs) || [];
      paintMarketGrid(pane);
    }).catch(function () {});
    apiJson('/api/habit/status').then(function (h) {
      skillState.habit = h;
      return apiJson('/api/habit/versions');
    }).then(function (v) {
      skillState.versions = (v && v.versions) || [];
      paintHabitBox(pane);
    }).catch(function () {});
  }

  function bindSkillEvents(pane) {
    pane.addEventListener('click', function (ev) {
      var btn = ev.target.closest('button');
      if (!btn) return;
      var act = btn.getAttribute('data-act');
      if (act === 'refresh-skills') {
        loadSkillData(pane);
        toast('Skill 库已刷新');
      } else if (act === 'extract-gene') {
        var name = (pane.querySelector('[data-slot="gene-name"]').value || '').trim();
        var text = (pane.querySelector('[data-slot="gene-samples"]').value || '').trim();
        apiJson('/api/skills/extract_gene', { method: 'POST', body: JSON.stringify({ name: name, text: text }) })
          .then(function (r) { toast('已提炼入库：' + ((r.skill && r.skill.name) || '新Skill')); loadSkillData(pane); })
          .catch(function (e) { toast('萃取失败：' + e.message); });
      } else if (act === 'run-race') {
        var topic = (pane.querySelector('[data-slot="race-topic"]').value || '').trim();
        var sa = (pane.querySelector('[data-slot="race-a"]').value || '').trim();
        var sb = (pane.querySelector('[data-slot="race-b"]').value || '').trim();
        apiJson('/api/skills/race', { method: 'POST', body: JSON.stringify({ topic: topic, skill_a: sa, skill_b: sb }) })
          .then(function (r) {
            var out = pane.querySelector('[data-slot="race-out"]');
            out.innerHTML = (r.candidates || []).map(function (c) {
              return '<div class="ym-pre"><b>[' + esc(c.slot) + '] ' + esc(c.skill_name) + '（预估分 ' + esc(c.estimated_score) + '）</b>\n标题：' + esc(c.title) + '\n钩子：' + esc(c.hook) + '</div>';
            }).join('');
          }).catch(function (e) { toast('赛马失败：' + e.message); });
      } else if (act === 'evolve-habit') {
        apiJson('/api/habit/evolve', { method: 'POST', body: JSON.stringify({ limit: 5 }) })
          .then(function (r) { toast(r.message || '进化完成'); loadSkillData(pane); })
          .catch(function (e) { toast('进化失败：' + e.message); });
      } else if (btn.hasAttribute('data-install-pack')) {
        var pid = btn.getAttribute('data-install-pack');
        apiJson('/api/skills/marketplace/install', { method: 'POST', body: JSON.stringify({ pack_id: pid }) })
          .then(function (r) { toast('已装配「' + r.pack_name + '」'); loadSkillData(pane); })
          .catch(function (e) { toast(e.message); });
      } else if (btn.hasAttribute('data-exp-skill') || btn.hasAttribute('data-seal-skill')) {
        var isSeal = btn.hasAttribute('data-seal-skill');
        var sid = btn.getAttribute(isSeal ? 'data-seal-skill' : 'data-exp-skill');
        var fmt = isSeal ? 'yimu-skill' : 'md';
        apiJson('/api/skills/export/' + encodeURIComponent(sid) + '?fmt=' + fmt).then(function (r) {
          if (WIN.navigator && WIN.navigator.clipboard) WIN.navigator.clipboard.writeText(r.content || '');
          toast('已复制技能 ' + (r.filename || sid) + ' 内容到剪贴板');
        }).catch(function (e) { toast('导出失败：' + e.message); });
      } else if (btn.hasAttribute('data-del-skill')) {
        var dsid = btn.getAttribute('data-del-skill');
        apiJson('/api/skills/delete', { method: 'POST', body: JSON.stringify({ name: dsid }) })
          .then(function () { toast('已删除私有技能 ' + dsid); loadSkillData(pane); })
          .catch(function (e) { toast(e.message); });
      } else if (btn.hasAttribute('data-rollback')) {
        var ver = Number(btn.getAttribute('data-rollback'));
        apiJson('/api/habit/rollback', { method: 'POST', body: JSON.stringify({ version: ver }) })
          .then(function (r) { toast(r.message || '已回滚'); loadSkillData(pane); })
          .catch(function (e) { toast(e.message); });
      }
    });

    pane.addEventListener('change', function (ev) {
      var el = ev.target;
      var act = el.getAttribute('data-act');
      if (act === 'filter-layer') { skillState.filterLayer = el.value; paintSkillGrid(pane); }
      else if (act === 'filter-plat') { skillState.filterPlat = el.value; loadSkillData(pane); }
      else if (act === 'import-file' && el.files && el.files[0]) {
        var f = el.files[0];
        var reader = new FileReader();
        reader.onload = function () {
          var dataUrl = String(reader.result || '');
          var b64 = dataUrl.indexOf(',') >= 0 ? dataUrl.split(',')[1] : '';
          apiJson('/api/skills/import', { method: 'POST', body: JSON.stringify({ filename: f.name, content_base64: b64 }) })
            .then(function (r) { toast('成功导入 ' + (r.count || 1) + ' 个 Skill'); loadSkillData(pane); })
            .catch(function (e) { toast('导入失败：' + e.message); });
        };
        reader.readAsDataURL(f);
      }
    });

    pane.addEventListener('input', function (ev) {
      if (ev.target.getAttribute('data-act') === 'search-skill') {
        skillState.keyword = ev.target.value || '';
        paintSkillGrid(pane);
      }
    });
  }

  /* ------------------------------------------------------------------ */
  /* Tab 2: 11 平台分发、图文转短视频、扩展下载与团队审校               */
  /* ------------------------------------------------------------------ */
  function renderDistMatrix(pane, ctx) {
    ensureStyles();
    var did = (ctx && ctx.state && ctx.state.draftId) || '';
    var headerTools =
      '<div class="ym-card">' +
      '  <div class="ym-head">' +
      '    <span class="ym-title">🧩 浏览器同步助手 & 售后排障工具</span>' +
      '    <div class="ym-row">' +
      '      <a class="ym-btn primary" href="/api/system/sync_helper" download="yimu-sync-helper-mv3.zip">下载 11 平台浏览器同步扩展</a>' +
      '      <button type="button" class="ym-btn" data-act="copy-diag">复制售后脱敏诊断包</button>' +
      '    </div>' +
      '  </div>' +
      '  <div class="ym-sub">无需托管平台密码，Chrome/Edge 安装同步助手扩展即可直填各创作后台草稿箱；遇故障一键复制脱敏诊断包。</div>' +
      '  <div data-slot="diag-out"></div>' +
      '</div>';

    if (!did) {
      pane.innerHTML = '<div class="ym-box">' + headerTools + '<div class="ym-card"><div class="ym-title">🚀 一鱼多吃 × 11 平台分发矩阵</div><div class="ym-sub">请先在左侧选择或生成一篇图文草稿，即可一键派生公众号/头条/小红书/知乎/微博/X 同步包、转为抖音/快手/视频号/TikTok/YouTube 短视频，或提交团队审校。</div></div></div>';
      bindDiagOnly(pane);
      return;
    }

    pane.innerHTML =
      '<div class="ym-box">' +
      headerTools +
      '  <div class="ym-card">' +
      '    <div class="ym-head">' +
      '      <span class="ym-title">🎬 同源图文一键转短视频（抖音/快手/视频号/TikTok/YouTube）</span>' +
      '      <span class="ym-sub">零额外生图，直接复用本篇图文配图与卡片</span>' +
      '    </div>' +
      '    <div class="ym-row">' +
      '      <select class="ym-select" style="width:auto;" data-slot="v-plat">' +
      '        <option value="douyin">抖音（9:16 中文）</option><option value="kuaishou">快手（9:16 中文）</option><option value="channels">微信视频号（9:16 中文）</option><option value="tiktok">TikTok（9:16 英文出海）</option><option value="youtube">YouTube（16:9 横屏英文）</option>' +
      '      </select>' +
      '      <button type="button" class="ym-btn" data-act="plan-video">预览口播脚本</button>' +
      '      <button type="button" class="ym-btn primary" data-act="render-video">合成短视频 MP4</button>' +
      '    </div>' +
      '    <div data-slot="video-out"></div>' +
      '  </div>' +
      '  <div class="ym-card">' +
      '    <div class="ym-head"><span class="ym-title">📡 11 平台全链路分发矩阵</span><button type="button" class="ym-btn" data-act="reload-dist">刷新状态</button></div>' +
      '    <div data-slot="dist-grid" class="ym-grid"><div class="ym-sub">加载中…</div></div>' +
      '    <div data-slot="bundle-out"></div>' +
      '  </div>' +
      '  <div class="ym-card">' +
      '    <div class="ym-head"><span class="ym-title">👥 团队审校工作流与成员协同</span></div>' +
      '    <div class="ym-row">' +
      '      <input type="text" class="ym-input" style="flex:1;" placeholder="审校说明或批注…" data-slot="rev-note" />' +
      '      <button type="button" class="ym-btn" data-act="rev-submit">提交主编审校</button>' +
      '      <button type="button" class="ym-btn primary" data-act="rev-approve">批准通过</button>' +
      '    </div>' +
      '    <div data-slot="rev-out" class="ym-sub"></div>' +
      '  </div>' +
      '</div>';

    function loadDist() {
      apiJson('/api/drafts/' + encodeURIComponent(did) + '/distribution').then(function (d) {
        var grid = pane.querySelector('[data-slot="dist-grid"]');
        if (!grid) return;
        grid.innerHTML = (d.platforms || []).map(function (p) {
          var badgeCls = p.status === 'published' || p.status === 'ready' ? 'ym-tag ok' : 'ym-tag muted';
          return (
            '<div class="ym-skill-item">' +
            '  <div class="ym-head"><strong>' + esc(p.name) + '</strong><span class="' + badgeCls + '">' + esc(p.status) + '</span></div>' +
            '  <div class="ym-sub">' + (p.modality === 'text_graphic' ? '图文矩阵' : '图文转视频') + ' · 比例 ' + esc(p.aspect) + (p.views ? (' · 播/阅 ' + esc(p.views)) : '') + '</div>' +
            '  <div class="ym-row">' +
            '    <button type="button" class="ym-btn" data-sync-plat="' + esc(p.id) + '">提取同步包</button>' +
            '    <button type="button" class="ym-btn" data-mark-win="' + esc(p.id) + '">记为已发布</button>' +
            '  </div>' +
            '</div>'
          );
        }).join('');
      }).catch(function () {});
    }

    pane.onclick = function (ev) {
      var btn = ev.target.closest('button');
      if (!btn) return;
      var act = btn.getAttribute('data-act');
      var platSel = pane.querySelector('[data-slot="v-plat"]');
      var vp = platSel ? platSel.value : 'douyin';
      if (act === 'copy-diag') {
        handleDiagCopy(pane);
      } else if (act === 'reload-dist') {
        loadDist();
      } else if (act === 'plan-video' || act === 'render-video') {
        var planOnly = (act === 'plan-video');
        toast(planOnly ? '正在生成口播方案…' : '正在复用草稿配图合成短视频…');
        apiJson('/api/drafts/' + encodeURIComponent(did) + '/article_to_video', {
          method: 'POST',
          body: JSON.stringify({ platform: vp, plan_only: planOnly, seconds: 15 })
        }).then(function (r) {
          var out = pane.querySelector('[data-slot="video-out"]');
          out.innerHTML = '<div class="ym-pre"><b>[' + esc(r.platform_name) + ' · ' + esc(r.aspect) + '] 复用图片 ' + esc(r.visual_count) + ' 张</b>\n口播脚本：\n' + esc(r.script) + (r.mp4 ? ('\n成片路径：' + esc(r.mp4) + '（' + esc(r.duration_s) + 's）') : '') + '</div>';
          loadDist();
        }).catch(function (e) { toast('转换失败：' + e.message); });
      } else if (act === 'rev-submit') {
        var note = (pane.querySelector('[data-slot="rev-note"]').value || '').trim();
        apiJson('/api/drafts/' + encodeURIComponent(did) + '/review/submit', {
          method: 'POST',
          body: JSON.stringify({ note: note })
        }).then(function (r) {
          pane.querySelector('[data-slot="rev-out"]').textContent = '审校状态：' + (r.review && r.review.status);
          toast('已提交至团队审校队列');
        }).catch(function (e) { toast(e.message); });
      } else if (act === 'rev-approve') {
        var comment = (pane.querySelector('[data-slot="rev-note"]').value || '').trim();
        apiJson('/api/drafts/' + encodeURIComponent(did) + '/review/decision', {
          method: 'POST',
          body: JSON.stringify({ decision: 'approved', comment: comment })
        }).then(function (r) {
          pane.querySelector('[data-slot="rev-out"]').textContent = '审校状态：' + (r.review && r.review.status);
          toast('审校已通过');
        }).catch(function (e) { toast(e.message); });
      } else if (btn.hasAttribute('data-sync-plat')) {
        var sp = btn.getAttribute('data-sync-plat');
        apiJson('/api/drafts/' + encodeURIComponent(did) + '/distribution/sync', {
          method: 'POST',
          body: JSON.stringify({ platform: sp })
        }).then(function (r) {
          var bo = pane.querySelector('[data-slot="bundle-out"]');
          bo.innerHTML = '<div class="ym-pre"><b>[' + esc(r.name) + '] 同步文案包</b>\n标题：' + esc(r.title) + '\n正文预览：\n' + esc((r.plain_text || '').slice(0, 600)) + '</div>';
          if (WIN.navigator && WIN.navigator.clipboard) WIN.navigator.clipboard.writeText((r.title || '') + '\n\n' + (r.plain_text || ''));
          toast('已提取并复制 ' + (r.name || sp) + ' 同步正文');
        }).catch(function (e) { toast(e.message); });
      } else if (btn.hasAttribute('data-mark-win')) {
        var wp = btn.getAttribute('data-mark-win');
        apiJson('/api/drafts/' + encodeURIComponent(did) + '/distribution/outcome', {
          method: 'POST',
          body: JSON.stringify({ platform: wp, status: 'published', views: 1000, likes: 50, skill_ids: ['viral-formulas', 'user-evolving-habit'] })
        }).then(function () { toast('已标记发布并回哺 Skill 战绩统计'); loadDist(); })
          .catch(function (e) { toast(e.message); });
      }
    };

    loadDist();
  }

  function handleDiagCopy(pane) {
    apiJson('/api/ops/diagnostic_bundle').then(function (res) {
      var txt = JSON.stringify(res, null, 2);
      var out = pane.querySelector('[data-slot="diag-out"]');
      if (out) out.innerHTML = '<div class="ym-pre">' + esc(txt.slice(0, 800)) + '</div>';
      if (WIN.navigator && WIN.navigator.clipboard) WIN.navigator.clipboard.writeText(txt);
      toast('已生成并复制脱敏诊断包');
    }).catch(function (e) { toast('获取失败：' + e.message); });
  }

  function bindDiagOnly(pane) {
    pane.onclick = function (ev) {
      var btn = ev.target.closest('button');
      if (btn && btn.getAttribute('data-act') === 'copy-diag') handleDiagCopy(pane);
    };
  }

  function registerAll() {
    if (!WIN.HX || typeof WIN.HX.registerStageTab !== 'function') return;
    WIN.HX.registerStageTab({
      id: 'skill_hub',
      label: 'Skill 工坊',
      workspaces: ['tasks', 'content', 'collect'],
      mount: renderSkillHub,
      refresh: renderSkillHub
    });
    WIN.HX.registerStageTab({
      id: 'dist_matrix',
      label: '分发与转视频',
      workspaces: ['tasks', 'content'],
      mount: renderDistMatrix,
      refresh: renderDistMatrix
    });
  }

  if (DOC.readyState === 'loading') DOC.addEventListener('DOMContentLoaded', registerAll);
  else registerAll();
})();

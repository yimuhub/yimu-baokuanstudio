# R5 五项返修 · 独立复验报告

- 生成时间：2026-11-25 17:48:55　基础地址：http://127.0.0.1:8790　外壳版本：15.9.13（版本未升级）
- 复验方式：headless Chromium（DPR=1，CDP/视口强制尺寸），真实鼠标点击；未改功能代码，未重启服务。
- 取证时源文件时间戳：

  - `harness-stage.css` — 2026-11-25 17:03:08
  - `index.html` — 2026-11-25 17:01:25
  - `harness-core.js` — 2026-11-25 16:19:50
  - `harness-rail.js` — 2026-11-25 16:14:07
  - `harness-thread.js` — 2026-11-25 17:43:29
  - `harness-collect.js` — 2026-11-25 16:45:40
  - `harness-ui.css` — 2026-11-25 16:14:24
  - `harness-collect.css` — 2026-11-25 16:29:01

## 一、总结论

**PASS（5 项返修功能全部通过；遗留 1 例 minor 布局溢出，不阻塞深度测试）**（5/5 项通过）

| 返修项 | 判定 | 关键证据 |
| --- | --- | --- |
| 1. 预览顶部去彩 / 小清新化 | PASS | r5v-preview-1440-light.png, r5v-preview-1231-dark.png |
| 2. 三风格互切 | PASS | r5v-style-v2.png, r5v-style-classic.png, r5v-style-back-harness.png |
| 3. 双栏收起/展开常驻入口 | PASS | r5v-expand-collect.png, r5v-expand-dashboard.png, r5v-expand-pricing.png, r5v-expand-profile.png, r5v-expand-settings.png, r5v-expand-studio.png |
| 4. 内容页冷启动自动选最新稿 | PASS | r5v-content-cold-v2.png |
| 5. 采集条目默认详情+真实正文 | PASS | r5v-collect-detail.png |

## 二、逐项复测结果

### 1. 预览顶部去彩（1440 浅 / 1231 深）— PASS

- **light_1440**：停靠态 `data-preview-dock=stage`=True；顶部可见节点 13 枚，grayscale 单色化 10 枚；彩色底/描边/文字/渐变/彩色投影问题 **0** 处；头部容器底色 rgb(255, 255, 255)，底部分隔线 rgb(231, 229, 222)（宽 1px）。
  - 正文 iframe 采样 36 个排版元素，正文非全部中性（强调色未被误杀）；pageerror 0。
- **dark_1231**：停靠态 `data-preview-dock=stage`=True；顶部可见节点 13 枚，grayscale 单色化 10 枚；彩色底/描边/文字/渐变/彩色投影问题 **0** 处；头部容器底色 rgb(30, 31, 29)，底部分隔线 rgb(44, 45, 39)（宽 1px）。
  - 正文 iframe 采样 36 个排版元素，正文非全部中性（强调色未被误杀）；pageerror 0。
- 截图：`design/harness-shots/r5v-preview-1440-light.png`、`r5v-preview-1231-dark.png`

### 2. 三风格互切 — PASS

真实点击链路（非调 API）：harness→v2→classic→harness，另补 v2→harness、classic→harness 两跳。

| 跳转 | 外壳落盘 | LS 落盘 | URL 参数 | 无重定向循环 | 隔离 hx=0 |
| --- | --- | --- | --- | --- | --- |
| harness->v2 | PASS | PASS | PASS | PASS | PASS |
| v2->classic | PASS | PASS | PASS | PASS | PASS |
| classic->harness | PASS | PASS | PASS | PASS | PASS |
| v2->harness | PASS | PASS | PASS | PASS | PASS |
| classic->harness | PASS | PASS | PASS | PASS | PASS |
- 截图：`r5v-style-v2.png`、`r5v-style-classic.png`、`r5v-style-back-harness.png`

### 3. 双栏收起 / 展开常驻入口 — PASS

- 覆盖 16 例（8 页 × 1440×900 / 1024×700）；舞台收起后贴边入口 `#hxStageRail` 与顶栏 `#hxTbStage` 均可真实点击展开；左栏 mini 后独立展开按钮 `#hxRailUnfold` 可恢复 full。
- 命中链遮挡检查：无遮挡，命中目标按钮或其子节点。
- 收起态截图：`design/harness-shots/r5v-expand-{dashboard,studio,pricing,profile,collect,settings}.png`

### 4. 内容页冷启动自动选最新草稿 — PASS

- 重测时间：2026-11-25 17:46:32（初版 PASS 判早，已退回原执行者修复 thread.js 后按三项硬指标复测）。
- 独立读 `/api/status` 计算最新稿：`dr-346633505c` 《别用闹钟叫醒自己，用这杯☕》（bodyMdLen=1258）。
- **cold_latest**：编辑器正文 `editorLen=1256`；占位隐藏=PASS；工作台显示=PASS；选中卡片 `.draft-card.on`=1；editorFilled=PASS，placeholderHidden=PASS，cardSelected=PASS，nonBlank=PASS，draftEqualsLatest=PASS
- **remembered**：编辑器正文 `editorLen=298`；占位隐藏=PASS；工作台显示=PASS；选中卡片 `.draft-card.on`=1；editorFilled=PASS，placeholderHidden=PASS，cardSelected=PASS，nonBlank=PASS，staysRemembered=PASS，memoryKept=PASS
- **invalid_fallback**：编辑器正文 `editorLen=1256`；占位隐藏=PASS；工作台显示=PASS；选中卡片 `.draft-card.on`=1；editorFilled=PASS，placeholderHidden=PASS，cardSelected=PASS，nonBlank=PASS，fallsBackToLatest=PASS，memoryCleared=PASS
- 硬指标：① `#wb-editor-input.value.length>0`（最新稿约 1256）；② 占位「请在左侧草稿箱中选择一篇内容」不可见；③ `.draft-card.on` ≥1。
- 截图：`design/harness-shots/r5v-content-cold-v2.png`（冷启动、手动 openDraft 之前，中栏可见正文）

### 5. 采集条目默认详情 + 真实正文 + 接口一致性 — PASS

- 选中条目：`tp-24c2735efe` 《巴基斯坦民众彻夜等候欢呼唱国歌》（来源 douyin，热榜第29位 热度7725375）；默认页签 = **详情**，非资产/空态。
- 详情元信息 6 格；检索参考条目 2 条，快照正文段 0 段。
- 独立重放 `POST /api/search`：返回 2 条，耗时 12674 ms；前端展示 2 条命中真实响应，缺失 0 条。
- 截图：`r5v-collect-detail.png`

## 三、回归门禁

- **harness_ui_verify.py**：hard_fail=0，scan_warns=5；隔离规则抽查 fails=0，模板挂载 fails=0。
- 门禁 JSON：`design/harness-verify-results/verify-20261125-174715.json`
- 扫描告警（WARN，非硬失败）：

  - WARN `harness-rail.js:47` bare_done_text
  - WARN `harness-thread.js:110` bare_done_text
  - WARN `harness-thread.js:1293` bare_done_text
  - WARN `harness-stage.js:525` bare_iframe
  - WARN `harness-collect.js:722` bare_done_text

### pytest 三件

| 用例文件 | 收集 | 通过 | 失败 |
| --- | --- | --- | --- |
| `test_v1100_workbench_shell.py` | 14 | 14 | 0 |
| `test_v1102_rail_prototype_parity.py` | 14 | 14 | 0 |
| `test_v1200_stage_layout.py` | 23 | 23 | 0 |
| **合计** | 51 | 51 | 0 |

## 四、24 组视口矩阵

- 8 页 ×（1440 浅 / 1231 深 / 1024 浅）= 24 例；干净 23 例。
- 横向溢出：['r5v-collect-1231-dark.png']；console pageerror：0；404 静态资源：0。
- 截图：`design/harness-shots/r5v-<page>-<combo>.png`（24 张）

## 五、Classic / V11 隔离

| 态 | hx- 节点数 | 业务面板 | harness 贴边按钮 | harness 左栏展开 | harness 顶栏 | pageerror |
| --- | --- | --- | --- | --- | --- | --- |
| classic | 0 | .side,#p-lite-mode,.lite-col-left | False | False | False | 0 |
| v2 | 0 | .side,#p-lite-mode,.lite-col-left | False | False | False | 0 |
- 全局风格胶囊 `.ym-shell` 为外壳无关入口（ym- 前缀，非 hx-）；harness 态按设计隐藏，v2/classic 紧凑圆形展示，未向经典/V11 注入 Harness 节点。

## 六、跨执行者冲突排查

- **风格持久化双写**（无冲突）：单一真源 window.YIMU_SHELL_STYLE（index.html 引导脚本）+ localStorage 键 yimu.shell.style；harness-core.js shellSet 仅委托该 API，兜底分支不直接写 LS；core 的 LS 映射已移除 style 键，未见第二处持久化写入。
- **stage.css 预览去彩 vs collect.css 详情样式**（无选择器重叠）：stage.css R5 区段作用域 body[data-shell=harness][data-preview-dock=stage] #hxStagePreviewMount #wb-preview-pane；collect.css 详情规则作用域 body[data-shell=harness] .hx-dt-*；二者子树不相交，实测未互相覆盖。
- **stage.css 内重复 .wb-nav-tab 规则块**（可接受（叠加不矛盾））：884 行前序块与 920 行 R5 块同选 .wb-nav-tab；R5 块在文件后位，filter/边框/底色声明为增补，无相互矛盾的取值。
- **采集新增页签对右栏页签条宽度的影响**（轻微关联风险）：collect 工作区在页签条注册「详情/采集分析」两枚页签；窄宽深色下列表现有 #hxStageCollapse 32px 按钮，页签条 #hxStageTabs 未设 overflow-x:auto，是唯一一例横向溢出的促成因素之一（见 failures）。

## 七、遗留风险与失败定位

- **[minor] M-1 · collect/1231-dark** — 选择器 `#hxStageTabs（.hx-stage-tabs-slot）`：scrollWidth=1250 / clientWidth=1231，横向溢出 19px；槽内 5 枚页签 + #hxStageCollapse(32px)，槽位仅 min-width:0 未设 overflow-x:auto。浅色同宽 1231 不溢出；其余 23 例无溢出、无 pageerror、无 404。
  - 建议：为 #hxStageTabs 增加 overflow-x:auto（页签可横向滑动），或收窄页签 padding/字号；不影响五项返修功能判定。

### 其他观察（不阻塞）

- 采集上游 `/api/search` 单次约 12.7s，返回 1–2 条；0 条时界面走诚实空态（提示未检索到可读结果 + 链接提取入口），不造假。
- 自动选稿的失效记忆清理在 300ms / 1200ms 两趟复核落地；若外壳刷新周期回读会话前 LS 快照，失效 id 会在下次冷启动再校验回退，中栏不致空白。
- 项 4 修复后复测：冷启动 / 记忆稿 / 失效回退三场景，中栏工作台均已显示、业务空态占位隐藏，编辑器正文与右栏预览均正常；连续两轮复测结论一致。

## 八、证据索引

- 结构化证据：`artifacts/r5v-preview.json`、`r5v-style.json`、`r5v-dualcol.json`、`r5v-autodraft2.json`（项 4 重测）、`r5v-collect.json`、`r5v-matrix.json`；旧版 `r5v-autodraft.json` 为初版偏早快照，已弃用。
- 本报告汇总：`artifacts/r5-final-verify.json`
- 矩阵脚本：`artifacts/r5v_matrix.py`；双栏：`r5v_dualcol.py`；选稿：`r5v_autodraft.py`；采集：`r5v_collect.py`；预览：`r5v_preview.py`；风格：`r5v_style.py`
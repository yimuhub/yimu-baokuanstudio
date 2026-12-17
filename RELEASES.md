# 🚀 YIMU Studio Releases & Changelog

All notable changes and milestones to **YIMU Studio (一幕·YIMU 爆款工作室)** are documented here.

---

## 📜 Version 15.12.0 · 长汀曲 (Long Sandbar Melody) · Browser Companion, Team Review & Enterprise Delivery · 2026-12-17

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "15.12.0"`, `__codename__ = "长汀曲"`, `__codename_en__ = "Long Sandbar Melody"`)

### 🎯 Milestone Summary

补齐 V15.12 生态扩展与企业商业交付关键短板：11 平台浏览器同步助手扩展、团队/MCN `sub_accounts` 子账号与三态审校流、受保护商业 Skill（`.yimu-skill`）封装与精选配方集市、售后脱敏诊断包及 PostgreSQL + Redis 多 Worker 集群编排。

### ⚡ Highlights

- **🧩 Chrome/Edge 同步助手扩展 (`extensions/yimu-sync-helper/`)**：Manifest V3 扩展及 `/api/system/sync_helper` 一键打包下载，安全打通 11 平台创作者草稿箱；
- **👥 团队子账号与审校工作流 (`core/team.py`)**：补齐成员角色、日额度管理及 `pending_review` / `approved` / `changes_requested` 审批闭环；
- **🔒 受保护 `.yimu-skill` 与精选集市 (`core/skill_hub.py`)**：HMAC-SHA256 签名混淆保护商业 Skill 不泄露源码，内置 4 套精选爆款组合包一键装配；
- **🛡️ 售后脱敏诊断包 & Redis 集群 (`core/diagnostics.py`, `core/dist_state.py`, `deploy/cloud/docker-compose.cluster.yml`)**：自动打码所有密钥的配置/日志/指标诊断导出，并支持 `YIMU_REDIS_URL` 多 Worker 共享滑窗限流。

---

## 📜 Version 15.11.0 · 烟雨录 (Misty Rain Record) · Self-Evolving Skill Hub & Omni-Modal Publishing · 2026-12-16

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "15.11.0"`, `__codename__ = "烟雨录"`, `__codename_en__ = "Misty Rain Record"`)

### 🎯 Milestone Summary

聚焦「**爆款基因 × 可生长 Skill 平台 + 多端图文一稿多发 + 同源图文转短视频一鱼多吃**」核心主航道，全面打通三层 Skill 资产隔离、外部 Skill 导入与爆款基因萃取、改稿差异自进化回滚、11 平台分发矩阵及公众号自动图床上传。

### ⚡ Highlights

- **🧠 三层隔离 Skill 工坊 (`core/skill_hub.py`)**：官方只读底座 + 工作区配方 + 个人私有库隔离；支持 `.md`/`.json`/`.zip` 导入导出、爆款文章基因一键萃取与双 Skill 赛马对比；
- **📈 改稿即进化与版本回滚 (`core/habit_learner.py`)**：编辑正文自动捕捉 AI 初稿到定稿差异，综合战绩反馈实现版本化自进化与一键回滚；
- **📡 11 平台分发矩阵 + 公众号传图闭环 (`core/distribution.py` & `adapters/wechat_mp.py`)**：覆盖公众号/头条/小红书/知乎/微博/X + 抖音/快手/视频号/TikTok/YouTube 全网同步包与战绩反哺，公众号推稿自动上传本地配图至微信 CDN；
- **🎬 同源图文一键转短视频 (`core/article_to_video.py`)**：零额外生图复用草稿配图与卡片，生成适配抖音/快手/视频号/TikTok/YouTube 的 9:16 & 16:9 短视频 MP4（含中英双语脚本与剪映联动）。

---

## 📜 Version 15.10.0 · 春山图 (Spring Mountain Scroll) · Single Harness & Design Tokens · 2026-12-11

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "15.10.0"`, `__codename__ = "春山图"`, `__codename_en__ = "Spring Mountain Scroll"`)
>
> 与云端部署版同版本同代号同步发版（代号序列只消耗一次）。

### 🎯 Milestone Summary

修复全站视觉一致性评审报告的 12 项问题，并渐进式把界面收敛到**单一 harness 外壳**——
今后升级只需维护一套前端，样式令牌、控件规格与外壳形态不再分叉。

### ⚡ Highlights

| # | Change | Detail |
|---|--------|--------|
| 1 | **设计令牌单一真源** | 新增 `tokens.css`：尺寸 / 字号 / 圆角 / 间距四阶；颜色只做别名映射到 `--hx-*` 真源，不新建第三套色板；加载在所有 harness 样式之后作为收口基线层 |
| 2 | **P0 根因修复** | `font: inherit` 的 shorthand 特异性压过 `.btn-sm`，导致按钮字号「碰巧继承到祖先值」——改为只继承字体族与字重，字号显式声明 |
| 3 | **P0 下拉箭头** | `background` 简写会连带重置 `background-image`；改用 `background-color` + `--arrow-svg` 自绘箭头，全站 12/12 下拉都有指示器 |
| 4 | **P0 中文竖排** | 按钮统一 `white-space: nowrap`，折行按钮 30+ → 0 |
| 5 | **单一 harness** | 移除 v2 / classic 的入口与运行时分支；`data-shell` 只写 harness；旧 URL 参数静默改写为规范 URL，旧链接不 404 不闪屏 |
| 6 | **渐进式过渡** | 保留 `YIMU_SHELL_STYLE` 契约与 `LEGACY_PARAMS` 判定表供后续新增外壳；v2/classic CSS 标注「零成本残留」暂留，可随时回滚 |
| 7 | **主操作有锚点** | `.btn.ok` 恢复为 accent 实心；入口类按钮降为次级；`.btn.warn` 改用独立警告色 |
| 8 | **控件组归一** | 顶栏分段 / 搜索 / 页签 / 折叠统一 30px，侧栏菜单 33px，侧栏搜索与顶栏搜索同规格；6 个口播稿文本域统一 120px |
| 9 | **移动端顶栏** | 4 个按钮由 46 / 66 / 66 / 35px 统一为 40px，文字不再竖排 |
| 10 | **工程约束** | 新增 30 项专项测试锁定令牌与单外壳契约；旧断言改为「经典版必须已移除」 |

### 📊 Measured Effect

| 指标 | 整改前 | 整改后 |
|---|---|---|
| 按钮高度 | 19 种 | **1 种（28px）** |
| 按钮圆角 | 8 种 | 6 种 |
| 下拉缺箭头 | 3 个 | **0** |
| 中文竖排按钮 | 30+ | **0** |
| 移动端顶栏高度 | 46 / 66 / 66 / 35px | **40 × 4** |
| 徽标圆角 | 8 档混杂 | 2 档为主 |

### ✅ Verified

`ci.sh` 五步全绿（pytest 1013 项 / 真活探针 / 术语 / 密钥 / ruff）；
Playwright 全回归 8 视图 + 移动端，0 控制台报错；5 类旧 URL 参数静默改写验证通过。

---

## 📜 Version 15.9.16 · 灯山图 (Lantern Hill Scroll) · Auto Update & Brand Dedup · 2026-12-10

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "15.9.16"`, `__codename__ = "灯山图"`, `__codename_en__ = "Lantern Hill Scroll"`)

### 🎯 Milestone Summary

补齐「检测新版本 → 触发升级」的自动链路，并消除 Harness 窄屏下顶栏/左栏重复品牌块。

### ⚡ Highlights

| # | Change | Detail |
|---|--------|--------|
| 1 | **自动版本检测** | 启动 1.8s 自检一次 + 每 30 分钟后台复查；复用既有 updater 引擎与 30s 缓存，不与侧栏徽章重复打 GitHub |
| 2 | **非阻断升级横幅** | 右下角提示版本号/更新说明/稍后提醒/一键升级；同版本忽略后不再打扰（localStorage） |
| 3 | **管理员一键升级** | 复用 `/api/system/upgrade`（git pull / Release 包热更新、SHA256 校验、数据保护）；`can_upgrade` 仅为展示信号，真实鉴权由 `guard_admin` 独立兜底 |
| 4 | **品牌去重** | 移除 Harness 顶栏重复 Logo/名称/徽章，保留含版本号副标题的左栏品牌区，窄屏不再双重显示 |
| 5 | **工程约束** | POST 携带 CSRF、文案走全站 i18n；新增 5 项专项测试锁定权限与只读检测契约 |

### ✅ Verified

`ci.sh` 5/5 全绿（pytest 979 项 / 真活探针 / 术语 / 密钥 / ruff）；Playwright 端到端
验证横幅在宽屏、深色主题、管理员与普通用户分支下均呈现正确。

---

## 📜 Version 15.9.15 · 雁回时 (Wild Geese Return) · Walkthrough Remediation · 2026-11-29

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "15.9.15"`, `__codename__ = "雁回时"`, `__codename_en__ = "Wild Geese Return"`)

### 🎯 Milestone Summary

五维拟人式走查（Agnes 真实端到端）的全部可代码化整改一次落地：生成遮罩可后台化、
发布结果卡、配置完成感、改写移交态、lint 入 CI 门禁；并包含上轮当场修复的
P1 主模型分叉。

### ⚡ Highlights

| # | Change | Detail |
|---|--------|--------|
| 1 | **生成遮罩可后台化** | 「转入后台」+ 右下角浮动条实时回显 + 真实耗时 ⏱ + 完成态行动条（查看成稿/一键配图/去发布）——不再锁死整站 |
| 2 | **发布结果卡** | 原生 alert → 弹窗内平台×状态明细卡；弹窗重置回确认态 |
| 3 | **配置完成感** | llm_ok 后「还没填 Key?」横幅自动消退；模型池拉取实时秒数反馈；编辑区标题跟随新 provider_id |
| 4 | **低额度升级触点** | 余额 ≤20%/≤3000 点：算力胶囊红色警示 + 每会话一次升级 toast |
| 5 | **改写移交态** | 提交即收起选项弹窗 → 后台进度窗（可最小化）；ETA 文案诚实化 |
| 6 | **lint 入 CI 门禁** | ci.sh 第 5 步 ruff 零容忍门禁；自动清账 636 条；fixture 统一 conftest 注册 |
| 7 | **P1 主模型分叉（上轮）** | `resolve_capability_default` 活动通道主模型优先 + 3 项回归锁；`/mobile` 别名；登录身份即时回显 |

### ✅ Verified

全量 pytest 全绿；`ci.sh` 5/5 全绿（新增 lint 门禁）；新交互真实浏览器实测
9/9（横幅消退 / 标题跟随 / 结果卡 / 浮条最小化-实时更新-完成态 / 行动条）。

---

## 📜 Version 15.9.14 · 青崖纪 (Green Cliff Record) · Review Closure & Performance Sweep · 2026-11-29

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "15.9.14"`, `__codename__ = "青崖纪"`, `__codename_en__ = "Green Cliff Record"`)

### 🎯 Milestone Summary

Harness 五项返修正式落地，并对近 7 天全部改动做了一次「需求完整性 / 回归
冲突 / 流程走通 / 性能 / 巨石代码」全维度审查收口：17 项性能问题、6 项功能
缺陷全部修复，静默红灯 4 天的全量门禁恢复全绿。

### ⚡ Highlights

| # | Change | Detail |
|---|--------|--------|
| 1 | **任务终态真源补漏** | harness `taskDot` 漏 `completed`（已完成任务错画「草稿」）、三处正则漏 `cancelled/interrupted`；收敛到 `isTerminalStatus/isSuccessStatus` + 新增 `HX.isActiveTask` |
| 2 | **boot 请求风暴** | CDP 归因：外壳启动并发拉 `/api/status`+`/api/tasks` 24 次；refresh 在途合并 / 资产单轮合并 / 轮询单次安装后 **24 → 10** |
| 3 | **状态载荷瘦身** | `/api/status` 剥离零消费的 `score_detail`，390KB → 338KB/次；`body_md` 等有真实消费者保留 |
| 4 | **低效逻辑清理** | 撤 600ms 双源轮询、拉而不用的 images 请求、镜像 120ms 节流、采集检索按话题缓存（A→B→A 零重放）、预览防陈旧、看门狗隐藏节流 |
| 5 | **诚实占位** | 头像/套餐/进度条/素材余量不再写死假值；采集默认页签统一「详情」；空关键词检索守卫 |
| 6 | **门禁升级** | API 探针计入 hard_fail；`test_no_internal_jargon` 静默红灯 4 天（16 处内部黑话）复原，全量 963 用例恢复全绿 |

### ✅ Verified

全量 **963** 用例通过；`ci.sh` 4/4 全绿（探针 2 PASS / 4 SKIP / 0 FAIL）；
`harness_ui_verify.py` hard_fail=0；真实浏览器三外壳冒烟 18/18（隔离 0 串扰、
pageerror=0、三风格互切闭环、采集默认详情、冷启动自动选稿）。

---

## 📜 Version 15.9.13 · 石泉境 (Stone Spring Realm) · Three-Column Default · 2026-11-24

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "15.9.13"`, `__codename__ = "石泉境"`, `__codename_en__ = "Stone Spring Realm"`)

### 🎯 Milestone Summary

恢复并固定「左栏功能导航 + 中栏恒定对话 + 右栏舞台/资产」的三栏工作台为默认界面。
这套 UI（v11 引入、v12 固定舞台、v15.3 / v15.6 持续迭代）从未被删除；
丢失感来自启动阈值 1280px：窗口窄过一次就整场留在经典版，且不会自动回来。

### ⚡ Highlights

| # | Change | Detail |
|---|--------|--------|
| 1 | **三栏默认** | 宽屏启动即 `data-shell="v2"`；1269px 实测 `210 / 719 / 340`，1129px 宽度校验 `210 / 579 / 340` |
| 2 | **阈值统一 1024** | 首屏判定与两处媒体查询从 `1280 / 1279` 下调到 `1024 / 1023`，与 `workbench-shell.js` 的 `BREAK` 对齐 |
| 3 | **首屏复核** | 启动瞬间若误读窄宽度，`DOMContentLoaded` 复核并回到 v2，不再把一次窄窗误锁成永久经典版 |
| 4 | **例外明确** | `?legacy=1` 仍进经典版；历史经典版记忆自动清除；内容工作台保留全屏编辑形态 |

### ✅ Verified

目标用例 **28 passed**，全量 **963** 用例与 CI 四步全绿；真实浏览器 1269×761：左栏导航、中栏对话、右栏「成稿 / 图片 / 视频 / 数据」资产台三栏同时可见，顶栏无横向溢出。

---

## 📜 Version 15.9.12 · 兰台章 (Orchid Terrace Verse) · Default View Fix · 2026-11-24

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "15.9.12"`, `__codename__ = "兰台章"`, `__codename_en__ = "Orchid Terrace Verse"`)

### 🎯 Milestone Summary

默认视图不再被「上一次访问」带跑：极简聊天模式固定为默认，经典版不再跨会话记忆。

### ⚡ Highlights

| # | Change | Detail |
|---|--------|--------|
| 1 | **默认回到极简聊天** | 新增 `yimu_system_mode_pref`，只有顶部胶囊写入；页面跳转 `persist:false`，不再把 `pro` 写成下次默认。旧键 `yimu_system_mode` 停止参与启动 |
| 2 | **新版外壳默认** | `yimu.shell.mode` 不再跨会话记忆；宽屏默认新版三栏，经典版需 `?legacy=1`；<1280px 仍按宽度回落，避免三栏挤压 |

### ✅ Verified

全量 **963** 用例通过；真实浏览器：启动极简 → 点内容工作台切全能 → 刷新回极简，
控制台 0 JS 错误。

---

## 🎋 Version 15.9.11 · 竹溪曲 (Bamboo Brook Melody) · Efficiency & Single Key Path · 2026-11-24

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "15.9.11"`, `__codename__ = "竹溪曲"`, `__codename_en__ = "Bamboo Brook Melody"`)

### 🎯 Milestone Summary

v15.9.8 操作审查「全部进行修复」的最后两项收口：路由层的无界默认线程池改为受界池；
卡密与邀请码的三处入口合并到同一个创建服务。

### ⚡ Highlights

| # | Change | Detail |
|---|--------|--------|
| 1 | **受界阻塞池** | 新增 `core/blocking.py`（默认 16 线程，`YIMU_BLOCKING_WORKERS` 2~64 可调）；41 处路由 `run_in_executor(None, …)` 改为 `await run_blocking(…)`，生图/改写/TTS 洪峰不再占满默认 32 线程、拖慢其他同步接口 |
| 2 | **卡密/邀请码同源** | `create_invite` 支持显式 `code`；`generate_cdkeys` 逐码委托它落库，保留 `YIMU-TOKEN-`/`YIMU-PRO-`/`YIMU-STUDIO-` 格式；参数校验、撞码检查、审计日志不再有两套 |

### ✅ Verified

全量 **963** 用例通过（新增 4 项 `tests/test_v15911_fixes.py`）；`ci.sh` 4/4 全绿
（探针 2 PASS / 4 SKIP / 0 FAIL）。

---

## 🌊 Version 15.9.10 · 江天阔 (Broad River Sky) · Wave 2 Closure · 2026-11-23

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "15.9.10"`, `__codename__ = "江天阔"`, `__codename_en__ = "Broad River Sky"`)

### 🎯 Milestone Summary

v15.9.8 操作审查「全部进行修复」的收尾版。v15.9.9 已落地 TTS 归一、gzip/渲染缓存、
索引、列表摘要化、任务读路径、模型真源等大项；Wave 2 在「测试顺序污染排查」处中断。
本版把剩余三项做完：配图风格单一真源、单机计费身份幂等、domain 死代码下线。

### ⚡ Highlights

| # | Change | Detail |
|---|--------|--------|
| 1 | **配图风格单一真源** | 三处硬编码下拉（灵感页 / 一句话成爆款 / 编辑器）统一由 `GET /api/drafts/image_styles` 填充；接口失败静默回退静态项 |
| 2 | **单机计费身份幂等** | `core.auth` 的 `u-admin`（`tenant_id='default'`）与 studio 随机租户 id 分叉，导致 `get_default_billing_user()` 重复 INSERT 撞 UNIQUE、`check_and_deduct` 明明有余额却 402；改为全局身份取人 + 冲突回查 + 扣费前归一会员行 |
| 3 | **domain 死代码下线** | 零调用 `ArticleQualityGate`（第三套 80 分门禁）删除；保留契约使用的 `normalize_score_100` 与图片去重函数，`/api/v10/health` 不动 |

### ✅ Verified

全量 **959** 用例通过；`ci.sh` 4/4 全绿（探针 2 PASS / 4 SKIP / 0 FAIL）；
真实浏览器：三处风格下拉均由接口填充（`data-style-source=api`），控制中心用户面板
首次进入即出数据，控制台 0 JS 错误。

---

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "15.9.9"`, `__codename__ = "鹤鸣篇"`, `__codename_en__ = "Crane Call Chapter"`)

### 🎯 Milestone Summary

一轮「机械门禁全绿、真实操作才断」的收口。pytest 954 项、CI 四道门禁全部通过的前提下，
靠真实浏览器走查与真实任务提交抓出两类运行时缺陷：一个是本轮自己引入的 P0 回归
（所有后台任务轮询等不到终态），一个是 Python 升级带来的安全 fail-open（路径包含判定）。
两者都补了回归锁，防止再犯。

### ⚡ Highlights

| # | Change | Detail |
|---|--------|--------|
| 1 | **任务终态断裂（P0）** | `done`/`completed` 两代词汇归一后前端 45 处仍写死 `=== 'done'`，配音/改写/生图/视频/发布/工单全部轮询到 30 分钟超时；收敛为后端 `TASK_TERMINAL_STATUSES` + 前端 `isTerminalStatus()` 唯一真源 |
| 2 | **路径判定 fail-open（P1·安全）** | Python 3.13+ `Path.resolve(strict=False)` 遇符号链接环不再抛错，坏链接被判为合法；补 `_resolves_cleanly()` 存在性走查，判据改为「存在但不可达」 |
| 3 | **静态资源破缓存** | `/static/*` 7 天强缓存 + 裸路径引用 = 发版后「新壳配旧 JS」；`render_dynamic_html()` 统一注入 `?v=<版本>`（幂等） |
| 4 | **免 Key 引擎口径统一** | `flux-schnell` 设置可选、后端恒用，工坊下拉却不列、闸门还判「无可用生图模型」；收敛单常量 + 下拉 + 闸门豁免 + 如实文案 |

### 🔍 为什么这类缺陷逃过了门禁

- **任务终态**：后端测试断言的是归一后的 `completed`，前端测试根本不跑轮询闭环。
  只有真实提交一个任务、看着界面是否动起来才暴露。
- **路径判定**：`test_broken_symlink_fails_closed` 一直存在且在 Python 3.12 下长期是绿的，
  换 3.13+ 立刻红——缺陷不是代码改出来的，是标准库行为变了。

### ✅ Verified

全量 **954** 用例通过；`ci.sh` 4/4 全绿（探针 2 PASS / 4 SKIP / 0 FAIL）；
真实浏览器：全站 7 页 JS 错误 0，真实配音任务端到端第 2 次探测收敛并产出 447KB 音频，
done/completed/failed/cancelled 四种词汇全部命中终态。

---

## 🌲 Version 15.9.8 · 月泉吟 (Moon Spring Chant) · Deep-Review Remediation Wave · 2026-11-20

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "15.9.8"`, `__codename__ = "月泉吟"`, `__codename_en__ = "Moon Spring Chant"`)

### 🎯 Milestone Summary

2026-11-19 全量深度剖析（三线代码走查 + 真实浏览器端到端实测 + GitHub 竞品全景调研）确认问题的集中整改：后端 18 项 / PC 前端 15 项 / 移动端 7 项 / 静态资源 3 项 / 容器化与文档 5 项五线并行落地。P0 资损面（流式计费漏损）、可靠性面（无超时请求、静默吞确认、while(true) 假失败、僵尸子进程）与安全面（升级供应链、SSRF）全部收口；Docker 从"宣称虚假"到真实可用；i18n 内容污染与版本号漂移根除。全量 934 用例 + CI 四道门禁全绿。

### ⚡ Highlights

| # | Change | Detail |
|---|--------|--------|
| 1 | **流式计费封堵** | `chat_stream` 全链路透传 user_id（BYOK 生效），`/api/stream/write` 开流前验余额（不足 402），官方通道流式不再"只记统计不扣费" |
| 2 | **全站请求超时** | `api()` 默认 60s AbortController + 28 处长接口分级配置；"按钮永久生成中只能刷新页面"根除 |
| 3 | **确认框有反馈** | PopupGuard 拦截从静默 `return false` 改 toast 告知（防抖），同步语义零破坏 |
| 4 | **IME 守卫** | PC 15 处 + 移动端全部裸 Enter 提交点统一 `imeSafeEnter`，拼音候选确认不再半截发送 |
| 5 | **升级供应链** | 默认移除第三方镜像（改 `upgrade.mirrors` 显式配置）；ZIP 下载 `.sha256` 强校验，失败不落盘 |
| 6 | **SSRF 防护** | 新增 `core/outbound_guard.py`：scheme 白名单 + 全 A/AAAA 私网/元数据拦截；多用户强制、单机放行环回 |
| 7 | **任务管线** | `spawn_user_task` 受界池 + 每用户并发闸门 + JOBS 过期清理；取消写 `cancelled` 独立状态并联动终止 ffmpeg 子进程；任务接口按用户隔离 |
| 8 | **轮询纪律** | PC 19 处 + 移动 6 处 `while(true)` 收拢 `pollJob/pollJobMini`：抖动容忍、时长上限、可取消、后台节流；"假失败"根除 |
| 9 | **磁盘治理** | `draft_expire_days` 默认 90 + 启动清理 + 体量告警；进度持久化失败不再静默 |
| 10 | **配置自愈** | 坏 YAML 存档 `.corrupt-<ts>` → 回退 `.bak` → 拒绝空配置启动；写前原子备份 |
| 11 | **影音工坊守门** | 无生图/视频模型时流水线按钮禁用 + 「去配置模型」引导条；分镜/TTS 不受影响；i18n 英文模式零残留 |
| 12 | **i18n 修复** | `[data-no-i18n]` 子树跳过（AI 内容 10 处标记）不再污染用户文案；title 版本号保留真源；语言同步事件化 |
| 13 | **Docker 落地** | Dockerfile（CJK 字体防卡片方框）+ compose（命名卷/healthcheck/必填口令）+ `deploy/cloud/` 指南；镜像构建实测通过 |
| 14 | **移动端** | 热榜菜单死链修复；等待文案诚实化（1~3 分钟 + 可离开本页）+ 防重复提交；触控目标 ≥28px |
| 15 | **文档口径** | README/EN/说明书：845 项测试统一口径、版本段 v15.9.x、「95% 匹配度」「即时声音克隆」措辞与实现对齐 |
| 16 | **回归锁** | `tests/test_v1598_backend_fixes.py`（32 项）+ 架构锁/紫色锁同步更新 |

**Full Changelog**: v15.9.7...v15.9.8

---

## 🌲 Version 15.9.7 · 松风令 (Pine Wind Edict) · Capability Defaults Unification · 2026-11-19

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "15.9.7"`, `__codename__ = "松风令"`, `__codename_en__ = "Pine Wind Edict"`)

### 🎯 Milestone Summary

V15.9.2→V15.9.6 五个版本（浏览器启动链路 / 执行位修复 / 设置收口+路径安全 / 任意删+运行时写入隔离 / 三通道分离）的周期性深审整改：四条能力线解析链统一同序，双源冲突逐项修复；预设目录计费可见性；移动端补齐 V15.9.6 同步。全量 912 用例 + CI 四道门禁全绿，浏览器实测走查通过。

### ⚡ Highlights

| # | Change | Detail |
|---|--------|--------|
| 1 | **四链统一排序** | 生图/生视频解析链统一为「单次指定 > 阶段绑定 > 能力线显式默认 > 通道内路由 > 自动」——移动端/旧弹窗残留的 agent_routing 不再压过 PC「设为默认」；ad_video 与 short_drama 排序相反的历史不一致对齐 |
| 2 | **文字线兜底** | `agents.model_for` 不再硬编码 `deepseek-chat`，跟随文字能力线跨通道解析；`llm.chat` 防串台护栏回退文字能力线而非预设 default |
| 3 | **preset_only 可见性** | 自动挑选落到内置预设目录模型（用户只为文字存过 Key）时全链路标注「［预设目录模型］」，私钥计费不再静默 |
| 4 | **移动端补同步** | 跨通道下拉值加 `通道/模型` 前缀（同名模型不再串台）+ 三线归属一行展示 + 文案对齐——此前移动端对 V15.9.6 零改动 |
| 5 | **幽灵供应商防护** | 全部通道删除后网关表单写入明确拒绝，不再落空键条目进池 |
| 6 | **缓存失效** | `_studioProvidersData` 五个变更点统一失效（此前永不失效，能力归属显示陈旧） |
| 7 | **测试守护补口** | 会话期间新建的 `data/config.local.yaml` 结束时删除；出厂样本零写入 |
| 8 | **回归锁** | `tests/test_v1597_capability_priority.py`（10 项）钉死全部修复 |

**Full Changelog**: v15.9.6...v15.9.7

---

## 🛶 Version 15.9.6 · 星槎引 (Star Raft Prelude) · Per-Capability Providers · 2026-11-18

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "15.9.6"`, `__codename__ = "星槎引"`, `__codename_en__ = "Star Raft Prelude"`)

### 🎯 Milestone Summary

一家通道不可能什么都有。你设了 A 家做文字（只有文本模型），又保存了 B 家（有生图/
生视频模型），但设置页的生图下拉里**只有 A 家的文本模型**——因为「系统默认」一直
只在**当前主通道**的模型池里找。本版把默认拆成三条独立的能力线：

**文字归文字，图归图，影归影；主通道只懂文字，也能用别家出图出片。**

### 🔧 What Changed

| 层 | 改动 |
|---|---|
| 配置 | 新增 `gateway.capability_defaults.{text,image,video}`，分别记录通道与模型 |
| 解析 | 「系统默认」先看显式绑定，再在**全部已配置通道**里按「主通道优先」自动挑选 |
| 解析 | 跨通道命中返回 `通道/模型` 前缀，解析器切到对应地址与密钥 |
| 路由 | 自动挑选跳过已删、无 Key 的通道；一家都没有时明确报「未配置」，不拿文本模型顶替 |
| 视频 | 视频切片按每个候选模型各自解析端点，不再用主通道地址发别家模型 |
| 保底 | 删除通道时同步清理指向它的生图/生视频默认，指针自动回到「自动」 |
| 界面 | 通道卡片「设为默认…」可选文字 / 生图 / 生视频 / 全功能，并用标签显示当前承担的能力 |
| 界面 | 生图设置升级为「生图 / 生视频设置」，两个下拉按通道分组、可跨通道任选 |
| 界面 | 影音工坊、短剧、分镜、短视频、首次引导、Agent 路由的下拉统一带通道归属 |
| 界面 | AI 视频配置里的默认视频模型不再只写一个生成时读不到的 JSON 字段 |

### 🧪 Verification

- `tests/test_v1596_capability_defaults.py`：12 项全新回归（跨通道自动/显式、全功能默认、删除清理、坏模型拒绝）
- 真实配置实测：主通道保持 `custom_520`，另存 B 家并设为生图默认 → 状态接口返回
  `provtestb/img-b`；改回「自动」仍自动选中 B 家；删除 B 家后指针自动清空
- 全量 `892 passed`，`ci.sh` 四道门禁全过

---

## 🗺️ Version 15.9.5 · 云程赋 (Cloud Journey Ode) · Every Channel Deletable · 2026-11-18

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "15.9.5"`, `__codename__ = "云程赋"`, `__codename_en__ = "Cloud Journey Ode"`)

### 🎯 Milestone Summary

你删掉了能删的 7 家，剩下 OpenAI / Claude / Gemini / 智谱 GLM / Kimi / Ollama / 百川
**七家怎么点删除都没反应**——卡片一直挂在列表里。原因有三层：删除函数第一步就用
「不在供应商池里」把它挡掉了（没保存过的内置预设本来就不在池里）；删掉活动通道会被
下一次读取原地复活成空条目；接口还一律回「已成功删除」，把失败盖得严严实实。

本版把删除语义改成「池里有就清池、没有就只拉黑」，**任意一家都能删**；已删的通道
不复活、不被路由命中、不能被设为活动通道；一家不剩时列表给明确空态而不是留白。

### 🔧 What Changed

| 层 | 改动 |
|---|---|
| 删除 | `delete_provider()` 不再要求「必须先保存过」；内置预设同样可删 |
| 删除 | 活动通道被删自动换一家还活着的；一家不剩则置空，不再默认回落 DeepSeek |
| 防复活 | `normalize()` 不再把 `provider_id or "deepseek"` 硬补进池；已删条目读取时一律剔除 |
| 路由 | 跨供应商查找跳过已删通道；空配置时 `chat()` 报「尚未配置任何模型服务」而不是拼空地址 |
| 接口 | 单删/批删如实回报，失败不再假报成功；批删给出 `missed` 明细 |
| 存储 | 运行时写入改为落 `data/config.local.yaml` 覆盖层，出厂 `config.yaml` 恢复只读 |
| 界面 | 列表删空的空态文案（添加自定义 / 快速载入预设 → 填 Key → 设为主通道） |

### 🧪 Verification

- `tests/test_v1595_provider_delete_all.py`：15 项全新回归
- 真实配置实测：那 7 家逐一删除成功 → 列表 0 家；重启进程后依旧 0 家（状态进覆盖层）
- 仓库 `config.yaml` 全程零改动（`git status` 干净）
- 全量 `880 passed`，`ci.sh` 四道门禁全过

---

## 🌊 Version 15.9.4 · 四海宁 (Four Seas Tranquil) · Settings Consolidated · 2026-11-18

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "15.9.4"`, `__codename__ = "四海宁"`, `__codename_en__ = "Four Seas Tranquil"`)

### 🎯 Milestone Summary

本版的主题是**收口**：设置只留一处，路径判定只留一种，成稿只出现正文。

设置页此前有三套东西在讲同一件事——「生图设置」和「写作默认设置」各存一份生图模型，
`localStorage` 还分叉成三个键，智能体弹窗里的下拉写回的又是第二个键，换个地方选模型
别处不跟着变。现在设置页顶部只留「三件事」：**① 模型与 Key / ② 生图引擎 / ③ 写作默认
风格**，每项一行只读值加一个按钮，细节收进折叠区；生图模型收敛为单一真源，旧键首次
读取时单向迁移，弹窗里那个重复下拉直接删除。

安全侧，`str(path).startswith(str(base))` 这类判定被彻底替换：它放过同前缀的兄弟目录，
而 `str(base).startswith(str(base.parent))` 更是恒为真。新增 `core/pathsafe.py` 用
`Path.relative_to` 做组件级判定，并给上传加上整包与解压双上限。

### 🔧 What Changed

| 层 | 改动 |
|---|---|
| 设置 | 顶部「三件事」总览；生图模型单一真源 `yimu_image_model`，三键同写、旧键单向迁移 |
| 设置 | 智能体弹窗重复的生图下拉删除，改只读回显 +「更换 →」；系统维护 4 卡与 API Vault 收进折叠区 |
| 交互 | 聊天发消息即出现「正在思考」气泡并逐步推进步骤，异常与中断同样收尾 |
| 交互 | 左栏子菜单可正常收起（捕获阶段监听跳过箭头按钮） |
| 交互 | 页面内图片点击放大：`srcdoc` 注入 + `postMessage` 回父页面开灯箱；接口补扫 `card-*.png` |
| 修复 | 成稿首尾不再露出 `<WritingBlock variant="document">`：标签名上限 11 → 24，另加包装标签黑名单 |
| 修复 | 两个全屏弹窗被塞进 `display:none` 容器（0×0）：`reparentFixedModals()` 搬到 `<body>` |
| 修复 | 浅色主题白底白字（写死 `#fff`）补深色覆盖 |
| 安全 | `is_within()` / `safe_join()` 替换 5 处前缀判定；job id 白名单；上传 20MB / 解压 40MB 上限 |
| 工程 | `scripts/release.py` 一次同步六处真源（version.py / pyproject / 代号簿 / 中英语言包 / README 徽章 / 指针推进） |

### 🧪 Verification

- `tests/test_v1594_settings_dedup.py`（13 项）、`tests/test_v1594_pathsafe.py`（13 项）全部通过
- 全量 `865 passed`，`ci.sh` 四道门禁全过
- 临时实例实测：`/api/aivideo/file/a..b` → 400，`?path=../refs_evil/x.md` → 404，`?path=../config.yaml` → 403
- 浏览器走查：无 JS 报错、无 5xx；弹窗实测 1440×1100；原图 2053×1152 正常放大
- 三平台安装包与本提交同源构建（源码与安装包一致）

---

## 🧱 Version 15.9.3 · 千秋盛 (Thousand Autumns Prosperous) · Bundled Kernel Exec-Bit Fix · 2026-11-17

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "15.9.3"`, `__codename__ = "千秋盛"`, `__codename_en__ = "Thousand Autumns Prosperous"`)

### 🎯 Milestone Summary

V15.9.2 把「内置浏览器启动即崩」误判为 ad-hoc 签名问题，客户机装上后**仍然弹同一个崩溃窗**。
V15.9.3 在相同环境（macOS 27.2.1 + Apple Silicon）复现并拿到 Chromium 自己的 FATAL 日志，
定位到真正原因——**打包解压丢了执行位**：

```
FATAL:crashpad/util/posix/spawn_subprocess.cc:231
posix_spawnp .../Helpers/chrome_crashpad_handler: Permission denied (13)
```

`ZipFile.extractall()` 不还原 `external_attr` 里的权限位，解压出来一律 `0644`；旧脚本只给主
可执行文件单点 `chmod`，于是 `chrome_crashpad_handler` 与 Renderer / GPU / Alerts Helper 等
**13 个 Mach-O 全部不可执行**。Chromium 启动第一步 spawn crashpad handler 就 `EACCES`，
`CHECK()` 失败触发 `__builtin_trap()` —— 对应崩溃报告的 `EXC_BREAKPOINT / SIGTRAP`、
`crashed on child side of fork pre-exec`、进程只活 0.05~0.15 ms。与签名、SIP、沙箱、
渲染、大模型均无关。

**验证方式**：同版本 CfT 只补执行位、其他一行不改 → 窗口立刻正常启动（连续存活 5 秒未崩），
Playwright 也能正常建页导航。

### 🔧 What Changed

| 层 | 改动 |
|---|---|
| 构建 | `restore_zip_perms()`：解压时按 `ZipInfo.external_attr` 还原权限，并按魔数（Mach-O / ELF）兜底补 `x` 位，覆盖 macOS 与 Linux |
| 构建 | `assert_executables()`：出厂断言，可执行映像缺执行位则**构建失败**，不再放出必崩的包 |
| 运行 | `heal_executable_perms()`：首次解析内置内核时自愈旧目录（幂等），老用户不必重装 |
| 运行 | 内置内核重回第一候选；探活失败落 `chromium/.broken` 标记，后续直接走系统浏览器，不再反复弹窗 |
| 文档 | 更正 V15.9.2 中「ad-hoc 签名」的错误结论 |

### 🧪 Verification

- `tests/test_v1593_bundled_exec_perms.py`：9 项新增回归全部通过
- `ci.sh` 四道门禁全过
- 真机复现 → 只补执行位 → 窗口正常启动，Playwright 建页导航成功

---

## 🧭 Version 15.9.2 · 万象衡 (Balance of All Things) · Window Launch Hardening · 2026-11-17

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "15.9.2"`, `__codename__ = "万象衡"`, `__codename_en__ = "Balance of All Things"`)

### 🎯 Milestone Summary

客户机（macOS 27.x + Apple Silicon）双击客户端弹出「Google Chrome for Testing 意外退出」、窗口不出现。崩溃报告显示进程只活了 **0.15 毫秒**、`crashed on child side of fork pre-exec`、`EXC_BREAKPOINT / SIGTRAP` —— 渲染子进程在 `fork` 之后 `exec` 之前被系统打断，Chromium 的 main 一行都没执行，与本项目业务代码无关。本次从"启动链路"和"崩溃兜底"两侧修复。

### 🩺 What changed

| # | Area | Detail |
|---|------|--------|
| 1 | **系统浏览器优先** | 客户端窗口候选顺序改为 Chrome / Edge / Brave 优先，内置内核降为兜底。内置 Chrome for Testing 是 ad-hoc 签名、无 hardened runtime / entitlements，在部分新版 macOS 上建不出沙箱子进程；客户机装了浏览器就没必要冒这个险 |
| 2 | **启动存活探测** | `desktop.py::_launch_and_probe()`：启动后探测 1.2s，进程已退出即跳过并换下一个候选。旧实现 `Popen` 不抛异常就返回成功，进程 0.15 秒后暴毙，界面毫不知情，用户只看到崩溃弹窗 |
| 3 | **窗口启动参数规范化** | 统一补 `--user-data-dir=<用户目录>/browser-profile`（与日常 Chrome 分开，避免 profile 锁冲突）、`--no-first-run`、`--no-default-browser-check`；内置内核额外 `--no-sandbox`（窗口只加载本机 localhost） |
| 4 | **Playwright 内核降级** | `core/browser_path.py::launch_chromium()` 新增 `_probe_browser()`：启动后真建一个 `about:blank` 页并导航，失败则关闭该内核、降级到系统浏览器。此前只在 `launch()` 抛异常时降级，而崩溃发生在连接建立之后的渲染子进程里 |
| 5 | **全失败有明确出口** | 所有候选都失败时打印原因并退回系统默认浏览器，不再"弹崩溃窗 + 界面干等" |

### ✅ 验收

- 新增 `tests/test_v1592_browser_launch_fallback.py` 9 项回归，覆盖候选顺序、参数结构、存活/暴毙判定、Playwright 降级与全失败抛错。

**Full Changelog**: https://github.com/yimuhub/yimu-baokuanstudio/compare/v15.9.1...v15.9.2

## 🧭 Version 15.9.1 · 九州同 (Nine Provinces One) · Settings Governance · 2026-11-14

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "15.9.1"`, `__codename__ = "九州同"`, `__codename_en__ = "Nine Provinces One"`)

### 🎯 Milestone Summary

系统设置与个人中心专项深审整改：15 项逻辑混乱逐项修复；出厂默认统一「系统默认」（Agnes 测试通道全退场）；四步完整首次引导（可跳过）；舞台导航根因修复；性能与巨石双修。全量 821 用例 + CI 四道门禁全绿，浏览器实测走查通过。

### ⚡ Highlights

| # | Change | Detail |
|---|--------|--------|
| 1 | **舞台导航根因修复** | `workbench-stage.js bindNav` 只绑第一个 `.nav-group`，「控制中心/个人中心」在底部组——点了没反应。全组接管后「去配置」直达模型服务配置弹窗 |
| 2 | **Agnes 默认全退场** | 出厂 `agents.*.model`/`image.model` 全空 = 系统默认；新增 `resolve_default_model(category)` 解析链；生图无池走免 Key 保底、视频无池给明确指引；`prompt_polish`/`short_drama`/`ad_video` 去硬编码 |
| 3 | **四步完整首次引导** | 免费额度 → 主链路 → 出图/出视频 → 审核与完成，右上角随时跳过；供应商下拉对齐真实预设（移除幽灵 `siliconflow`）；JS 外置 `web/static/js/onboarding.js` |
| 4 | **水印断链修复** | 移动端水印保存此前是静默空操作（`/api/settings` 无 watermark 分支、`/api/status` 不回显）——保存与回显双双修复 |
| 5 | **移动端激活语义对齐** | 保存供应商不再强制抢占主通道（与 PC「保存≠激活」一致）+ 独立「设为主网关」；移除无 Key 字段的「云端网关参数直连」旧表单 |
| 6 | **跨通道路由污染修复** | 编辑新模型服务不再预填别家的 Agent 路由（旧实现兜底到活动通道的 routing，保存即写脏） |
| 7 | **媒体名称真持久化** | `users.media_name` 列 + `GET/POST /api/user/media_name`；此前只存 localStorage 却提示「已保存」，换设备即丢 |
| 8 | **审核设置 UI 落地** | `content_guard.enabled` 进 config.yaml（环境变量仍可强制覆盖）+ 设置页开关卡片 + 词库统计展示；`GET/POST /api/compliance/settings`（仅管理员） |
| 9 | **Copilot 选择修复** | 只选供应商不选模型：补默认模型而非回裸供应商名（旧实现必失配后静默回落）；生图下拉移除后端不存在的虚构模型 |
| 10 | **保存语义诚实化** | `/api/models/save` 仅保存时不再宣称「已立即热生效」，明确提示「保存≠激活」+ 当前主通道 |
| 11 | **性能节流** | `/api/status` 过期清理从每轮询全表扫描 → 每小时一次 |
| 12 | **巨石拆分** | `studio/releases_page.py` 790 行单函数 → 模板文件 + 40 行渲染器；引导 JS 外置；残留 `console.log` 清零 |

**Full Changelog**: v15.9.0...v15.9.1

---

## 🔥 Version 15.9.0 · 星火继 (Spark Relay) · Deep Audit Remediation · 2026-11-12

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "15.9.0"`, `__codename__ = "星火继"`, `__codename_en__ = "Spark Relay"`)

### 🎯 Milestone Summary

3 天改动(15 提交/86 文件/+5174 行,v15.6.0→v15.8.4)全面核对后的深审整改发布:需求实现核对通过、回归冲突 0、性能与巨石双修。

### ⚡ Deep Audit Remediation

| # | Change | Detail |
|---|--------|--------|
| 1 | **上帝函数再拆** | `handle_copilot_chat` 944→628 行:CREATE 意图分支(324 行,全网检索→融合仿写→建稿→配图→卡片→评分全流程)抽出为 `core/copilot.py::_intent_create`(行为逐字节一致) |
| 2 | **计量写盘节流** | `llm_metering` 每次 LLM 调用全量 JSON 落盘改为内存镜像+15s 节流持久化+atexit 强制冲刷(资金权威仍在 DB 账本,此处仅统计) |
| 3 | **3 天改动核对** | v15.6.0 三栏拖拽/v15.8.0 客户端整改/v15.8.1 凭证内置/v15.8.3 单一真源/v15.8.4 七项修复——全部声明与代码实现一致,R12 能力匹配与保存≠激活等前置整改完整存活 |

**Full Changelog**: v15.8.4...v15.9.0

## 🌅 Version 15.8.4 · 朝晖颂 (Dawn Glow Ode) · 全仓审查修复与全端同步重建 · 2026-11-12

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "15.8.4"`, `__codename__ = "朝晖颂"`)

- **性能与配置缓存**：`core/llm.py` `load_config()` 新增基于文件元数据签名的缓存与 `deepcopy` 隔离，避免重复读盘与解析。
- **接口与水印修复**：统一 `_draft_view()`（`/api/status` 与 `GET /api/drafts` 口径一致、消除重复 `glob`）；`core/watermark.py` 兼容 `data/config.local.yaml` 叠加并修复 Windows `arial.ttf` 路径。
- **工程卫生**：`web/admin.py` 迁移至 FastAPI `lifespan`、`core/copilot.py` 修复 `maxsplit=1` 警告、清理路由死导入，并重建发布 Windows / macOS / Linux 全平台客户端。

---

## 🌅 Version 15.8.3 · 朝晖颂 (Dawn Glow Ode) · 通道配置单一真源 · 2026-11-11

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "15.8.3"`, `__codename__ = "朝晖颂"`)

### 🎯 客户缺陷

Windows 客户端在「设置 → 模型服务」填好 API 地址与密钥，点「灵感与选题 → 一句话生成爆款」，
仍然提示大模型不可用。排查结论：不是密钥错，是**同一份配置存了两份、读的是另一份**。

| 症状 | 写入位置 | 读取位置 | 后果 |
|------|----------|----------|------|
| 用户填的 Key 不生效 | 安装目录 `.env` | 用户目录 `secrets.env`（优先级更高） | 旧示例值 `test_key` 一直赢 |
| 用户填的地址不生效 | `gateway.providers.<pid>` | `gateway.base_url`（出厂快照） | 请求打向老地址 |
| 备用通道形同虚设 | —— | 只遍历内置预设 | 用户自建通道永不入选，一跳到底 |

### ✅ 本次交付

| # | 事项 | 结果 |
|---|------|------|
| 1 | 单一真源 | 新增 `core/provider_registry.py`；供应商池是唯一存储，地址/模型/路由改为派生视图 |
| 2 | 密钥落点 | 只写用户目录 `secrets.env`（0600），与读取优先级同向；安装目录 `.env` 不再承接写入 |
| 3 | 示例值识别 | `test_key` 一类占位值一律视为「未配置」，触发备用通道而不是必然 401 |
| 4 | 备用链 | 改为「内置预设 ∪ 用户已保存池」，自建通道也能被自动接管 |
| 5 | 可诊断 | 新增 `GET /api/models/diagnose`；失败信息逐通道列出地址与成因；前端弹窗显示具体原因 |
| 6 | 防复发 | AST 级护栏：registry/llm/user_paths 之外出现 `MEDIAFLOW_KEY_*` 字面量即测试失败 |

### 🧪 验证

- 新增 13 项回归锁（`tests/test_v1583_provider_single_source.py`），复现路径：出厂配置 → 首次启动迁移 → 设置页保存 → 重启 → 解析端点。
- 修复前：解析结果 `base=出厂地址`、`key=test_key`；修复后：`base=用户地址`、`key=用户密钥`。

## 🌅 Version 15.8.2 · 朝晖颂 (Dawn Glow Ode) · 代码卫生清理 · 2026-11-11

删除 13 个零引用死函数（约 −150 行），清理孤儿 import；`notify` / `scheduler` / `tts`
曾被 AST 误判为死代码，复核后完整恢复（装饰器注册属活代码）。
扫描实证：0 重复函数体 / 0 重复路由 / 0 重复 JS 函数 / 0 TODO / 0 `console.log`。

## 🌅 Version 15.8.1 · 朝晖颂 (Dawn Glow Ode) · 源码与安装包一致重建 · 2026-11-11

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "15.8.1"`, `__codename__ = "朝晖颂"`, `__codename_en__ = "Dawn Glow Ode"`)

### 🎯 Milestone Summary

v15.8.0 的安装包构建于两项热修（打包鉴权、建库幂等）**之前**，导致「源码」与「用户手里的包」
存在细微差异。本版把三平台 6 个资产全部用当前源码重建，源码与安装包完全一致；
同时落地内置官方凭证机制，并把云库的 7639 行单体后端真正拆开。

### ✅ 本次交付

| # | 事项 | 结果 |
|---|------|------|
| 1 | 安装包与源码一致 | 三平台 6 个资产全部由 v15.8.1 tag 重新构建（含 macOS `.dmg`） |
| 2 | 内置官方凭证机制 | 构建期从 Secret 生成 `official_credential.json`（0600）；客户机零联网、不再走 `trial/claim`；不覆盖用户自定义 Key；每包重新生成配额 |
| 3 | 构建期硬门禁 | `YIMU_REQUIRE_OFFICIAL_KEY=1` 时缺凭证直接失败，避免悄悄产出「没有官方通道」的包 |
| 4 | 云库巨石拆分 | `web/admin.py` 7639 → 2020 行，路由迁入 18 个族模块；路由表逐条等价（332 → 332，零丢失/零新增），`teams` 13 条云库独有端点保留 |
| 5 | 云库补 CI | 此前完全没有 Actions，新增与本地版同口径的四道门禁 |
| 6 | 护栏跟着代码走 | 静态护栏改扫聚合源；变异测试验证后门注入能被实时捕获 |

### ⚠️ 关于「内置官方凭证」的当前状态

机制已落地并通过回归，但**本版安装包尚未嵌入真实 Key** —— 两个仓库此前从未配置
`YIMU_OFFICIAL_BOOTSTRAP_KEY` 这个 Secret。配置后重跑打包工作流即可自动带 Key，无需改代码：

```bash
# 方式一：脚本写入并校验格式
python scripts/set_official_key.py --repo yimuhub/yimu-baokuanstudio

# 方式二：手工写入 GitHub Secrets（Settings → Secrets → Actions）
#   Name:  YIMU_OFFICIAL_BOOTSTRAP_KEY
#   Value: <官方通道 API Key>
```

写入后重跑 `Build Native Desktop Installers` 工作流，新产出的包即「安装完直接可用官方通道」。

### 🔧 工程化

- 云库新增 `tests/test_routes_smoke.py`（4 项鉴权冒烟），用反向白名单锁死匿名 200 越权。
- 修复拆分副作用：`/api/health` 迁入 `system.py` 后仍引用 `admin.health`。
- 全量回归：本地版 778 项、云库 622 项全部通过；四道门禁全绿。

**Full Changelog**: v15.8.0...v15.8.1

## ⛵ Version 15.8.0 · 归帆渡 (Homebound Ferry) · 客户端缺陷全栈整改 · 2026-11-10

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "15.8.0"`, `__codename__ = "归帆渡"`, `__codename_en__ = "Homebound Ferry"`)

### 🎯 Milestone Summary

依据《一幕工作室客户端缺陷排查报告（V15.7.0）》的 F1–F6 / R1–R10 / S1–S8，
按「不是某一个客户端的问题，而是整条代码链路」的口径做全栈整改：
Windows / macOS / Linux 三端、源码包与离线包、Web 服务、成稿与预览、分享与发布、
配置与打包模板一次性对齐，并补 18 项 V15.8 专项回归测试。

### ✅ 已修复

| # | 客户反馈 | 修复内容 |
|---|---------|---------|
| 1 | F1 双击桌面快捷方式无反应 | Windows VBS 的 `WshShell.Run ..., 0` 会连 pywebview 主窗体一起隐藏，三处模板统一改为 `1`；新增 `app/launch_desktop.py` 启动垫片并统一 UTF-8 环境，`pythonw.exe` 无控制台时日志仍写入文件 |
| 2 | F4 重复双击开出多个窗口 | 跨平台原子锁 `instance.lock` + 已有窗口唤起；端口探测区分「本应用已在跑 / 被别的程序占用」，占用时自动换端口 |
| 3 | F2 草稿正文配图裂图 | 新增正文配图命名契约：模型只输出 `{{IMG:N}}`，落库前拦截自造文件名，成稿按序号映射到磁盘真实 `cover.png` / `sec-N.png`；提示词、回写入口、成稿编排、预览编译全链路统一 |
| 4 | F3 小红书预览 404 | 六平台预览统一编译，补齐从未生成的 `preview-xhs.html`；预览/分享路由懒生成，老草稿打开自动自愈；矩阵数据补 `xhs.preview_url` |
| 5 | 预览死链直接输出裂图 | 编译前做图片存在性校验，缺失时显示「配图缺失，已跳过」；发布前质量闸拦截缺图草稿，并给出可操作提示 |
| 6 | F5 配置文件明文放密钥 | 敏感项统一写入用户数据目录 `secrets.env`（权限 0600），安装目录 `.env` 只留非敏感项；旧版本升级时自动迁出；三平台启动/部署脚本与设置页统一 |
| 7 | F6 草稿列表接口 404 | 新增 `GET /api/drafts`，返回统一摘要、缩略图与六平台预览地址，并登记进 `docs/CONTRACT.md` |
| 8 | 默认通道未配置 Key 时报错含糊 | `/api/status` 增加 `active_key_set` / `key_hint`；空 Key 报错改为明确引导到「设置 → 模型服务」或联网领取官方试用凭证 |
| 9 | 出厂日志目录为空 | 桌面启动与首次运行自举即写启动日志（安装目录与用户数据目录双落点），异常也留痕 |

### 🔧 工程化

- 修复历史隐患：`from core.imagegen import recompile_previews` 被 3 处引用但函数不存在，异常被静默吞掉 → 已补齐并统一委托 `core.previews.recompile_previews`。
- `save_preview()` 增加平台标识白名单，防止 `preview-../../x.html` 路径穿越。
- 新增 `tests/test_v158_client_defects.py`（18 项），覆盖启动链路、密钥迁移、配图契约、六平台预览、质量闸与分享链接。
- 全量 `pytest` 通过；CI 四道门禁（pytest / 真活探针 / 术语 / 密钥扫描）通过；改动文件相对 HEAD 基线未新增静态检查问题。

**Full Changelog**: v15.7.0...v15.8.0

## 🎶 Version 15.7.0 · 长歌行 (Long Song Journey) · Review Actions Shipped · 2026-11-09

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "15.7.0"`, `__codename__ = "长歌行"`, `__codename_en__ = "Long Song Journey"`)

### 🎯 Milestone Summary

全流程实测走查报告(2026-11-09)的建议全部落地;同日推送 GitHub 并触发三平台桌面客户端构建(见 tag 工作流)。

### ✅ Review Actions Shipped

| # | Change | Detail |
|---|--------|--------|
| 1 | **生成耗时回显** | 一句话成稿进度实时显示「已 Ns · 全链路约 3-5 分钟」,消除黑盒等待(P1 整改) |
| 2 | **保存即收** | 模型服务配置保存成功后 1.2s 自动收起弹窗并 toast(P2 整改) |
| 3 | **访问模式开关** | 系统设置新增「访问模式」卡:单机免密 ↔ 多用户注册(YIMU_MULTIUSER 写 .env,重启生效);本机免密不再覆盖注册流(P2 整改) |
| 4 | **邀请返佣常驻入口** | 价格页顶部「邀请好友,双方受益(20% 返佣)」横幅 → 个人中心邀请码管理 |
| 5 | **push 级云 CI** | 新增 `.github/workflows/ci.yml`:push/PR 自动跑四道门禁(补齐此前仅本地 ci.sh 的短板) |
| 6 | **契约同步** | access-mode 双路由登记 CONTRACT.md |

**Full Changelog**: v15.6.0...v15.7.0

## 🌌 Version 15.6.0 · 星野阔 (Starfield Wide) · Resizable Workbench & Session-Scoped Assets · 2026-11-09

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "15.6.0"`, `__codename__ = "星野阔"`, `__codename_en__ = "Starfield Wide"`)

### 🎛️ What changed

| # | Area | Detail |
|---|------|--------|
| 1 | **Resizable split view** | Draggable divider between editor and preview; double-click / arrow keys / `Home` to reset; persisted to `localStorage` |
| 2 | **DOM fix** | `#split-workbench` was closed too early since R11 — handle and preview were outside the flex container, so dragging never worked |
| 3 | **Header settings** | Removed the "admin logged in" badge; added a gear menu to pin tool categories, rest go into "More" |
| 4 | **Session-scoped assets** | A fresh conversation shows an empty state instead of stale scores/cards/images; the publish bar appears only when a deliverable exists |
| 5 | **Export / publish** | Copy, export (ZIP cards or HTML article) and publish all give real feedback instead of silent no-ops |
| 6 | **Quality** | 47 undefined-name errors in routers fixed; CI lint gate green; full pytest suite green |

**Full Changelog**: v15.5.1...v15.6.0

## ⚖️ Version 15.5.0 · 玉衡明 (Jade Balance Bright) · Editor Footer Realigned · 2026-11-09

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "15.5.0"`, `__codename__ = "玉衡明"`, `__codename_en__ = "Jade Balance Bright"`)

### 🎨 Editor Footer Realigned（用户圈注协调化整改）

| # | Change | Detail |
|---|--------|--------|
| 1 | **按钮行协调** | 💾保存并重新渲染 + ⚡AI 改写提升 一行排布 |
| 2 | **派生平台横排胶囊** | 「🎯派生到」+ 6 平台胶囊（公众号/小红书/头条/知乎/微博/𝕏）横排 + 全选/反选右置；消灭竖排文字与错位 |
| 3 | **派生 CTA 全宽** | 「🚀按需派生所选平台」全宽按钮（nowrap 防挤压），提示语「Ctrl+S 即存即渲 · 按勾选生成」右置 |
| 4 | **i18n** | 新底栏全部词条入英文字典 |

**Full Changelog**: v15.4.0...v15.5.0

## 🌊 Version 15.4.0 · 四海晏 (Four Seas at Peace) · Toolbar 2.0 · 2026-11-09

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "15.4.0"`, `__codename__ = "四海晏"`, `__codename_en__ = "Four Seas at Peace"`)

### 🎯 Milestone Summary

内容工作台工具条 2.0（用户圈注反馈整改）：**19 个彩色按钮收纳为 6 个常驻动作 + 3 个分组菜单**，编辑/预览核心内容大面积回归视野；功能一项不少。

### 🧰 Toolbar 2.0

| # | Change | Detail |
|---|--------|--------|
| 1 | **主条 6 动作** | ⚡AI 改写提升 · 🎨AI 智能配图 · 🖼️配图▾ · 📋复制/导出▾ · 📢多端发布 · ⋯更多▾ |
| 2 | **三个收纳菜单** | 配图▾（10 风格预设+换风格+配图管理）；复制/导出▾（公众号/头条/知乎/微博/卡片包）；更多▾（五端裂变/富文本/口播稿/素材库/评分×2/定向重写/单平台重写栏/侧边编辑/Agent 协作） |
| 3 | **进阶面板折叠** | 爆款基因溯源条 + 保底巡航熔炉条默认收纳为「进阶面板」细条开关，内容照常填充 |
| 4 | **编辑条去重** | 富文本/AI 改写提升的重复按钮移除（保留主条入口）；footer 只留「💾 保存并重新渲染」+ AI 改写提升 |
| 5 | **i18n 同步** | 新工具条全部词条入英文字典 |

**Full Changelog**: v15.3.0...v15.4.0

## 🌌 Version 15.3.0 · 九霄阔 (Broad Ninth Heaven) · Shell UX Overhaul · 2026-11-08

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "15.3.0"`, `__codename__ = "九霄阔"`, `__codename_en__ = "Broad Ninth Heaven"`)

### 🎯 Milestone Summary

三栏外壳交互大修（2026-11-08 用户实测反馈 11 项全部落地）：导航减肥、一键折叠、工作台全屏形态、重复入口清障。

### 🖥️ Shell UX Overhaul

| # | Change | Detail |
|---|--------|--------|
| 1 | **导航减肥** | 移除「操盘大屏/内容工作台/极简模式」的无效二级菜单（v2 外壳下无落点/重复）；「套餐与价格」并入个人中心顶部入口卡，主导航 8→7 项 |
| 2 | **左栏一键折叠** | 折叠按钮一键收成图标栏（记忆态持久化），图标悬停显名称；清除折叠态下的文字残留与 logo 重叠 |
| 3 | **内容工作台全屏形态** | 点击「内容工作台」→ 左栏自动收成图标 + 中栏对话隐藏 + 右栏工作台全屏；切回其它页面自动还原 |
| 4 | **小红书卡片进右栏** | 成稿页选择小红书 → 5 张磨砂卡片预览（点击灯箱放大）+ 单张下载 + ⬇ 打包下载 |
| 5 | **重复入口清障** | 去掉中栏「极简/全能」模式切换（新外壳下无差异）；去掉顶栏「跟随系统」主题循环（与左下角明暗开关重复）；修复左下角「个人中心」在 v2 外壳下点击无反应 |
| 6 | **「控制中心」更名「系统设置」** | 导航/面板/i18n 三处同步（中文+英文词条） |

**Full Changelog**: v15.2.0...v15.3.0

## ⛵ Version 15.2.0 · 千帆举 (Thousand Sails) · Provider Unification & Settings 2.0 · 2026-11-08

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "15.2.0"`, `__codename__ = "千帆举"`, `__codename_en__ = "Thousand Sails"`)

### 🎯 Milestone Summary

供应商三层能力统一整改（2026-11-08 复查裁定）：消除「上游模型服务 / 个人专属 Key / API 网关」三条能力线的互相制约，设置中心 UI 现代化重构。

### 🔀 Provider Unification（矛盾消除）

| # | Fix | Detail |
|---|-----|--------|
| 1 | **保存≠激活** | `save_provider_config` 默认 `is_set_active=False`：为交叉路由配置第二家模型服务不再静默抢占全站主通道；激活走显式「🌟 保存并设为主通道」或 `set_active` 接口（首次配置仍自动兜底生效） |
| 2 | **BYOK 能力匹配** | 用户专属 Key 不再劫持一切请求：未指定模型 → 用户 Key；显式模型 ∈ 用户能力池（预设/配置池/custom 聚合透传）→ 用户 Key；超出能力（如运营网关 agnes-*）→ 自动回落平台通道。修复「用户配了 Key 反而把运营路由的模型发往错误供应商必然 404」的隐性 Bug |
| 3 | **计量去重** | chat 与 chat_stream 双份计量实现合并为 `_meter_call` 统一入口；移除死代码 `saveGateway`（默认激活语义隐患） |

### 🎨 Settings 2.0（设置中心现代化）

| # | Change | Detail |
|---|--------|--------|
| 4 | **三层架构总览** | 设置页顶部新增「AI 连接」定位卡：运营层（模型服务）/ 用户层（个人 Key）/ 网关层（对外转售）三层职责与入口一目了然 |
| 5 | **分组卡片网格** | 设置项重组为「模型服务 / 内容与质量 / 系统维护」三组现代化卡片（状态徽章 + hover 反馈 + 底部操作条），全量兼容既有 JS 绑定 |
| 6 | **文案纯净** | 面向用户文案中「供应商」等内部黑话全部改为用户语言，i18n 英文词条同步补齐 |

**Full Changelog**: v15.1.0...v15.2.0

## 🌠 Version 15.1.0 · 万象新 (Grand Renewal) · Two-Line Fusion · 2026-11-08

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "15.1.0"`, `__codename__ = "万象新"`, `__codename_en__ = "Grand Renewal"`)

### 🎯 Milestone Summary

本版本完成**双线融合**：远端发布线（v10.3.0→v14.0.0 的三栏工作台重构、A2 全功能离线安装包、亮色模式全站统一、存储态/展示态分离、系统诊断日志、文本纯净管线等 24 个提交）与本地商业交付级整改线（在线支付闭环、上传安全守卫、首篇体验券、收入看板、巨石拆分）在 V15 版本线下合流为一线。合并消解 30 个文件冲突，全量 CI 四道门禁跑绿。

### 🔀 Fusion Highlights（双向融合要点）

| # | 内容 | 说明 |
|---|------|------|
| 1 | **远端语义改动全量保全** | v10.3 稳定性大修（存储态/展示态分离、`_ensure_core_tables`/`_migrate_columns` 一次性迁移、draft_history 缺列修复）、系统诊断日志、0 元开通漏洞修复（卡密仅 paid 后下发）、`DraftOwnerRoute` v14 强化（未登录 401 + did 形态 400）等全部保留 |
| 2 | **本地整改增量回植** | 在远端 admin.py 基底上重新应用：支付/续费 6 端点、上传安全守卫、收入看板（API+看板页）、首篇体验券、小白术语减负 |
| 3 | **巨石拆分在融合基底上重跑** | v14 admin.py（7,629 行/280 路由）整体迁出至 `web/routers/` 18 域；`split_admin.py` 管线自动化，族内顺序保持 |
| 4 | **测试脚手架升级** | 远端新增 routes_smoke 等测试接入 `iter_effective_routes`（惰性路由展开）；版本锚全面前瞻化（主版本元组含 15.，更新中枢断言脱敏） |

**Full Changelog**: v14.0.0...v15.1.0（版本线统一规范见 [VERSION_POLICY.md](VERSION_POLICY.md)）

---

## 💳 Version 15.0.0 · 太平令 (Great Peace Edict) · Commerce-Ready Hardening & Version Line Unification · 2026-11-08

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "15.0.0"`, `__codename__ = "太平令"`, `__codename_en__ = "Great Peace Edict"`)

### 🎯 Milestone Summary

依据《五维综合审查报告》(2026-11-08) 的 P0/P1/P2 整改路线图，本版本完成 **9 项功能新增 + 4 项安全/性能加固**，将产品从「有条件达标」推进到「商业交付级达标线」：支付闭环打通、上传攻击面清零、新用户首篇完整体验保障、收入看板与续费提醒落地。

### 💰 Commerce & Monetization (P0)

| # | Feature | Detail |
|---|---------|--------|
| 1 | **在线支付闭环（双通道 + 沙箱）** | 新增 `studio/membership/payments.py`：虎皮椒（微信/支付宝扫码，MD5 验签）+ Stripe Checkout（Webhook HMAC-SHA256 验签）+ 沙箱模拟收银台。回调验签 → `settle_paid_order` 幂等确认收款 → **卡密自动兑换到下单用户**，7×24 无人值守收款漏斗成立；金额不符拒绝自动核销留人工。密钥走环境变量，未配置时自动回落线下核销链路，收款永不中断 |
| 2 | **新用户首篇完整体验券** | 新增 `studio/first_piece.py`：每个账号终身一次，首次产出超 512 tokens 长文时自动启用——不限长度、不占每日免费次数、不扣算力点，保证新用户免费完整产出第一篇作品后再谈转化 |
| 3 | **收入看板（GMV/MRR/ARPU）** | 新增 `studio/membership/revenue.py` + `/api/admin/metrics` 扩展：累计实收、MRR（按套餐周期折算 30 天）、ARPU、付费转化率、按套餐分布、近 N 天日收入序列、退款单列；运营看板页新增收入卡片区 |
| 4 | **续费提醒自动化** | 付费会员到期前 7/3/1 天经既有通知通道自动提醒（24h 节流幂等，通道未配置只落台账）；调度引擎每日扫描，支持管理端手动触发 |

### 🔐 Security & Performance Hardening (P0/P1)

| # | Fix | Detail |
|---|-----|--------|
| 5 | **上传攻击面清零** | 新增 `core/upload_guard.py` 统一上传守卫：服务端生成文件名（路径穿越免疫）+ 扩展名白名单 + 大小上限；修复 BGM/素材上传历史路径穿越漏洞（web/admin.py）、编辑器上传任意扩展名落盘；补齐广告片参考图/音频/数字人照片大小限制；`draft_dir()` 拒绝 `..`/分隔符穿越 ID |
| 6 | **DB 连接税清除** | `core/db.py conn()` 快速路径改为**索引探测式自愈**：干净库 3 次索引 seek 即返回（实测 2 万行草稿表 1.35ms/conn，与表大小解耦），坏数据自愈语义完整保留；`drafts(user_id/platform/tenant_id/updated_at)` 四索引迁移化落地 |
| 7 | **发布闭环补齐（头条 API）** | 新增 `adapters/toutiao_publish.py`：配置 `TOUTIAO_COOKIE` 后头条直进草稿箱（宽松解析，接口变化自动回落人工队列）；小红书排队文案改为可行动指引（明示组件状态与替代动作） |

### 🧹 Engineering Debt (P2)

| # | Change | Detail |
|---|--------|--------|
| 8 | **死代码清理** | AST 全仓交叉引用核实后删除 7 个零引用函数（`delete_scheduled_post`/`list_users_crud`/`auto_clean_topics`/`detect_intent`/`check_draft`/`format_pure_twitter_export`/`prepare_cards`） |
| 9 | **上帝函数开始拆解** | 967 行 `handle_copilot_chat` 的上下文组装阶段抽出为 `core/copilot_context.py`（人设/文风/技能注入 + 模型解析 + LLM 工厂，行为逐字节一致）；`billing_adapter` 新增公开工厂 `web_session()`，跨层私有调用治理起步（app/deps.py 已切换） |
| 10 | **小白术语减负** | 控制中心新增「3 个 API 入口」通俗说明卡（含直达配置按钮）；我的API/系统配置/网关服务三入口悬停提示全部改为可行动白话 |
| 11 | **版本断言脱敏** | 更新检查测试不再硬编码版本白名单（线上发 14.0.0 即红灯的历史教训），改为 semver 合法性 + 比较逻辑一致性校验 |

### 🏗️ Monolith Decomposition（R11 · 巨石拆分完成）

| # | Change | Detail |
|---|--------|--------|
| 12 | **web/admin.py 7,162 行 → 1,929 行（-73%）** | 271 条路由按路径前缀族整体迁出至 `web/routers/` 17 个域模块（drafts 54 / media 52 / billing 22 / workspace 22 / skills 22 / auth / system / topics / tools / assets / ops / models / tasks / admin_users / files / pages），`scripts/split_admin.py` AST 自动化搬迁，族内注册顺序保持不变（参数路由永不吞并字面路由） |
| 13 | **归属校验路由类稳定化** | `DraftOwnerRoute` 抽出至 `web/draft_guard.py` 独立模块——修复 admin reload 场景下「类对象换新导致 82 条 {did} 路由归属校验失效」的隐患，`{did}` fail-closed 语义与拆分前逐字节一致（TestDraftIsolation 全绿护栏） |
| 14 | **拆分等价性保障** | 契约锁死测试（CONTRACT.md ↔ app 双向）+ 578 用例全量回归 + CI 四道门禁全绿；测试侧新增 `iter_effective_routes`（兼容 FastAPI 惰性 `_IncludedRouter`）与 `web_routing_source`（合并路由源视图）两个共享脚手架 |

**Full Changelog**: v14.0.0...v15.0.0（版本线自本版起统一对齐 V15，见 VERSION_POLICY.md）

### 🔖 Version Line Unification（版本线统一裁定，随本版生效）

远端发布线曾独立演进至 v14.0.0，而部分工作区停在 v10.2.1，造成版本号与代号双漂移（一次未推送的本地 v11.0.0「长风谣」与远端 v11.0.0 撞号）。经裁定：

- 全线跳过 v11~v14 占用段，统一对齐 **V15**；
- **此后所有日常迭代只在 15.x.y 内小版本递增**；主版本跳升仅限开发者书面申请并修订 [VERSION_POLICY.md](VERSION_POLICY.md)；
- 代号序列登记簿已补记远端实际消耗（长风谣/沧海吟/山岳赋/江河曲/竹韵篇/梅雪镜/兰心曲）并扩容至 76 号，下一号「万象新」。 · 测试：533 存量 + 43 新增回归用例（上传守卫 7 / 支付 12 / 首篇券 5 / 收入 7 / 发布 6 / 小白 UX 5 / 契约锁 1）

---

## 🎐 Version 14.0.0 · Light Mode Consistency & WorkBuddy-Style Composer · 2026-11-07

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "14.0.0"`, `__codename__ = "兰心曲"`, `__codename_en__ = "Orchid Melody"`)

Light mode looked broken for one root cause: seven semantic tokens were referenced with dark fallbacks
(`var(--card2, #0f1621)` and friends) but were **never actually defined**, so light mode inherited dark
surfaces. The selected left-rail item rendered dark-on-dark at a **1.06 contrast ratio** — effectively
invisible — and the empty-state guide card and the composer both came out as near-black slabs.
On top of that the send button was squeezed into an ellipse, and "improve prompt" spun for 45 seconds
without ever producing text.

| Area | What changed |
|---|---|
| **Light mode tokens** | `--card2 / --border2 / --border3 / --text-dim / --active / --hover / --accbg` are now defined in both `:root` and `[data-theme="light"]`. Audited page by page: low-contrast text dropped from 22/39/57 findings to 0–1. |
| **Inline accent colours** | Hard-coded dark-theme accents (`#f0883e`, `#58a6ff`, `#3fb950`…) only reached 1.4–3.8:1 on white. 40 attribute-selector rules fold them to a deeper shade of the same hue — no HTML restructuring. |
| **Send button geometry** | The button was a flex child stretched to 28×42 by the textarea, turning `border-radius: 50%` into an ellipse. Now locked to 32×32 with `aspect-ratio: 1/1` and `flex: 0 0 32px` at every input height. |
| **WorkBuddy-style composer** | Attachments, model picker and one-click prompt polish, laid out in a `cb-composer` three-band structure. Attachment chips are individually removable. |
| **Attachments** | New `POST /api/copilot/attach` + `core/copilot_files.py`. Multi-encoding text fallbacks, docx paragraphs preserved via `word/document.xml`, pdf via pypdf, images served statically. 10 MB per file, 6 per message, 12 000-char body cap. |
| **Prompt polish** | New `POST /api/copilot/polish_prompt` + `core/prompt_polish.py`. Uses the model when available (`source="llm"`), falls back to a platform-specific structure template otherwise (`source="template"`), and says which one it used. |
| **Why polish was slow** | The default channel resolved to a reasoning model: unbounded it generated to the context limit (35–45 s); capped it burned every token on the chain of thought and returned an empty body. Fixed with direct-output models first, a `max_tokens` cap, an 18-second total budget and a 10-minute result cache — **45 s down to ~4 s**, and now actually model-written instead of silently templated. |
| **`llm.chat(max_tokens=...)`** | New optional parameter. Default `None` keeps every existing long-form call bit-for-bit unchanged. |

## ❄️ Version 13.0.0 · A2 Full Offline Installer · 2026-11-06

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "13.0.0"`, `__codename__ = "梅雪镜"`, `__codename_en__ = "Plum-Snow Mirror"`)

The desktop installers used to be 1–3 MB because they were **source archives with an installer shell** —
no Python runtime, no dependencies, and several required directories were missing entirely.
On a clean machine the app could not even import `web.admin` (`ModuleNotFoundError: gateway`).
13.0.0 rebuilds the delivery chain so every prerequisite is installed at build time.

| Area | What changed |
|---|---|
| **Self-contained runtime** | Relocatable Python 3.11 (Windows embeddable / `python-build-standalone` on macOS & Linux) plus the full dependency set pre-installed into `runtime/site-packages`. |
| **Built-in Chromium** | Chrome for Testing ships inside the bundle and serves both the desktop window and Playwright; no system browser needed. |
| **Complete resources** | `gateway/`, `app/`, `skills/`, `config.yaml`, `installer/` and all other runtime directories are now included. |
| **Official channel** | Factory config points at the official cloud gateway; bootstrap injects a bundled/claimed credential and never overwrites a user-supplied API Key. |
| **Fresh factory quota** | Billing, demo calls and usage counters are regenerated from scratch — no developer balances or test users ship to customers. |
| **Zero-touch installers** | `.exe`, `.dmg`, `.deb` and portable archives all exec the bundled interpreter. No venv, no pip, no Homebrew, no network. |
| **CI gates** | Offline smoke test (`/api/version` via bundled Python) and a 90 MB archive floor on every platform; a source-only shell can no longer be published. |

Expected compressed size: **roughly 250–320 MB per platform** (up from 1–3 MB), which is what a
genuinely full-featured, zero-configuration desktop application costs.

## 🎋 Version 12.1.0 · Page-Enter Data · 2026-11-04

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "12.1.0"`, `__codename__ = "竹韵篇"`, `__codename_en__ = "Bamboo Rhythm"`)

Patch release on top of the right-pane stage. The stage itself was right; the pages inside it were
still opening without their data, so several of them sat on their own loading state forever.

| Area | What changed |
|---|---|
| **Page-enter hooks** | A single `pageLoaders` table now runs the right loader for Dashboard, Workspace, Console and Pricing the moment a page opens. Pricing no longer shows 「正在从定价中心加载套餐与权益」 forever. |
| **Stage re-routing** | The `switchToPage` wrapper executed the stage and returned early, skipping the page's own bootstrap. It now runs the original first — hooks, data, sub-view, highlight — then moves the panel. |
| **Re-open** | Opening the page that is already on stage reuses it instead of moving it again, so scroll position and input focus survive. |
| **Console pipeline** | The one-line mechanism note became a five-step flow: trending sweep → pick winners → AI draft → short video → DingTalk card. |

## 🌲 Version 12.0.0 · Right-Pane Stage · 2026-11-04

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "12.0.0"`, `__codename__ = "松涛境"`, `__codename_en__ = "Pinewave Realm"`)

Major release. The interaction model is rebuilt around one rule: **the rail never moves,
the conversation never moves, every feature opens on the right — and the right pane goes full screen.**

| Area | What changed |
|---|---|
| **Middle pane** | `#p-lite-mode` is pinned. No menu click can replace the conversation. The seven feature panels are hidden from `<main>` by CSS. |
| **Right pane** | Becomes a real stage. Clicking a rail item moves that panel into the right pane — DOM relocation, not a rewrite, so every onclick, listener, scroll position and form state survives. |
| **Layout pivot** | Opening a feature flips the three columns: the chat shrinks to 340–400px, the stage takes the rest. |
| **Full screen** | Button, double-click on the title, or `Esc`. `.assets` is a stacking context, so it is raised together with the stage — otherwise the rail would cover it. |
| **Routing** | `switchToPage()` is redirected to the stage while it is open, so pages never switch in an invisible `<main>`. |
| **Color** | Eight purple variants (100+ occurrences) collapsed into the brand orange `#f0883e`. |
| **Detail fixes** | Rail sub-trees became an accordion; sub-tabs wrap instead of clipping; cards lost their glow borders; page headings lost their rainbow gradients; buttons no longer break into two lines. |

## 🌊 Version 11.1.1 · Pixel Fixes · 2026-11-04

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "11.1.1"`, `__codename__ = "江河曲"`, `__codename_en__ = "River Rhapsody"`)

Patch release. Four visual deviations left over from 11.1.0, found by comparing real
screenshots against the prototype block by block. Zero feature change.

| Area | What changed |
|---|---|
| **Brand color** | The base stylesheet pinned `.btn.primary` to a purple gradient with `!important`. Primary buttons (发布, save, generate) now use the prototype orange `#f0883e`, and the 极简 / 全能 mode pills were brought along. |
| **Left rail footer** | The user card used to be squeezed to 50px, so 个人中心 overlapped the gear icon. Now row one holds theme / gateway / classic / control center, row two holds the full-width 个人中心 · 已登录 card. |
| **Icon** | 控制中心 switched from a sun-like glyph to a sliders glyph, readable at 15px. |
| **Header at narrow widths** | Below 1400px the page subtitle collapses and the mode pills tighten up. 1280 / 1366 / 1512 all measure zero overlap and `scrollWidth === innerWidth`. |

## 🏔 Version 11.1.0 · Prototype Parity · 2026-11-04

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "11.1.0"`, `__codename__ = "山岳赋"`, `__codename_en__ = "Mountain Hymn"`)

Minor release. The three-pane shell from 11.0.x only had the frame — the left rail was still the old
two-line nav, the center was still two panels side by side, and the header had overlapping elements.
This release rebuilds all three panes to match the prototype, with zero feature loss.

| Area | What changed |
|---|---|
| **Left rail** | Brand block (logo + two lines) · orange **＋ 新建创作** · 30px single-line nav with line icons · expandable sub-tree (35 real entries across 8 pages) · **最近产出** list bound to live drafts · compact bottom bar |
| **Center** | Page subtitle under the title · pill strip replacing the old chip row, with two entry icons docked right · rounded composer with circular send · "从这里开始" guide cards that disappear once the conversation starts |
| **Right panel** | New bottom action bar: **复制 / 导出 / 发布**, wired to existing copy / zip / publish functions |
| **Isolation** | Every new rule is scoped under `body[data-shell="v2"]`; classic mode and <1280px fallback are untouched |
| **i18n** | All injected strings ship in Chinese and English, including the 35 sub-entries |

**Verification** — full `pytest` green; ruff `F821,E9` clean; 8 pages × 1512px with zero horizontal
overflow and zero console errors; classic mode screenshot-compared against 11.0.1.

---

## 🩹 Version 11.0.1 · Quality Gate Fix · 2026-11-04

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "11.0.1"`, `__codename__ = "沧海吟"`, `__codename_en__ = "Oceanic Ode"`)

Patch release. The v11.0.0 three-pane shell is functionally unchanged — this only turns the project's own quality gates back to green.

### 🔧 Fixed

- **Jargon gate**: a CSS comment added during the V11 layout pass contained the internal word 「占位」, which the user-facing copy scanner (`tests/test_no_internal_jargon.py`) bans. Reworded to 「提示文案」. No behavioural change.
- **Version-gate churn**: `tests/test_v1100_workbench_shell.py` no longer hard-codes `11.0.0` / 「长风谣」; it now cross-validates `version.py` against `release-codenames.json` (version, both codenames, last history row, no duplicate in sequence). `test_v1002` / `test_v1020` now read the expected version from `version.py` instead of repeating a literal, so future patch releases stop touching tests.

### 🏷 Codename

`沧海吟 / Oceanic Ode` — sequence index 4 consumed; `next_index` is now 5 (「山岳赋 / Mountain Hymn」).

---

## 🧭 Version 11.0.0 · Three-Pane Workbench Shell · 2026-11-04

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "11.0.0"`, `__codename__ = "长风谣"`, `__codename_en__ = "Longwind Ballad"`)

The main screen is now a real workbench: **left rail (functions) · center stage (the work) · right rail (the assets)**. Nothing was rewritten — the seven existing panels, ~400 functions and 117 endpoints are untouched; the shell only re-allocates the viewport.

### 🧱 Shell

| # | Capability | Detail |
|---|-----------|--------|
| 1 | **Three columns, freely resizable** | Two 11px drag handles between the panes. Left 200–420px, right 300–680px, center never below 460px. Double-click a handle to reset; widths are remembered in `localStorage` and default sensibly by screen width (248/400 → 224/360 → 210/340). |
| 2 | **Right rail = real assets, not a mock** | Four tabs bound to live data: **Draft** (platform switch, genuine typeset preview in a sandboxed iframe, version history with one-click rollback), **Images** (draft artwork, click-to-zoom lightbox, ← → navigation), **Videos** (`/api/video/tasks`, playable finished cuts), **Analytics** (current draft score, background tasks, asset totals). |
| 3 | **Selection follows you** | Picking a draft in the Workbench or finishing one in Lite Mode updates the right rail instantly; navigating to the Media Studio flips it to the video tab. |
| 4 | **Focus mode** | "⛶ Expand" fills the screen with the draft at a 940px measure; `Esc` or the floating badge returns. |
| 5 | **Header auto-collapse** | When the center column narrows, low-priority header actions move into a "⋯ More" menu by importance, keeping the header a single 57px row on every width — no feature is dropped. |
| 6 | **Classic mode round-trip** | `?legacy=1` / `?classic=1` renders the original interface verbatim, with a persistent "⚡ New Workbench" pill to come back. Below 1280px the app falls back to classic automatically. |

### 📐 Layout Fixes Brought by the Narrower Center Column

- Lite Mode's two columns compress instead of overflowing; panel sub-tabs scroll horizontally instead of wrapping into two rows.
- Verified at 1920×1080, 1512×945, 1440×900 and 1280×800: zero horizontal overflow on all seven panels, zero console errors.

---

## 🩹 Version 10.3.2 · Provider Ping Auth Fix · 2026-11-03

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "10.3.2"`, `__codename__ = "鸿蒙始"`, `__codename_en__ = "Primordial Dawn"`)

### 🔌 Model Service Connectivity Test

| # | Fix | Detail |
|---|-----|--------|
| 1 | **"Test connection" always returned HTTP 401 when editing a saved model service** | The settings form deliberately clears the API-key field when you open an existing service (its placeholder says "leave blank to keep the current key"). The ping endpoint, however, used that blank field verbatim and therefore sent **no `Authorization` header at all**: the official channel answered `401 invalid api key`, a self-hosted / AgnesAI endpoint answered `401 Token not provided`. The key was never wrong — replaying the same saved key returns 200. `core/llm.resolve_provider_key()` now resolves the credential as *typed key → saved key for this service → platform key on platform endpoints*, and reports which one was used (`key_source`). |
| 2 | **"Fetch models" had the same blind spot** | It now shares the same resolver, so testing and model discovery can no longer drift apart. `/api/models/ping` forwards `provider_id` so the backend knows which saved key to use. |
| 3 | **Keys copied with a `Bearer ` prefix, quotes, or zero-width characters failed** | `clean_api_key()` strips prefixes, wrapping quotes, full-width spaces and zero-width junk before the header is built — no more `Bearer Bearer sk-...`. |
| 4 | **401 messages were unactionable** | The UI now states whether a blank field will fall back to the saved key, shows which credential was validated, and on 401 says either "no API key was sent" or "this key was rejected upstream". |

### 🔒 Security Boundary (unchanged)

A saved key is only reused when the `base_url` you are testing matches the one stored for that service, and the platform master key is only attached to platform-owned endpoints. Pointing `base_url` at your own server still yields **no credential at all** — verified by regression tests.

---

## 🩹 Version 10.3.1 · Onboarding Wizard Fixes · 2026-11-03

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "10.3.1"`, `__codename__ = "鸿蒙始"`, `__codename_en__ = "Primordial Dawn"`)

### 🚪 First-Run Onboarding

| # | Fix | Detail |
|---|-----|--------|
| 1 | **✕ / Next / Finish did nothing** | `closeWizard()` called `modal('m-wizard').classList…` while `modal()` returned `undefined` → guaranteed `TypeError`. The dialog could never be dismissed and `POST /api/onboarding/done` was never sent, so new users were trapped in a wizard that reappeared on every reload. `modal()` now returns the element; `closeWizard()` is defensive and always persists the "done" flag. |
| 2 | **Backdrop click / Esc didn't persist dismissal** | Both paths now route through `closeWizard()`, so closing by any means stops the wizard from coming back. |
| 3 | **Bottom button pushed outside the viewport** | On 1366×768 laptops (and 125% scaling), `max-height:88vh` + inner scrolling hid "下一步 / 完成引导" below the fold — it looked like a dead button. The overlay now starts top-aligned with its own scroll, and each step's action bar is a sticky, opaque footer that is always visible. |
| 4 | **Step chips were inert** | Clicking a chip now jumps back to any step already reached; not-yet-reached steps stay locked. |
| 5 | **Failed key save still showed "done"** | Saving a self-hosted API key now aborts on failure with the button in a "saving…" state; an empty key focuses and highlights the input instead of just toasting. |
| 6 | **Default admin never saw the wizard** | The auto-login path evaluated `wizard.show` from the pre-login response (always `false`). Status is fetched again after login, and register/login now raise the wizard immediately. |

---

## 🛠️ Version 10.3.0 · Stability Overhaul & Diagnostics · 2026-11-03

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "10.3.0"`, `__codename__ = "鸿蒙始"`, `__codename_en__ = "Primordial Dawn"`)

### 🔧 Reliability & Output Quality

| # | Fix | Detail |
|---|-----|--------|
| 1 | **Windows rewrite always failed** | `draft_history` column migration only ran on first-time DB creation, so existing databases never received the `title` column. New drafts worked (no history row), every rewrite failed (needs history row). Migration now runs on the fast path plus a last-metre `ALTER TABLE` fallback. |
| 2 | **Storage vs. display separation** | Body text keeps Markdown in the database so WeChat HTML can render real `<strong>`; symbols are stripped only at plain-text exits (card images, XHS/Weibo/Toutiao/Zhihu, copy, raw). |
| 3 | **Stray `**` printed on card images** | The Pillow kicker was drawn without sanitising, so `**核心痛点**` landed on the PNG. Fixed, plus card HTML now maps `**bold**` to `<b>bold</b>`. |
| 4 | **Silent regressions from normalisation** | `# 标题` / `### 标题` normalised to `【标题】` broke every `startswith("# ")` / `startswith("### ")` parser — XHS title lost, card sections degraded. New `extract_leading_title()` and unified `is_section_heading()`; 9 call sites fixed. |
| 5 | **System diagnostics log** | Settings → 🩺 System Diagnostics: ring buffer + rotating file, env snapshot (OS/Python/encoding/writable dirs/`draft_history` columns), step-by-step rewrite tracing, auto-redaction of secrets, copy/save/filter/clear in the UI. |
| 6 | **Windows CI packaging** | Build scripts printed Chinese/emoji to a `cp1252` console and crashed the installer build. Stdout now reconfigured to UTF-8; installer version is injected via `/DMyAppVersion` instead of being hard-coded in the `.iss`. |

---

## 🚀 Version 10.2.1 · Native Application Installers (.exe, .dmg, .deb) · 2026-10-23

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "10.2.1"`, `__codename__ = "鸿蒙始"`, `__codename_en__ = "Primordial Dawn"`)

### 📦 Native Installer Milestone (Windows .exe / macOS .dmg / Linux .deb)

| # | Architecture Feature | Detail |
|---|----------------------|--------|
| 1 | **Windows Setup Installer (`.exe`)** | Professional Inno Setup 6 installer (`YIMU-Studio-Windows-Setup-v10.2.1.exe`). Wizard setup, installs to Programs, creates Desktop icon, Start Menu shortcuts, and uninstaller. |
| 2 | **macOS Disk Image (`.dmg`)** | Native Apple DMG image (`YIMU-Studio-macOS-v10.2.1.dmg`). Standard drag-to-Applications layout with bundled `一幕·YIMU 爆款工作室.app`. |
| 3 | **Linux System Package (`.deb`)** | Debian/Ubuntu package (`yimu-studio_10.2.1_amd64.deb`). Registers `/usr/bin/yimu-studio` and desktop application menu entry. |
| 4 | **3-Platform Matrix CI/CD** | GitHub Actions `.github/workflows/build-desktop-client.yml` builds all 3 native installers in parallel on Windows, macOS, and Linux runners. |

---

## 🎬 Version 10.2.0 · Zero-Config Standalone Desktop Client · 2026-10-23

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "10.2.0"`, `__codename__ = "鸿蒙始"`, `__codename_en__ = "Primordial Dawn"`)

### 🖥️ Cross-Platform Native Standalone Desktop Client Milestone (Win / Mac / Linux)

| # | Architecture Feature | Detail |
|---|----------------------|--------|
| 1 | **Native Desktop App Runner (`desktop.py`)** | Dual-engine runner: utilizes `pywebview` for 100% frameless/native desktop window with zero browser bars; auto-falls back to Chromium/Edge `--app` mode or default browser. Auto-terminates backend daemon on window close. |
| 2 | **Silent Windows Desktop Launcher (`一幕桌面客户端.vbs`)** | Launches directly into desktop window without any black console command prompt. Prioritizes bundled portable Python runtime (`runtime\pythonw.exe`). |
| 3 | **macOS & Linux Desktop Suites** | `一幕桌面客户端.command` (macOS double-click launcher), `一幕桌面客户端_linux.sh`, and `一幕桌面客户端.desktop` (freedesktop menu entry). |
| 4 | **Embedded Portable Runtime Architecture** | `一键启动.bat` and `一键升级.bat` Step 0 directly checks `runtime\python.exe`. Standalone desktop releases run completely self-contained with zero system Python installation or PATH configuration. |
| 5 | **Automated Desktop Bundler & CI Pipeline** | `scripts/build_desktop_client.py` and `.github/workflows/build-desktop-client.yml` for zero-friction release packaging. |

---

## 🛡️ Version 10.1.12 · Windows 7 to 11 Universal Architecture · 2026-10-23

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "10.1.12"`, `__codename__ = "鸿蒙始"`, `__codename_en__ = "Primordial Dawn"`)

### 🔧 Ultimate Windows Startup & Upgrade Resilience (Win7 / 8 / 8.1 / 10 / 11)

| # | Architecture Feature | Detail |
|---|----------------------|--------|
| 1 | **Static WindowsApps Isolation** | Never attempts to invoke 0-byte Store execution aliases on Windows 11; statically filters them before `CreateProcessW` can trigger a console crash. |
| 2 | **Direct Path First (27+ Paths)** | Exhaustively scans standard installation paths across `ProgramFiles`, `LocalAppData`, `C:\`, `D:\`, `E:\`, Anaconda, Miniconda for Python 3.9-3.12. |
| 3 | **Windows 7 Native Adaptation** | Detects NT 6.1 kernel, provides dedicated Windows 7 Python 3.10/3.11 download guidance, suppresses raster font `chcp` switching issues, and supports Python 3.9+. |
| 4 | **No-Flash Window Guarantee** | All error and exit branches are bounded by explicit `pause` and label jumps; console window remains permanently open for user inspection. |

---

## 🛡️ Version 10.1.11 · Cross-Platform Full-Chain Resilience · 2026-10-23

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "10.1.11"`, `__codename__ = "鸿蒙始"`, `__codename_en__ = "Primordial Dawn"`)

### 🔧 Full Cross-Platform Startup & Upgrade Audit & Zero-Dependency Updater

| # | Component | Enhancement Detail |
|---|-----------|-------------------|
| 1 | **`一键升级.bat`** | Aligned with `一键启动.bat`: added `python --version` dynamic execution check, discarded Microsoft Store 0-byte fake python, Python ≥ 3.10 verification, venv creation error trap with pause, and data/logs pre-warming. |
| 2 | **`core/updater.py`** | Decoupled from `core.llm` / `httpx` / `yaml`. Built-in pure stdlib `.env` parser guarantees 100% zero-dependency updater execution even in bare or broken environments. |
| 3 | **`一键启动_linux.sh`** | Injected `auto_heal_all_sqlite_databases()` prior to startup, ensuring database constraints and missing columns automatically self-heal. |
| 4 | **`一键升级_linux.sh`** | Optimized execution order (preferred `.venv` python) and integrated database self-healing. |
| 5 | **`一键启动.command`** | macOS startup script integrated with `auto_heal_all_sqlite_databases()`. |
| 6 | **`一键升级.command`** | macOS upgrade script integrated with multi-candidate Python interpreter search and database self-healing. |
| 7 | **`服务器一键部署.sh`** | Linux server production deployment integrated with `auto_heal_all_sqlite_databases()`. |

---

## 🛡️ Version 10.1.10 · Zero-Crash One-Click Start · 2026-10-23

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "10.1.10"`, `__codename__ = "鸿蒙始"`, `__codename_en__ = "Primordial Dawn"`)

### 🔧 Patch Notes · 一键启动 Windows 11 闪退彻底修复

**Root Cause Fixed** — Windows 11 machines without a real Python installation have a Microsoft Store `python.exe` placeholder (0-byte `ReparsePoint`) in `PATH`. The old `一键启动.bat` used `where python` which succeeds for this placeholder, then called `python -m venv` which triggered a Store redirect and silently crashed the CMD window with no error shown.

**Fixes Applied**:
| # | Fix | Detail |
|---|-----|--------|
| 1 | **Real-execution validation** | After `where python` succeeds, immediately run `python --version` — Store placeholders return non-zero, real Python returns 0 |
| 2 | **Python ≥ 3.10 version gate** | Validates `sys.version_info >= (3,10)` after finding an interpreter; gives a clear message if too old |
| 3 | **venv creation error trap** | Checks `errorlevel` after `python -m venv .venv`; on failure prints readable error + `pause` instead of silent exit |
| 4 | **pip install error trap** | Dependency install failures now pause with a readable error instead of silently aborting |
| 5 | **Auto `.env` creation** | If `.env` is missing, automatically copies from `.env.example` on startup |
| 6 | **Store alias guidance** | Error message for "Python not found" now explains the Store alias issue and how to disable it |
| 7 | **Expanded path scanning** | Also checks `%ProgramFiles%\Python3xx` directories |

**Files Changed**: `一键启动.bat`

---

## 🌌 Version 10.1.9 · Zero-Popup Silent Self-Healing Auto-Upgrade · 2026-10-22

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "10.1.9"`, `__codename__ = "鸿蒙始"`, `__codename_en__ = "Primordial Dawn"`)

- **Permanent Eradication of Windows Git Credential Manager Popups**:
  - Removed obsolete `git credential fill` execution: since the repository is 100% public open-source, all read and update operations execute anonymously without prompting for GitHub credentials.
  - Injected `_safe_git_env()` with `GIT_TERMINAL_PROMPT=0`, `GCM_INTERACTIVE=never`, `GIT_ASKPASS=""`, strictly disabling all GUI and terminal credential dialogs across Windows, macOS, and Linux.
- **Robust Multi-Tier Upgrade Fallback & Instant Synchronization**:
  - Seamless auto-fallback: if `git pull` encounters network blocks, branch conflicts, or missing Git on Windows, `perform_upgrade()` automatically falls back to downloading the latest Release ZIP archive from high-speed mirror channels (`github.com` -> `ghfast.top` -> `ghproxy.net`).
  - Safe data isolation: protected user configurations (`config.yaml`, `data/`, `.env`) from being overwritten during archive extractions.
  - Aligned Windows `一键升级.bat` with non-interactive flags, ensuring zero popups in both web UI and desktop batch environments.

---

## 🌌 Version 10.1.8 · Self-Healing Rewrite & Resilient Auto-Scoring · 2026-10-22

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "10.1.8"`, `__codename__ = "鸿蒙始"`, `__codename_en__ = "Primordial Dawn"`)

- **Permanent Fix for Workbench & Copilot Rewrite Failures**:
  - Upgraded `_parse_rewrite` into full self-healing mode: accurately parses Markdown bold prefixes (`**TITLE_WX:**`), headings (`### TITLE_WX`), Chinese brackets (`【微信标题】:`) and unformatted pure Markdown outputs.
  - Eradicated `RuntimeError("重写解析失败")`: when LLMs omit structural tags, the system intelligently extracts the lead sentence as title and the body as article text with 100% success.
  - Optimized rewrite latency & reliability: disabled redundant 5-image AI generation in `rewrite_draft_once` to reuse existing visual assets, slashing rewrite duration from 30s to 2s and preventing external image API timeouts.
- **Permanent Fix for Minimal Mode Missing Scores / Auto-Scoring Failure**:
  - Implemented missing `rewrite_with_feedback(draft_id, score_res)` in `core.judge` to eradicate `AttributeError` during automated quality improvement loops.
  - Implemented `_heuristic_draft_eval(draft)` fallback algorithm in `core.judge`, guaranteeing a valid 7-dimensional score even if LLM review calls timeout or produce invalid JSON.
  - Guaranteed database persistence of fallback scores in `core.copilot`: drafts are 100% saved with valid scores, eliminating `score: null` / `⚖️ 未评分` frontend badges.

---

## 🌌 Version 10.1.7 · Zero-Failure Foreign-Key Decoupled Auto-Heal & Windows Resilience · 2026-10-16

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "10.1.7"`, `__codename__ = "鸿蒙始"`, `__codename_en__ = "Primordial Dawn"`)

- **Exhaustive Root-Cause Fix for `CHECK constraint failed: ck_drafts_status`**:
  - Identified and fixed root cause where active implicit SQLite transactions blocked `PRAGMA foreign_keys=OFF`, causing `DROP TABLE drafts` to fail with `FOREIGN KEY constraint failed` due to `draft_history` references, silently aborting table rebuilds.
  - Implemented automatic transaction rollback and autocommit (`isolation_level = None`) mode during schema rebuilds, guaranteeing foreign key deactivation and 100% successful table reconstruction.
  - Added multi-stage fallback in `add_draft`: if constraint errors occur under legacy locked states, the system automatically falls back to compliant `'draft'` status and core column insertions, 100% eliminating runtime crashes.
  - Added startup and pre-copilot hook running database constraint self-healing automatically before message processing.
  - Updated frontend workbench draft count filter to count both `'preview'` and `'draft'` statuses seamlessly.

---

## 🌌 Version 10.1.6 · Ultimate Cross-Platform SQLite Auto-Heal & Robust Windows Sync · 2026-10-16

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "10.1.6"`, `__codename__ = "鸿蒙始"`, `__codename_en__ = "Primordial Dawn"`)

- **Bulletproof Root-Cause Resolution for `CHECK constraint failed: ck_drafts_status`**:
  - Eliminated silent table rebuild rollback caused when historical tables lacked `tenant_id` column during index recreation.
  - Implemented `STANDARD_DRAFT_COLUMNS` full-schema baseline ensuring all required modern columns (`tenant_id`, `platform`, `user_id`, `needs_review`) and zero CHECK constraints are always properly populated with safe defaults.
  - Added `auto_heal_all_sqlite_databases()` to automatically inspect and self-heal all `.db` database files in `data/` (`mediaflow.db`, `yimu.db`, etc.) on module import, startup, and upgrade.
  - Enhanced Windows `一键升级.bat` with 4-tier fallback: `git pull origin` -> `ghfast.top` mirror -> `ghproxy.net` mirror -> Release ZIP online archive extraction, guaranteeing 100% upgrade success on Windows under any network condition.
  - Added database constraint self-healing step directly into `一键启动.bat` and `一键升级.bat`.

---

## 🌌 Version 10.1.5 · Zero-Loss Database Auto-Heal & Draft Status Integrity · 2026-10-16

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "10.1.5"`, `__codename__ = "鸿蒙始"`, `__codename_en__ = "Primordial Dawn"`)

- **Permanent Fix for `CHECK constraint failed: ck_drafts_status`**:
  - Completely eradicated runtime `sqlite3.IntegrityError: CHECK constraint failed: ck_drafts_status` when drafting in Minimal Mode or transitioning draft lifecycle states (`preview`, `draft`, `pending_review`, `published`, `approved`, `failed`).
  - Implemented SQLite standard 12-step zero-loss table rebuild migration (`_auto_heal_drafts_check_constraint`) in `core.db.conn()` and `studio.db._migrate_missing_columns()`.
  - Seamlessly auto-heals legacy SQLite databases created prior to v10.1.5, preserving 100% of existing draft rows, titles, and histories without requiring manual user intervention or database resets.
  - Removed restrictive `CheckConstraint` on `Draft.status` in `studio.db_models.Draft` to decouple business status progression from static database DDL constraints.
  - Added triple-layer self-healing retry in `core.db.add_draft()` to guarantee 100% crash-free creation on all platforms.

---

## 🌌 Version 10.1.4 · Robust Dual-Mode Auto-Update & Draft Integrity Fix · 2026-10-16

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "10.1.4"`, `__codename__ = "鸿蒙始"`, `__codename_en__ = "Primordial Dawn"`)

- **Robust Windows & Cross-Platform Dual-Mode Auto-Updater**:
  - Solved Windows failure to auto-update when installed from GitHub Release ZIP (non-Git repo) by adding archive hot-patch download and extraction engine (`core/updater.py`).
  - Added multi-mirror fallback (`ghfast.top`, `ghproxy.net`) for domestic network acceleration, overcoming GitHub connection resets and timeouts.
  - Added port 8790 running process cleanup before upgrading to prevent Windows file locking and stale memory persistence.
  - Intercepted fake success messages: update scripts now strictly verify pull status and dynamically output actual upgraded version (`V10.1.4`).
- **Complete Fix for Drafts `platform` NOT NULL Constraint Crash**:
  - Added `server_default=""` and defaults across SQLAlchemy `Draft` model and SQLite schema.
  - Enhanced `core.db.add_draft` to explicitly populate `platform`, `tenant_id`, `updated_at`, and `needs_review`.
  - Added automatic column migration and empty default value healing in `core.db.conn()`.

---

## 🌌 Version 10.1 · Dynamic Versions Across All Pages (鸿蒙始 · 全端动态版本单一真源) · 2026-10-15

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "10.1"`, `__codename__ = "鸿蒙始"`, `__codename_en__ = "Primordial Dawn"`)

- **Dynamic Version Extraction Across All Pages (Single Source of Truth)**:
  - Eliminated all hardcoded version badges, static headers/footers, and manual floor versions (`floorVer`) across PC dashboard (`index.html`), mobile app (`mobile.html`), pricing page (`pages/pricing.html`), and admin pages (`users_admin.html`, `audit_admin.html`, `metrics`).
  - Introduced unified frontend dynamic version manager `web/static/js/version-sync.js` (`window.AppVersion`) that automatically synchronizes `document.title`, `.version-badge`, `[data-app-version]`, and ID containers from `/api/version` and `<meta name="app-version">`.
  - Backend template rendering pipeline (`render_dynamic_html`) automatically injects current `version.py` single-source-of-truth into HTML templates and SSR meta tags, preventing version drift and screen flicker.

---

## 🌌 Version 10.0.1 · Mobile & PC Unified Token Metric (鸿蒙始 · 双端统一度量) · 2026-10-15

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "10.0.1"`, `__codename__ = "鸿蒙始"`, `__codename_en__ = "Primordial Dawn"`)

- **Full-End Token Metric Unification (All Aligned to PC Single Source of Truth)**:
  - Mobile client (`web/templates/mobile.html`) now pulls tokens, credits consumed, total authorized credits, and tier display directly from `/api/billing/ui/me` and `/api/auth/me`.
  - Added real-time token & tier pill widget (`💎 算力: X Token | 档位`) to the mobile app header, matching PC's top navigation bar.
  - Eliminated legacy hardcoded static token numbers (e.g., `500,000 Token` and fallback `3000`) in mobile UI and user profiles.
  - Unified `/api/auth/me` payload to include `credits_left`, `credits_total`, `credits_used`, `tier_display`, and dynamic progress bar.

---

## 🌌 Version 10.0.0 · Big-Tech Clean Architecture & Full-Stack Unification (鸿蒙始 · Primordial Dawn) · 2026-10-15

> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "10.0.0"`, `__codename__ = "鸿蒙始"`, `__codename_en__ = "Primordial Dawn"`)

- **Clean Architecture 4-Layer Refactoring (`app/` · `domain/` · `infra/` · `web/`)**:
  - `app/`: Unified `RequestContext` dependency injection (`app/deps.py`), Pydantic v2 billing & order schemas (`app/schemas/billing.py`), and `/api/v10/health` architecture health probe (`app/routers/architecture.py`).
  - `domain/`: Unified `BillingService` facade (`domain/billing/service.py`), `ArticleQualityGate` & `normalize_score_100` (`domain/pipeline/article_pipeline.py`), `dedupe_wechat_html_images` (`domain/pipeline/image_pipeline.py`), and externalized YAML prompt registry (`domain/prompts/registry.py` & `templates.yaml`).
  - `infra/`: `StructuredLogger` with `trace_id`/`user_id` (`infra/logging.py`) and `BrowserPopupCircuitBreaker` single-popup guard (`infra/crawlers/popup_guard.py`).
  - `web/`: Extracted inline HTML pages from `web/admin.py` into `web/templates/pages/{pricing,users_admin,audit_admin}.html`, design system CSS tokens (`web/static/css/design-tokens.css`), and standalone locale dictionaries (`web/static/locales/{zh-CN,en-US}.json`).
- **Integrated `/pricing` Fixed Sidebar & End-to-End Purchase Closed Loop**:
  - Integrated `💎 套餐与价格` into the fixed left navigation sidebar (`#p-pricing` & `/pricing`) and connected the complete 4-step purchase, 1-step payment confirmation & code redemption, tier upgrade, cancellation, and refund lifecycle.
- **Engineering Standards & Architecture Guard (`pyproject.toml` & `tests/test_v10_architecture_guard.py`)**:
  - Added unified `pyproject.toml` and automated architecture guard tests locking V10.0.0 invariants.

---

## 🌟 Version 10.0.0 · Pristine Rhythm (澄音境 · 正文深度去噪与排版素简专项) · 2026-10-14

> **Milestone**: Full-Pipeline Text Denoising Engine + Anti-Clutter Symbol Cleansing + Strict Hashtag Boundary Guard + Cross-Platform Section Typography  
> **Codename**: 澄音境 (Pristine Rhythm · 素简澄澈，正文纯净)  
> **Slogan**: One Thought. One Scene. Infinite Worlds · Pristine Rhythm (一念起 一幕开 万象生 · 素简澄澈，正文纯净)  
> **Licensor**: yimu.hyipf.com  
> **Release Date**: 2026-10-14  
> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "10.0.0"`)  

### 🧹 1. 系统级正文深度去噪引擎 (`core/text_denoise.py`)
- **粗糙分割线彻底剔除**：自动识别并剥离独占一行的 `***`、`* * *`、`---`、`___`、`- - -` 分割线，消除排版断裂感；
- **星号降噪规范化**：将容易影响阅读的 `***加粗斜体***` 优雅降噪为标准 `**加粗**`，彻底清除孤立与残余的 `***` 杂质；
- **正文标题降噪与排版升级**：
  - 彻底终结正文充斥 `###`、`##` 等影响阅读观感的原始 Markdown 符号；
  - 中文序号标题（如 `### 一、核心观点`）平滑转换为自然编号；
  - 普通小节标题（如 `### 核心优势`）规范化转为高颜值中文方头括号 `【核心优势】`，兼顾阅读舒适感与视觉识别。

### 🏷️ 2. `#` 话题与标签严格边界守卫
- **用途严格收敛**：正文中约束 `#` 严格且仅能用于文末话题标签（如 `#自媒体 #AI爆款`）与成对社交话题（如 `#今日热点#`）；
- **孤立杂音清洗**：彻底清除正文句中混杂的孤立无意义 `#` 符号（如 `关于#AI 的讨论`、`第#1条建议`），无损还原清晰文本。

### 🎨 3. 多端排版引擎与配图智能对齐
- **排版引擎原生支持**：微信公众号、今日头条、知乎等渲染器全面兼容方头括号 `【...】` 与中文序号小节，自动赋予专属 `<h3>` 主题样式；
- **配图链路精准适配**：配图提取引擎与小节插图智能对齐无噪标题，图片精准绑定所属小节。

---

## 🌟 Version 10.0.0 · Pristine Mirror (澄澈镜 · 极简模式与全链路排版图片去重专项) · 2026-10-14

> **Milestone**: Full-Pipeline Image Deduplication for WeChat MP Typesetting + Unified Layout Rendering Contract + Self-Healing Draft Cache  
> **Codename**: 澄澈镜 (Pristine Mirror · 澄澈明镜，图文无瑕)  
> **Slogan**: One Thought. One Scene. Infinite Worlds · Pristine Mirror (一念起 一幕开 万象生 · 澄澈分明，绝无重复)  
> **Licensor**: yimu.hyipf.com  
> **Release Date**: 2026-10-14  
> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "10.0.0"`)  

### 🖼️ 1. 极简模式与全链路首次排版图片防重复彻底根治
- **三层防重过滤防线**：
  - **输入层 (`_dedupe_markdown_images`)**：在 Markdown 语法树注入与处理阶段，严格过滤同 URL 重复图片及连续相邻紧挨堆叠的图片标记；
  - **转换层 (`md_to_wechat_html`)**：解析正文提取已有图片集 `seen_img_urls`，修剪外部 `effective_images` 字典；单篇 HTML 输出严格保证规范化 URL 仅渲染一次，彻底终结正文与字典配图双写冲突；
  - **输出层 (`_dedupe_wechat_html_images`)**：针对微信公众号 HTML 输出全局正则扫描，自动清除重复 `<img>` 标签及空段落。
- **全平台多端排版契约统一收口**：
  - 将 `core.themes.md_to_wechat_html`、`core.imagegen`（成套生图与局部重绘）、`core.fission`（母稿派生）、`adapters.wechat_mp`、`web.admin` 等全部微信公众号排版调用统一路由至具有守卫能力的高阶 `core.layouter.render`。
- **草稿箱与分发预览自愈清洗**：
  - 接口 `GET /api/drafts/{did}/raw/wechat_mp` 增加历史缓存自愈机制，旧草稿在首次排版与二次查看时自动完成图片去重自愈与缓存重写。

---

## 🌟 Version 10.0.0 · Luminous Chronicles (浮光录 · 全栈精铸与架构贯通篇) · 2026-10-14

> **Milestone**: Full-Stack Security Hardening + BYOK/Free-Demo Pipeline Unification + 6D Persona Injection + 10x DB Speedup  
> **Codename**: 浮光录 (Luminous Chronicles · 浮光掠影，字字珠玑)  
> **Slogan**: One Thought. One Scene. Infinite Worlds · Luminous Chronicles (一念起 一幕开 万象生 · 浮光掠影，字字珠玑)  
> **Licensor**: yimu.hyipf.com  
> **Release Date**: 2026-10-14  
> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "10.0.0"`)  

### 🛡️ 1. Security & Reverse-Proxy Hardening
- **Reverse-Proxy Loopback Protection**: `_is_loopback` now validates `X-Forwarded-For` and `X-Real-IP` headers so cloud deployments behind Nginx/Caddy never mistake proxied internet traffic for localhost admin access.
- **Drive-by CSRF & Multi-Tab Cookie Stability**: `CSRFMiddleware` blocks cross-origin mutations even without session cookies, checks `yimu_session`, and reuses valid `csrf_token` cookies across tabs and preview iframes.
- **HTTP-Friendly CSP**: `upgrade-insecure-requests` is now emitted only on HTTPS requests, fixing asset loading on plain HTTP server deployments.
- **Nonce-Authenticated API Key Vault (`v2$`)**: `core/auth.py` encrypts user API keys with a 16-byte random nonce + HMAC-SHA256 keystream while retaining backward-compatible decryption for legacy keys.

### 🔗 2. Auth, Metering & BYOK Pipeline Unification
- **End-to-End `user_id` Propagation**: `core/agents.py` and `core/llm.py` automatically resolve `user_id` from request context, connecting personal API Vault keys and daily free-demo quotas to all creation workflows.
- **Zero-Deduction BYOK**: `require_credits` automatically waives platform credit deductions when the user has an active BYOK API key configured.
- **Unified V6/V7 Session Cookies**: Login and registration now issue both `mf_v6_token` and `yimu_session` cookies with cross-compatible HMAC verification, unlocking `/api/membership/me`, `/api/admin/launch_mode`, and `/api/admin/invites` from the Web UI.
- **Thread-Safe Metering**: `studio/llm_metering.py` protects JSON state with a re-entrant lock and prunes historical date keys automatically.

### ⚡ 3. Product, Performance & Operations Upgrades
- **6D Persona Auto-Injection**: Workspace 6D persona & voiceprint rules are automatically injected into writing, director, and ad-creative agents.
- **10x SQLite Connection Speedup**: `core/db.py:conn()` caches schema initialization per database file inode instead of running 40+ DDL/PRAGMA checks on every query.
- **Funnel & Scheduler Completeness**: Main registration and drafting flows now record `signup` and `first_draft_created` events and redeem `invite_code`; `core/scheduler.py` supports cross-hour 15-minute windows and persists daily execution state; `core/updater.py` preserves local `config.yaml` edits across `git pull`.

---

## 🌟 Version 9.3.2 · Free First, Pay Later (扶风翼 · Gale Wings) · 2026-10-14

> **Milestone**: Official-Channel Free Trial Quota + First-Run Onboarding Wizard + Dual Data-Access Unification  
> **Codename**: 扶风翼 (Gale Wings · 好风借力，振翅高飞，免费先行)  
> **Slogan**: One Thought. One Scene. Infinite Worlds · Gale Wings: Free First, Pay Later (一念起 一幕开 万象生 · 扶风振翅，免费先行)  
> **Licensor**: yimu.hyipf.com  
> **Release Date**: 2026-10-14  
> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "9.3.2"`)  
> **Release Policy**: Previous releases remain permanently frozen via Git tags. New releases upload directly with clear upgrade paths and comparative changelogs.

### 🎁 1. Official-Channel Free Trial Quota — First Success Before First Paywall
- **Daily Free Quota**: Every new user (Free tier) gets **3 free lightweight AI generations per day** via the `yimu_official` channel — **no API Key required**. Single-call output capped at `FREE_DEMO_MAX_OUTPUT_TOKENS` (512) to control cost; the quota resets at midnight local time (UTC+8).
- **Seamless Fallback to Billing**: Once the daily free quota is exhausted, calls automatically fall back to the standard compute-credit deduction path — identical behavior to the existing billing contract, including `InsufficientCreditsError` semantics.
- **Persistence**: Daily counters are persisted to `data/free_demo_calls.json` (git-ignored, billing state), so restarts do not reset the quota.
- **UI Visibility**: `GET /api/models/providers` and the official-channel summary now expose `free_demo.left_today` so the dashboard can show how many free calls remain today.

### 🚀 2. First-Run Onboarding Wizard (3-Step, 30 Seconds)
- **Show Condition**: Logged in AND onboarding not yet marked done AND no user-owned API Key configured (checked server-side in `GET /api/auth/status`).
- **Step 1 — Free Quota Awareness**: Explains the daily free trial and the 3,000-credit signup grant.
- **Step 2 — Choose Your Main Engine**: Either start on the official channel instantly (recommended, no Key) or add your own API Key (DeepSeek / OpenAI / Claude / 通义千问 / 硅基流动 / custom) via the existing encrypted Vault endpoint.
- **Step 3 — Done**: CTA to the Inspiration Generator. Closes the wizard at any time via `POST /api/onboarding/done`, which persists the dismissal to `data/user_onboarding_done.json` so it never nags again.
- **i18n**: All wizard copy registered in `i18n_dict.json` (1,835+ terms), zero Chinese residue in English mode.

### 🏛️ 3. Dual Data-Access Unification (P0 Debt Paydown)
- **Single ORM Source of Truth**: `users` and `user_api_keys` are now fully declared in `studio/db_models.py` (SQLAlchemy) with all V6-era columns (`plan`, `quota_used`, `quota_max`, `last_login`) and the `UserApiKey` model.
- **Raw-sqlite Self-Healing Demoted to Fallback**: `core/db.py:ensure_users_columns` is retained as an idempotent safety net; studio `init_db` no longer risks "no such column" crashes on fresh installs.
- **Time-Column Encoding Unified**: `users.created_at` / `users.last_login` / `user_api_keys.created_at` are now TEXT ISO-8601 columns via `FlexibleDateTime`; legacy float/epoch values are read-compatibly parsed, new writes are always ISO. No more mixed-encoding `fromisoformat` crashes.
- **Tests Updated**: `test_r3_monetization` now asserts the ORM schema *contains* the V6 columns (the bug is gone at the schema level, not just patched at runtime); `test_llm_metering` gains 5 new cases covering free-quota exhaustion, paid-tier exclusion, long-output exclusion, and left-today tracking.

### ⚖️ 4. Contract & Terminology Hygiene
- `POST /api/onboarding/done` registered in `docs/CONTRACT.md` route list (contract lock test passes).
- All new user-facing copy avoids internal jargon (术语检查门禁全绿).

---

## 🌟 Version 9.3.1 · Server One-Click Deploy & Production Daemon (万象融) · 2026-10-14

> **Milestone**: Full Production Server One-Click Deployer (`服务器一键部署.sh`), Systemd Daemon & Automated Releases  
> **Codename**: 万象融 (Cross-Platform Unified · 全域跨端，融通万象)  
> **Slogan**: One Thought. One Scene. Infinite Worlds · Cross-Platform Unified (一念起 一幕开 万象生 · 全域跨端)  
> **Licensor**: yimu.hyipf.com  
> **Release Date**: 2026-10-14  
> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "9.3.1"`)  
> **Release Policy**: Previous releases remain permanently frozen via Git tags. New releases upload directly with clear upgrade paths and comparative changelogs.

### 🖥️ 1. Production Server One-Click Deployer (`服务器一键部署.sh`)
- **Single-Line Remote Curl Execution**: Support immediate turn-key deployment on brand new bare-metal or cloud servers via `curl -fsSL https://raw.githubusercontent.com/yimuhub/yimu-baokuanstudio/main/服务器一键部署.sh | bash`.
- **Symlink Aliases**: Provided convenience symlinks `一键部署.sh` and `deploy.sh` pointing directly to `服务器一键部署.sh`.
- **Multi-Distribution Package Manager Auto-Detection**: Full auto-healing and installation of essential system packages (`git`, `curl`, `wget`, `python3`, `python3-venv`, `pip`, `ffmpeg`, `sqlite3`, `lsof`) on Debian/Ubuntu (`apt`), CentOS/RHEL/Rocky/Fedora (`dnf`/`yum`), Arch Linux (`pacman`), and Alpine Linux (`apk`).
- **Automated Virtualenv Isolation & Mirror Fallback**: Creates dedicated `.venv`, upgrades pip, and attempts ultra-fast PyPI mirror with automatic PyPI fallback.
- **Production Secrets Initialization & Auto-Migration**: Automatically generates cryptographically strong `YIMU_SECRET_KEY` (64-char hex) and random admin credentials, while preserving existing `.env` files and executing non-destructive SQLite/Postgres schema initialization.
- **Systemd Daemon Service Integration**: Creates and enables `/etc/systemd/system/yimu.service` for automatic boot-up startup, process restart supervision, and log streaming into `logs/web.out`.

### 🔄 2. Upstream Update Check & Tag Synchronization Hardening
- **Semver Regression Guard**: Hardened `core/updater.py` to prevent stale GitHub Release metadata from masking newer tags or local versions.
- **Immediate GitHub Release Synchronization**: Streamlined GitHub Releases creation pipeline to push V9.3.1 to the GitHub Release list immediately.

---

## 🌟 Version 9.3.0 · Cross-Platform Unified (万象融) · 2026-10-13

> **Milestone**: Native Linux Production Engine, Versionless Cross-Platform Launch Suites & Automated GitHub Releases  
> **Codename**: 万象融 (Cross-Platform Unified · 全域跨端，融通万象)  
> **Slogan**: One Thought. One Scene. Infinite Worlds · Cross-Platform Unified (一念起 一幕开 万象生 · 全域跨端)  
> **Licensor**: yimu.hyipf.com  
> **Release Date**: 2026-10-13  
> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "9.3.0"`)  
> **Release Policy**: Previous releases remain permanently frozen via Git tags. New releases upload directly with clear upgrade paths and comparative changelogs.

### 🐧 1. Native Linux Production Engine & Cloud Daemon Supervisor
- **Native Production Script (`一键启动_linux.sh`)**: Built-in support for Ubuntu, Debian, CentOS, RHEL, Arch, and Alpine with automated virtual environment provisioning, multi-thread uvicorn daemonization, port conflict resolution, external IP resolution, and system status health check (`status`, `logs`, `restart`, `stop`).
- **Linux Upgrade Assistant (`一键升级_linux.sh`)**: Seamless Git branch pull, pip dependency alignment, database structure migrations, and zero-downtime hot reloading.

### ⚡ 2. Versionless Clean Cross-Platform Launchers
- Deprecated and removed legacy numbered launch scripts (e.g. `*V8.bat`, `*V8.command`).
- Standardized cross-platform entry points without version suffixes:
  - Windows: `一键启动.bat` / `一键升级.bat`
  - macOS: `一键启动.command` / `一键升级.command`
  - Linux: `一键启动_linux.sh` / `一键升级_linux.sh`
  - Universal Unix: `一键启动.sh` / `一键升级.sh`

### 🚀 3. Automated Instant GitHub Releases Synchronization
- Integrated automated GitHub Release workflows and REST API sync pipelines, ensuring every code commit and version push instantly populates GitHub Releases list.
- Cleaned up legacy historical version labels and unified whole codebase to modern standard.

---

## 🌟 Version 9.2.0 · Divine Forge (天工开) · 2026-10-13

> **Milestone**: Custom Distribution Platforms & Agent Layout Skill Distillation Hub  
> **Codename**: 天工开 (Divine Forge · 巧夺天工，开物成务)  
> **Slogan**: One Thought. One Scene. Infinite Worlds · Divine Forge (一念起 一幕开 万象生 · 天工开物)  
> **Licensor**: yimu.hyipf.com  
> **Release Date**: 2026-10-13  
> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "9.2.0"`)  
> **Release Policy**: Previous releases remain permanently frozen via Git tags. New releases upload directly with clear upgrade paths and comparative changelogs.

### 🌐 1. Custom Content Distribution Platform & Agent Layout Skills Hub
- **Custom Platform Management**: Configure any third-party or vertical content platform URLs directly in Profile Center (`#p-profile`).
- **Smart URL Detection**: Instant detection of platform name, domain, and icon from any URL.
- **Toutiao Feed Layout Standard**: Defaults to Toutiao high-density feed layout specifications (bold headlines, red accents, highlighted quote cards).
- **Agent Layout Skill Distillation**: Enter any sample article URL; the Agent analyzes and extracts visual layout styling rules (fonts, margins, quotes, palettes) into an executable Agent Layout Skill with live preview.

### 🛡️ 2. Brand Translation Purity & Lock
- Eliminated erroneous reverse translations that caused "一幕·一幕", guaranteeing strict brand presentation as **一幕·YIMU** in Chinese mode.
- Cleaned up top navigation on `/releases` page by removing commercial pricing menus for a pure release showcase.

---

## 🌟 Version 9.1.1 · Infinite Worlds (万象生) · 2026-10-13

> **Milestone**: Complete 1,768 UI Terms Zero-Residue Bilingual Engine & Deep Subview Purity  
> **Codename**: 万象生 (Infinite Worlds)  
> **Slogan**: One Thought. One Scene. Infinite Worlds. (一念起 · 一幕开 · 万象生)  
> **Licensor**: yimu.hyipf.com  
> **Release Date**: 2026-10-13  
> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "9.1.1"`)  
> **Release Policy**: Previous releases (e.g. `v9.1.0`, `v9.0.0`, `v8.3.33`, `v8.3.2`) remain permanently frozen via Git tags. New releases upload directly with clear upgrade paths and comparative changelogs.

### 🌐 1. Complete Zero-Residue Bilingual Engine (全站 1,768 词条零残留双语引擎)
- **1,768 Terms Comprehensive Dictionary**: Scanned and cataloged 100% of all UI nodes across primary navigation, secondary sub-tabs, drawers, modals, buttons, options, alerts, and tooltips, achieving **0.0% residual Chinese** in English mode.
- **Bidirectional Lossless Reversibility**: Built-in `_orig_zh` caching, $O(1)$ `EXACT_MAP`, `PHRASE_LIST`, and `REVERSE_PHRASE_LIST` guarantee that switching back to Chinese restores exact native text without distortion.
- **Dynamic Title & Subview Synchronization**: Primary menu clicks, sub-tabs (`switchSubTab`), modals, and MutationObservers instantly update language bindings at runtime.

### 🔄 2. Single Source of Truth Upgrade to 9.1.1
- Unified single source of truth across all modules, templates, headers, docstrings, licenses, and contracts to `V9.1.1` / `9.1.1`.

---

## 🌟 Version 9.1.0 · Infinite Worlds (万象生) · 2026-10-13

> **Milestone**: Full i18n Bilingual Unification & GitHub Releases Integration  
> **Codename**: 万象生 (Infinite Worlds)  
> **Slogan**: One Thought. One Scene. Infinite Worlds. (一念起 · 一幕开 · 万象生)  
> **Licensor**: yimu.hyipf.com  
> **Release Date**: 2026-10-13  
> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "9.1.0"`)  
> **Release Policy**: Previous releases (e.g. `v9.0.0`, `v8.3.33`, `v8.3.2`) remain permanently frozen via Git tags. New releases upload directly with clear upgrade paths and comparative changelogs.

### 🌐 1. Full i18n Bilingual Unification (全站中英文绝对统一)
- **100% Pure English Mode**: When switched to English, all UI text, modals, placeholders, titles, metrics, tooltips, and prompts become 100% pure English. No half-Chinese/half-English state is permitted.
- **100% Pure Chinese Mode**: When switched to Chinese, all UI content displays 100% pure natural Chinese.
- **Zero Inconsistency**: Automated DOM text walker and bidirectional dictionaries enforce complete coverage across all dynamic and static views.

### 📦 2. GitHub Releases Integration (GitHub Releases 官方发布展示)
- Fully published official releases via GitHub REST API for all version tags (`v9.1.0`, `v9.0.0`, `v8.3.33`, `v8.3.2`).
- Installed `/releases` and `/api/releases` endpoints showcasing interactive changelogs and version evolution matrices.

### 🔄 3. Code-Wide Version Unification (全仓版本号统一)
- Unified single source of truth across all modules, templates, headers, docstrings, licenses, and contracts to `V9.1.0` / `9.1.0`.

---

## 🏷️ Version 9.0.0 · Infinite Worlds (万象生) · 2026-10-13

> **Milestone**: 2K Crystal-Clear Image Engine & Global i18n Launch  
> **Codename**: 万象生 (Infinite Worlds)  
> **Slogan**: One Thought. One Scene. Infinite Worlds. (一念起 · 一幕开 · 万象生)  
> **Licensor**: yimu.hyipf.com  
> **Release Date**: 2026-10-13  
> **Single Source of Truth**: [`version.py`](version.py) (`__version__ = "9.0.0"`)  

### 📊 Release Comparison Matrix: V8.3.33 vs V9.0.0

| Dimension | V8.3.33 (Archived Stable Release) | V9.0.0 (Latest Major Milestone) | Evolution & Impact |
|---|---|---|---|
| **Image Resolution** | 1024x1024 (Standard 1K) | **2048x1152 / 1152x2048 / 2048x2048 (2K)** | 200% resolution boost, ultra-sharp detail |
| **Atmospheric Clarity** | Prone to foggy / smoky AI haze | **Zero-Haze Crystal Prompt Pipeline** | Hardened negative prompting, vivid saturation |
| **Image Model Alignment**| Standard fallback logic | **Agnes Model Contract Specialization** | Strict size normalization, resilient 400 recovery |
| **Billing & Compute UI** | Split topbar buttons & external links | **Unified Billing & Compute Capsule** | Deep consolidation of credits, pricing & CDKEY |
| **Internationalization** | Simplified Chinese only | **Dual-Engine i18n (English & Chinese)** | Hot toggle on Desktop & Mobile, pure EN README |
| **Account & Security** | Manual auth sync | **Self-Service Password Change** | Integrated into Profile & Auth modals |
| **GitHub Release Tag** | `git checkout v8.3.33` (Frozen) | `git checkout v9.0.0` (Latest) | Distinct release archives on GitHub |

### 🎬 1. 2K Crystal-Clear Visual Storyboarding & Zero-Haze Prompting
- **Native 2K Resolution by Default**: Articles and inspirations now default to pristine 2K canvas dimensions (`2048x1152` landscape for WeChat/News, `1152x2048` vertical for RED/Mobile, and `2048x2048` square).
- **Agnes Model Optimization & Defogging Filter**:
  - Integrated zero-haze transparent prompt engineering (`crystal-clear sharp focus, vibrant saturated colors, crisp details, zero haze`).
  - Proactively blocks hazy, foggy, smoky, blurry artifacts that previously caused dull, plastic visual aesthetics.
  - Hardened fallback mechanism with graceful dimension handling compliant with strict upstream image APIs.
- **Cinematic Read-First Storyboard Law**: Visual Agent reads article prose end-to-end before dispatching image generation, achieving over 95% semantic consistency between copy and visual artwork.

### 💎 2. Unified Commercial Billing & Compute Portal
- **Consolidated Entry Point**: Merged the compute token balance and membership tier status into one unified pill in the top navigation bar.
- **One-Stop Modal**: Direct access to plan pricing, credit breakdown, capacity estimations, and activation CDKEY redemption from a single modal.
- **De-cluttered Topbar**: Removed legacy redundant standalone release links and unneeded upgrade overview pages for a cleaner, modern creator workspace.

### 🌐 3. Global Bilingual Internationalization (i18n Engine)
- **Instant Hot-Toggle**: Seamlessly switch between **English** and **简体中文 (Simplified Chinese)** via the `🌐` button on both Desktop and Mobile navigation headers without reloading the page.
- **Persistent Storage**: Language selection is saved locally via `localStorage('yimu_lang')` and dispatches `yimu_lang_changed` events across the DOM.
- **Bilingual Documentation**: Shipped complete English documentation (`README.md`) alongside Chinese (`README_ZH.md`).

### 🔐 4. Account Security & Creator Persona
- **Self-Service Password Management**: Added secure password change workflow (`POST /api/auth/change_password`) directly in the Profile Center and Auth Modal.
- **6-Dimensional Creator Persona**: Integrated digital voiceprint, audience profile, and tone-of-voice settings with live agent prompt synthesis.

### 🧪 5. Quality & CI Verification
- **Test Suite Alignment**: 429+ automated tests and canary test suites verified with 100% pass rate.
- **4-Tier CI Gateways**: All 4 guardrail stages passing in `bash ci.sh`.

---

## 🏷️ Version 8.3.33 · 星河引 (Galactic Beacon) · 2026-10-13
- Deep integration of Membership and Token Ledger into the Personal Profile Center.
- Interactive plan cards in billing modals with real-time API quote loading.
- Gateway routing stability fixes.

---

## 🏷️ Version 8.3.2 · 视觉大跃迁 (Visual Quantum Leap) · 2026-10-12
- Introduction of 10 Cinematic Visual Aesthetic Presets (Documentary, Swiss Minimal, Cyberpunk, Anime, etc.).
- Conversational visual style hot-swapping via creator Copilot.
- Xiaohongshu 5-act panoramic frosted glass card compilation engine.

---

<div align="center">
  <sub>Copyright © 2026 <a href="https://yimu.hyipf.com">yimu.hyipf.com</a> · All rights reserved.</sub>
</div>

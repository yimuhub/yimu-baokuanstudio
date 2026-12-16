# 🛠️ 一幕·YIMU 爆款工作室 · 项目开发指南与版本专属命名规范
# YIMU Studio · Developer Guide & Version Naming Registry

> **版权主体 / Licensor**: [yimu.hyipf.com](https://yimu.hyipf.com)  
> **开源许可证 / License**: Business Source License 1.1 (BUSL-1.1)  
> **官方主页 / Website**: https://yimu.hyipf.com  

---

## 目录 (Table of Contents)
1. [项目开发概述 (Overview)](#1-项目开发概述-overview)
2. [本地快速开发与调试 (Quick Start & Dev Env)](#2-本地快速开发与调试-quick-start--dev-env)
3. [核心架构与代码规范 (Architecture & Conventions)](#3-核心架构与代码规范-architecture--conventions)
4. [质量保障与持续集成 CI 门禁 (CI & Quality Gateways)](#4-质量保障与持续集成-ci-门禁-ci--quality-gateways)
5. [版本专属命名哲学与规范体系 (Version Naming System)](#5-版本专属命名哲学与规范体系-version-naming-system)
6. [全景版本代号规划库（绝不重复 · 寓意吉祥）](#6-全景版本代号规划库绝不重复--寓意吉祥)

---

## 1. 项目开发概述 (Overview)

「一幕·YIMU 爆款工作室」是面向自媒体创作者与内容团队的「爆款基因 × 可进化 Skill 平台」+ 全网图文多发与图文转短视频引擎（内部集成兼容 OpenAI 的 Token 算力供给服务，升级路线详见 [`UPGRADE_PLAN.md`](UPGRADE_PLAN.md)）。

### 核心设计原则
1. **纯净发布原则 (Pure Release Policy)**：GitHub 仓库主分支与主页仅保留生产级纯净代码与官方文档，所有内部研讨、草稿记录、过程评审一律过滤，保持仓库极致专业。
2. **单一真源铁律 (Single Source of Truth)**：全仓版本号以根目录 [`version.py`](version.py) 的 `__version__` 为唯一基准，严禁任何业务代码硬编码次级版本。
3. **版本线锁定铁律 (Version Line Lock，v15.0.0 起生效)**：主版本锁定 **V15**，日常迭代一律在 `15.x.y` 内小版本递增；主版本跳升仅限开发者书面申请并修订 [`VERSION_POLICY.md`](VERSION_POLICY.md)。发版前必须 `git fetch --tags && git pull`，落后工作区禁止发版。详见 [`VERSION_POLICY.md`](VERSION_POLICY.md)《版本号管理规范》。
4. **影视级分镜铁律 (Cinematic Storyboarding Law)**：AI 视觉生成严禁粗暴盲盒出图，必须坚持“先通读全文、再总结镜头情绪、段落 1:1 精准回填”的视听语言标准。
5. **全域多语言纯净性 (i18n Purity)**：中英文模式之间绝对纯净切换，英文模式下中文残留数严格为 0，中文模式下还原纯正自然表达。

---

## 2. 本地快速开发与调试 (Quick Start & Dev Env)

### 环境依赖
- Python 3.11+ (服务端推荐 3.12.x；桌面离线包构建内置 3.11；启动脚本兼容 3.9+)
- Node.js (可选，仅用于部分前端资源压缩打包)
- Git 2.30+

### 一键搭建
```bash
# 1. 克隆纯净仓库
git clone https://github.com/yimuhub/yimu-baokuanstudio.git
cd yimu-baokuanstudio

# 2. 创建并激活虚拟环境
python3.12 -m venv .venv
source .venv/bin/activate  # macOS / Linux
# 或 .venv\Scripts\activate  # Windows

# 3. 安装全量生产与开发依赖
pip install -r requirements.txt

# 4. 配置环境变量 (参考 .env.example)
cp .env.example .env

# 5. 启动本地开发服务 (支持热重载；口令请换成高强度随机值)
env YIMU_ADMIN_PASSWORD=your-strong-admin-password \
    YIMU_SECRET_KEY=your_secret_key \
    python -m uvicorn web.admin:app --host 127.0.0.1 --port 8790 --reload
```

---

## 3. 核心架构与代码规范 (Architecture & Conventions)

```
yimu-baokuanstudio/
├── version.py              # ⭐ 全仓版本号单一真源 (__version__, __codename__)
├── UPGRADE_PLAN.md         # ⭐ 战略校准与功能升级路线图
├── skills/                 # ⭐ 爆款基因库与可进化 Skill 规则资产
├── gateway/                # 内部 Token 中转与算力供给模块（OpenAI 兼容协议、限速）
├── studio/                 # 核心业务服务：多平台流水线、会员计费、任务调度
├── core/                   # 基础设施：LLM 调度、技能自进化、排版/视觉/转视频引擎、安全中间件
├── web/                    # Web 前端与后台：FastAPI 端点、静态资源、HTML 模板
│   ├── static/js/          # 核心 JS 运行时（i18n.js, i18n_dict.json 等）
│   └── templates/          # PC 端 (index.html) 与 移动端 (mobile.html)
├── tests/                  # 自动化测试用例（全套回归、真活探针与双向契约门禁）
├── docs/                   # 官方技术文档（系统功能说明书、接口契约等）
├── scripts/                # 自动化发版、Releases 同步等工程脚本
├── ci.sh                   # ⭐ 一键 CI 五道门禁检验脚本
├── LICENSE                 # BSL 1.1 开源代码源许可证
├── README.md               # 官方纯英文说明文档
└── README_EN.md            # English documentation（README.md 为中文默认）
```

---

## 4. 质量保障与持续集成 CI 门禁 (CI & Quality Gateways)

提交任何代码到主分支前，**必须执行且 100% 通过** `bash ci.sh` 四道门禁：

```bash
bash ci.sh
```

| 门禁关卡 | 检查项目 | 判据与要求 |
|---|---|---|
| **Gate 1** | **自动化单元与业务测试** | 439 项 pytest 覆盖率测试全部 PASS，无任何失败 |
| **Gate 2** | **真活实体探针** | 语音合成与网关路由真实产物校验，严禁伪造测试 |
| **Gate 3** | **术语与用户文案审查** | 严防内部黑话、占位符或未完成标记暴露至客户端 |
| **Gate 4** | **密钥与凭证安全审计** | 严禁任何硬编码 API Key、私钥或敏感隐私凭据入库 |

---

## 5. 版本专属命名哲学与规范体系 (Version Naming System)

为赋予每个版本鲜明的生命力与文化厚度，一幕·YIMU 团队确立了**「三字东方影视与宇宙意象」**的专属版本命名体系：

### 核心规则
1. **全域唯一，永不重复**：每一个小版本号（如 9.1.0、9.1.1）及后续大版本（如 9.2、9.3、10.0）均配发专有专属代号，已用代号永久归档，后续更新绝不重用。
2. **寓意深远吉祥**：代号必须蕴含开创、生机、高远、澄澈、通透等正向寓意，体现视觉与思想的升华。
3. **技术特性呼应**：代号须与该版本主攻的核心功能、技术突破或用户体验飞跃紧密契合。
4. **中英双语对齐**：每个中文代号配发电影质感英文译名，同步呈现于 GitHub Releases 与全屏演进展台中。

---

## 6. 全景版本代号规划库（绝不重复 · 寓意吉祥）

### 📜 历史与当前已发布版本谱系 (Historical & Active)

| 版本号 | 专属中文代号 | 英文代号 | 寓意释义 | 里程碑技术特性 | 状态 |
|:---:|:---:|:---:|:---|:---|:---:|
| **V8.2.x** | **星河引** | Galactic Beacon | 汇聚灵感，引星入河 | 数字人形象记忆库与多通道声音克隆 | 归档 |
| **V8.3.2** | **智瞳境** | Vision Eye | 慧眼识珠，分镜天成 | 影视短剧分镜配图与十大美学风格预设 | 归档 |
| **V8.3.33** | **灵犀汇** | Unified Mind | 心有灵犀，身份归一 | 独立个人中心与算力账本强一致整合 | 归档 |
| **V9.0.0** | **万象生** | Infinite Worlds | 一念起·一幕开·万象生 | 原生 2K 影视超清生图与全站中英双语国际化 | 归档 |
| **V9.1.0** | **凌云破** | Soaring Sky | 扶摇直上，破壁出新 | 全站纯英/纯中绝对统一与 Agnes 协议归一 | 归档 |
| **V9.1.1** | **流光澈** | Crystal Clarity | 流光溢彩，至真至澈 | 1,768 词条全域双语零残留与全系统弹窗覆盖 | 归档 |
| **V9.2.0** | **天工开** | Divine Forge | 巧夺天工，开物成务 | 自定义内容分发派生平台 · Agent 智能排版技能中枢 · 全域一幕·YIMU 纯净锁定 | 归档 |
| **V9.3.2** | **扶风翼** | Gale Wings | 好风借力，振翅高飞 | 官方通道免费体验额度与首次登录引导（免费先行） | 归档 |
| **V10.0.0** | **回响曲** | Echo Melody | 念念不忘，必有回响 | `/pricing` 深度融入系统固定侧栏、全流程购买核销闭环、百分制评分统一与80+自动重写 | 归档 |
| **V9.4.4** | **澄澈镜** | Pristine Mirror | 澄澈分明，绝无重复 | 极简模式与全链路首次排版图片防重复彻底根治、三层去重闭环与排版契约统一 | 归档 |
| **V10.0.0** | **鸿蒙始** | Primordial Dawn | 天地初开，全新纪元 | 大厂级 Clean Architecture 四层架构重塑、`/pricing` 固定侧栏融合与全流程购买闭环 | **当前最新** |

---

### 🚀 未来大版本与小版本专属规划库 (Future Master Registry)
> *注：后续每个小版本发布时，按照功能特性从下方规划表中按序选用，每个代号一经启用即永久锁定。*

#### 🪐 9.2 系列：多模态影音工坊与智能自动化
| 规划版本 | 专属中文代号 | 英文代号 | 寓意释义 | 规划方向 |
|:---:|:---:|:---:|:---|:---|
| **V9.2.1** | **织锦篇** | Brocade Weaver | 锦绣文章，丝丝入扣 | 长文分镜细节多机位智能缝合 |
| **V9.2.2** | **点睛笔** | Dragon's Touch | 画龙点睛，妙笔生花 | AI 视觉微调重绘与局部画质增强 |

#### 🪐 9.3 系列：自媒体爆款矩阵与多端协同分发
| 规划版本 | 专属中文代号 | 英文代号 | 寓意释义 | 规划方向 |
|:---:|:---:|:---:|:---|:---|
| **V9.3.0** | **青云志** | Ambition Peak | 志存高远，平步青云 | 矩阵化多账号自动同步与分发中枢 |
| **V9.3.1** | **万象融** | Cross-Platform Unified | 融通万象，全域跨端 | 服务器生产级一键部署与 Systemd 守护 |
| **V9.3.2** | **扶风翼** | Gale Wings | 好风借力，振翅高飞 | 官方通道免费体验额度与首次登录引导（免费先行） |

#### 🪐 9.4 系列：长篇故事结构与叙事张力引擎
| 规划版本 | 专属中文代号 | 英文代号 | 寓意释义 | 规划方向 |
|:---:|:---:|:---:|:---|:---|
| **V10.0.0** | **浮光录** | Luminous Chronicles | 浮光掠影，字字珠玑 | 8 幕微短剧剧本冲突编排与深度改写 |
| **V10.0.0** | **沉影吟** | Shadow Rhythm | 光影沉醉，情动于中 | 台词情绪声学与配乐节奏自适应对齐 |
| **V10.0.0** | **回响曲** | Echo Melody | 念念不忘，必有回响 | 读者留存度与情绪峰终体验模型优化 |

#### 🪐 9.5 系列：全网热榜监控与实时爆款雷达
| 规划版本 | 专属中文代号 | 英文代号 | 寓意释义 | 规划方向 |
|:---:|:---:|:---:|:---|:---|
| **V9.5.0** | **苍穹变** | Celestial Surge | 风云际会，气吞苍穹 | 全网各大平台热搜热榜实时感知与提炼 |
| **V9.5.1** | **惊雷动** | Thunder Bloom | 平地惊雷，声振寰宇 | 突发爆款新闻题材秒级成稿引擎 |
| **V9.5.2** | **聚澜川** | Torrent Confluence | 万流归海，汇聚成澜 | 垂直领域高质量知识库与 RAG 深度检索 |

#### 🪐 9.6 系列：高保真数字人与美学品鉴中枢
| 规划版本 | 专属中文代号 | 英文代号 | 寓意释义 | 规划方向 |
|:---:|:---:|:---:|:---|:---|
| **V9.6.0** | **瑶台镜** | Jade Mirror | 明镜高悬，至臻至美 | 4K 级数字人唇形同步与超写实肢体表现 |
| **V9.6.1** | **凝脂珀** | Amber Glow | 温润如玉，光泽内蕴 | 电影级色彩调色风格滤镜库深度丰富 |
| **V9.6.2** | **照影台** | Reflective Dais | 顾盼生辉，神形兼备 | 6 维创作者虚拟分身记忆持续进化 |

#### 🪐 9.7 系列：企业级架构与高可用分布式集群
| 规划版本 | 专属中文代号 | 英文代号 | 寓意释义 | 规划方向 |
|:---:|:---:|:---:|:---|:---|
| **V9.7.0** | **紫极天** | Imperial Zenith | 紫气东来，品质顶峰 | 多租户隔离企业级集群与云原生支持 |
| **V9.7.1** | **泰山安** | Granite Steady | 稳若泰山，坚不可摧 | 异地容灾冷备与网关高并发削峰填谷 |
| **V9.7.2** | **磐石基** | Bedrock Anchor | 坚如磐石，万仞不动 | 敏感词与合规安全检测全链路零延时 |

#### 🪐 9.8 系列：智能合规与自主进化评测
| 规划版本 | 专属中文代号 | 英文代号 | 寓意释义 | 规划方向 |
|:---:|:---:|:---:|:---|:---|
| **V9.8.0** | **乾坤定** | Cosmic Harmony | 乾坤底定，全能自洽 | 7 维爆款质量评分与自蒸馏反馈回路 |
| **V9.8.1** | **衡天尺** | Celestial Scale | 尺度精准，法度森严 | 各主流平台发布风控模型深度动态适配 |
| **V9.8.2** | **守一真** | Pure Essence | 坚守初心，返璞归真 | 内容原创度雷达与洗稿风险杜绝系统 |

#### 🪐 9.9 系列：全球化全语种出海创作矩阵
| 规划版本 | 专属中文代号 | 英文代号 | 寓意释义 | 规划方向 |
|:---:|:---:|:---:|:---|:---|
| **V9.9.0** | **踏浪行** | Wave Rider | 长风破浪，扬帆远航 | 多语言本土化文化适配与海外平台直连 |
| **V9.9.1** | **渡沧海** | Ocean Voyager | 沧海横流，方显英雄 | TikTok、YouTube Shorts 格式原生支持 |
| **V9.9.2** | **归潮引** | Tide Master | 潮起云涌，尽收眼底 | 跨语种热搜实时翻译与全球爆款选题对齐 |

#### 🌌 10.0 跨代里程碑：新一代自主智能体剧组网络
| 规划版本 | 专属中文代号 | 英文代号 | 寓意释义 | 规划方向 |
|:---:|:---:|:---:|:---|:---|
| **V10.0.0** | **鸿蒙始** | Primordial Dawn | 天地初开，全新纪元 | 全自主 Multi-Agent 影视短剧制片厂大模型体系 |
| **V10.1.0** | **烛龙照** | Dragon's Lumina | 烛照九幽，万物洞明 | 全链路多模态声画一体生成模型接入 |
| **V10.2.0** | **昆仑阙** | Kunlun Summit | 巍巍昆仑，冠绝苍穹 | 交互式生成短剧沙盒游戏引擎原生联动 |
| **V10.3.0** | **太虚引** | Void Nexus | 太虚无界，智意互融 | 沉浸式空间计算与全息分镜创作体验 |

---

## 7. 提交与合并规范 (Commit Guidelines)

为保障 GitHub 仓库纯净与专业性，所有 Commit Message 遵循统一的语义化规范：

```bash
feat(module): 新增核心功能
fix(module): 修复特定缺陷
docs(guide): 完善开发者或用户文档
refactor(module): 代码重构与性能优化
test(suite): 完善自动化测试用例
chore(build): 依赖更新或工程脚本维护
```

提交代码前请确认：
1. 运行 `bash ci.sh` 确保 4 道门禁 100% 全绿；
2. 杜绝任何中间草稿、审查纪要或临时文件提交到版本库；
3. 更新版本号时，严格同步 [`version.py`](version.py) 与本规划库中的专属代号。

---

## 8. 内置官方凭证（V15.8.1 机制）

### 机制说明

- **构建期注入**：`scripts/build_full_bundle.py` 从 `YIMU_OFFICIAL_BOOTSTRAP_KEY`（GitHub Actions Secret）
  读取官方 Key，生成结构化文件 `app/.bootstrap/official_credential.json`（含 `schema` / `bundle_id` /
  `version` / `platform` / `channel` / `base_url` / `issued_at` / `factory_credits` / `key`），权限 `0600`。
  仓库与源码里**绝不**存放任何真实可扣费 Key。
- **客户机零联网**：`scripts/first_run_bootstrap.py` 只读随包凭证或进程环境变量，
  **已彻底移除运行期 `POST /trial/claim` 设备试用凭证申领**。断网、官方网关不可达都不影响启动。
- **绝不覆盖用户 Key**：用户在「设置 → 模型服务」填过自备 API Key 后，自举一个字节都不动；
  敏感项一律写用户数据目录 `secrets.env`（0600），安装目录不留明文。
- **升级重新生成配额**：每个包有唯一 `bundle_id`（写入 `MANIFEST.json`）。换包时清零免费体验次数
  与 LLM 用量计数、把赠送额度补足到 200000，同时**保留**用户草稿、兑换码、消费历史、引导完成标记。
- **硬门禁**：`YIMU_REQUIRE_OFFICIAL_KEY=1` 时，缺凭证的构建直接失败；
  `scripts/verify_bundle.py` 还会校验来源枚举、凭证结构、`bundle_id` 一致性、`0600` 权限，
  并拒绝任何残留 `trial-claim` 的包。关闭门禁时仍可出包，但 `MANIFEST.official_key_source=unset`
  并打印明显告警。

### 管理员一次性启用（真实 Key 不进仓库）

```bash
# 1. 把专用官方 Key 写到一个本地文件（只有一行，切勿提交）
# 2. 写入 Secret 并开启硬门禁
python scripts/set_official_key.py --key-file /path/to/official_key.txt \
    --repo yimuhub/yimu-baokuanstudio
# 3. 之后任意一次 tag 触发的打包都会把凭证注入三平台安装包
#    临时关闭：python scripts/set_official_key.py --disable --repo yimuhub/yimu-baokuanstudio
```

等价的手工配置：仓库 `Settings → Secrets and variables → Actions` 中新增
Secret `YIMU_OFFICIAL_BOOTSTRAP_KEY` 与 Variable `YIMU_REQUIRE_OFFICIAL_KEY=1`。

> ⚠ **安全须知**：主库是公开仓库，Release 安装包任何人可下载，随包 Key 一定能被解包提取。
> 该 Key 必须是**专用、限额、可轮换**的官方推广 Key，并定期轮换；不要放主账号密钥。
> 若不便提供真实 Key，保持 `YIMU_REQUIRE_OFFICIAL_KEY=0` 即可正常出包，此时安装包不含内置 Key，
> 用户可在「设置 → 模型服务」填入自己的 API Key 后使用。

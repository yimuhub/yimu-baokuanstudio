<div align="center">

<img src="web/static/img/logo.png" alt="一幕·YIMU 爆款工作室 Logo" width="220" />

# 🎬 一幕·YIMU 爆款工作室 (YIMU Studio)

**面向自媒体创作者与内容团队的「爆款基因 × 可进化 Skill 平台」+ 全网图文一稿多发与图文转短视频引擎**

[![Version](https://img.shields.io/badge/version-15.12.0-orange.svg?style=flat-square)](version.py)
[![License: BSL 1.1](https://img.shields.io/badge/license-BUSL--1.1-blue.svg?style=flat-square)](LICENSE)
[![Licensor](https://img.shields.io/badge/%E8%AE%B8%E5%8F%AF%E6%96%B9-yimu.hyipf.com-0284c7.svg?style=flat-square)](https://yimu.hyipf.com)
[![Copyright](https://img.shields.io/badge/%E7%89%88%E6%9D%83%E5%BD%92%E5%B1%9E-%C2%A9%202026%20yimu.hyipf.com-orange.svg?style=flat-square)](https://yimu.hyipf.com)
[![Python](https://img.shields.io/badge/python-3.12+-green.svg?style=flat-square)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/framework-FastAPI-009688.svg?style=flat-square)](https://fastapi.tiangolo.com)
[![Platform](https://img.shields.io/badge/platform-macOS%20%7C%20Linux%20%7C%20Windows%20%7C%20Docker-blueviolet.svg?style=flat-square)](#-快速启动)
[![CI Status](https://img.shields.io/badge/CI-5%2F5%20Green-success.svg?style=flat-square)](ci.sh)

<p align="center">
  <b>一念起 · 一幕开 · 万象生</b><br>
  <i>One Thought. One Scene. Infinite Worlds.</i>
</p>

[English](README_EN.md) • **简体中文**

[🎯 升级方案](UPGRADE_PLAN.md) • [✨ 功能特性](#-核心特性矩阵) • [🚀 快速启动](#-快速启动) • [📖 系统说明书](docs/系统功能说明书.md) • [🏗️ 系统架构](#-系统架构) • [🛠️ 开发指南](DEVELOPMENT.md) • [📦 发行日志](RELEASES.md) • [📜 开源协议](#-开源许可与版权主体-license--copyright)

</div>

---

## 💡 为什么选择「一幕·YIMU」？

在当今内容创作与 AI 生成的时代，绝大多数 AI 写作工具普遍存在两大核心痛点：
1. **文案假大空、塑料感严重**：生成套话堆砌，缺乏深度论据与抓人眼球的黄金前 3 秒；
2. **配图与内容割裂脱节**：盲盒式生图，生成的图片与文章段落风马牛不相及，甚至出现廉价怪异的 AI 塑料感与灰蒙蒙的烟雾模糊感。

**一幕·YIMU** 围绕自媒体内容创作者与内容团队的真实增长闭环打造：
- **🧠 爆款基因提炼 × 可生长 Skill 技能平台**：内置精选爆款写作/运营/视觉技能库，支持用户自由**导入外部 Skill**、从爆文样本一键**萃取文风与结构基因**，并在日常创作改稿与复盘中**自我总结、自我进化**，让平台随使用越变越强；
- **📝 文字/图文主战场与全渠道一稿多发**：一套核心爆款母本 + 先通读全文后影视级分镜配图，秒级自动编译并面向 **微信公众号、今日头条、小红书、知乎、微博、X（Twitter）** 同步生产原生高质量图文与小红书磨砂卡片；
- **🎬 同源图文一键转短视频（一鱼多吃）**：弱化从零抽卡的重型生成，依托已完稿图文与现成配图，AI 自动提炼口播脚本并合成竖屏/横屏短视频，一键延展分发至 **抖音、快手、微信视频号、TikTok、YouTube**；
- **⚡ 幕后内部 Token 供给底座**：内嵌 OpenAI 兼容内部算力中转服务，让不愿折腾多方 API Key 的创作者充点即可开箱使用（高级用户亦可自备 Key）；
- **🌐 全球化双语原生引擎 (i18n)**：全站支持中英双语自由热切换，助力国内矩阵与海外 X / TikTok / YouTube 出海分发。

---

## ✨ 核心特性矩阵

### 1. 🧠 爆款基因提取 × 可进化 Skill 技能平台（核心引擎）
- **74+ 内置爆款基因 Skill**：覆盖热点拆解、标题赛马、去 AI 味、公众号深文、小红书种草、X 串推与口播脚本；
- **支持导入与文风基因蒸馏**：支持创建/导入自定义 Skill 或贴入爆款范文一键提炼可复用写作军规；
- **日常创作自主进化 (`user-evolving-habit`)**：持续从创作者的历史定稿与修改偏好中自我总结、沉淀个人专属创作技能。

### 2. 📝 全网爆款图文创作与 6 平台自适应分发
- **全网热点雷达与合规前置**：实时聚合热点并提炼事实论据，发布前自动经过内容安全词库拦截；
- **6 大文字平台原生编译与协同**：一键生成并适配 **微信公众号**（美学排版/草稿推送）、**今日头条**、**小红书**（3:4 磨砂毛玻璃卡片工坊）、**知乎**、**微博**、**X（Twitter Thread）**；
- **创作者 Copilot 与局部微创精修**：段落级定点改写与标题赛马，其余正文与排版毫厘不损。

### 3. 🎬 影视级分镜头配图与 2K 通透画质
- **先通读、再分镜、精回填**：彻底告别盲盒出图，Cover 为建立镜头，各节为叙事中景/特写，10 大视觉美学风格一键热切换；
- **图片赛马优选 + 零烟雾提示词管线**：2K 原生高清锐度增强，确保图文段落一一对应。

### 4. 📱 同源图文转短视频：一鱼多吃延展收割
- **图文母本直出短视频**：依托爆款图文资产提炼新闻快报/数字人口播/混剪故事等脚本，复用已有配图+Edge-TTS 配音+BGM 混音+字幕合成视频；
- **面向 5 大视频生态延展**：支持输出适配 **抖音、快手、微信视频号、TikTok、YouTube** 的竖屏/横屏视频，并支持一键导出剪映草稿进行精修（另保留分镜实验室能力供进阶探索）。

### 5. 🏛️ 多工作室空间隔离与幕后算力燃料供给
- 支持创建多个独立工作室（Workspace），隔离草稿、人设、技能与资产；
- 内部集成兼容 `/v1/chat/completions` 的 Token 中转服务与统一积分账本，为软件内创作者提供开箱即用的稳定算力供给。

---

## 🏗️ 系统架构

```mermaid
flowchart TD
    subgraph UI["交互展现层 (PC / Mobile 双端 · 中英双语)"]
        WebPC["🖥️ PC 创作者工作台"]
        WebMobile["📱 移动随身端"]
    end

    subgraph SkillCore["🧠 爆款基因 × 可进化 Skill 平台"]
        OfficialSkills["官方爆款 Skill 底座"]
        ImportSkills["外部导入 & 爆文基因萃取"]
        EvolveSkills["日常创作自我总结与进化"]
    end

    subgraph MainLoop["📝 主战引擎：多端图文创作与视频一鱼多吃"]
        CopilotCore["图文精创 & 2K 分镜配图"]
        LayoutCore["6 平台图文编译 (微信/头条/小红书/知乎/微博/X)"]
        VideoCore["图文转短视频一鱼多吃 (抖音/快手/视频号/TikTok/YouTube)"]
    end

    subgraph Infra["⚙️ 幕后基座与算力燃料"]
        TokenRelay["内部 Token 中转供给与账本"]
        Safety["合规拦截 & 多工作区存储隔离"]
    end

    UI --> SkillCore
    SkillCore --> MainLoop
    MainLoop --> Infra
```

---

## 🚀 快速启动

### 环境要求
- **Python**: 3.11+（服务端推荐 3.12+，桌面离线打包内置 3.11）
- **操作系统**: macOS / Linux / Windows
- **可选依赖**: ffmpeg（视频合成需要）

### 本地部署运行

```bash
# 1. 克隆仓库
git clone https://github.com/yimuhub/yimu-baokuanstudio.git
cd yimu-baokuanstudio

# 2. 创建并激活虚拟环境
python3.12 -m venv .venv
source .venv/bin/activate  # Windows 用户: .venv\Scripts\activate

# 3. 安装依赖包
pip install -r requirements.txt

# 4. 配置环境变量
cp .env.example .env
# 生成管理员口令（.env.example 里没有真实口令；留空或沿用 local-admin/admin/123456
# 会被后端判定为「未配置」，导致管理员登录被拒、本机免密也关闭）
python scripts/ensure_admin_password.py .env
# 其它密钥：编辑 .env 填写 YIMU_SECRET_KEY（或用 openssl rand -hex 32 生成）

# 5. 启动开发服务
python -m uvicorn web.admin:app --host 127.0.0.1 --port 8790
```

### 🖥️ 多端跨平台一键运行脚本 (免版本号)

- **macOS 用户**：直接双击运行根目录下的 `一键启动.command`（一键升级运行 `一键升级.command`）；
- **Windows 用户**：直接双击运行根目录下的 `一键启动.bat`（一键升级运行 `一键升级.bat`）；
- **Linux 桌面/服务器用户**：终端运行 `./一键启动_linux.sh`（一键升级运行 `./一键升级_linux.sh`）。

---

### 🌐 Linux 服务器生产级一键部署 (全新单行命令)

针对公网云服务器（Ubuntu / Debian / CentOS / Rocky / Alpine 等），支持通过一行命令全自动完成底层依赖安装、源码拉取、独立虚拟环境配置、随机高强度密钥生成、数据库迁移与 Systemd 开机自启：

```bash
# 全新裸服务器单行极速全自动部署
curl -fsSL https://raw.githubusercontent.com/yimuhub/yimu-baokuanstudio/main/服务器一键部署.sh | bash

# 或在已检出仓库内直接运行：
chmod +x 服务器一键部署.sh && ./服务器一键部署.sh
```

启动完成后，打开浏览器访问：**`http://127.0.0.1:8790/`**（默认管理员密码见 `.env` 设置）。

---

### Docker 容器化启动

```bash
cp deploy/cloud/env.example .env   # 先设置管理口令 YIMU_ADMIN_PASSWORD(必填)
docker compose up -d --build
```

数据持久化、升级与反向代理等完整说明见 **[deploy/cloud/README.md](deploy/cloud/README.md)**。

---

## 🧪 持续集成与质量测试

本项目具备完善的工程化测试与五道防线门禁：

```bash
bash ci.sh
```

- ✅ **第 1 步**：全量单元与回归测试（`pytest`，含双向路由锁死与商业安全加固校验）
- ✅ **第 2 步**：核心出稿 / 仿写 / 交付 / 语音 / 视频 / 计量 6 项真活探针（全绿零跳过）
- ✅ **第 3 步**：用户文案术语规范扫描（严防内部黑话暴露）
- ✅ **第 4 步**：全量代码敏感凭证扫描（严禁任何 API Key 入库）
- ✅ **第 5 步**：`ruff check .` 全规则零容忍静态检查

---

## 📦 当前最新版本：v15.12.0（长汀曲 · Long Sandbar Melody）

- 🧩 **11 平台浏览器同步助手扩展 (`extensions/yimu-sync-helper/`)**：Chrome/Edge MV3 扩展一键下载（`GET /api/system/sync_helper`），复用创作者本机后台登录态将成稿直填草稿箱，安全零 Cookie 托管；
- 👥 **团队/MCN 子账号与三态审校流 (`core/team.py`)**：真实落地 `admin`/`reviewer`/`writer` 子成员角色、每日额度上限及「提交审校 → 主编批注 → 批准通过」协同工作流；
- 🔒 **受保护商业 Skill（`.yimu-skill`）与精选集市**：HMAC-SHA256 签名封装，写手可调用但禁止导出明文源码；精选 4 套爆款组合包一键装配；
- 🛡️ **售后脱敏诊断包 & 企业集群 Profile**：一键导出自动打码的排障诊断包（`/api/ops/diagnostic_bundle`），新增 `core/dist_state.py` Redis 滑窗限流与 `deploy/cloud/docker-compose.cluster.yml` 多 Worker 集群编排；
- 核心底座能力（`v15.11.0` 烟雨录）：三层隔离 Skill 工坊、改稿 Diff 自进化与版本回滚、公众号自动传图替换、11 平台矩阵及同源图文转短视频；
- 战略蓝图请参阅 **[战略升级方案 (UPGRADE_PLAN.md)](UPGRADE_PLAN.md)**，完整记录请参阅 **[RELEASES.md](RELEASES.md)**。

---

## 📖 详细系统文档

想要了解更详细的系统设计与功能操作指引，请参阅：
- 📘 **[系统功能说明书 (完整操作与业务指南)](docs/系统功能说明书.md)**
- 🛠️ **[项目开发指南与版本专属命名规范 (DEVELOPMENT.md)](DEVELOPMENT.md)**
- 📦 **[版本发布日志 (RELEASES.md)](RELEASES.md)**
- 📝 **[版本变更日志 (CHANGELOG.md)](CHANGELOG.md)**
- 🤝 **[贡献指南 (CONTRIBUTING.md)](CONTRIBUTING.md)**
- 🔒 **[安全政策 (SECURITY.md)](SECURITY.md)**

---

## 📜 开源许可与版权主体 (License & Copyright)

- **版权主体 / 许可方 (Licensor)**：[yimu.hyipf.com](https://yimu.hyipf.com)
- **版权声明**：Copyright © 2026 [yimu.hyipf.com](https://yimu.hyipf.com). All Rights Reserved.
- **开源许可证**：**Business Source License 1.1 (BSL 1.1 / BUSL-1.1)**

### 📄 授权与商业使用规则
- 🎁 **免费个人与创作者使用**：个人学习、科学研究、非商业用途、以及个人自媒体内容创作（包括通过个人自媒体账号获得的广告收益与带货收益）**永久免费，无需申请授权**；
- 💼 **小微商用免授权**：任何主体在连续 12 个月内通过本作品直接产生的商业价值低于人民币 10 万元的，**完全免费，无需申请授权**；
- 🏢 **规模商业授权**：商业价值达到或超过人民币 10 万元的规模化商用或 SaaS 平台运营，须取得 **yimu.hyipf.com** 官方商业授权登记（可免费登记或协议阶梯定价，联系邮箱：yimu@hyipf.com）；
- 🔄 **公版自动转换**：每个版本自公开发布之日起满四年后，自动转换为完全自由的 **Apache License 2.0** 协议。

详细条款请参阅 [LICENSE](LICENSE)。

---

<div align="center">
  <sub>Copyright © 2026 <a href="https://yimu.hyipf.com">yimu.hyipf.com</a> · 版权所有，保留所有权利</sub>
</div>

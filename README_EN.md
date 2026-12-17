<div align="center">

<img src="web/static/img/logo.png" alt="YIMU Studio Logo" width="220" />

# 🎬 YIMU Studio (一幕·YIMU)

**The Self-Evolving Viral Skill Platform, Multi-Platform Graphic Publishing Matrix & Article-to-Video Growth Engine for Digital Creators**

[![Version](https://img.shields.io/badge/version-15.12.0-orange.svg?style=flat-square)](version.py)
[![License: BSL 1.1](https://img.shields.io/badge/license-BUSL--1.1-blue.svg?style=flat-square)](LICENSE)
[![Licensor](https://img.shields.io/badge/Licensor-yimu.hyipf.com-0284c7.svg?style=flat-square)](https://yimu.hyipf.com)
[![Copyright](https://img.shields.io/badge/Copyright-%C2%A9%202026%20yimu.hyipf.com-orange.svg?style=flat-square)](https://yimu.hyipf.com)
[![Python](https://img.shields.io/badge/python-3.12+-green.svg?style=flat-square)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/framework-FastAPI-009688.svg?style=flat-square)](https://fastapi.tiangolo.com)
[![Platform](https://img.shields.io/badge/platform-macOS%20%7C%20Linux%20%7C%20Windows%20%7C%20Docker-blueviolet.svg?style=flat-square)](#-quick-start)
[![i18n](https://img.shields.io/badge/i18n-English%20%7C%20%E4%B8%AD%E6%96%87-cyan.svg?style=flat-square)](#-multi-language-support-i18n)
[![CI Status](https://img.shields.io/badge/CI-5%2F5%20Green-success.svg?style=flat-square)](ci.sh)

<p align="center">
  <b>One Thought. One Scene. Infinite Worlds.</b><br>
  <i>一念起 · 一幕开 · 万象生</i>
</p>

**English** • [简体中文](README.md)

[🎯 Upgrade Plan](UPGRADE_PLAN.md) • [✨ Features](#-core-features) • [🚀 Quick Start](#-quick-start) • [🏗️ Architecture](#-system-architecture) • [📦 Releases](RELEASES.md) • [🛠️ Dev Guide](DEVELOPMENT.md) • [📜 License](#-license--copyright-terms)

</div>

---

## 💡 Why YIMU Studio?

In the era of AI-generated content (AIGC), creators face two fatal bottlenecks:
1. **Generic, Plastic Copywriting**: Hollow clichés, lacking deep analytical arguments and the crucial 3-second hook that stops users from scrolling.
2. **Disconnected, Low-Quality Visuals**: Blind-box image generation where illustrations bear zero relevance to article sections, often plagued by hazy fog, blurriness, or weird AI artifacts.

**YIMU Studio (`v15.10.0` baseline · upgrading to `v15.11.0`)** is built around the real growth loop of digital creators and content teams:
- **🧠 Viral Gene Extraction × Self-Evolving Skill Platform**: Comes with 74+ battle-tested skills for trending analysis, writing, and platform optimization; supports importing external skills, extracting reusable rules from viral reference articles, and autonomously evolving personalized creator habits over time.
- **📝 Graphic & Text Multi-Platform Publishing**: Turn one core viral draft + full-text-aware 2K storyboarding visuals into native layouts for **WeChat Official Account, Toutiao, Xiaohongshu (RED 5-act frosted cards), Zhihu, Weibo, and X (Twitter Threads)**.
- **🎬 Article-to-Video Multiplication**: Reuse finished articles and illustrations to quickly produce voiceover/highlight short videos (9:16 & 16:9 + Jianying project export) for **Douyin, Kuaishou, WeChat Channels, TikTok, and YouTube**.
- **⚡ Internal Token Fuel Relay**: Embedded OpenAI-compatible token relay and credit ledger so creators can top up and create out-of-the-box without juggling API keys (advanced BYOK remains supported).
- **🌐 Native i18n**: Instant EN / 中文 hot-toggle across desktop and mobile interfaces.

---

## ✨ Core Features

### 1. 🧠 Viral Gene Extraction & Self-Evolving Skill Platform
- **74+ Curated Creator Skills**: Headline racing, de-AI polishing, viral formulas, cross-platform diffs, and script writing;
- **Import & Style Distillation**: Save/import custom skill prompts or distill viral articles into structured rules;
- **Autonomous Habit Learning (`user-evolving-habit`)**: Captures editorial preferences from completed drafts so the workspace improves with daily use.

### 2. 📝 Multi-Channel Text & Graphic Matrix
- **WeChat / Toutiao / RED / Zhihu / Weibo / X**: Native rich-text themes, 3:4 RED frosted-glass card generator, Twitter thread cleaner, and pre-publish compliance checks;
- **Targeted Micro-Surgery Copilot**: Edit individual sections or specific RED cards without disturbing the rest of the layout.

### 3. 🎬 Cinematic Storyboarding & 2K Full-Text Visuals
- Reads the full draft before storyboarding covers (Establishing Shot) and section visuals (Narrative Medium/Close-up) across 10 curated aesthetic presets.

### 4. 📱 Article-to-Short-Video Extension
- Compresses articles into spoken scripts, adds Edge-TTS voiceovers, subtitles, BGM mixing, and exports ready-to-edit Jianying projects for **Douyin, Kuaishou, Channels, TikTok, and YouTube**.

### 5. 🏛️ Multi-Workspace Isolation & Internal Token Hub
- Physical isolation per creator/brand workspace for drafts, assets, personas, and skills; internal token relay powers seamless usage.

---

## 🌐 Multi-Language Support (i18n)

YIMU Studio V9.0 introduces a comprehensive internationalization engine:
- **Instant Hot-Toggle**: Switch between **English** and **简体中文 (Simplified Chinese)** with a single click on the top header button (`🌐 EN / 中文`), without page reloads.
- **Persistent Preferences**: Language preference is automatically saved locally in `localStorage` and preserved across sessions.
- **Full Coverage**: Navigation bars, toolbars, modal dialogs, status badges, and mobile interfaces are fully translated.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    subgraph UI["Presentation Layer (PC / Mobile · i18n)"]
        WebPC["🖥️ PC Creator Workbench"]
        WebMobile["📱 Mobile Companion"]
    end

    subgraph SkillCore["🧠 Viral Gene × Self-Evolving Skill Platform"]
        OfficialSkills["Built-in Viral Skills"]
        ImportSkills["Import & Gene Extraction"]
        EvolveSkills["Autonomous Habit Evolution"]
    end

    subgraph MainLoop["📝 Multi-Platform Graphics & Article-to-Video"]
        CopilotCore["Article Writing & 2K Storyboard Images"]
        LayoutCore["6-Platform Text/Graphic Compiler (WeChat/Toutiao/RED/Zhihu/Weibo/X)"]
        VideoCore["Article-to-Video Multiplication (Douyin/Kuaishou/Channels/TikTok/YouTube)"]
    end

    subgraph Infra["⚙️ Internal Fuel & Compliance Base"]
        TokenRelay["Internal Token Relay & Credit Ledger"]
        Safety["Compliance Guard & Workspace Isolation"]
    end

    UI --> SkillCore
    SkillCore --> MainLoop
    MainLoop --> Infra
```

---

## 🚀 Quick Start

### System Requirements
- **Python**: 3.12+
- **Operating System**: macOS / Linux / Windows
- **Optional**: `ffmpeg` (required for video synthesis)

### Local Setup

```bash
# 1. Clone repository
git clone https://github.com/yimuhub/yimu-baokuanstudio.git
cd yimu-baokuanstudio

# 2. Create and activate virtual environment
python3.12 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Generate the admin password (.env.example ships no real password; an empty,
# local-admin/admin/123456 value is treated as "not configured" by the backend,
# which rejects admin login and also disables local passwordless access)
python scripts/ensure_admin_password.py .env
# Other secrets: set YIMU_SECRET_KEY in .env (or generate via openssl rand -hex 32)

# 5. Start the server
python -m uvicorn web.admin:app --host 127.0.0.1 --port 8790
```

### 🖥️ Cross-Platform Launch Suites (Zero Version Suffix)

- **macOS**: Double-click `一键启动.command` in the project root (`一键升级.command` for updates).
- **Windows**: Double-click `一键启动.bat` in the project root (`一键升级.bat` for updates).
- **Linux (Desktop / Server)**: Run `./一键启动_linux.sh` in terminal (`./一键升级_linux.sh` for updates).

---

### 🌐 Linux Production Server One-Click Deployment (Single Command)

For public cloud instances (Ubuntu / Debian / CentOS / Rocky / Alpine, etc.), deploy the complete production stack with automatic dependency provisioning, virtual environment isolation, cryptographic token generation, database migration, and Systemd daemon setup:

```bash
# Single-line full automated deployment for fresh cloud servers
curl -fsSL https://raw.githubusercontent.com/yimuhub/yimu-baokuanstudio/main/服务器一键部署.sh | bash

# Or run directly inside cloned repository:
chmod +x 服务器一键部署.sh && ./服务器一键部署.sh
```

Once started, open your browser and navigate to: **`http://127.0.0.1:8790/`** (Log in with your configured admin password).

---

### Docker Deployment

```bash
cp deploy/cloud/env.example .env   # set the required YIMU_ADMIN_PASSWORD first
docker compose up -d --build
```

See **[deploy/cloud/README.md](deploy/cloud/README.md)** for volumes, upgrades and reverse-proxy guidance.

---

## 🧪 Continuous Integration & Testing

YIMU Studio enforces strict software engineering quality with a 5-gate CI pipeline:

```bash
bash ci.sh
```

- ✅ **Gate 1**: Full unit & regression test suite (`pytest`, including contract locks & hardening tests)
- ✅ **Gate 2**: 6/6 live execution probes (drafting, rewriting, multi-platform delivery, TTS, ffmpeg video, metering)
- ✅ **Gate 3**: User-facing terminology scanner
- ✅ **Gate 4**: Zero-credentials leak scan
- ✅ **Gate 5**: `ruff check .` strict zero-warning static check

---

## 📦 Latest Release: v15.12.0 (Long Sandbar Melody · 长汀曲)

- 🧩 **11-Platform Browser Sync Extension (`extensions/yimu-sync-helper/`)**: Downloadable Manifest V3 extension (`GET /api/system/sync_helper`) to sync drafts straight into creator editors using local sessions;
- 👥 **Team Sub-Accounts & 3-State Review Flow (`core/team.py`)**: Real `admin`/`reviewer`/`writer` roles, quota limits, and draft review queue (`submit` → `approved` / `changes_requested`);
- 🔒 **Protected `.yimu-skill` Packages & Curated Marketplace**: HMAC-signed encrypted commercial skill sharing without leaking plaintext prompts, plus one-click starter pack installation;
- 🛡️ **After-Sales Diagnostic Bundle & Redis/PG Cluster Profile**: Secret-masked diagnostic export (`/api/ops/diagnostic_bundle`), optional `YIMU_REDIS_URL` distributed rate limiting, and `deploy/cloud/docker-compose.cluster.yml`;
- Core foundation (`v15.11.0`): 3-tier isolated Skill Hub, edit-diff self-evolution & rollback, WeChat CDN auto-upload, 11-platform matrix & article-to-video;
- See **[Upgrade Plan (UPGRADE_PLAN.md)](UPGRADE_PLAN.md)** & **[RELEASES.md](RELEASES.md)** for full details.

---

## 📜 License & Copyright Terms

- **Copyright Entity & Licensor**: [yimu.hyipf.com](https://yimu.hyipf.com)
- **Copyright Notice**: Copyright © 2026 [yimu.hyipf.com](https://yimu.hyipf.com). All rights reserved.
- **License**: **Business Source License 1.1 (BSL 1.1 / BUSL-1.1)**

### 📄 Commercial Terms & Use Grant
- 🎁 **Free for Individuals & Creators**: Personal learning, research, non-commercial use, and personal digital creator workflows (including ad and e-commerce affiliate revenues earned via personal social media channels) are **100% free forever without requiring commercial authorization**.
- 💼 **Small & Micro Commercial Exemption**: Any entity whose commercial revenue directly generated through this software is below RMB ¥100,000 (or equivalent USD) in any consecutive 12-month period is **completely exempt from licensing fees**.
- 🏢 **Scaled Enterprise Licensing**: Commercial usage exceeding RMB ¥100,000 or SaaS platform operation requires official commercial authorization from **yimu.hyipf.com** (Free registration or tiered agreements available; contact: `yimu@hyipf.com`).
- 🔄 **Automatic Open Source Conversion**: Exactly four years after the public release date of each version, that version automatically converts to the fully open-source **Apache License 2.0**.

For full legal terms, please read [LICENSE](LICENSE).

---

<div align="center">
  <sub>Copyright © 2026 <a href="https://yimu.hyipf.com">yimu.hyipf.com</a> · All rights reserved.</sub>
</div>

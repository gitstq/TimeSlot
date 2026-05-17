# 📅 TimeSlot

**Lightweight Terminal Intelligent Schedule Engine | 轻量级终端智能日程调度引擎**

[English](#english) | [简体中文](#简体中文) | [繁體中文](#繁體中文)

---

## 简体中文

### 🎉 项目介绍

TimeSlot 是一款**零外部依赖**的轻量级终端智能日程调度引擎，专为开发者设计。灵感来源于 GitHub Trending 上热门的日程调度基础设施项目（如 cal.com），我们独立自研了这款专注于终端场景的日程管理工具。

**解决的核心痛点：**
- 🖥️ 开发者日常在终端工作，切换到图形化日历应用打断心流
- ⚡ 现有终端日历工具依赖重、配置复杂、启动慢
- 🔍 缺乏智能冲突检测和空闲时段推荐
- 🌏 跨时区协作时手动换算时间容易出错

**自研差异化亮点：**
- 🚫 **零外部依赖** — 纯 Python 标准库实现，无需 pip install 任何第三方包
- 🧠 **智能冲突检测** — 自动识别日程时间冲突，支持空闲时段推荐
- 🌏 **多时区支持** — 内置常用时区转换，一键查看各地时间
- 🔁 **循环事件** — 支持每日/每周/双周/每月循环日程
- 📊 **可视化时间线** — 终端内直观展示日程分布
- 📤 **多格式导出** — 支持 JSON / iCalendar / Markdown 格式导出

### ✨ 核心特性

- 📝 **事件管理** — 添加、删除、更新、搜索日程事件
- ⚡ **智能冲突检测** — 自动发现时间重叠，推荐最佳空闲时段
- 📊 **可视化时间线** — 终端内彩色时间线展示日程分布
- 📈 **统计面板** — 日/周/月维度的日程统计分析
- 🌏 **多时区支持** — 内置 30+ 常用时区，支持实时转换
- 🔁 **循环事件** — 每日/每周/双周/每月自动重复
- 🏷️ **标签分类** — 按标签和优先级筛选管理
- 📤 **多格式导出** — JSON / iCalendar(.ics) / Markdown
- 🔍 **全文搜索** — 标题、描述、标签、地点模糊搜索
- 🎨 **彩色终端输出** — 按优先级自动着色，支持 NO_COLOR 环境变量
- 💾 **本地持久化** — JSON 格式存储，数据完全在本地

### 🚀 快速开始

**环境要求：** Python 3.9+

```bash
# 克隆仓库
git clone https://github.com/gitstq/TimeSlot.git
cd TimeSlot

# 直接运行（无需安装依赖！）
python3 -m src.cli --help

# 或者安装为命令行工具
pip install -e .

# 之后可以直接使用
timeslot --help
```

**快速上手：**

```bash
# 添加一个会议
timeslot add "团队站会" --start "09:00" --duration 30m --tag "work" --priority high

# 查看今日日程
timeslot list --date today

# 查看时间线
timeslot timeline --date today

# 检测冲突
timeslot conflicts --date today

# 查看统计
timeslot stats --period week
```

### 📖 详细使用指南

#### 添加事件

```bash
# 基本用法
timeslot add "项目评审" --start "2025-05-17 14:00" --duration 2h

# 完整参数
timeslot add "客户会议" \
  --start "2025-05-17 10:00" \
  --duration 1h30m \
  --desc "Q2 季度回顾" \
  --priority urgent \
  --tag "meeting" \
  --location "3号会议室" \
  --recurrence weekly \
  --color red
```

#### 查看日程

```bash
# 查看今天
timeslot list

# 查看指定日期
timeslot list --date 2025-05-17

# 按标签筛选
timeslot list --tag work

# 按优先级筛选
timeslot list --priority high
```

#### 时间线可视化

```bash
# 默认时间线（6:00 - 23:00）
timeslot timeline

# 自定义时间范围
timeslot timeline --hour-start 8 --hour-end 20
```

#### 冲突检测

```bash
# 检测今日冲突
timeslot conflicts

# 检测指定日期冲突
timeslot conflicts --date 2025-05-17
```

#### 导出日程

```bash
# 导出为 JSON
timeslot export --format json --output schedule.json

# 导出为 iCalendar（可导入 Google Calendar、Outlook 等）
timeslot export --format ics --output schedule.ics

# 导出为 Markdown
timeslot export --format markdown --output schedule.md
```

#### 时区工具

```bash
# 查看当前时间
timeslot tz now

# 列出常用时区
timeslot tz list

# 时间转换
timeslot tz convert --from Asia/Shanghai --to America/New_York --time "09:00"
```

### 💡 设计思路与迭代规划

**设计理念：**
- **零依赖哲学** — 不引入任何第三方库，确保在任何 Python 环境中开箱即用
- **开发者优先** — 所有操作通过 CLI 完成，不打断终端工作流
- **数据本地化** — 所有数据存储在本地 `~/.timeslot/` 目录，保护隐私

**技术选型：**
- Python 标准库（argparse, json, datetime, zoneinfo, pathlib）
- JSON 文件存储（轻量、可读、可版本控制）
- ANSI 转义码实现彩色终端输出

**后续迭代计划：**
- [ ] 📡 CalDAV 协议支持，同步 Google Calendar / iCloud
- [ ] 🤖 AI 智能日程建议（基于习惯分析）
- [ ] 🔔 终端桌面通知提醒
- [ ] 📊 交互式 TUI 界面（基于 curses）
- [ ] 🔄 Git 风格的日程变更日志

### 📦 打包与部署

```bash
# 使用 pip 安装
pip install -e .

# 或构建分发包
pip install build
python -m build

# 生成的包在 dist/ 目录下
# timeslot-1.0.0-py3-none-any.whl
# timeslot-1.0.0.tar.gz
```

**兼容环境：**
- Python 3.9+
- Linux / macOS / Windows
- 任何支持 ANSI 转义码的终端

### 🤝 贡献指南

欢迎贡献！请遵循以下规范：

1. Fork 本仓库
2. 创建特性分支：`git checkout -b feature/amazing-feature`
3. 提交更改：`git commit -m 'feat: add amazing feature'`
4. 推送分支：`git push origin feature/amazing-feature`
5. 提交 Pull Request

**提交规范：** 遵循 Angular 提交规范
- `feat:` 新功能
- `fix:` 修复问题
- `docs:` 文档更新
- `refactor:` 代码重构
- `test:` 测试相关
- `chore:` 构建/工具相关

### 📄 开源协议

本项目基于 [MIT License](LICENSE) 开源。

---

## 繁體中文

### 🎉 專案介紹

TimeSlot 是一款**零外部依賴**的輕量級終端智能日程調度引擎，專為開發者設計。靈感來源於 GitHub Trending 上熱門的日程調度基礎設施專案，我們獨立自研了這款專注於終端場景的日程管理工具。

**解決的核心痛點：**
- 🖥️ 開發者日常在終端工作，切換到圖形化日曆應用打斷心流
- ⚡ 現有終端日曆工具依賴重、配置複雜、啟動慢
- 🔍 缺乏智能衝突檢測和空閒時段推薦
- 🌏 跨時區協作時手動換算時間容易出錯

**自研差異化亮點：**
- 🚫 **零外部依賴** — 純 Python 標準庫實現，無需 pip install 任何第三方套件
- 🧠 **智能衝突檢測** — 自動識別日程時間衝突，支持空閒時段推薦
- 🌏 **多時區支持** — 內建常用時區轉換，一鍵查看各地時間
- 🔁 **循環事件** — 支持每日/每週/雙週/每月循環日程
- 📊 **可視化時間線** — 終端內直觀展示日程分佈
- 📤 **多格式匯出** — 支持 JSON / iCalendar / Markdown 格式匯出

### ✨ 核心特性

- 📝 **事件管理** — 新增、刪除、更新、搜尋日程事件
- ⚡ **智能衝突檢測** — 自動發現時間重疊，推薦最佳空閒時段
- 📊 **可視化時間線** — 終端內彩色時間線展示日程分佈
- 📈 **統計面板** — 日/週/月維度的日程統計分析
- 🌏 **多時區支持** — 內建 30+ 常用時區，支持即時轉換
- 🔁 **循環事件** — 每日/每週/雙週/每月自動重複
- 🏷️ **標籤分類** — 按標籤和優先級篩選管理
- 📤 **多格式匯出** — JSON / iCalendar(.ics) / Markdown
- 🔍 **全文搜尋** — 標題、描述、標籤、地點模糊搜尋
- 🎨 **彩色終端輸出** — 按優先級自動著色，支持 NO_COLOR 環境變數
- 💾 **本地持久化** — JSON 格式存儲，資料完全在本地

### 🚀 快速開始

**環境要求：** Python 3.9+

```bash
# 克隆倉庫
git clone https://github.com/gitstq/TimeSlot.git
cd TimeSlot

# 直接運行（無需安裝依賴！）
python3 -m src.cli --help

# 或者安裝為命令列工具
pip install -e .

# 之後可以直接使用
timeslot --help
```

**快速上手：**

```bash
# 新增一個會議
timeslot add "團隊站會" --start "09:00" --duration 30m --tag "work" --priority high

# 查看今日日程
timeslot list --date today

# 查看時間線
timeslot timeline --date today

# 偵測衝突
timeslot conflicts --date today

# 查看統計
timeslot stats --period week
```

### 📖 詳細使用指南

#### 新增事件

```bash
# 基本用法
timeslot add "專案評審" --start "2025-05-17 14:00" --duration 2h

# 完整參數
timeslot add "客戶會議" \
  --start "2025-05-17 10:00" \
  --duration 1h30m \
  --desc "Q2 季度回顧" \
  --priority urgent \
  --tag "meeting" \
  --location "3號會議室" \
  --recurrence weekly \
  --color red
```

#### 查看日程

```bash
# 查看今天
timeslot list

# 查看指定日期
timeslot list --date 2025-05-17

# 按標籤篩選
timeslot list --tag work

# 按優先級篩選
timeslot list --priority high
```

#### 匯出日程

```bash
# 匯出為 JSON
timeslot export --format json --output schedule.json

# 匯出為 iCalendar（可匯入 Google Calendar、Outlook 等）
timeslot export --format ics --output schedule.ics

# 匯出為 Markdown
timeslot export --format markdown --output schedule.md
```

### 💡 設計思路與迭代規劃

**設計理念：**
- **零依賴哲學** — 不引入任何第三方庫，確保在任何 Python 環境中開箱即用
- **開發者優先** — 所有操作透過 CLI 完成，不打斷終端工作流
- **資料本地化** — 所有資料存儲在本地 `~/.timeslot/` 目錄，保護隱私

**後續迭代計劃：**
- [ ] 📡 CalDAV 協議支持，同步 Google Calendar / iCloud
- [ ] 🤖 AI 智能日程建議（基於習慣分析）
- [ ] 🔔 終端桌面通知提醒
- [ ] 📊 互動式 TUI 介面（基於 curses）

### 🤝 貢獻指南

歡迎貢獻！請遵循 Angular 提交規範：
- `feat:` 新功能
- `fix:` 修復問題
- `docs:` 文件更新
- `refactor:` 程式碼重構

### 📄 開源協議

本專案基於 [MIT License](LICENSE) 開源。

---

## English

### 🎉 Introduction

TimeSlot is a **zero-dependency** lightweight terminal intelligent schedule engine designed specifically for developers. Inspired by popular scheduling infrastructure projects trending on GitHub (like cal.com), we independently developed this terminal-focused schedule management tool.

**Core Pain Points Solved:**
- 🖥️ Developers work in terminals daily; switching to GUI calendar apps breaks flow state
- ⚡ Existing terminal calendar tools are heavy, complex to configure, and slow to start
- 🔍 Lack of intelligent conflict detection and free slot recommendations
- 🌏 Manual timezone conversion during cross-region collaboration is error-prone

**Differentiated Highlights:**
- 🚫 **Zero External Dependencies** — Pure Python standard library, no third-party packages needed
- 🧠 **Smart Conflict Detection** — Automatically identifies scheduling overlaps, recommends free slots
- 🌏 **Multi-Timezone Support** — Built-in 30+ common timezones with instant conversion
- 🔁 **Recurring Events** — Daily/weekly/biweekly/monthly recurrence patterns
- 📊 **Visual Timeline** — Colorful terminal timeline for intuitive schedule overview
- 📤 **Multi-Format Export** — JSON / iCalendar / Markdown export support

### ✨ Core Features

- 📝 **Event Management** — Add, remove, update, and search schedule events
- ⚡ **Smart Conflict Detection** — Auto-detect time overlaps, suggest optimal free slots
- 📊 **Visual Timeline** — Color-coded terminal timeline display
- 📈 **Statistics Dashboard** — Day/week/month schedule analytics
- 🌏 **Multi-Timezone** — 30+ built-in timezones with real-time conversion
- 🔁 **Recurring Events** — Daily/weekly/biweekly/monthly auto-repeat
- 🏷️ **Tag Categories** — Filter and organize by tags and priorities
- 📤 **Multi-Format Export** — JSON / iCalendar(.ics) / Markdown
- 🔍 **Full-Text Search** — Fuzzy search across title, description, tag, location
- 🎨 **Color Terminal Output** — Auto-coloring by priority, NO_COLOR support
- 💾 **Local Persistence** — JSON storage, data stays on your machine

### 🚀 Quick Start

**Requirements:** Python 3.9+

```bash
# Clone the repository
git clone https://github.com/gitstq/TimeSlot.git
cd TimeSlot

# Run directly (no dependencies to install!)
python3 -m src.cli --help

# Or install as a CLI tool
pip install -e .

# Then use directly
timeslot --help
```

**Quick Examples:**

```bash
# Add a meeting
timeslot add "Team Standup" --start "09:00" --duration 30m --tag "work" --priority high

# View today's schedule
timeslot list --date today

# View timeline
timeslot timeline --date today

# Detect conflicts
timeslot conflicts --date today

# View statistics
timeslot stats --period week
```

### 📖 Detailed Usage Guide

#### Adding Events

```bash
# Basic usage
timeslot add "Project Review" --start "2025-05-17 14:00" --duration 2h

# Full parameters
timeslot add "Client Meeting" \
  --start "2025-05-17 10:00" \
  --duration 1h30m \
  --desc "Q2 Quarterly Review" \
  --priority urgent \
  --tag "meeting" \
  --location "Conference Room 3" \
  --recurrence weekly \
  --color red
```

#### Listing Events

```bash
# View today
timeslot list

# View specific date
timeslot list --date 2025-05-17

# Filter by tag
timeslot list --tag work

# Filter by priority
timeslot list --priority high
```

#### Visual Timeline

```bash
# Default timeline (6:00 - 23:00)
timeslot timeline

# Custom time range
timeslot timeline --hour-start 8 --hour-end 20
```

#### Conflict Detection

```bash
# Check today's conflicts
timeslot conflicts

# Check specific date
timeslot conflicts --date 2025-05-17
```

#### Export Schedule

```bash
# Export as JSON
timeslot export --format json --output schedule.json

# Export as iCalendar (importable to Google Calendar, Outlook, etc.)
timeslot export --format ics --output schedule.ics

# Export as Markdown
timeslot export --format markdown --output schedule.md
```

#### Timezone Utilities

```bash
# View current time
timeslot tz now

# List common timezones
timeslot tz list

# Convert time
timeslot tz convert --from Asia/Shanghai --to America/New_York --time "09:00"
```

### 💡 Design Philosophy & Roadmap

**Design Principles:**
- **Zero-Dependency Philosophy** — No third-party libraries, works out of the box in any Python environment
- **Developer-First** — All operations via CLI, no context switching from terminal workflow
- **Local-First Data** — All data stored locally in `~/.timeslot/`, privacy guaranteed

**Tech Stack:**
- Python Standard Library (argparse, json, datetime, zoneinfo, pathlib)
- JSON File Storage (lightweight, readable, version-controllable)
- ANSI Escape Codes for colorful terminal output

**Roadmap:**
- [ ] 📡 CalDAV protocol support for Google Calendar / iCloud sync
- [ ] 🤖 AI-powered schedule suggestions (habit-based analysis)
- [ ] 🔔 Terminal desktop notification reminders
- [ ] 📊 Interactive TUI interface (curses-based)
- [ ] 🔄 Git-style schedule changelog

### 📦 Build & Deploy

```bash
# Install with pip
pip install -e .

# Or build distribution packages
pip install build
python -m build

# Generated packages in dist/ directory:
# timeslot-1.0.0-py3-none-any.whl
# timeslot-1.0.0.tar.gz
```

**Compatible Environments:**
- Python 3.9+
- Linux / macOS / Windows
- Any terminal supporting ANSI escape codes

### 🤝 Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork this repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Commit your changes: `git commit -m 'feat: add amazing feature'`
4. Push to the branch: `git push origin feature/amazing-feature`
5. Submit a Pull Request

**Commit Convention:** Follow Angular commit convention
- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation update
- `refactor:` Code refactoring
- `test:` Test related
- `chore:` Build/tooling related

### 📄 License

This project is licensed under the [MIT License](LICENSE).

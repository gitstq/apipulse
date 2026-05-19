<div align="center">

# 🚀 APIPulse

**Lightweight HTTP API Testing CLI Tool | 轻量级HTTP API测试CLI工具**

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg)]()
[![Zero Dependencies](https://img.shields.io/badge/Zero-Dependencies-orange.svg)]()

[English](#english) | [简体中文](#简体中文) | [繁體中文](#繁體中文)

</div>

---

<a name="english"></a>
## 🎉 English

### ✨ Overview

APIPulse is a **zero-dependency**, lightweight HTTP API testing CLI tool designed for developers who need fast, efficient API testing without the bloat. Inspired by HTTPie's simplicity and Postman's collection management, APIPulse brings the best of both worlds to your terminal.

**🎯 Why APIPulse?**
- **Zero Dependencies**: Core functionality uses only Python standard library
- **Lightweight**: Single file, minimal resource usage
- **Collection Management**: Organize and reuse your API requests
- **Environment Variables**: Switch between dev/staging/prod environments seamlessly
- **Test Assertions**: Built-in testing capabilities without extra tools
- **Request History**: Auto-save and replay previous requests

### ✨ Core Features

| Feature | Description |
|---------|-------------|
| 🌐 **HTTP Methods** | Support for GET, POST, PUT, PATCH, DELETE, HEAD, OPTIONS |
| 📦 **Collections** | Save and organize requests into reusable collections |
| 🔧 **Environments** | Multi-environment support with variable substitution |
| ✅ **Assertions** | Built-in status, JSON, header, and timing assertions |
| 📝 **History** | Automatic request history with replay capability |
| 🔄 **cURL Export** | Convert requests to cURL commands |
| 🎨 **Colorized Output** | Beautiful, readable terminal output |
| 🔒 **SSL Support** | HTTPS with configurable SSL verification |

### 🚀 Quick Start

#### Installation

```bash
# Clone the repository
git clone https://github.com/gitstq/apipulse.git
cd apipulse

# Option 1: Run directly (no installation)
python3 apipulse.py --help

# Option 2: Install via pip
pip install -e .

# Option 3: Create alias
alias ap='python3 /path/to/apipulse.py'
```

#### Basic Usage

```bash
# Simple GET request
apipulse GET https://api.example.com/users

# POST with form data
apipulse POST https://api.example.com/users name=John email=john@example.com

# POST with JSON data
apipulse POST https://api.example.com/users --json '{"name": "John"}'

# Add headers
apipulse GET https://api.example.com/users Authorization:"Bearer token123"

# Query parameters
apipulse GET https://api.example.com/users page=1 limit=10
```

### 📖 Detailed Usage

#### Collection Management

```bash
# Create a collection
apipulse collection create my-api --description "My API Collection"

# Add request to collection
apipulse collection add my-api get-users GET https://api.example.com/users

# List collections
apipulse collection list

# Run request from collection
apipulse collection run my-api get-users

# Show collection details
apipulse collection show my-api
```

#### Environment Management

```bash
# Create environment
apipulse env create production --base-url https://api.prod.com -v api_key=secret123

# List environments
apipulse env list

# Switch environment
apipulse env use production

# Show environment details
apipulse env show production
```

**Dynamic Variables:**
- `{{$timestamp}}` - Current Unix timestamp
- `{{$uuid}}` - Random UUID
- `{{$randomInt}}` - Random integer
- `{{$isoTimestamp}}` - ISO format timestamp

#### Test Assertions

```bash
# Status code assertion
apipulse GET https://api.example.com/users --assert status:200

# JSON path assertion
apipulse GET https://api.example.com/users --assert json:data.length=10

# Header assertion
apipulse GET https://api.example.com/users --assert header:content-type

# Response time assertion
apipulse GET https://api.example.com/users --assert time:2.0

# Multiple assertions
apipulse GET https://api.example.com/users --assert status:200 --assert json:data.0.id --assert time:1.0
```

#### Request History

```bash
# View history
apipulse history list

# Show specific request
apipulse history show abc123

# Replay request
apipulse history replay abc123

# Clear history
apipulse history clear
```

#### Export to cURL

```bash
# Generate cURL command
apipulse GET https://api.example.com/users --curl
```

### 💡 Design Philosophy

APIPulse was built with these principles:

1. **Simplicity First**: Commands should be intuitive and easy to remember
2. **Zero Dependencies**: No pip install hell - just Python 3.8+
3. **Developer Experience**: Beautiful output, helpful error messages
4. **Scripting Friendly**: Perfect for CI/CD pipelines and automation
5. **Portable**: Single file that works everywhere Python runs

### 📦 Project Structure

```
apipulse/
├── apipulse.py      # Main application (single file!)
├── setup.py         # Package setup
├── pyproject.toml   # Modern Python packaging
├── requirements.txt # Optional dependencies
├── Makefile         # Development tasks
├── LICENSE          # MIT License
└── README.md        # This file
```

### 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'feat: Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

<a name="简体中文"></a>
## 🎉 简体中文

### ✨ 项目介绍

APIPulse 是一个**零依赖**的轻量级 HTTP API 测试 CLI 工具，专为需要快速、高效 API 测试的开发者设计。受 HTTPie 的简洁语法和 Postman 的集合管理功能启发，APIPulse 将两者的优点带到您的终端。

**🎯 为什么选择 APIPulse？**
- **零依赖**: 核心功能仅使用 Python 标准库
- **轻量级**: 单文件，资源占用极小
- **集合管理**: 组织和复用您的 API 请求
- **环境变量**: 在开发/测试/生产环境间无缝切换
- **测试断言**: 内置测试能力，无需额外工具
- **请求历史**: 自动保存和重放历史请求

### ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🌐 **HTTP 方法** | 支持 GET、POST、PUT、PATCH、DELETE、HEAD、OPTIONS |
| 📦 **请求集合** | 保存和组织请求到可复用的集合中 |
| 🔧 **环境管理** | 多环境支持，支持变量替换 |
| ✅ **断言测试** | 内置状态码、JSON、Header 和响应时间断言 |
| 📝 **历史记录** | 自动请求历史，支持重放 |
| 🔄 **cURL 导出** | 将请求转换为 cURL 命令 |
| 🎨 **彩色输出** | 美观、易读的终端输出 |
| 🔒 **SSL 支持** | HTTPS 支持，可配置 SSL 验证 |

### 🚀 快速开始

#### 安装

```bash
# 克隆仓库
git clone https://github.com/gitstq/apipulse.git
cd apipulse

# 方式 1: 直接运行（无需安装）
python3 apipulse.py --help

# 方式 2: 通过 pip 安装
pip install -e .

# 方式 3: 创建别名
alias ap='python3 /path/to/apipulse.py'
```

#### 基础用法

```bash
# 简单的 GET 请求
apipulse GET https://api.example.com/users

# POST 表单数据
apipulse POST https://api.example.com/users name=John email=john@example.com

# POST JSON 数据
apipulse POST https://api.example.com/users --json '{"name": "John"}'

# 添加请求头
apipulse GET https://api.example.com/users Authorization:"Bearer token123"

# 查询参数
apipulse GET https://api.example.com/users page=1 limit=10
```

### 📖 详细使用指南

#### 集合管理

```bash
# 创建集合
apipulse collection create my-api --description "我的 API 集合"

# 添加请求到集合
apipulse collection add my-api get-users GET https://api.example.com/users

# 列出所有集合
apipulse collection list

# 运行集合中的请求
apipulse collection run my-api get-users

# 查看集合详情
apipulse collection show my-api
```

#### 环境管理

```bash
# 创建环境
apipulse env create production --base-url https://api.prod.com -v api_key=secret123

# 列出所有环境
apipulse env list

# 切换环境
apipulse env use production

# 查看环境详情
apipulse env show production
```

**动态变量：**
- `{{$timestamp}}` - 当前 Unix 时间戳
- `{{$uuid}}` - 随机 UUID
- `{{$randomInt}}` - 随机整数
- `{{$isoTimestamp}}` - ISO 格式时间戳

#### 测试断言

```bash
# 状态码断言
apipulse GET https://api.example.com/users --assert status:200

# JSON 路径断言
apipulse GET https://api.example.com/users --assert json:data.length=10

# Header 断言
apipulse GET https://api.example.com/users --assert header:content-type

# 响应时间断言
apipulse GET https://api.example.com/users --assert time:2.0

# 多个断言
apipulse GET https://api.example.com/users --assert status:200 --assert json:data.0.id --assert time:1.0
```

#### 请求历史

```bash
# 查看历史
apipulse history list

# 显示特定请求
apipulse history show abc123

# 重放请求
apipulse history replay abc123

# 清空历史
apipulse history clear
```

#### 导出为 cURL

```bash
# 生成 cURL 命令
apipulse GET https://api.example.com/users --curl
```

### 💡 设计理念

APIPulse 遵循以下设计原则：

1. **简洁优先**: 命令直观易记
2. **零依赖**: 无需 pip 安装依赖 - 只需 Python 3.8+
3. **开发者体验**: 美观的输出，友好的错误提示
4. **脚本友好**: 完美适配 CI/CD 流水线和自动化
5. **可移植性**: 单文件，可在任何运行 Python 的地方使用

### 📦 项目结构

```
apipulse/
├── apipulse.py      # 主应用（单文件！）
├── setup.py         # 包安装配置
├── pyproject.toml   # 现代 Python 打包配置
├── requirements.txt # 可选依赖
├── Makefile         # 开发任务
├── LICENSE          # MIT 许可证
└── README.md        # 本文件
```

### 🤝 贡献指南

欢迎贡献！请随时提交 Pull Request。

1. Fork 本仓库
2. 创建您的功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交您的更改 (`git commit -m 'feat: 添加 amazing 功能'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 打开 Pull Request

### 📄 开源协议

本项目采用 MIT 许可证 - 详情请参阅 [LICENSE](LICENSE) 文件。

---

<a name="繁體中文"></a>
## 🎉 繁體中文

### ✨ 專案介紹

APIPulse 是一個**零依賴**的輕量級 HTTP API 測試 CLI 工具，專為需要快速、高效 API 測試的開發者設計。受 HTTPie 的簡潔語法和 Postman 的集合管理功能啟發，APIPulse 將兩者的優點帶到您的終端機。

**🎯 為什麼選擇 APIPulse？**
- **零依賴**: 核心功能僅使用 Python 標準庫
- **輕量級**: 單檔案，資源占用極小
- **集合管理**: 組織和復用您的 API 請求
- **環境變數**: 在開發/測試/生產環境間無縫切換
- **測試斷言**: 內置測試能力，無需額外工具
- **請求歷史**: 自動保存和重放歷史請求

### ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🌐 **HTTP 方法** | 支援 GET、POST、PUT、PATCH、DELETE、HEAD、OPTIONS |
| 📦 **請求集合** | 保存和組織請求到可復用的集合中 |
| 🔧 **環境管理** | 多環境支援，支援變數替換 |
| ✅ **斷言測試** | 內置狀態碼、JSON、Header 和響應時間斷言 |
| 📝 **歷史記錄** | 自動請求歷史，支援重放 |
| 🔄 **cURL 匯出** | 將請求轉換為 cURL 命令 |
| 🎨 **彩色輸出** | 美觀、易讀的終端輸出 |
| 🔒 **SSL 支援** | HTTPS 支援，可配置 SSL 驗證 |

### 🚀 快速開始

#### 安裝

```bash
# 克隆倉庫
git clone https://github.com/gitstq/apipulse.git
cd apipulse

# 方式 1: 直接運行（無需安裝）
python3 apipulse.py --help

# 方式 2: 透過 pip 安裝
pip install -e .

# 方式 3: 建立別名
alias ap='python3 /path/to/apipulse.py'
```

#### 基礎用法

```bash
# 簡單的 GET 請求
apipulse GET https://api.example.com/users

# POST 表單資料
apipulse POST https://api.example.com/users name=John email=john@example.com

# POST JSON 資料
apipulse POST https://api.example.com/users --json '{"name": "John"}'

# 添加請求頭
apipulse GET https://api.example.com/users Authorization:"Bearer token123"

# 查詢參數
apipulse GET https://api.example.com/users page=1 limit=10
```

### 📖 詳細使用指南

#### 集合管理

```bash
# 建立集合
apipulse collection create my-api --description "我的 API 集合"

# 添加請求到集合
apipulse collection add my-api get-users GET https://api.example.com/users

# 列出所有集合
apipulse collection list

# 運行集合中的請求
apipulse collection run my-api get-users

# 查看集合詳情
apipulse collection show my-api
```

#### 環境管理

```bash
# 建立環境
apipulse env create production --base-url https://api.prod.com -v api_key=secret123

# 列出所有環境
apipulse env list

# 切換環境
apipulse env use production

# 查看環境詳情
apipulse env show production
```

**動態變數：**
- `{{$timestamp}}` - 當前 Unix 時間戳
- `{{$uuid}}` - 隨機 UUID
- `{{$randomInt}}` - 隨機整數
- `{{$isoTimestamp}}` - ISO 格式時間戳

#### 測試斷言

```bash
# 狀態碼斷言
apipulse GET https://api.example.com/users --assert status:200

# JSON 路徑斷言
apipulse GET https://api.example.com/users --assert json:data.length=10

# Header 斷言
apipulse GET https://api.example.com/users --assert header:content-type

# 響應時間斷言
apipulse GET https://api.example.com/users --assert time:2.0

# 多個斷言
apipulse GET https://api.example.com/users --assert status:200 --assert json:data.0.id --assert time:1.0
```

#### 請求歷史

```bash
# 查看歷史
apipulse history list

# 顯示特定請求
apipulse history show abc123

# 重放請求
apipulse history replay abc123

# 清空歷史
apipulse history clear
```

#### 匯出為 cURL

```bash
# 生成 cURL 命令
apipulse GET https://api.example.com/users --curl
```

### 💡 設計理念

APIPulse 遵循以下設計原則：

1. **簡潔優先**: 命令直觀易記
2. **零依賴**: 無需 pip 安裝依賴 - 只需 Python 3.8+
3. **開發者體驗**: 美觀的輸出，友好的錯誤提示
4. **腳本友好**: 完美適配 CI/CD 流水線和自動化
5. **可移植性**: 單檔案，可在任何運行 Python 的地方使用

### 📦 專案結構

```
apipulse/
├── apipulse.py      # 主應用（單檔案！）
├── setup.py         # 套件安裝配置
├── pyproject.toml   # 現代 Python 打包配置
├── requirements.txt # 可選依賴
├── Makefile         # 開發任務
├── LICENSE          # MIT 授權條款
└── README.md        # 本檔案
```

### 🤝 貢獻指南

歡迎貢獻！請隨時提交 Pull Request。

1. Fork 本倉庫
2. 建立您的功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交您的更改 (`git commit -m 'feat: 添加 amazing 功能'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 開啟 Pull Request

### 📄 開源協議

本專案採用 MIT 授權條款 - 詳情請參閱 [LICENSE](LICENSE) 檔案。

---

<div align="center">

**Made with ❤️ by the APIPulse Team**

⭐ Star us on GitHub — it motivates us a lot!

</div>

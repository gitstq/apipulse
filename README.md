<div align="center">

# 🚀 APIPulse

**Lightweight Terminal HTTP API Testing & Debugging Engine | 轻量级终端HTTP API测试与调试引擎**

[![Python](https://img.shields.io/badge/Python-3.7+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg)]()
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-brightgreen.svg)]()

</div>

---

## 🌐 Language Selection | 语言选择

- [🇺🇸 English](README_EN.md)
- [🇨🇳 简体中文](README_CN.md)

---

## 🎉 项目介绍

**APIPulse** 是一款轻量级、零依赖的终端HTTP API测试与调试引擎，专为追求效率和简洁的开发者设计。灵感来源于httpie和curl等流行工具，APIPulse更进一步，提供了集成测试环境、请求历史记录、环境管理和基于集合的测试功能。

### 为什么选择APIPulse？

- **🚀 零依赖**: 纯Python实现，仅使用标准库 - 无需pip安装的麻烦
- **⚡ 极速响应**: 最小化开销，即时启动，完美适合快速API测试
- **🎯 开发者友好**: 直观的命令行界面，语法高亮和格式化输出
- **📊 请求历史**: 自动跟踪和重放之前的请求
- **🔧 环境管理**: 在开发、测试和生产环境之间无缝切换
- **📦 集合支持**: 组织和批量运行多个API测试
- **🌈 美观输出**: 彩色响应和JSON语法高亮

---

## ✨ 核心特性

| 特性 | 描述 |
|------|------|
| **HTTP方法** | 支持 GET、POST、PUT、PATCH、DELETE、HEAD、OPTIONS |
| **自定义请求头** | 易于管理的请求头，支持变量替换 |
| **请求体** | 支持原始数据、表单数据和JSON载荷 |
| **环境变量** | 基于模板的变量替换，使用 `{{variable}}` 语法 |
| **请求历史** | 自动跟踪，支持详细查看和重放 |
| **集合测试** | 将多个请求分组作为测试套件执行 |
| **SSL控制** | 可选禁用SSL验证用于测试 |
| **超时配置** | 可自定义请求超时时间 |

---

## 🚀 快速开始

### 环境要求

- Python 3.7 或更高版本
- 无需外部依赖

### 安装方式

#### 方式1：直接下载

```bash
# 克隆仓库
git clone https://github.com/gitstq/apipulse.git
cd apipulse

# 添加执行权限并加入PATH
chmod +x apipulse.py
sudo cp apipulse.py /usr/local/bin/apipulse
```

#### 方式2：pip安装

```bash
pip install apipulse
```

#### 方式3：独立脚本

直接下载 `apipulse.py` 并运行：

```bash
python apipulse.py --help
```

---

## 📖 使用指南

### 基础HTTP请求

```bash
# GET请求
apipulse get https://api.example.com/users

# POST JSON数据
apipulse post https://api.example.com/users -j '{"name": "张三", "email": "zhangsan@example.com"}'

# POST表单数据
apipulse post https://api.example.com/login -f username=admin -f password=secret

# PUT请求
apipulse put https://api.example.com/users/1 -j '{"name": "李四"}'

# DELETE请求
apipulse delete https://api.example.com/users/1

# 自定义请求头
apipulse get https://api.example.com/protected -H "Authorization: Bearer token123" -H "X-API-Key: secret"
```

### 环境管理

```bash
# 列出环境
apipulse env list

# 创建/设置环境变量
apipulse env set production API_KEY your_secret_key

# 切换环境
apipulse env use production

# 显示当前环境变量
apipulse env show

# 在请求中使用变量 (语法: {{variable_name}})
apipulse get https://api.example.com/data -H "Authorization: Bearer {{API_KEY}}"
```

### 请求历史

```bash
# 查看最近的请求
apipulse history

# 查看特定请求详情
apipulse history -s 42

# 清空历史
apipulse history --clear
```

### 集合测试

```bash
# 列出集合
apipulse collection list

# 运行集合
apipulse collection run my-api-tests
```

---

## 💡 设计思路

APIPulse遵循以下设计原则：

1. **简洁性**: 无需复杂配置，学习曲线极低
2. **零依赖**: 纯Python标准库，最大化可移植性
3. **开发者体验**: 美观、可读的输出，支持语法高亮
4. **灵活性**: 支持多种认证方法和数据格式
5. **生产力**: 历史和集合功能，提高API测试效率

---

## 📦 打包与部署

### 构建源码包

```bash
# 克隆仓库
git clone https://github.com/gitstq/apipulse.git
cd apipulse

# 构建包
python setup.py sdist bdist_wheel

# 本地安装
pip install -e .
```

### 跨平台可执行文件

使用PyInstaller构建独立可执行文件：

```bash
# 安装PyInstaller
pip install pyinstaller

# 构建
pyinstaller --onefile --name apipulse apipulse.py

# 可执行文件位于 dist/apipulse
```

---

## 🤝 贡献指南

我们欢迎贡献！请查看 [CONTRIBUTING.md](CONTRIBUTING.md) 了解贡献规范。

---

## 📄 开源协议

本项目采用 MIT 协议 - 详见 [LICENSE](LICENSE) 文件。

---

## 🔗 相关链接

- **GitHub**: https://github.com/gitstq/apipulse
- **问题反馈**: https://github.com/gitstq/apipulse/issues
- **版本发布**: https://github.com/gitstq/apipulse/releases

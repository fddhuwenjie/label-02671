# CBOM Analyzer - 密码资产清单分析平台

基于 YARA 特征文件，对开源代码进行密码学函数检测，自动生成密码资产清单（CBOM - Cryptographic Bill of Materials）。

## 快速开始

本项目提供两种使用方式：

### 方式一：命令行工具（轻量级，推荐）

无需 Docker，仅需 Python 3.10+ 即可直接使用：

```bash
cd backend
pip install -r requirements.txt

# 分析代码
python cli.py -y crypto.yar -c ./your_code -l python -o report.json
```

> 💡 CLI 是完全独立的 Python 程序，不依赖数据库或 Web 服务，适合集成到 CI/CD 流程中。

### 方式二：Web 管理平台（全功能）

提供可视化界面、用户管理、历史记录等完整功能：

```bash
docker-compose up --build -d
```

访问 http://localhost:8081 使用管理后台。

---

## How to Run (Docker)

### 环境要求
- Docker 20.10+
- Docker Compose v2+

### 一键启动

```bash
docker-compose up --build -d
```

启动后访问：
- **管理后台**: http://localhost:8081
- **后端API**: http://localhost:8000
- **API文档**: http://localhost:8000/docs
- **数据库**: PostgreSQL @ localhost:5432

### 停止服务

```bash
docker-compose down
```

### 清理数据

```bash
docker-compose down -v
```

## 自动化测试

项目包含完整的单元测试套件，使用 pytest 框架。

### 运行测试

```bash
cd backend

# 安装测试依赖
pip install pytest pytest-asyncio

# 运行所有测试
pytest

# 运行测试并显示覆盖率
pytest --cov=app --cov-report=html

# 运行特定测试文件
pytest tests/test_yara_parser.py -v

# 运行特定测试类
pytest tests/test_analyzers.py::TestCAnalyzer -v
```

### 测试覆盖范围

| 测试模块 | 覆盖内容 |
|----------|----------|
| test_yara_parser.py | YARA规则解析、meta字段提取、多规则处理 |
| test_fuzzy_matcher.py | 精确匹配、模糊匹配、阈值边界、库前缀匹配 |
| test_analyzers.py | C/Python/Java分析器、token提取、文件扫描 |
| test_cbom_generator.py | CBOM报告生成、组件分组、元数据格式 |

## 命令行使用 (CLI)

除了 Web 界面，还支持通过命令行直接进行代码分析：

### 安装依赖

```bash
cd backend
pip install -r requirements.txt
```

### 命令行参数

```bash
python cli.py --yara <yara_files...> --code <code_path> --lang <language> [options]
```

| 参数 | 简写 | 必填 | 说明 |
|------|------|------|------|
| --yara | -y | ✅ | YARA特征文件路径，支持多个文件或目录 |
| --code | -c | ✅ | 待分析的代码路径 |
| --lang | -l | ✅ | 代码语言 (c/c++/cpp/python/java/c#/csharp/rust/perl) |
| --output | -o | ❌ | 输出报告文件路径（默认stdout） |
| --threshold | -t | ❌ | 模糊匹配阈值 0-1（默认0.6） |
| --summary | | ❌ | 仅输出摘要信息 |
| --verbose | -v | ❌ | 显示详细日志 |

### CLI 示例

```bash
# 分析Python代码（单个YARA文件）
python cli.py -y signatures/crypto.yar -c ./src -l python

# 使用多个YARA文件
python cli.py -y mbedtls.yar openssl.yar botan.yar -c ./project -l c

# 使用多个目录
python cli.py -y ./sigs/crypto/ ./sigs/tls/ -c ./app -l java

# 混合使用文件和目录
python cli.py -y rules.yar ./more_rules/ -c ./code -l c++

# 分析C代码并保存报告
python cli.py -y rules.yar -c ./project -l c -o report.json

# 显示摘要信息
python cli.py -y sigs/ -c ./app -l java --summary -v

# 调整匹配阈值
python cli.py -y crypto.yar -c ./code -l rust --threshold 0.7
```

### 输出示例

```json
{
  "metadata": {
    "tool": "CBOM Analyzer",
    "version": "1.0.0",
    "target": "./src",
    "language": "python"
  },
  "summary": {
    "total_files_scanned": 15,
    "total_matches": 8,
    "total_components": 3,
    "risk_level": "medium",
    "scan_duration": 1.23
  },
  "components": [...]
}
```

## Services

| 服务 | 技术栈 | 端口 | 说明 |
|------|--------|------|------|
| frontend-admin | React 18 + Ant Design 5 + Vite | 8081 | 管理后台 |
| backend | Python 3.12 + FastAPI + SQLAlchemy | 8000 | 后端API |
| db | PostgreSQL 16 | 5432 | 数据库 |

### 数据库配置
- 数据库名: `cbom_db`
- 用户名: `cbom_user`
- 密码: `cbom_pass_2024`

## 测试账号

| 角色 | 用户名 | 密码 | 权限说明 |
|------|--------|------|----------|
| 管理员 | admin | admin123 | 全部权限：用户管理、特征文件上传/删除、分析任务管理 |
| 普通用户 | testuser | user123 | 查看特征文件、创建/查看分析任务 |

## 题目内容

### 项目概述

开发一个基于 YARA 特征文件的密码学代码分析平台，核心功能包括：

1. **YARA 特征文件管理**：上传、解析、管理 YARA 格式的密码函数特征文件
2. **多语言代码分析**：支持 C/C++、Python、Java、C#、Rust、Perl 等语言的代码扫描
3. **模糊匹配引擎**：采用前缀匹配、子串匹配、Levenshtein 距离等多种策略进行函数签名匹配
4. **CBOM 报告生成**：生成标准化 JSON 格式的密码资产清单报告
5. **RBAC 权限系统**：管理员与普通用户角色分离，管理员拥有用户管理、数据删除等特权

### 安全特性

| 安全项 | 实现方式 |
|--------|----------|
| CORS | 白名单域名控制，通过 `CORS_ORIGINS` 环境变量配置 |
| JWT Token | 2 小时过期，HS256 签名 |
| 文件上传 | 仅允许 `.yar` / `.yara` 扩展名，50MB 大小限制 |
| 路径穿越防护 | `code_path` 规范化后必须位于 `/app/scans` 目录下 |
| 权限控制 | 管理员专属接口返回 403，普通用户不可越权 |
| 全局异常处理 | `GlobalExceptionHandler` 统一 API 响应格式 |

### 权限矩阵

| 操作 | 管理员 | 普通用户 |
|------|--------|----------|
| 仪表盘 | Yes | Yes |
| 查看特征文件 | Yes | Yes |
| 上传/删除特征文件 | Yes | No |
| 创建分析任务 | Yes | Yes |
| 查看分析报告 | Yes | Yes |
| 删除分析任务 | Yes | No |
| 用户管理（CRUD） | Yes | No |

### 核心特性

#### 模糊匹配策略
- **精确匹配**: 函数名完全一致，置信度 100%
- **前缀匹配**: 基于库前缀匹配（如 `mbedtls_ssl_` 前缀），自动关联同库变体
- **子串匹配**: 特征串在代码标识符中出现
- **模糊匹配**: 基于 SequenceMatcher 的编辑距离相似度

#### 支持的 YARA 特征格式

> ⚠️ **注意**：本项目使用自定义的正则解析器（`yara_parser.py`）而非 `yara-python` 库，以避免 C 依赖并简化部署。
> 
> **支持的特性**：
> - 标准 `rule` 定义语法
> - `meta` 段：library、version、function、description 等字段
> - `strings` 段：字符串变量定义（`$var = "string"`）
> - `condition` 段：基本条件表达式
> 
> **不支持的特性**（如需完整 YARA 支持，请集成 `yara-python` 库）：
> - 十六进制字符串（`$hex = { E2 34 A1 }`）
> - 正则表达式字符串（`$re = /regex/`）
> - 复杂条件表达式（`any of them`、`#var > 5`）
> - `include` 指令
> - 模块导入（`import "pe"`）

```
rule Func_embedssl
{
    meta:
        description = "Functions extracted from embedssl.h"
        total_functions = 93

    strings:
        $func002 = "mbedtls_ssl_async_cancel_t"
        $func003 = "mbedtls_ssl_async_resume_t"
}
```

#### 可扩展架构
- 语言分析器采用插件式架构，每种语言一个独立文件
- 新增语言支持只需实现 `BaseAnalyzer` 接口并注册到 `ANALYZER_MAP`
- 已实现: C/C++, Python, Java, C#, Rust, Perl

### 项目结构

```
├── backend/                    # FastAPI 后端服务
│   ├── app/
│   │   ├── analyzers/         # 语言分析器（可扩展）
│   │   ├── controllers/       # API 路由控制器
│   │   ├── core/              # 核心引擎（YARA解析/模糊匹配/CBOM生成）
│   │   ├── entities/          # 数据库实体
│   │   ├── exceptions/        # 全局异常处理
│   │   ├── repositories/      # 数据访问层
│   │   ├── schemas/           # DTO 数据传输对象
│   │   └── services/          # 业务逻辑层
│   ├── Dockerfile
│   └── requirements.txt
├── frontend-admin/            # React 管理后台
│   ├── src/
│   │   ├── api/               # API 客户端
│   │   ├── components/        # 公共组件
│   │   └── pages/             # 页面组件
│   ├── Dockerfile
│   └── nginx.conf
├── db/
│   └── init.sql               # 数据库初始化脚本
├── docker-compose.yml
└── README.md
```

### API 接口

| 方法 | 路径 | 权限 | 说明 |
|------|------|------|------|
| POST | /api/auth/login | Public | 用户登录 |
| POST | /api/auth/register | Public | 用户注册 |
| GET | /api/auth/me | Auth | 获取当前用户 |
| GET | /api/signatures | Auth | 特征文件列表 |
| POST | /api/signatures | Admin | 上传特征文件 |
| GET | /api/signatures/:id | Auth | 特征文件详情 |
| DELETE | /api/signatures/:id | Admin | 删除特征文件 |
| GET | /api/analyses | Auth | 分析任务列表 |
| POST | /api/analyses | Auth | 创建分析任务 |
| GET | /api/analyses/:id | Auth | 分析任务详情 |
| GET | /api/analyses/:id/report | Auth | 获取 CBOM 报告 |
| DELETE | /api/analyses/:id | Admin | 删除分析任务 |
| GET | /api/dashboard/stats | Auth | 仪表盘统计 |
| GET | /api/users | Admin | 用户列表 |
| POST | /api/users | Admin | 创建用户 |
| PUT | /api/users/:id | Admin | 更新用户 |
| DELETE | /api/users/:id | Admin | 删除用户 |
| GET | /api/health | Public | 健康检查 |

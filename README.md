# Godot 离线文档查询服务 (godot-docs-mcp)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Godot 4.x](https://img.shields.io/badge/Godot-4.x-green.svg)](https://godotengine.org/)

本地部署的 Godot 文档查询工具，通过 MCP（Model Context Protocol）协议为 AI 助手提供准确的文档参考，避免代码生成时出现 API 使用错误或版本不匹配的问题。

[English Documentation](README_EN.md) | [中文文档](README.md)

---

## 📋 目录

- [功能特性](#-功能特性)
- [快速开始](#-快速开始)
- [安装步骤](#-安装步骤)
- [配置说明](#-配置说明)
- [可用工具](#-可用工具)
- [使用示例](#-使用示例)
- [项目结构](#-项目结构)
- [获取文档](#-获取文档)
- [常见问题](#-常见问题)
- [开发测试](#-开发测试)
- [相关链接](#-相关链接)

---

## ✨ 功能特性

- 🔌 **MCP 协议支持** - 无缝集成 Claude Desktop、Cursor 等 AI 工具
- 🚀 **快速响应** - 本地运行，无需联网，毫秒级响应
- 📚 **全文搜索** - 支持 Godot 4.x 官方文档的全文检索
- 🌐 **多语言支持** - 支持中英文混合查询
- 🧹 **智能清洗** - 自动过滤 HTML 标签，提取核心内容
- 🔍 **精准查询** - 支持按文档类型过滤（类参考、教程、入门指南等）

---

## 🚀 快速开始

```bash
# 1. 克隆项目
git clone <repository-url>
cd godot-docs-mcp

# 2. 安装依赖
pip install -e .

# 3. 下载并配置 Godot 文档
# 将文档解压到项目根目录下的 godot-docs-html-master 文件夹

# 4. 构建索引（首次使用）
python -c "from src.index import build_index; build_index()"

# 5. 测试运行
python -m src.server
```

---

## 📦 安装步骤

### 环境要求

- **Python**: 3.10 或更高版本
- **Godot 文档**: HTML 格式的离线文档

### 安装依赖

使用 pip：
```bash
pip install -e .
```

使用 uv（推荐，更快速）：
```bash
uv pip install -e .
```

---

## ⚙️ 配置说明

### 环境变量

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| `GODOT_DOCS_PATH` | Godot 文档路径 | `./godot-docs-html-master` |
| `GODOT_INDEX_PATH` | 索引文件存储路径 | `~/.cache/godot-mcp-index` |

#### 设置环境变量

**Windows:**
```cmd
set GODOT_DOCS_PATH=D:\path\to\godot-docs-html
set GODOT_INDEX_PATH=D:\path\to\index
```

**Linux/Mac:**
```bash
export GODOT_DOCS_PATH="/path/to/godot-docs-html"
export GODOT_INDEX_PATH="/path/to/index"
```

### Claude Desktop 配置

**配置文件位置：**
- Windows: `%APPDATA%\Claude\claude_desktop_config.json`
- macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`

**配置示例：**
```json
{
  "mcpServers": {
    "godot-docs": {
      "command": "uv",
      "args": [
        "--directory",
        "D:\\path\\to\\godot-docs-mcp",
        "run",
        "src/server.py"
      ],
      "env": {
        "GODOT_DOCS_PATH": "D:\\path\\to\\godot-docs-html-master"
      }
    }
  }
}
```

### Cursor 配置

在 Cursor 设置中找到 **MCP** 选项，添加相同配置即可。

📖 详细配置指南请参考 [MCP_CONFIG_GUIDE.md](MCP_CONFIG_GUIDE.md)。

---

## 🛠️ 可用工具

### 1. search_docs - 搜索文档

在本地文档中搜索关键词，支持中英文混合查询。

```python
search_docs(query, limit=10, doc_type=None)
```

**参数说明：**

| 参数 | 类型 | 说明 | 默认值 |
|------|------|------|--------|
| `query` | str | 搜索关键词 | 必填 |
| `limit` | int | 返回结果数量 | 10 |
| `doc_type` | str | 文档类型过滤 | None |

**doc_type 可选值：**
- `class` - 类参考文档
- `tutorial` - 教程
- `about` - 关于
- `getting_started` - 入门指南

**示例：**
```python
# 搜索定时器相关文档
search_docs("timer create")
search_docs("创建定时器")

# 搜索 Node2D 类文档
search_docs("Node2D", doc_type="class")

# 获取更多结果
search_docs("signal", limit=20)
```

### 2. read_doc - 读取文档

读取指定文档的完整内容。

```python
read_doc(url, max_length=None)
```

**参数说明：**

| 参数 | 类型 | 说明 | 默认值 |
|------|------|------|--------|
| `url` | str | 文档 URL（从搜索结果获取） | 必填 |
| `max_length` | int | 最大字符数限制 | None |

**示例：**
```python
# 先搜索
results = search_docs("Node2D")
# 从结果中获取 URL 并读取
read_doc(results[0]["url"])
```

### 3. get_class_doc - 获取类文档

快速获取指定 Godot 类的完整文档。

```python
get_class_doc(class_name)
```

**示例：**
```python
get_class_doc("Node2D")
get_class_doc("Timer")
get_class_doc("HTTPRequest")
```

### 4. rebuild_index - 重建索引

强制重新构建文档索引，当文档更新或索引损坏时使用。

```python
rebuild_index()
```

### 5. index_status - 查看索引状态

查看当前索引的统计信息和状态。

```python
index_status()
```

---

## 💡 使用示例

### 基础使用流程

在 AI 对话中直接提问，AI 会自动调用文档查询工具：

```
用户：如何在 Godot 中创建一个定时器？

AI: [自动执行 search_docs("timer create")]
    [自动执行 read_doc(...)]
    
根据 Godot 文档，创建定时器有以下几种方式：

1. 使用 Timer 节点
   - 添加 Timer 节点到场景
   - 设置 wait_time 属性
   - 连接 timeout 信号
   - 调用 start() 方法启动

2. 使用 create_timer() 函数
   ...
```

### 推荐工作流程

1. **搜索** - 使用 `search_docs()` 查找相关文档
2. **筛选** - 从结果中选择最相关的条目
3. **读取** - 使用 `read_doc()` 或 `get_class_doc()` 获取详细内容
4. **生成** - 基于准确的文档信息生成代码

---

## 📁 项目结构

```
godot-docs-mcp/
├── pyproject.toml          # 项目配置文件
├── README.md               # 使用说明（中文）
├── README_EN.md            # 使用说明（英文）
├── MCP_CONFIG_GUIDE.md     # MCP 配置详细指南
├── godot-docs-html-master/ # Godot 离线文档目录
├── test_full.py            # 完整功能测试
├── test_search.py          # 搜索功能测试
└── src/
    ├── __init__.py         # 包初始化
    ├── config.py           # 配置管理
    ├── parser.py           # HTML 文档解析
    ├── index.py            # 搜索索引管理
    └── server.py           # MCP 服务器入口
```

---

## 📥 获取文档

### 从官网下载

**稳定版（推荐）：**
```bash
wget https://docs.godotengine.org/_static/godot-docs-stable.zip
unzip godot-docs-stable.zip -d godot-docs-html-master/
```

**最新版：**
```bash
wget https://docs.godotengine.org/_static/godot-docs-latest.zip
unzip godot-docs-latest.zip -d godot-docs-html-master/
```

### Windows 用户

1. 访问 [Godot 文档下载页面](https://docs.godotengine.org/)
2. 点击页面底部的 "Download offline docs" 链接
3. 下载后解压到项目目录

---

## ❓ 常见问题

### 索引构建失败

**可能原因：**
- 文档目录路径不正确
- 磁盘空间不足（需要约 100-200MB）
- 文档格式不匹配

**解决方案：**
```bash
# 1. 检查路径设置
echo $GODOT_DOCS_PATH  # Linux/Mac
echo %GODOT_DOCS_PATH%  # Windows

# 2. 检查磁盘空间

# 3. 手动重建索引
python -c "from src.index import build_index; build_index()"
```

### 搜索无结果

**排查步骤：**
1. 运行 `index_status()` 检查索引状态
2. 确认索引中有文档：`index_status()` 查看文档数量
3. 尝试使用英文关键词（文档主要为英文）
4. 如索引为空，运行 `rebuild_index()` 重建

### MCP 连接问题

**检查清单：**
- [ ] Python 环境和依赖已正确安装
- [ ] 配置文件中使用绝对路径
- [ ] 路径中的反斜杠已正确转义（Windows 使用 `\\`）
- [ ] 检查 MCP 服务器日志输出

**查看日志：**
```bash
python -m src.server
```

---

## 🧪 开发测试

### 运行测试

```bash
# 测试搜索功能
python test_search.py

# 测试完整功能
python test_full.py

# 直接运行服务器
python -m src.server

# 使用 uv 运行
uv run src/server.py
```

### 调试模式

```bash
# 查看详细日志
python -m src.server --verbose
```

---

## 📄 许可证

MIT License

---

## 🔗 相关链接

- [English Documentation](README_EN.md) - 英文版使用说明
- [MCP_CONFIG_GUIDE.md](MCP_CONFIG_GUIDE.md) - MCP 配置详细指南
- [Godot Engine](https://godotengine.org/) - Godot 引擎官网
- [Godot 文档](https://docs.godotengine.org/) - Godot 官方文档
- [MCP 协议](https://modelcontextprotocol.io/) - Model Context Protocol
- [Whoosh 搜索引擎](https://bitbucket.org/mchaput/whoosh/) - 本项目使用的搜索引擎

---

<p align="center">
  <em>如果这个项目对你有帮助，请给一个 ⭐️ Star 支持！</em>
</p>
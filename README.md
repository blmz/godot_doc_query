# Godot 离线文档查询服务

本地部署的 Godot 文档查询工具，通过 MCP 协议为 AI 助手提供准确的文档参考，避免代码生成时出现 API 使用错误或版本不匹配的问题。

## 功能说明

- 本地运行，无需联网，响应速度快
- 支持 Godot 4.x 官方文档的全文搜索
- 自动清洗 HTML 内容，提取核心信息
- 可在 Claude Desktop、Cursor 等 AI 工具中直接使用

## 安装步骤

### 环境准备

- Python 3.10 或更高版本
- Godot 离线文档（HTML 格式）

### 安装依赖

```bash
pip install -e .
```

如果使用 uv：

```bash
uv pip install -e .
```

## 配置说明

### 文档路径

默认查找项目根目录下的 `godot-docs-html-master` 目录。如需自定义，设置环境变量：

```bash
# Windows
set GODOT_DOCS_PATH=D:\path	o\godot-docs-html

# Linux/Mac
export GODOT_DOCS_PATH="/path/to/godot-docs-html"
```

索引文件默认存储在 `~/.cache/godot-mcp-index`，可通过 `GODOT_INDEX_PATH` 修改。

### Claude Desktop 配置

配置文件位置：
- Windows: `%APPDATA%\Claude\claude_desktop_config.json`
- macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "godot-docs": {
      "command": "uv",
      "args": [
        "--directory",
        "D:\path\to\godot_doc_query",
        "run",
        "src/server.py"
      ],
      "env": {
        "GODOT_DOCS_PATH": "D:\path\to\godot-docs-html-master"
      }
    }
  }
}
```

### Cursor 配置

在 Cursor 的设置中找到 MCP 选项，添加相同配置即可。详细配置说明可参考 [MCP_CONFIG_GUIDE.md](MCP_CONFIG_GUIDE.md)。

## 可用工具

### 搜索文档

```
search_docs(query, limit=10, doc_type=None)
```

在本地文档中搜索关键词。支持中英文混合查询。

参数说明：
- `query`: 搜索词，如 "Node2D 旋转" 或 "how to create timer"
- `limit`: 返回结果数量，默认 10 条
- `doc_type`: 文档类型，可选 `class`、`tutorial`、`about`、`getting_started`

### 读取文档

```
read_doc(url, max_length=None)
```

读取指定文档的完整内容。URL 从搜索结果中获取。

### 类文档查询

```
get_class_doc(class_name)
```

快速获取指定类的文档，如 `get_class_doc("Node2D")`。

### 索引管理

```
rebuild_index()  # 重建索引
index_status()   # 查看索引状态
```

更新文档后执行 `rebuild_index()` 重新建立索引。

## 使用示例

在 AI 对话中，可以直接提问，AI 会自动调用文档查询工具：

```
用户: 如何在 Godot 中创建一个定时器？

AI: [自动执行 search_docs("timer create")]
    [自动执行 read_doc(...)]
    根据文档，创建定时器需要...
```

建议的使用流程：
1. 先搜索相关文档
2. 选择最相关的结果读取内容
3. 基于准确的文档信息生成代码

## 项目结构

```
godot_doc_query/
├── pyproject.toml          # 项目配置文件
├── README.md               # 使用说明
├── MCP_CONFIG_GUIDE.md     # MCP 配置详细指南
├── godot-docs-html-master/ # Godot 离线文档目录
└── src/
    ├── __init__.py
    ├── config.py           # 配置管理
    ├── parser.py           # HTML 文档解析
    ├── index.py            # 搜索索引管理
    └── server.py           # MCP 服务器入口
```

## 获取文档

从 Godot 官网下载离线文档：

```bash
# 稳定版
wget https://docs.godotengine.org/_static/godot-docs-stable.zip

# 最新版
wget https://docs.godotengine.org/_static/godot-docs-latest.zip

# 解压到项目目录
unzip godot-docs-stable.zip -d godot-docs-html-master/
```

Windows 用户可直接从浏览器下载后解压。

## 常见问题

**索引构建失败**
- 检查文档目录路径是否正确
- 确保磁盘空间充足（约需 100-200MB）
- 尝试运行 `rebuild_index()` 重建索引

**搜索无结果**
- 运行 `index_status()` 检查索引状态
- 如索引为空，等待构建完成或手动重建
- 尝试使用英文关键词查询

**MCP 连接问题**
- 确认 Python 环境和依赖已正确安装
- 配置中使用绝对路径
- 检查 MCP 服务器日志输出

## 开发测试

```bash
# 测试运行
python -m src.server

# 或使用 uv
uv run src/server.py
```

## 许可证

MIT License

## 相关链接

- [Godot Engine](https://godotengine.org/)
- [MCP 协议文档](https://modelcontextprotocol.io/)
- [Whoosh](https://bitbucket.org/mchaput/whoosh/) - 纯 Python 搜索引擎
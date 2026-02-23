# MCP 服务器配置指南

## Cline (VS Code 扩展) 配置

### 方法 1: 通过设置界面配置

1. 打开 VS Code 设置 (Ctrl+,)
2. 搜索 "Cline MCP Settings"
3. 点击 "Edit in settings.json"
4. 添加以下配置：

```json
{
  "cline_mcp_servers": {
    "godot-offline": {
      "command": "python",
      "args": ["e:/MyCode/Python/godot_doc_query/src/server.py"],
      "env": {
        "GODOT_DOCS_PATH": "e:/MyCode/Python/godot_doc_query/godot-docs-html-master"
      }
    }
  }
}
```

### 方法 2: 直接编辑配置文件

编辑文件：`%APPDATA%\Code\User\globalStorage\saoudrizwan.claude-dev\settings\cline_mcp_settings.json`

```json
{
  "mcpServers": {
    "godot-offline": {
      "command": "python",
      "args": ["e:/MyCode/Python/godot_doc_query/src/server.py"],
      "env": {
        "GODOT_DOCS_PATH": "e:/MyCode/Python/godot_doc_query/godot-docs-html-master"
      }
    }
  }
}
```

### 方法 3: 使用 uv (推荐，更稳定)

```json
{
  "mcpServers": {
    "godot-offline": {
      "command": "uv",
      "args": [
        "--directory",
        "e:/MyCode/Python/godot_doc_query",
        "run",
        "src/server.py"
      ]
    }
  }
}
```

---

## Claude Code (CLI) 配置

编辑配置文件：`~/.config/claude-code/config.json` (Linux/Mac) 或 `%APPDATA%\claude-code\config.json` (Windows)

```json
{
  "mcp": {
    "servers": {
      "godot-offline": {
        "command": "python",
        "args": ["e:/MyCode/Python/godot_doc_query/src/server.py"],
        "env": {
          "GODOT_DOCS_PATH": "e:/MyCode/Python/godot_doc_query/godot-docs-html-master"
        }
      }
    }
  }
}
```

或者使用绝对路径的 Python：

```json
{
  "mcp": {
    "servers": {
      "godot-offline": {
        "command": "C:\\Python313\\python.exe",
        "args": ["e:/MyCode/Python/godot_doc_query/src/server.py"]
      }
    }
  }
}
```

---

## Qwen Code (通义灵码) 配置

### 方法 1: 通过设置界面

1. 打开 VS Code
2. 按 Ctrl+Shift+P 打开命令面板
3. 输入 "Qwen Code: Configure MCP Servers"
4. 添加配置：

```json
{
  "mcpServers": {
    "godot-offline": {
      "command": "python",
      "args": ["e:/MyCode/Python/godot_doc_query/src/server.py"],
      "env": {
        "GODOT_DOCS_PATH": "e:/MyCode/Python/godot_doc_query/godot-docs-html-master"
      }
    }
  }
}
```

### 方法 2: 编辑配置文件

编辑文件：`%APPDATA%\Code\User\settings.json`

```json
{
  "qwen.mcpServers": {
    "godot-offline": {
      "command": "python",
      "args": ["e:/MyCode/Python/godot_doc_query/src/server.py"],
      "env": {
        "GODOT_DOCS_PATH": "e:/MyCode/Python/godot_doc_query/godot-docs-html-master"
      }
    }
  }
}
```

---

## 验证配置

### 在 Cline 中验证

1. 重启 VS Code
2. 打开 Cline 聊天窗口
3. 输入：`@godot-offline 搜索 Timer 类`
4. 或输入：`请搜索 Godot Timer 相关的文档`

### 在 Claude Code 中验证

```bash
claude
> 请搜索 Godot Timer 相关的文档
```

### 在 Qwen Code 中验证

1. 重启 VS Code
2. 打开通义灵码聊天
3. 输入：`搜索 Godot Timer 类文档`

---

## 常见问题

### 1. Python 找不到模块错误

确保已安装依赖：
```bash
cd e:/MyCode/Python/godot_doc_query
pip install -e .
```

### 2. 路径错误

- 使用绝对路径
- Windows 路径使用正斜杠 `/` 或双反斜杠 `\\`
- 确保路径中包含的目录确实存在

### 3. 权限问题

如果 Python 无法执行，尝试：
- 以管理员身份运行 VS Code
- 或将 Python 添加到系统 PATH

### 4. 使用虚拟环境

如果使用虚拟环境，配置应为：
```json
{
  "mcpServers": {
    "godot-offline": {
      "command": "e:/MyCode/Python/godot_doc_query/.venv/Scripts/python.exe",
      "args": ["e:/MyCode/Python/godot_doc_query/src/server.py"]
    }
  }
}
```

---

## 使用示例

### 示例 1: 搜索类文档
```
请帮我查找 Godot 中 Timer 类的用法
```

### 示例 2: 搜索教程
```
如何在 Godot 中创建 HTTP 请求？
```

### 示例 3: 获取特定类
```
@get_class_doc Node2D
```

### 示例 4: 查看索引状态
```
@index_status
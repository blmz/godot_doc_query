# Godot Offline Documentation Query Service (godot-docs-mcp)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Godot 4.x](https://img.shields.io/badge/Godot-4.x-green.svg)](https://godotengine.org/)

A locally deployed Godot documentation query tool that provides accurate documentation references for AI assistants through the MCP (Model Context Protocol), helping avoid API usage errors or version mismatches in code generation.

[English Documentation](README_EN.md) | [中文文档](README.md)

---

## 📋 Table of Contents

- [Features](#-features)
- [Quick Start](#-quick-start)
- [Installation](#-installation)
- [Configuration](#-configuration)
- [Available Tools](#-available-tools)
- [Usage Examples](#-usage-examples)
- [Project Structure](#-project-structure)
- [Getting Documentation](#-getting-documentation)
- [Troubleshooting](#-troubleshooting)
- [Development & Testing](#-development--testing)
- [Related Links](#-related-links)

---

## ✨ Features

- 🔌 **MCP Protocol Support** - Seamless integration with Claude Desktop, Cursor, and other AI tools
- 🚀 **Fast Response** - Runs locally without internet connection, millisecond-level response
- 📚 **Full-Text Search** - Full-text search support for Godot 4.x official documentation
- 🌐 **Multi-Language** - Supports mixed Chinese and English queries
- 🧹 **Smart Cleaning** - Automatically filters HTML tags and extracts core content
- 🔍 **Precise Query** - Supports filtering by document type (class reference, tutorials, getting started, etc.)

---

## 🚀 Quick Start

```bash
# 1. Clone the project
git clone <repository-url>
cd godot-docs-mcp

# 2. Install dependencies
pip install -e .

# 3. Download and configure Godot documentation
# Extract documentation to godot-docs-html-master folder in project root

# 4. Build index (first time use)
python -c "from src.index import build_index; build_index()"

# 5. Test run
python -m src.server
```

---

## 📦 Installation

### Prerequisites

- **Python**: 3.10 or higher
- **Godot Documentation**: Offline documentation in HTML format

### Install Dependencies

Using pip:
```bash
pip install -e .
```

Using uv (recommended, faster):
```bash
uv pip install -e .
```

---

## ⚙️ Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `GODOT_DOCS_PATH` | Godot documentation path | `./godot-docs-html-master` |
| `GODOT_INDEX_PATH` | Index file storage path | `~/.cache/godot-mcp-index` |

#### Setting Environment Variables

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

### Claude Desktop Configuration

**Configuration file locations:**
- Windows: `%APPDATA%\Claude\claude_desktop_config.json`
- macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`

**Example configuration:**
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

### Cursor Configuration

Find the **MCP** option in Cursor settings and add the same configuration.

📖 For detailed configuration guide, see [MCP_CONFIG_GUIDE.md](MCP_CONFIG_GUIDE.md).

---

## 🛠️ Available Tools

### 1. search_docs - Search Documentation

Search keywords in local documentation. Supports mixed Chinese and English queries.

```python
search_docs(query, limit=10, doc_type=None)
```

**Parameters:**

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `query` | str | Search keyword | Required |
| `limit` | int | Number of results to return | 10 |
| `doc_type` | str | Document type filter | None |

**Available doc_type values:**
- `class` - Class reference documentation
- `tutorial` - Tutorials
- `about` - About pages
- `getting_started` - Getting started guides

**Examples:**
```python
# Search for timer-related documentation
search_docs("timer create")
search_docs("创建定时器")

# Search Node2D class documentation
search_docs("Node2D", doc_type="class")

# Get more results
search_docs("signal", limit=20)
```

### 2. read_doc - Read Documentation

Read the full content of a specified document.

```python
read_doc(url, max_length=None)
```

**Parameters:**

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `url` | str | Document URL (from search results) | Required |
| `max_length` | int | Maximum character limit | None |

**Example:**
```python
# Search first
results = search_docs("Node2D")
# Get URL from results and read content
read_doc(results[0]["url"])
```

### 3. get_class_doc - Get Class Documentation

Quickly get complete documentation for a specific Godot class.

```python
get_class_doc(class_name)
```

**Examples:**
```python
get_class_doc("Node2D")
get_class_doc("Timer")
get_class_doc("HTTPRequest")
```

### 4. rebuild_index - Rebuild Index

Force rebuild the documentation index. Use when documentation is updated or index is corrupted.

```python
rebuild_index()
```

### 5. index_status - View Index Status

View statistics and status of the current index.

```python
index_status()
```

---

## 💡 Usage Examples

### Basic Usage Flow

In AI conversations, ask questions directly and the AI will automatically call documentation query tools:

```
User: How to create a timer in Godot?

AI: [Automatically executes search_docs("timer create")]
    [Automatically executes read_doc(...)]
    
According to Godot documentation, there are several ways to create a timer:

1. Using Timer node
   - Add Timer node to scene
   - Set wait_time property
   - Connect timeout signal
   - Call start() method to start

2. Using create_timer() function
   ...
```

### Recommended Workflow

1. **Search** - Use `search_docs()` to find relevant documentation
2. **Filter** - Select the most relevant entries from results
3. **Read** - Use `read_doc()` or `get_class_doc()` to get detailed content
4. **Generate** - Generate code based on accurate documentation information

---

## 📁 Project Structure

```
godot-docs-mcp/
├── pyproject.toml          # Project configuration file
├── README.md               # Usage guide (Chinese)
├── README_EN.md            # Usage guide (English)
├── MCP_CONFIG_GUIDE.md     # MCP configuration detailed guide
├── godot-docs-html-master/ # Godot offline documentation directory
├── test_full.py            # Full functionality test
├── test_search.py          # Search functionality test
└── src/
    ├── __init__.py         # Package initialization
    ├── config.py           # Configuration management
    ├── parser.py           # HTML document parsing
    ├── index.py            # Search index management
    └── server.py           # MCP server entry point
```

---

## 📥 Getting Documentation

### Download from Official Website

**Stable version (recommended):**
```bash
wget https://docs.godotengine.org/_static/godot-docs-stable.zip
unzip godot-docs-stable.zip -d godot-docs-html-master/
```

**Latest version:**
```bash
wget https://docs.godotengine.org/_static/godot-docs-latest.zip
unzip godot-docs-latest.zip -d godot-docs-html-master/
```

### For Windows Users

1. Visit [Godot Documentation](https://docs.godotengine.org/)
2. Click the "Download offline docs" link at the bottom of the page
3. Download and extract to the project directory

---

## ❓ Troubleshooting

### Index Build Failed

**Possible causes:**
- Incorrect documentation directory path
- Insufficient disk space (requires about 100-200MB)
- Documentation format mismatch

**Solutions:**
```bash
# 1. Check path configuration
echo $GODOT_DOCS_PATH  # Linux/Mac
echo %GODOT_DOCS_PATH%  # Windows

# 2. Check disk space

# 3. Manually rebuild index
python -c "from src.index import build_index; build_index()"
```

### No Search Results

**Troubleshooting steps:**
1. Run `index_status()` to check index status
2. Verify documents exist in index: check document count in `index_status()`
3. Try using English keywords (documentation is primarily in English)
4. If index is empty, run `rebuild_index()` to rebuild

### MCP Connection Issues

**Checklist:**
- [ ] Python environment and dependencies are correctly installed
- [ ] Use absolute paths in configuration
- [ ] Backslashes are properly escaped in paths (use `\\` on Windows)
- [ ] Check MCP server log output

**View logs:**
```bash
python -m src.server
```

---

## 🧪 Development & Testing

### Running Tests

```bash
# Test search functionality
python test_search.py

# Test full functionality
python test_full.py

# Run server directly
python -m src.server

# Run with uv
uv run src/server.py
```

### Debug Mode

```bash
# View detailed logs
python -m src.server --verbose
```

---

## 📄 License

MIT License

---

## 🔗 Related Links

- [中文文档](README.md) - Chinese Documentation
- [MCP_CONFIG_GUIDE.md](MCP_CONFIG_GUIDE.md) - MCP Configuration Guide
- [Godot Engine](https://godotengine.org/) - Godot Engine Official Website
- [Godot Documentation](https://docs.godotengine.org/) - Godot Official Documentation
- [MCP Protocol](https://modelcontextprotocol.io/) - Model Context Protocol
- [Whoosh Search Engine](https://bitbucket.org/mchaput/whoosh/) - Search engine used by this project

---

<p align="center">
  <em>If this project helps you, please give it a ⭐️ Star!</em>
</p>
"""
Godot 离线文档 MCP 服务器
提供 search_docs 和 read_doc 两个工具，用于查询本地 Godot 文档
"""
import asyncio
import sys
from pathlib import Path
from typing import Optional

from mcp.server.fastmcp import FastMCP

from .config import Config
from .index import get_index_manager, IndexManager


# 创建 MCP 服务器实例
mcp = FastMCP(
    "godot-offline-docs",
    dependencies=["beautifulsoup4", "whoosh"],
)

# 全局变量
_config: Optional[Config] = None
_index_manager: Optional[IndexManager] = None


def get_config() -> Config:
    """获取配置（延迟初始化）"""
    global _config
    if _config is None:
        _config = Config.from_env()
    return _config


def get_index_mgr() -> IndexManager:
    """获取索引管理器（延迟初始化）"""
    global _index_manager
    if _index_manager is None:
        _index_manager = get_index_manager(get_config())
        # 确保索引已初始化
        _index_manager.ensure_index()
    return _index_manager


@mcp.tool()
async def search_docs(
    query: str,
    limit: int = 10,
    doc_type: Optional[str] = None
) -> str:
    """
    在本地 Godot 文档中搜索关键词。
    
    参数:
        query: 用户的问题或关键词，如 "Node2D 旋转" 或 "how to create timer"
        limit: 最大返回结果数 (默认 10)
        doc_type: 可选的文档类型过滤，可选值："class", "tutorial", "about", "getting_started"
    
    返回:
        匹配的文档标题和本地路径列表，格式为 Markdown
    
    示例:
        search_docs("Node2D 旋转")
        search_docs("timer", limit=5, doc_type="class")
    """
    index_mgr = get_index_mgr()
    
    # 如果索引为空，尝试构建
    stats = index_mgr.get_stats()
    if stats.get("indexed", 0) == 0 and not index_mgr.is_indexing:
        # 异步构建索引
        asyncio.create_task(_build_index_background())
        return "索引正在构建中，请稍后再试..."
    
    results = index_mgr.search(query, limit=limit, doc_type=doc_type)
    
    if not results:
        return f"未找到与 '{query}' 相关的文档。"
    
    # 格式化输出（紧凑格式，节省 token）
    icons = {"class": "📦", "tutorial": "📖", "getting_started": "🚀", "about": "ℹ️"}
    output = [f"找到 {len(results)} 篇相关文档：\n"]
    
    for i, hit in enumerate(results, 1):
        icon = icons.get(hit["doc_type"], "📄")
        output.append(f"{i}. {icon} **{hit['title']}** [{hit['doc_type']}] → `{hit['url']}`")
    
    output.append("\n用 read_doc(url) 读取内容，类文档可加 section 参数读取特定章节。")
    
    return "\n".join(output)


@mcp.tool()
async def read_doc(url: str, max_length: Optional[int] = None) -> str:
    """
    读取指定 URL 的文档内容。
    
    参数:
        url: 文档 URL，通常从 search_docs 的返回结果中获取
        max_length: 可选的最大字符数限制（默认由配置决定）
    
    返回:
        文档的纯文本内容，包含标题和正文
    
    示例:
        read_doc("file:///.../classes/class_node2d.html")
    """
    index_mgr = get_index_mgr()
    config = get_config()
    
    # 首先尝试从索引获取
    doc = index_mgr.get_document(url)
    
    # 如果索引中没有，尝试直接从文件读取
    if not doc:
        # 从 URL 转回文件路径
        if url.startswith("file://"):
            file_path = url[7:]  # 移除 "file://" 前缀
            # URL 编码解码
            from urllib.parse import unquote
            file_path = unquote(file_path)
            doc = index_mgr.get_document_by_path(file_path)
    
    if not doc:
        return f"❌ 文档不存在或无法读取：{url}"
    
    # 限制内容长度
    content_limit = max_length or config.MAX_CONTENT_LENGTH
    content = doc["content"]
    truncated = len(content) > content_limit
    
    if truncated:
        content = content[:content_limit] + "\n\n...（内容已截断）"
    
    # 格式化输出
    output = [
        f"# {doc['title']}",
        f"\n**类型**: {doc['doc_type']}",
        f"\n**来源**: `{doc['url']}`",
        "\n---\n",
        content,
    ]
    
    if truncated:
        output.append("\n> 提示：内容已被截断，请尝试搜索更具体的关键词。")
    
    return "\n".join(output)


@mcp.tool()
async def get_class_doc(class_name: str) -> str:
    """
    快速获取指定类的文档。
    
    参数:
        class_name: Godot 类名，如 "Node2D", "Timer", "HTTPRequest"
    
    返回:
        类的文档内容
    
    示例:
        get_class_doc("Node2D")
        get_class_doc("Timer")
    """
    # 在索引中搜索
    index_mgr = get_index_mgr()
    results = index_mgr.search(class_name, limit=5, doc_type="class")
    
    # 查找精确匹配的类
    for hit in results:
        if hit["title"].lower() == class_name.lower():
            return await read_doc(hit["url"])
    
    # 如果没有精确匹配，返回最相关的结果
    if results:
        return await read_doc(results[0]["url"])
    
    return f"❌ 未找到类 '{class_name}' 的文档。"


@mcp.tool()
async def rebuild_index() -> str:
    """
    强制重建文档索引。
    
    当文档更新后或索引损坏时使用此工具。
    注意：重建索引可能需要较长时间。
    
    返回:
        重建结果信息
    """
    index_mgr = get_index_mgr()
    
    if index_mgr.is_indexing:
        return "⚠️ 索引正在构建中，请等待完成。"
    
    # 在新线程中执行重建
    loop = asyncio.get_running_loop()
    
    def build():
        count = index_mgr.build_index(force=True)
        return count
    
    try:
        count = await loop.run_in_executor(None, build)
        return f"✅ 索引重建完成，共索引 {count} 篇文档。"
    except Exception as e:
        return f"❌ 索引重建失败：{e}"


@mcp.tool()
async def index_status() -> str:
    """
    查看索引状态统计信息。
    
    返回:
        索引状态信息，包括文档数量、状态等
    """
    index_mgr = get_index_mgr()
    stats = index_mgr.get_stats()
    config = get_config()
    
    status_emoji = {
        "ready": "✅",
        "indexing": "🔄",
        "error": "❌",
        "not_initialized": "⏳",
    }
    
    output = [
        "## Godot 文档索引状态",
        f"\n状态：{status_emoji.get(stats.get('status', 'unknown'), '❓')} {stats.get('status', 'unknown')}",
        f"已索引文档数：**{stats.get('indexed', 0)}**",
        f"文档目录：`{config.DOCS_ROOT}`",
        f"索引目录：`{stats.get('index_dir', 'N/A')}`",
    ]
    
    return "\n".join(output)


def _extract_section(content: str, section: str) -> str:
    """从文档中提取指定章节，用于减少 token 消耗"""
    import re

    # 常用章节名映射（支持别名）
    aliases = {
        "description": ["Description", "描述"],
        "properties": ["Property Descriptions", "Properties", "属性"],
        "methods": ["Method Descriptions", "Methods", "方法"],
        "signals": ["Signals", "信号"],
        "enums": ["Enumerations", "枚举"],
        "constants": ["Constants", "常量"],
    }

    targets = aliases.get(section.lower(), [section])

    # 按二级标题 (##) 分割
    parts = re.split(r'(?=^## )', content, flags=re.MULTILINE)

    for part in parts:
        heading = part.split('\n', 1)[0].lstrip('#').strip()
        for target in targets:
            if target.lower() in heading.lower():
                return part.strip()

    # 未找到时列出可用章节
    headings = [p.split('\n', 1)[0].lstrip('#').strip()
                for p in parts if p.strip().startswith('##')]
    return f"未找到章节 '{section}'。可用：{', '.join(headings)}"


async def _build_index_background():
    """后台构建索引"""
    index_mgr = get_index_mgr()
    loop = asyncio.get_running_loop()
    
    def build():
        count = index_mgr.build_index()
        return count
    
    try:
        count = await loop.run_in_executor(None, build)
        print(f"Background index build complete: {count} documents")
    except Exception as e:
        print(f"Background index build failed: {e}")


def main():
    """MCP 服务器入口函数"""
    # 初始化配置和索引管理器
    config = get_config()
    index_mgr = get_index_mgr()
    
    print(f"Godot Offline Docs MCP Server")
    print(f"Docs root: {config.DOCS_ROOT}")
    print(f"Index dir: {config.INDEX_DIR}")
    
    # 检查文档目录是否存在
    if not config.DOCS_ROOT.exists():
        print(f"⚠️ 警告：文档目录不存在：{config.DOCS_ROOT}")
        print("请确保 godot-docs-html-master 目录存在于项目根目录，")
        print("或通过 GODOT_DOCS_PATH 环境变量指定路径。")
    
    # 检查索引是否存在，为空时同步构建（在 mcp.run() 启动事件循环之前）
    stats = index_mgr.get_stats()
    if stats.get("indexed", 0) == 0:
        print("ℹ️ 索引不存在或为空，正在构建...")
        try:
            count = index_mgr.build_index()
            print(f"✅ 索引构建完成，共索引 {count} 篇文档。")
        except Exception as e:
            print(f"⚠️ 索引构建失败：{e}，服务器仍将启动。")
    
    # 运行 MCP 服务器
    mcp.run()


if __name__ == "__main__":
    main()
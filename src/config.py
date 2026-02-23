"""
Godot MCP 服务器配置文件
"""
from pathlib import Path
from dataclasses import dataclass


@dataclass
class Config:
    """服务器配置类"""
    # 默认文档根目录，用户可通过环境变量覆盖
    DOCS_ROOT: Path = Path(__file__).parent.parent / "godot-docs-html-master"
    
    # 索引存储路径
    INDEX_DIR: Path = Path.home() / ".cache" / "godot-mcp-index"
    
    # 文档语言版本（影响分词策略）
    LANG: str = "zh_CN"
    
    # 搜索结果最大数量
    SEARCH_LIMIT: int = 10
    
    # 文档内容最大字符数（避免上下文过长）
    MAX_CONTENT_LENGTH: int = 8000
    
    @classmethod
    def from_env(cls) -> "Config":
        """从环境变量加载配置"""
        import os
        
        docs_root = os.environ.get("GODOT_DOCS_PATH")
        index_dir = os.environ.get("GODOT_INDEX_PATH")
        
        return cls(
            DOCS_ROOT=Path(docs_root) if docs_root else cls.DOCS_ROOT,
            INDEX_DIR=Path(index_dir) if index_dir else cls.INDEX_DIR,
        )


# 文档类型映射（用于分类搜索结果）
DOC_TYPE_PATTERNS = {
    "class": "/classes/",
    "tutorial": "/tutorials/",
    "about": "/about/",
    "getting_started": "/getting_started/",
    "community": "/community/",
    "engine_details": "/engine_details/",
}
"""
索引管理模块
使用 Whoosh 引擎构建和管理 Godot 文档的全文索引
"""
import os
import threading
from pathlib import Path
from typing import List, Optional, Dict, Any

from whoosh.fields import Schema, TEXT, ID, STORED, KEYWORD
from whoosh.index import create_in, exists_in, open_dir, EmptyIndexError
from whoosh.qparser import MultifieldParser, OrGroup
from whoosh.analysis import Tokenizer, Token

from .config import Config, DOC_TYPE_PATTERNS
from .parser import HTMLParser


class ChineseTokenizer(Tokenizer):
    """中英文混合分词器：中文使用 jieba 搜索模式分词，英文按词分割"""

    def __call__(self, value, positions=False, chars=False, keeporiginal=False,
                 removestops=True, start_pos=0, start_char=0, mode='', **kwargs):
        import jieba
        t = Token(positions, chars, removestops=removestops)
        pos = start_pos
        for word in jieba.cut_for_search(value):
            word = word.strip().lower()
            if not word or all(c in ' \t\n\r' for c in word):
                continue
            t.original = t.text = word
            t.boost = 1.0
            if positions:
                t.pos = pos
                pos += 1
            yield t


def get_schema() -> Schema:
    """获取索引 Schema 定义"""
    analyzer = ChineseTokenizer()
    return Schema(
        url=ID(stored=True, unique=True),           # 相对路径，如 classes/class_node2d.html
        title=TEXT(stored=True, analyzer=analyzer),  # 页面标题
        content=TEXT(stored=True, analyzer=analyzer), # 正文内容
        doc_type=KEYWORD(stored=True, sortable=True),  # 文档类型
        file_path=STORED,                           # 原始文件路径
        keywords=KEYWORD(stored=True),              # 额外关键词
    )


class IndexManager:
    """文档索引管理器"""
    
    def __init__(self, config: Optional[Config] = None):
        self.config = config or Config.from_env()
        self.schema = get_schema()
        self.ix = None
        self._lock = threading.Lock()
        self._indexing = False
    
    def ensure_index(self) -> bool:
        """
        确保索引存在，如果不存在则创建
        返回是否成功打开或创建索引
        """
        try:
            # 确保索引目录存在
            self.config.INDEX_DIR.mkdir(parents=True, exist_ok=True)
            
            # 检查索引是否存在
            if not exists_in(str(self.config.INDEX_DIR)):
                print(f"Creating new index at {self.config.INDEX_DIR}")
                self.ix = create_in(str(self.config.INDEX_DIR), self.schema)
                return True
            else:
                print(f"Opening existing index at {self.config.INDEX_DIR}")
                self.ix = open_dir(str(self.config.INDEX_DIR))
                return True
        except Exception as e:
            print(f"Error ensuring index: {e}")
            return False
    
    def build_index(self, force: bool = False) -> int:
        """
        构建或重建索引
        
        Args:
            force: 是否强制重建（删除现有索引）
            
        Returns:
            索引的文档数量
        """
        if force:
            print("Force rebuilding index...")
            # 删除现有索引
            import shutil
            if self.config.INDEX_DIR.exists():
                shutil.rmtree(self.config.INDEX_DIR)
            self.config.INDEX_DIR.mkdir(parents=True)
            self.ix = create_in(str(self.config.INDEX_DIR), self.schema)
        else:
            if not self.ensure_index():
                return 0
        
        self._indexing = True
        
        try:
            writer = self.ix.writer()
            parser = HTMLParser()
            count = 0
            
            # 遍历文档目录
            docs_root = self.config.DOCS_ROOT
            
            if not docs_root.exists():
                print(f"Docs root not found: {docs_root}")
                writer.cancel()
                return 0
            
            print(f"Indexing documents from {docs_root}")
            
            # 使用线程池加速处理
            html_files = []
            for root, _, files in os.walk(docs_root):
                for file in files:
                    if file.endswith(".html"):
                        html_files.append(Path(root) / file)
            
            print(f"Found {len(html_files)} HTML files")
            
            # 批量处理文件
            batch_size = 100
            for i in range(0, len(html_files), batch_size):
                batch = html_files[i:i + batch_size]
                for file_path in batch:
                    try:
                        doc_data = parser.parse_html(file_path)
                        
                        # 跳过空内容文档
                        if not doc_data.get("content"):
                            continue
                        
                        # 添加关键词（从路径提取）
                        keywords = self._extract_keywords(file_path)
                        # 存储相对路径，减少 token 消耗
                        rel_url = file_path.relative_to(docs_root).as_posix()
                        
                        writer.add_document(
                            url=rel_url,
                            title=doc_data["title"],
                            content=doc_data["content"],
                            doc_type=doc_data["doc_type"],
                            file_path=doc_data["file_path"],
                            keywords=keywords,
                        )
                        count += 1
                    except Exception as e:
                        print(f"Error indexing {file_path}: {e}")
                
                # 每批提交一次（非最后一批不优化）
                is_last_batch = (i + batch_size) >= len(html_files)
                writer.commit(optimize=is_last_batch)
                if not is_last_batch:
                    writer = self.ix.writer()
                print(f"Indexed {count}/{len(html_files)} documents")
            
            print(f"Index build complete: {count} documents")
            return count
            
        except Exception as e:
            print(f"Error building index: {e}")
            return 0
        finally:
            self._indexing = False
    
    def _extract_keywords(self, file_path: Path) -> str:
        """从文件路径提取关键词"""
        path_str = str(file_path)
        keywords = []
        
        # 添加匹配的文档类型作为关键词
        for doc_type, pattern in DOC_TYPE_PATTERNS.items():
            if pattern in path_str:
                keywords.append(doc_type)
                break
        
        # 从文件名提取类名
        if file_path.stem.startswith("class_"):
            class_name = file_path.stem[6:]  # 移除 "class_" 前缀
            keywords.append(class_name)
            # 添加驼峰命名变体
            if "_" in class_name:
                keywords.append(class_name.replace("_", ""))
        
        return " ".join(keywords)
    
    def search(self, query: str, limit: int = 10, doc_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        搜索文档
        
        Args:
            query: 搜索关键词
            limit: 最大结果数
            doc_type: 可选的文档类型过滤
            
        Returns:
            搜索结果列表
        """
        if not self.ix:
            if not self.ensure_index():
                return []
        
        results = []
        
        try:
            with self.ix.searcher() as searcher:
                # 使用多字段搜索（标题、内容、关键词）
                parser = MultifieldParser(
                    ["title", "content", "keywords"],
                    self.ix.schema,
                    group=OrGroup
                )
                q = parser.parse(query)
                
                # 执行搜索
                if doc_type:
                    # 添加类型过滤
                    from whoosh.query import And, Term
                    q = And([q, Term("doc_type", doc_type)])
                
                hits = searcher.search(q, limit=limit)
                
                for hit in hits:
                    results.append({
                        "url": hit["url"],
                        "title": hit["title"],
                        "doc_type": hit["doc_type"],
                        "score": hit.score,
                    })
                    
        except EmptyIndexError:
            print("Index is empty, please build index first")
        except Exception as e:
            print(f"Search error: {e}")
        
        return results
    
    def get_document(self, url: str) -> Optional[Dict[str, Any]]:
        """
        根据 URL 获取文档内容
        
        Args:
            url: 文档 URL
            
        Returns:
            文档数据或 None
        """
        if not self.ix:
            if not self.ensure_index():
                return None
        
        try:
            with self.ix.searcher() as searcher:
                from whoosh.query import Term
                q = Term("url", url)
                results = searcher.search(q, limit=1)
                
                if results:
                    hit = results[0]
                    return {
                        "url": hit["url"],
                        "title": hit["title"],
                        "content": hit["content"],
                        "doc_type": hit["doc_type"],
                        "file_path": hit["file_path"],
                    }
        except Exception as e:
            print(f"Get document error: {e}")
        
        return None
    
    def get_document_by_path(self, file_path: str) -> Optional[Dict[str, Any]]:
        """
        根据文件路径获取文档内容（用于 URL 不存在时）
        
        Args:
            file_path: 文件路径
            
        Returns:
            文档数据或 None
        """
        path = Path(file_path)
        if not path.exists():
            return None
        
        parser = HTMLParser()
        return parser.parse_html(path)
    
    @property
    def is_indexing(self) -> bool:
        """是否正在索引"""
        return self._indexing
    
    def get_stats(self) -> Dict[str, Any]:
        """获取索引统计信息"""
        if not self.ix:
            return {"indexed": 0, "status": "not_initialized"}
        
        try:
            with self.ix.searcher() as searcher:
                return {
                    "indexed": searcher.doc_count(),
                    "status": "indexing" if self._indexing else "ready",
                    "index_dir": str(self.config.INDEX_DIR),
                }
        except Exception:
            return {"indexed": 0, "status": "error"}


# 全局索引管理器实例
_index_manager: Optional[IndexManager] = None


def get_index_manager(config: Optional[Config] = None) -> IndexManager:
    """获取或创建全局索引管理器"""
    global _index_manager
    if _index_manager is None:
        _index_manager = IndexManager(config)
    return _index_manager
"""
HTML 解析与清洗模块
负责解析 Godot 文档 HTML 文件，提取核心内容并转换为纯文本
"""
from pathlib import Path
from bs4 import BeautifulSoup, NavigableString
from typing import Optional
import re

from .config import DOC_TYPE_PATTERNS, Config


class HTMLParser:
    """Godot 文档 HTML 解析器"""
    
    def __init__(self):
        self.config = Config.from_env()
    
    def parse_html(self, file_path: Path) -> dict:
        """
        解析 HTML 文件，提取标题、内容和元数据
        
        Args:
            file_path: HTML 文件路径
            
        Returns:
            包含 url, title, content, doc_type 的字典
        """
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                soup = BeautifulSoup(f.read(), 'html.parser')
            
            # 提取标题
            title = self._extract_title(soup, file_path)
            
            # 提取正文内容
            content = self._extract_content(soup)
            
            # 确定文档类型
            doc_type = self._get_doc_type(file_path)
            
            return {
                "url": file_path.as_uri(),
                "title": title,
                "content": content,
                "doc_type": doc_type,
                "file_path": str(file_path),
            }
        except Exception as e:
            print(f"Error parsing {file_path}: {e}")
            return {
                "url": file_path.as_uri(),
                "title": file_path.stem,
                "content": "",
                "doc_type": "unknown",
                "file_path": str(file_path),
            }
    
    def _extract_title(self, soup: BeautifulSoup, file_path: Path) -> str:
        """提取页面标题"""
        # 尝试从 title 标签获取
        if soup.title:
            title = soup.title.string or ""
            # 清理 Godot 文档的标准后缀
            title = title.replace(" — Godot Engine latest documentation", "")
            title = title.replace(" — Godot Engine stable documentation", "")
            title = title.replace(" — Godot Engine 4.x documentation", "")
            title = title.strip()
            if title:
                return title
        
        # 尝试从 h1 标签获取
        h1 = soup.find("h1")
        if h1:
            title = h1.get_text(separator=" ", strip=True)
            # 清理 "(DEV)" 等前缀
            title = re.sub(r"^\([^)]*\)\s*", "", title)
            return title.strip()
        
        # 回退到文件名
        return file_path.stem.replace("_", " ").title()
    
    def _extract_content(self, soup: BeautifulSoup) -> str:
        """
        提取正文内容，去除导航栏、页脚等噪音
        """
        # 查找主要内容区域
        main_content = None
        
        # 尝试多个可能的位置
        selectors = [
            {"name": "div", "class_": "wy-nav-content"},
            {"name": "div", "class_": "body"},
            {"name": "div", "attrs": {"role": "main"}},
            {"name": "article"},
            {"name": "main"},
        ]
        
        for selector in selectors:
            tag_name = selector["name"]
            if "class_" in selector:
                main_content = soup.find(tag_name, class_=selector["class_"])
            elif "attrs" in selector:
                main_content = soup.find(tag_name, attrs=selector["attrs"])
            else:
                main_content = soup.find(tag_name)
            if main_content:
                break
        
        if not main_content:
            # 如果找不到主要内容区，使用整个 body
            main_content = soup.find("body") or soup
        
        # 清理不需要的元素
        self._remove_noise(main_content)
        
        # 提取文本内容
        text = self._extract_text(main_content)
        
        return text
    
    def _remove_noise(self, soup: BeautifulSoup) -> None:
        """移除导航栏、页脚、广告等噪音元素"""
        noise_selectors = [
            # 导航相关
            {"name": "nav"},
            {"name": "div", "class_": "wy-nav-side"},
            {"name": "div", "class_": "wy-menu"},
            {"name": "div", "class_": "wy-menu-vertical"},
            {"name": "div", "class_": "rst-versions"},
            # 页脚相关
            {"name": "footer"},
            {"name": "div", "class_": "footer"},
            # 搜索框
            {"name": "div", "class_": "wy-side-nav-search"},
            {"name": "form", "attrs": {"role": "search"}},
            # 目录
            {"name": "div", "class_": "toc"},
            {"name": "div", "class_": "toctree-wrapper"},
            # 其他噪音
            {"name": "script"},
            {"name": "style"},
            {"name": "link"},
            {"name": "meta"},
            # 代码行号
            {"name": "div", "class_": "linenodiv"},
            {"name": "span", "class_": "linenos"},
            # 复制按钮
            {"name": "button", "class_": "copybtn"},
            # 面包屑导航
            {"name": "ul", "class_": "breadcrumbs"},
        ]
        
        for selector in noise_selectors:
            tag_name = selector["name"]
            if "class_" in selector:
                matches = soup.find_all(tag_name, class_=selector["class_"])
            elif "attrs" in selector:
                matches = soup.find_all(tag_name, attrs=selector["attrs"])
            else:
                matches = soup.find_all(tag_name)
            for tag in matches:
                tag.decompose()
    
    def _extract_text(self, element) -> str:
        """
        从元素中提取文本，保持合理的格式
        """
        lines = []
        
        def process_element(elem, depth=0):
            if isinstance(elem, NavigableString):
                text = str(elem).strip()
                if text:
                    lines.append(text)
                return
            
            # 处理不同类型的元素
            tag_name = getattr(elem, 'name', '').lower()
            
            if tag_name in ['p', 'li']:
                text = elem.get_text(separator=" ", strip=True)
                if text:
                    lines.append(text)
                    lines.append("")  # 段落间空行
            elif tag_name in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
                text = elem.get_text(separator=" ", strip=True)
                if text:
                    prefix = "#" * int(tag_name[1])
                    lines.append(f"{prefix} {text}")
                    lines.append("")
            elif tag_name in ['pre', 'code']:
                text = elem.get_text()
                if text:
                    lines.append("```")
                    lines.append(text.strip())
                    lines.append("```")
                    lines.append("")
            elif tag_name == 'table':
                lines.append(self._extract_table(elem))
                lines.append("")
            elif tag_name in ['ul', 'ol']:
                for child in elem.children:
                    process_element(child, depth + 1)
            else:
                # 递归处理子元素
                for child in elem.children:
                    process_element(child, depth + 1)
        
        process_element(element)
        
        # 合并并清理结果
        result = "\n".join(lines)
        # 移除多余空行
        result = re.sub(r"\n{3,}", "\n\n", result)
        return result.strip()
    
    def _extract_table(self, table) -> str:
        """提取表格内容为文本"""
        rows = []
        for tr in table.find_all("tr"):
            cells = []
            for cell in tr.find_all(["td", "th"]):
                text = cell.get_text(separator=" ", strip=True)
                cells.append(text)
            if cells:
                rows.append(" | ".join(cells))
        return "\n".join(rows)
    
    def _get_doc_type(self, file_path: Path) -> str:
        """根据文件路径确定文档类型"""
        path_str = str(file_path)
        
        for doc_type, pattern in DOC_TYPE_PATTERNS.items():
            if pattern in path_str:
                return doc_type
        
        # 特殊处理类文档
        if "classes/class_" in path_str:
            return "class"
        
        return "other"


def parse_html_file(file_path: Path) -> dict:
    """便捷函数：解析单个 HTML 文件"""
    parser = HTMLParser()
    return parser.parse_html(file_path)
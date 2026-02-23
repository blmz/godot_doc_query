"""完整测试 MCP 服务器功能"""
from src.index import get_index_manager
from src.parser import HTMLParser
from pathlib import Path

print("=" * 50)
print("Godot 离线文档 MCP 服务器测试")
print("=" * 50)

idx = get_index_manager()

# 测试 1: 搜索功能
print("\n【测试 1】搜索 'Timer' 类文档")
print("-" * 40)
results = idx.search('Timer', limit=5, doc_type='class')
if not results:
    # 如果没有指定类型，尝试一般搜索
    results = idx.search('Timer', limit=5)

for i, r in enumerate(results):
    print(f"{i+1}. {r['title']}")
    print(f"   类型：{r['doc_type']}, 分数：{r['score']:.2f}")
    print(f"   URL: {r['url'][:80]}...")

# 测试 2: 读取文档
print("\n【测试 2】读取 Timer 类文档内容")
print("-" * 40)
if results:
    # 查找第一个 class 类型的结果
    class_result = None
    for r in results:
        if r['doc_type'] == 'class' or 'class_' in r['url']:
            class_result = r
            break
    
    if not class_result:
        class_result = results[0]
    
    print(f"读取文档：{class_result['title']}")
    doc = idx.get_document(class_result['url'])
    
    if doc:
        print(f"✓ 成功读取文档")
        print(f"  标题：{doc['title']}")
        print(f"  类型：{doc['doc_type']}")
        print(f"  内容长度：{len(doc['content'])} 字符")
        print(f"\n  内容预览 (前 500 字符):")
        print(f"  {'-' * 40}")
        print(f"  {doc['content'][:500]}...")
    else:
        print("✗ 读取失败，尝试直接从文件读取...")
        # 尝试直接从文件读取
        if class_result['url'].startswith('file://'):
            file_path = class_result['url'][7:]
            from urllib.parse import unquote
            file_path = unquote(file_path)
            print(f"  文件路径：{file_path}")
            parser = HTMLParser()
            doc = parser.parse_html(Path(file_path))
            if doc and doc.get('content'):
                print(f"✓ 直接从文件读取成功")
                print(f"  标题：{doc['title']}")
                print(f"  内容长度：{len(doc['content'])} 字符")
                print(f"\n  内容预览:")
                print(f"  {'-' * 40}")
                print(f"  {doc['content'][:500]}...")
            else:
                print("✗ 直接从文件读取也失败了")

# 测试 3: 搜索其他关键词
print("\n【测试 3】搜索其他关键词")
print("-" * 40)

test_queries = ['signal', 'Node2D', 'HTTP']
for query in test_queries:
    results = idx.search(query, limit=3)
    print(f"\n搜索 '{query}': 找到 {len(results)} 条结果")
    for r in results[:2]:
        print(f"  - {r['title']} ({r['doc_type']})")

# 测试 4: 索引统计
print("\n【测试 4】索引统计信息")
print("-" * 40)
stats = idx.get_stats()
print(f"索引状态：{stats['status']}")
print(f"已索引文档数：{stats['indexed']}")
print(f"索引目录：{stats.get('index_dir', 'N/A')}")

print("\n" + "=" * 50)
print("测试完成!")
print("=" * 50)
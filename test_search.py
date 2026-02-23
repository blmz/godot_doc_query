"""测试搜索功能"""
from src.index import get_index_manager

idx = get_index_manager()

# 测试搜索
print("=== 搜索 'Node2D' ===")
results = idx.search('Node2D', limit=5)
for i, r in enumerate(results):
    print(f"{i+1}. {r['title']} ({r['doc_type']})")

print("\n=== 搜索 'Timer' ===")
results = idx.search('Timer', limit=5)
for i, r in enumerate(results):
    print(f"{i+1}. {r['title']} ({r['doc_type']})")

print("\n=== 搜索 'signal' ===")
results = idx.search('signal', limit=5)
for i, r in enumerate(results):
    print(f"{i+1}. {r['title']} ({r['doc_type']})")

# 测试读取文档
print("\n=== 读取文档内容 ===")
results = idx.search('Timer', limit=3)
if results:
    doc = idx.get_document(results[0]['url'])
    if doc:
        print(f"标题：{doc['title']}")
        print(f"类型：{doc['doc_type']}")
        print(f"内容长度：{len(doc['content'])} 字符")
        print(f"内容预览：{doc['content'][:300]}...")

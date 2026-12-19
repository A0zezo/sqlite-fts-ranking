"""Rank a small corpus with FTS5 and BM25, and show what the LIKE baseline cannot do."""
from ftssearch import connect, index, like_search, search

DOCS = [
    ("Vector search basics", "Approximate nearest neighbour search over embeddings using HNSW graphs."),
    ("Retrieval evaluation", "Measure recall and precision when you retrieve documents from an index."),
    ("Chunking for RAG", "Split long documents into chunks before embedding them for retrieval."),
    ("Python packaging", "Build a wheel and publish it to a package index with twine."),
    ("Gradient boosting", "Train trees sequentially on residuals and evaluate with cross validation."),
    ("FastAPI streaming", "Stream server-sent events from an async endpoint without buffering."),
    ("Tokenizers", "Convert text into tokens, then map tokens to embedding vectors."),
    ("SQLite internals", "B-trees, write-ahead logging and the query planner in SQLite."),
]

db = connect()
print(f"indexed {index(db, DOCS)} documents into an FTS5 table with the porter stemmer")
print()

for query in ("vector search", "retrieving documents", "python package index", "embedding", "trees"):
    results = search(db, query, limit=3)
    print(f"query: {query!r}")
    for title, score in results:
        print(f"  {score:8.3f}  {title}")
    if not results:
        print("  (no match)")
    print()

print("stemming: query 'retrieving'")
print("  FTS5:", [title for title, _ in search(db, "retrieving")])
print("  LIKE:", like_search(db, "retrieving"))
print()
print("multi-term queries need every term:")
print("  'vector packaging' ->", search(db, "vector packaging"))
print("  'embedding tokens' ->", [title for title, _ in search(db, "embedding tokens")])
print()
print("query syntax characters are neutralised:")
for odd in ('"quoted"', "AND OR", "embedding*", "-vector"):
    print(f"  {odd!r:14} -> {len(search(db, odd))} result(s)")

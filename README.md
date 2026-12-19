# sqlite-fts-ranking

Full-text search in SQLite with FTS5 and its built-in BM25 ranking, next to a LIKE baseline. The index uses the porter stemmer, and user input is tokenised and re-quoted before it reaches MATCH so query syntax characters cannot break the search.

## Layout

```
ftssearch/search.py    connect, index, search, like_search
tests/test_search.py   7 tests
demo.py                the run below
```

## Run it

```
pip install -r requirements.txt
python demo.py
python -m pytest -q
```

## Real output

`python demo.py`:

```
indexed 8 documents into an FTS5 table with the porter stemmer

query: 'vector search'
    -3.210  Vector search basics

query: 'retrieving documents'
    -2.239  Retrieval evaluation
    -1.880  Chunking for RAG

query: 'python package index'
    -4.586  Python packaging

query: 'embedding'
    -0.475  Tokenizers
    -0.460  Vector search basics
    -0.445  Chunking for RAG

query: 'trees'
    -0.971  Gradient boosting
    -0.940  SQLite internals

stemming: query 'retrieving'
  FTS5: ['Retrieval evaluation', 'Chunking for RAG']
  LIKE: []

multi-term queries need every term:
  'vector packaging' -> []
  'embedding tokens' -> ['Tokenizers']

query syntax characters are neutralised:
  '"quoted"'     -> 0 result(s)
  'AND OR'       -> 0 result(s)
  'embedding*'   -> 3 result(s)
  '-vector'      -> 2 result(s)
```

`python -m pytest -q`:

```
.......                                                                  [100%]
7 passed in 0.01s
```

## What the numbers say

- 8 documents in an FTS5 table with the porter stemmer. `python package index` scores -4.586 for the packaging document; `vector search` -3.210 for the vector document.
- Stemming is the difference that matters: querying `retrieving` finds two documents through FTS5 and none through LIKE, because LIKE matches substrings and the documents say `retrieve` and `retrieval`.
- Multi-term queries are AND by default: `vector packaging` returns nothing, while `embedding tokens` finds the tokenizers document.
- Query strings containing quotes, `AND OR`, `*` or a leading `-` return results instead of raising, because every term is re-quoted before MATCH.

## Limits

- BM25 scores are negative and corpus-relative: they order results inside this table and cannot be compared across tables or corpora. The 8-document corpus makes them especially noisy.
- AND semantics by default. There is no OR, phrase or proximity support in this wrapper, even though FTS5 offers them.
- The porter stemmer is English. Other languages get no stemming, and there is no accent folding.
- No fuzzy or typo matching: `retreival` finds nothing.
- The LIKE baseline is a plain substring match, case-insensitive for ASCII only, so it is a deliberately weak comparison, not a fair retrieval baseline.

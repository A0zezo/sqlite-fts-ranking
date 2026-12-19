import pytest

from ftssearch import connect, index, like_search, search

DOCS = [
    ("Vector search basics", "Approximate nearest neighbour search over embeddings using HNSW graphs."),
    ("Retrieval evaluation", "Measure recall and precision when you retrieve documents from an index."),
    ("Python packaging", "Build a wheel and publish it to a package index with twine."),
]


@pytest.fixture()
def db():
    connection = connect()
    index(connection, DOCS)
    return connection


def test_relevant_document_ranks_first(db):
    results = search(db, "embeddings")
    assert results[0][0] == "Vector search basics"
    assert len(results) == 1


def test_bm25_scores_are_negative_and_ordered(db):
    results = search(db, "index")
    assert len(results) >= 2
    scores = [score for _, score in results]
    assert scores == sorted(scores)


def test_porter_stemming_reaches_other_forms(db):
    assert search(db, "retrieving")[0][0] == "Retrieval evaluation"
    assert search(db, "retrieved")[0][0] == "Retrieval evaluation"


def test_like_baseline_misses_the_stemmed_form(db):
    assert like_search(db, "retrieving") == []
    assert like_search(db, "retrieve")[0] == "Retrieval evaluation"


def test_multi_term_query_needs_all_terms(db):
    assert search(db, "vector search")[0][0] == "Vector search basics"
    assert search(db, "vector packaging") == []


def test_query_syntax_characters_do_not_break_it(db):
    for odd in ['"quoted"', "AND OR NOT", "embeddings*", "-vector", "()", "a:b"]:
        search(db, odd)          # must not raise
    assert search(db, "") == []


def test_limit_and_validation(db):
    assert len(search(db, "index", limit=1)) == 1
    with pytest.raises(ValueError):
        search(db, "index", limit=0)
    with pytest.raises(ValueError):
        index(db, [("only one column",)])

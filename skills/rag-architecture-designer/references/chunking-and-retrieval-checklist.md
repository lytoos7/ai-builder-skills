# RAG Architecture & Debugging Checklist

## Ingestion
- [ ] Stripped boilerplate headers, footers, and page numbers
- [ ] Preserved tables as Markdown/structured text
- [ ] Attached metadata: `source_url`, `doc_id`, `section_title`, `updated_at`, `acl_group`
- [ ] Recorded an ingestion version/hash per document so re-embedding is incremental, not a full rebuild
- [ ] Near-duplicate documents detected before indexing (same content under different URLs/versions)

## Chunking — pick by document type, not by habit

| Document type | Strategy | Starting size | Notes |
| :--- | :--- | :--- | :--- |
| Manuals, docs, wikis | Structure-aware (headings first) | 300-600 tokens, 10-15% overlap | Prepend title + section path to every chunk |
| Contracts, policies | Clause/section split | 400-800 tokens | Never split a clause across chunks; keep numbering |
| Source code | Function/class boundaries | One symbol per chunk | Include file path + signature as metadata |
| Chat/support logs | One conversation thread | Whole thread, capped ~800 tokens | Keep speaker turns together |
| Tables | Row-group extraction | 10-30 rows per chunk | Repeat the header row in every chunk |

Signs your chunking is wrong: answers quote half a rule (chunks too small / split mid-rule),
or retrieved chunks contain the answer buried in unrelated text (chunks too large).

## Retrieval
- [ ] Hybrid search enabled (dense embeddings + BM25 lexical)
- [ ] Reciprocal Rank Fusion (RRF, k=60 is a sane default) or a documented alternative merges the two rankings
- [ ] Reranker applied to top 20-50 candidates -> top 5-8 context chunks
- [ ] ACL and freshness filters enforced in the database query, never after generation
- [ ] Exact-ID / SKU / error-string queries tested separately — these must hit via BM25 even if dense search misses

## Chunk metadata schema (minimum)

```json
{
  "chunk_id": "doc-4821#s3-c2",
  "doc_id": "doc-4821",
  "source_url": "https://example.com/policies/refunds",
  "title": "Refund Policy",
  "section_path": ["Billing", "Refunds", "Exceptions"],
  "updated_at": "2026-11-15",
  "acl_group": "support-internal",
  "ingestion_version": "v7"
}
```

## Evaluation
- [ ] Golden query set (>= 30 real user queries with expected source chunks)
- [ ] Tracked Recall@5 and MRR per pipeline change
- [ ] Tracked faithfulness (claims supported by retrieved chunks) and abstention accuracy
- [ ] Retrieval and generation scored separately — a generation fix must not mask a retrieval regression

## Failure diagnosis — check in this order

| Symptom | First check | Usual cause |
| :--- | :--- | :--- |
| Answer hallucinates facts | Were the right chunks in top-k? | If not, it is a retrieval problem, not a prompt problem |
| Right chunk retrieved, answer still wrong | Chunk position and total context size | Answer buried mid-context ("lost in the middle") or truncated |
| Exact codes/names never found | BM25 branch of hybrid search | Pure dense search; add lexical search + RRF |
| Stale answers after doc updates | `updated_at` filter and re-index job | Old chunks never deleted; version your ingestion |
| One tenant sees another's data | ACL filter placement | Filtering after generation instead of inside the query |
| Good offline scores, bad in production | Golden set composition | Golden set built from docs, not from real user queries |

## Runnable code — Reciprocal Rank Fusion

```python
from collections import defaultdict


def reciprocal_rank_fusion(
    ranked_lists: list[list[str]],
    k: int = 60,
    top_n: int = 10,
) -> list[tuple[str, float]]:
    """Merge multiple ranked doc_id lists into a single RRF-scored list."""
    scores: dict[str, float] = defaultdict(float)
    for ranking in ranked_lists:
        for rank, doc_id in enumerate(ranking, start=1):
            scores[doc_id] += 1.0 / (k + rank)
    return sorted(scores.items(), key=lambda item: item[1], reverse=True)[:top_n]


# Example: combine dense vector top-k and BM25 lexical top-k
dense_hits = ["doc_12#c3", "doc_04#c1", "doc_09#c2"]
bm25_hits = ["doc_09#c2", "doc_15#c1", "doc_12#c3"]
fused = reciprocal_rank_fusion([dense_hits, bm25_hits], k=60, top_n=5)
```

## Runnable code — retrieval metrics (Recall@k & MRR)

```python
def recall_at_k(retrieved: list[str], relevant: set[str], k: int = 5) -> float:
    if not relevant:
        return 1.0
    # Deduplicate first: counting a repeated ID twice could push the
    # score above 1.0.
    unique_retrieved = list(dict.fromkeys(retrieved[:k]))
    hits = sum(1 for doc_id in unique_retrieved if doc_id in relevant)
    return hits / len(relevant)


def mrr(retrieved: list[str], relevant: set[str]) -> float:
    for idx, doc_id in enumerate(retrieved, start=1):
        if doc_id in relevant:
            return 1.0 / idx
    return 0.0
```

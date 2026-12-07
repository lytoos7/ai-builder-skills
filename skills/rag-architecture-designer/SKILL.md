---
name: rag-architecture-designer
description: Architect and troubleshoot Retrieval-Augmented Generation (RAG) pipelines including document ingestion, chunking, hybrid search, reranking, and citation grounding. Use when the user asks to design a RAG system, choose chunk sizes or vector databases, fix bad retrieval quality, reduce RAG hallucinations, or evaluate retrieval metrics like Recall@k and MRR.
license: Commercial (see LICENSE)
---

# rag-architecture-designer

Design end-to-end RAG architectures that prioritize retrieval quality and verifiable grounding before tuning the generator LLM.

## When to Use

- Designing a new document Q&A, knowledge base, or enterprise search assistant
- Diagnosing why a RAG pipeline returns irrelevant chunks or hallucinates answers
- Selecting chunking strategies, embedding models, hybrid search, and rerankers
- Setting up retrieval evaluation metrics (Recall@k, MRR, NDCG)

## Steps

1. Profile the corpus and query patterns:
   - Identify document types (PDFs with tables, markdown docs, code, chat logs) and update frequency.
   - Classify query types: exact keyword/ID lookups, conceptual questions, or multi-hop synthesis.

2. Choose a default ingestion and chunking strategy:
   - Default to structure-aware chunking (split by headings/sections first, target 300-600 tokens with 10-15% overlap).
   - Prepend document title and section hierarchy metadata to every chunk so isolated chunks retain context.
   - For PDFs with complex tables, extract tables into Markdown or HTML separately instead of naive character splitting.

3. Build a hybrid retrieval + reranking stack:
   - Combine dense vector search with lexical BM25 search using Reciprocal Rank Fusion (RRF) so exact IDs, SKUs, and acronyms are never missed.
   - Retrieve top 20-50 candidates, then apply a cross-encoder reranker to keep the top 5-8 chunks for the LLM context.
   - Apply metadata filters (tenant ID, permissions, document date) inside the database query, never after generation.

4. Enforce grounded generation and evaluate separately:
   - Require inline chunk citations (e.g. `[doc_id#chunk]`) and an explicit "not found in sources" fallback.
   - Measure retrieval (Recall@5, MRR) independently from generation (faithfulness, answer relevance) using `references/chunking-and-retrieval-checklist.md`.

## Gotchas

- Do not blame the LLM when the right chunk was never retrieved. Always inspect the retrieved top-k chunks first.
- Pure vector search fails on exact product codes, error strings, and proper nouns; always pair with BM25/keyword search.
- Enforce document-level access control (ACL) filters at query time to prevent cross-tenant data leaks.

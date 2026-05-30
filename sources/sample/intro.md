# Vector Databases — a 5-minute intro

## Why
- Embeddings turn text/images into points in high-dimensional space
- Similar items end up close together
- Search becomes "find nearest neighbors"

## How it works
1. Embed the query with the same model used for documents
2. Compare against stored vectors (cosine / dot product)
3. Return the top-k closest items

## Pipeline
Documents -> Embed -> Index -> Query -> Rank -> Results

## Tradeoffs
- Exact search is accurate but slow at scale
- Approximate nearest neighbor (ANN) trades a little recall for big speedups
- Index choice (HNSW, IVF) depends on size and latency budget

## Takeaway
Vector DBs make semantic search practical: embed once, query fast.

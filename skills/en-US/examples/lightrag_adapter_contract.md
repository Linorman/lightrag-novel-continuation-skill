# LightRAG Adapter Contract

This file defines the minimum integration contract between the fiction-continuation workflow and a LightRAG knowledge base.

The ready-to-use implementation is available at `scripts/lightrag_adapter.py`. Use this file as the contract and reference notes for adapting project-specific endpoints.

## Unified function

```python
async def retrieve_context(
    query: str,
    mode: str = "mix",
    only_context: bool = True,
    query_id: str | None = None,
    top_k: int | None = 20,
    chunk_top_k: int | None = 10,
    max_total_tokens: int | None = 12000,
) -> dict:
    """Return normalized LightRAG retrieval data for the continuation workflow."""
```

Return shape:

```python
{
    "query_id": "R01_adjacent_plot",
    "mode": "mix",
    "query": "...",
    "raw_context": "...",
    "entities": [],
    "relationships": [],
    "chunks": [
        {
            "source_ref": "R01:chunk:1",
            "text": "...",
            "file_path": None,
            "chapter_id": None,
            "scene_id": None,
            "score": None,
        }
    ],
    "references": [],
    "metadata": {
        "only_context": True,
        "warnings": [],
    },
}
```

## LightRAG Core example

```python
from lightrag import QueryParam


async def retrieve_context_core(rag, query, mode="mix", query_id=None, **kwargs):
    param = QueryParam(
        mode=mode,
        only_need_context=kwargs.get("only_context", True),
        top_k=kwargs.get("top_k", 20),
        chunk_top_k=kwargs.get("chunk_top_k", 10),
        max_total_tokens=kwargs.get("max_total_tokens", 12000),
    )
    result = await rag.aquery(query, param=param)
    qid = query_id or "R_custom"
    return {
        "query_id": qid,
        "mode": mode,
        "query": query,
        "raw_context": result,
        "entities": [],
        "relationships": [],
        "chunks": [
            {
                "source_ref": f"{qid}:raw_context",
                "text": result,
                "file_path": None,
                "chapter_id": None,
                "scene_id": None,
                "score": None,
            }
        ],
        "references": [],
        "metadata": {"only_context": True, "warnings": []},
    }
```

## Server or Open WebUI prefix examples

```text
/mixcontext After Chapter 47, what are the states of Lin Zhao, Shen Heng, the Gray Tower, and the Inner Court leak?
/localcontext Lin Zhao current physical state emotional state knowledge boundary recent chapters
/globalcontext Gray Tower tunnel Inner Court leak main-arc foreshadowing unresolved clues
/naivecontext recent three chapters Lin Zhao POV investigation scene style dialogue rhythm
```

When only chat-style context commands are available, paste the returned context into `retrieval_results` and preserve the command as `query`.

## HTTP API wrapper recommendation

When using HTTP APIs, do not let writer or auditor prompts depend on endpoint details. Wrap the API result behind a normalized adapter.

```python
import httpx


async def retrieve_context_http(base_url, api_key, query, mode="mix", query_id=None, **kwargs):
    headers = {"X-API-Key": api_key} if api_key else {}
    payload = {
        "query": query,
        "mode": mode,
        "only_need_context": kwargs.get("only_context", True),
        "include_chunk_content": kwargs.get("include_chunk_content", True),
        "include_references": True,
        "top_k": kwargs.get("top_k", 20),
        "chunk_top_k": kwargs.get("chunk_top_k", 10),
        "max_total_tokens": kwargs.get("max_total_tokens", 12000),
    }
    async with httpx.AsyncClient(timeout=120) as client:
        response = await client.post(f"{base_url}/query/data", json=payload, headers=headers)
        response.raise_for_status()
        data = response.json()

    qid = query_id or "R_custom"
    chunks = data.get("data", {}).get("chunks", [])
    for index, chunk in enumerate(chunks, start=1):
        chunk.setdefault("source_ref", f"{qid}:chunk:{index}")

    return {
        "query_id": qid,
        "mode": mode,
        "query": query,
        "raw_context": data,
        "entities": data.get("data", {}).get("entities", []),
        "relationships": data.get("data", {}).get("relationships", []),
        "chunks": chunks,
        "references": data.get("data", {}).get("references", []),
        "metadata": data.get("metadata", {"only_context": True, "warnings": []}),
    }
```

## Integration requirements

- Keep retrieval and writing separate.
- Preserve `query_id` and `source_ref` across all artifacts.
- Return context-only results whenever possible. HTTP APIs should receive `only_need_context`, while local wrapper code may keep the friendlier `only_context` parameter name.
- Request chunk content for auditability when the API supports `include_chunk_content`.
- Surface API errors as blockers instead of falling back to invention.
- Never write approved deltas back to LightRAG without human approval.

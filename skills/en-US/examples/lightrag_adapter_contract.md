# LightRAG Adapter Contract

This file defines the minimum integration contract between the fiction-continuation workflow and LightRAG.

## 1. Unified function

```python
def retrieve_context(
    query: str,
    mode: str = "mix",
    only_context: bool = True,
    top_k: int | None = 20,
    chunk_top_k: int | None = 10,
    max_total_tokens: int | None = 12000,
) -> dict:
    """Return LightRAG retrieval data for the continuation workflow."""
```

Return shape:

```python
{
    "query_id": "R01",
    "mode": "mix",
    "query": "...",
    "raw_context": "...",
    "entities": [],
    "relationships": [],
    "chunks": [],
    "references": [],
    "metadata": {},
}
```

## 2. LightRAG Core example

```python
from lightrag import QueryParam

async def retrieve_context_core(rag, query, mode="mix", **kwargs):
    param = QueryParam(
        mode=mode,
        only_need_context=True,
        top_k=kwargs.get("top_k", 20),
        chunk_top_k=kwargs.get("chunk_top_k", 10),
        max_total_tokens=kwargs.get("max_total_tokens", 12000),
    )
    result = await rag.aquery(query, param=param)
    return {
        "mode": mode,
        "query": query,
        "raw_context": result,
        "entities": [],
        "relationships": [],
        "chunks": [],
        "references": [],
        "metadata": {},
    }
```

## 3. Server / Open WebUI prefix examples

```text
/mixcontext After Chapter 47, what are the states of Lin Zhao, Shen Heng, the Gray Tower, and the Inner Court leak?
/localcontext Lin Zhao current physical state emotional state knowledge boundary recent chapters
/globalcontext Gray Tower tunnel Inner Court leak main-arc foreshadowing unresolved clues
/naivecontext recent three chapters Lin Zhao POV investigation scene style dialogue rhythm
```

## 4. HTTP API wrapper recommendation

When using HTTP APIs, do not let the Writer prompt depend on endpoint details. Wrap the API result behind a normalized adapter.

Pseudo-code:

```python
import httpx

async def retrieve_context_http(base_url, api_key, query, mode="mix", **kwargs):
    headers = {"X-API-Key": api_key} if api_key else {}
    payload = {
        "query": query,
        "mode": mode,
        "include_references": True,
        "top_k": kwargs.get("top_k", 20),
        "chunk_top_k": kwargs.get("chunk_top_k", 10),
        "max_total_tokens": kwargs.get("max_total_tokens", 12000),
    }
    async with httpx.AsyncClient(timeout=120) as client:
        response = await client.post(f"{base_url}/query/data", json=payload, headers=headers)
        response.raise_for_status()
        data = response.json()
    return {
        "mode": mode,
        "query": query,
        "raw_context": data,
        "entities": data.get("data", {}).get("entities", []),
        "relationships": data.get("data", {}).get("relationships", []),
        "chunks": data.get("data", {}).get("chunks", []),
        "references": data.get("data", {}).get("references", []),
        "metadata": data.get("metadata", {}),
    }
```

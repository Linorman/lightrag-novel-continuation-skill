# LightRAG Adapter Contract

本文件定义小说续写 workflow 与 LightRAG 的最低集成接口。

## 1. 统一函数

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

返回：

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

## 2. Core Python 示例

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

## 3. Server / Open WebUI 前缀示例

```text
/mixcontext 第47章结尾后，林照、沈珩、灰塔、内廷泄密分别处于什么状态？
/localcontext 林照 当前身体状态 心理状态 认知边界 最近章节
/globalcontext 灰塔密道 内廷泄密 主线伏笔 未回收线索
/naivecontext 最近三章 林照视角 侦查场景 文风 对白节奏
```

## 4. HTTP API 封装建议

如果使用 HTTP API，不要让 Writer prompt 直接依赖 endpoint。先写一个 adapter，把 API 结果标准化为 workflow 所需结构。

伪代码：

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

# LightRAG Adapter Contract

本文件定义小说续写 workflow 与 LightRAG 知识库之间的最低集成接口。

可直接使用的实现位于 `scripts/lightrag_adapter.py`。本文件作为接口契约和项目定制参考。

## 统一函数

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

返回结构：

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

## LightRAG Core 示例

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

## Server 或 Open WebUI 前缀示例

```text
/mixcontext 第47章结尾后，林照、沈珩、灰塔、内廷泄密分别处于什么状态？
/localcontext 林照 当前身体状态 心理状态 认知边界 最近章节
/globalcontext 灰塔密道 内廷泄密 主线伏笔 未回收线索
/naivecontext 最近三章 林照视角 侦查场景 文风 对白节奏
```

如果只有 chat-style context 命令可用，把返回上下文粘贴进 `retrieval_results`，并保留原命令作为 `query`。

## HTTP API 封装建议

如果使用 HTTP API，不要让 writer 或 auditor prompt 依赖具体 endpoint。先写 adapter，把 API 结果标准化。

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

## 集成要求

- 保持检索和写作分离。
- 在所有产物中保留 `query_id` 和 `source_ref`。
- 尽可能返回 context-only 结果。HTTP API 应接收 `only_need_context`，本地 wrapper 可继续保留更易读的 `only_context` 参数名。
- API 支持时请求 `include_chunk_content`，方便后续审校直接看到证据原文。
- API 错误应转为 blocker，不要回退到编造。
- 未经人工确认，不得把 delta package 写回 LightRAG。

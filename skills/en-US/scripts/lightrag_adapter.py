from __future__ import annotations

import inspect
from typing import Any


VALID_MODES = {"local", "global", "hybrid", "mix", "naive", "bypass"}


class AdapterError(RuntimeError):
    """Raised when LightRAG retrieval cannot be normalized safely."""


def normalize_mode(mode: str | None) -> str:
    """Normalize LightRAG mode names and chat prefixes to base modes."""
    if not mode:
        return "mix"
    normalized = mode.strip().lower()
    if normalized.startswith("/"):
        normalized = normalized[1:]
    if normalized.endswith("context"):
        normalized = normalized[: -len("context")]
    if normalized not in VALID_MODES:
        allowed = ", ".join(sorted(VALID_MODES))
        raise AdapterError(f"Unsupported LightRAG mode '{mode}'. Allowed modes: {allowed}")
    return normalized


def build_http_payload(
    query: str,
    mode: str = "mix",
    only_context: bool = True,
    include_chunk_content: bool = True,
    include_references: bool = True,
    top_k: int | None = 20,
    chunk_top_k: int | None = 10,
    max_total_tokens: int | None = 12000,
) -> dict[str, Any]:
    """Build the canonical HTTP payload for LightRAG query endpoints."""
    return {
        "query": query,
        "mode": normalize_mode(mode),
        "only_need_context": only_context,
        "include_chunk_content": include_chunk_content,
        "include_references": include_references,
        "top_k": top_k,
        "chunk_top_k": chunk_top_k,
        "max_total_tokens": max_total_tokens,
    }


def normalize_retrieval_result(
    response: Any,
    *,
    query: str,
    mode: str = "mix",
    query_id: str | None = None,
    only_context: bool = True,
) -> dict[str, Any]:
    """Normalize LightRAG Core, HTTP, or copied context output to one shape."""
    qid = query_id or "R_custom"
    normalized_mode = normalize_mode(mode)
    data_section = response.get("data", response) if isinstance(response, dict) else {}

    if isinstance(data_section, dict):
        entities = _as_list(data_section.get("entities"))
        relationships = _as_list(data_section.get("relationships"))
        references = _as_list(data_section.get("references"))
        chunks = _normalize_chunks(data_section.get("chunks"), qid)
    else:
        entities = []
        relationships = []
        references = []
        chunks = []

    raw_context = response
    if isinstance(response, dict):
        raw_context = response.get("raw_context", response)
        metadata = dict(response.get("metadata") or {})
    else:
        metadata = {}

    if not chunks and isinstance(raw_context, str):
        chunks = [_raw_context_chunk(raw_context, qid)]

    metadata.setdefault("only_context", only_context)
    metadata.setdefault("warnings", [])

    return {
        "query_id": qid,
        "mode": normalized_mode,
        "query": query,
        "raw_context": raw_context,
        "entities": entities,
        "relationships": relationships,
        "chunks": chunks,
        "references": references,
        "metadata": metadata,
    }


def normalize_chat_context(
    command: str,
    response_text: str,
    *,
    query_id: str | None = None,
) -> dict[str, Any]:
    """Normalize a chat-style `/mixcontext ...` command and copied response."""
    command = command.strip()
    if not command:
        raise AdapterError("Chat context command is empty.")
    parts = command.split(maxsplit=1)
    mode = normalize_mode(parts[0])
    query = parts[1] if len(parts) > 1 else ""
    return normalize_retrieval_result(
        response_text,
        query=query,
        mode=mode,
        query_id=query_id or "R_chat",
        only_context=True,
    )


async def retrieve_context_http(
    base_url: str,
    query: str,
    *,
    mode: str = "mix",
    only_context: bool = True,
    query_id: str | None = None,
    api_key: str | None = None,
    endpoint: str = "/query/data",
    top_k: int | None = 20,
    chunk_top_k: int | None = 10,
    max_total_tokens: int | None = 12000,
    include_chunk_content: bool = True,
    timeout: int = 120,
    client: Any | None = None,
) -> dict[str, Any]:
    """Retrieve context from a LightRAG HTTP API and normalize the result."""
    payload = build_http_payload(
        query,
        mode=mode,
        only_context=only_context,
        include_chunk_content=include_chunk_content,
        include_references=True,
        top_k=top_k,
        chunk_top_k=chunk_top_k,
        max_total_tokens=max_total_tokens,
    )
    headers = {"X-API-Key": api_key} if api_key else {}
    url = f"{base_url.rstrip('/')}/{endpoint.lstrip('/')}"

    try:
        if client is not None:
            response = await _maybe_await(client.post(url, json=payload, headers=headers))
            await _raise_for_status(response)
            data = await _response_json(response)
        else:
            import httpx

            async with httpx.AsyncClient(timeout=timeout) as http_client:
                response = await http_client.post(url, json=payload, headers=headers)
                response.raise_for_status()
                data = response.json()
    except Exception as exc:  # noqa: BLE001 - normalize API/client errors for callers.
        raise AdapterError(f"LightRAG HTTP retrieval failed: {exc}") from exc

    return normalize_retrieval_result(
        data,
        query=query,
        mode=mode,
        query_id=query_id,
        only_context=only_context,
    )


async def retrieve_context_core(
    rag: Any,
    query: str,
    *,
    mode: str = "mix",
    only_context: bool = True,
    query_id: str | None = None,
    top_k: int | None = 20,
    chunk_top_k: int | None = 10,
    max_total_tokens: int | None = 12000,
    query_param_factory: Any | None = None,
) -> dict[str, Any]:
    """Retrieve context from an in-process LightRAG object and normalize it."""
    try:
        if query_param_factory is None:
            from lightrag import QueryParam

            query_param_factory = QueryParam

        param = query_param_factory(
            mode=normalize_mode(mode),
            only_need_context=only_context,
            top_k=top_k,
            chunk_top_k=chunk_top_k,
            max_total_tokens=max_total_tokens,
        )

        if hasattr(rag, "aquery"):
            response = await _maybe_await(rag.aquery(query, param=param))
        elif hasattr(rag, "query"):
            response = await _maybe_await(rag.query(query, param=param))
        else:
            raise AdapterError("LightRAG object must expose 'aquery' or 'query'.")
    except AdapterError:
        raise
    except Exception as exc:  # noqa: BLE001 - normalize runtime/import errors for callers.
        raise AdapterError(f"LightRAG Core retrieval failed: {exc}") from exc

    return normalize_retrieval_result(
        response,
        query=query,
        mode=mode,
        query_id=query_id,
        only_context=only_context,
    )


def _as_list(value: Any) -> list[Any]:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def _normalize_chunks(chunks: Any, query_id: str) -> list[dict[str, Any]]:
    normalized = []
    for index, chunk in enumerate(_as_list(chunks), start=1):
        source_ref = f"{query_id}:chunk:{index}"
        if isinstance(chunk, str):
            normalized.append(
                {
                    "source_ref": source_ref,
                    "text": chunk,
                    "file_path": None,
                    "chapter_id": None,
                    "scene_id": None,
                    "score": None,
                }
            )
            continue
        if isinstance(chunk, dict):
            item = dict(chunk)
            item.setdefault("source_ref", source_ref)
            item.setdefault("file_path", None)
            item.setdefault("chapter_id", None)
            item.setdefault("scene_id", None)
            item.setdefault("score", None)
            normalized.append(item)
            continue
        normalized.append(
            {
                "source_ref": source_ref,
                "text": str(chunk),
                "file_path": None,
                "chapter_id": None,
                "scene_id": None,
                "score": None,
            }
        )
    return normalized


def _raw_context_chunk(raw_context: str, query_id: str) -> dict[str, Any]:
    return {
        "source_ref": f"{query_id}:raw_context",
        "text": raw_context,
        "file_path": None,
        "chapter_id": None,
        "scene_id": None,
        "score": None,
    }


async def _maybe_await(value: Any) -> Any:
    if inspect.isawaitable(value):
        return await value
    return value


async def _raise_for_status(response: Any) -> None:
    method = getattr(response, "raise_for_status", None)
    if method is not None:
        await _maybe_await(method())


async def _response_json(response: Any) -> Any:
    json_method = getattr(response, "json", None)
    if json_method is None:
        raise AdapterError("HTTP response object has no json() method.")
    return await _maybe_await(json_method())

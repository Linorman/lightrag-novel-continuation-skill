import asyncio
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.lightrag_adapter import (  # noqa: E402
    AdapterError,
    build_http_payload,
    normalize_chat_context,
    normalize_mode,
    normalize_retrieval_result,
    retrieve_context_http,
)


def test_normalize_mode_accepts_context_prefixes():
    assert normalize_mode("/mixcontext") == "mix"
    assert normalize_mode("localcontext") == "local"
    assert normalize_mode("global") == "global"


def test_normalize_retrieval_result_adds_source_refs_to_chunks():
    result = normalize_retrieval_result(
        {
            "data": {
                "chunks": [
                    "raw chunk text",
                    {"text": "structured chunk", "score": 0.92},
                ],
                "entities": [{"name": "Lin Zhao"}],
                "relationships": [{"src": "Lin Zhao", "dst": "Gray Tower"}],
                "references": [{"file_path": "chapter-47.md"}],
            },
            "metadata": {"request_id": "abc"},
        },
        query="After Chapter 47 states",
        mode="mixcontext",
        query_id="R01",
    )

    assert result["query_id"] == "R01"
    assert result["mode"] == "mix"
    assert result["chunks"][0]["source_ref"] == "R01:chunk:1"
    assert result["chunks"][0]["text"] == "raw chunk text"
    assert result["chunks"][1]["source_ref"] == "R01:chunk:2"
    assert result["metadata"]["only_context"] is True
    assert result["metadata"]["request_id"] == "abc"


def test_build_http_payload_uses_context_only_defaults():
    payload = build_http_payload(
        "query text",
        mode="/naivecontext",
        top_k=7,
        chunk_top_k=3,
        max_total_tokens=999,
    )

    assert payload == {
        "query": "query text",
        "mode": "naive",
        "only_need_context": True,
        "include_chunk_content": True,
        "include_references": True,
        "top_k": 7,
        "chunk_top_k": 3,
        "max_total_tokens": 999,
    }


def test_normalize_chat_context_parses_command_and_response():
    result = normalize_chat_context(
        "/localcontext Lin Zhao current state",
        "Lin Zhao is injured but mobile.",
        query_id="R02",
    )

    assert result["query_id"] == "R02"
    assert result["mode"] == "local"
    assert result["query"] == "Lin Zhao current state"
    assert result["chunks"][0]["source_ref"] == "R02:raw_context"


def test_retrieve_context_http_normalizes_injected_client_response():
    class FakeResponse:
        def raise_for_status(self):
            self.raised = True

        def json(self):
            return {
                "data": {
                    "chunks": [{"text": "canon chunk"}],
                    "entities": [],
                    "relationships": [],
                    "references": [],
                },
                "metadata": {"request_id": "xyz"},
            }

    class FakeClient:
        def __init__(self):
            self.calls = []

        async def post(self, url, json, headers):
            self.calls.append((url, json, headers))
            return FakeResponse()

    client = FakeClient()

    result = asyncio.run(
        retrieve_context_http(
            "https://lightrag.example",
            "After Chapter 47 states",
            mode="mixcontext",
            query_id="R01",
            api_key="secret",
            client=client,
        )
    )

    url, payload, headers = client.calls[0]
    assert url == "https://lightrag.example/query/data"
    assert payload["mode"] == "mix"
    assert payload["only_need_context"] is True
    assert payload["include_chunk_content"] is True
    assert "only_context" not in payload
    assert headers == {"X-API-Key": "secret"}
    assert result["chunks"][0]["source_ref"] == "R01:chunk:1"


def test_retrieve_context_http_wraps_api_errors():
    class FailingClient:
        async def post(self, url, json, headers):
            raise RuntimeError("network down")

    try:
        asyncio.run(
            retrieve_context_http(
                "https://lightrag.example",
                "query",
                client=FailingClient(),
            )
        )
    except AdapterError as exc:
        assert "LightRAG HTTP retrieval failed" in str(exc)
    else:
        raise AssertionError("expected AdapterError")

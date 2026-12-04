from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from app.core.generator import generate  # type: ignore # noqa
from app.core.generator_stream import generate_stream  # type: ignore # noqa


def _mock_openai(monkeypatch, responses):
    client = MagicMock()
    client.chat.completions.create.side_effect = responses
    monkeypatch.setattr("openai.OpenAI", lambda api_key: client)
    monkeypatch.setattr(
        "app.core.generator.get_settings",
        lambda: SimpleNamespace(
            llm_provider="openai",
            llm_api_key="test-key",
            llm_model="test-model",
            llm_max_output_tokens=64,
        ),
    )
    return client


@pytest.mark.asyncio
async def test_generate_success(monkeypatch):
    """Kiểm tra gọi OpenAI qua cấu hình LLM chung."""
    response = SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content="OK"))]
    )
    client = _mock_openai(monkeypatch, [response])
    assert await generate([{"role": "user", "content": "Hi"}]) == "OK"
    client.chat.completions.create.assert_called_once_with(
        model="test-model",
        messages=[{"role": "user", "content": "Hi"}],
        max_completion_tokens=64,
    )


@pytest.mark.asyncio
async def test_generate_retry_then_success(monkeypatch):
    """Kiểm tra logic retry khi gặp lỗi 503 rồi thành công."""
    response = SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content="Fixed"))]
    )
    _mock_openai(monkeypatch, [Exception("503 Service Unavailable"), response])
    monkeypatch.setattr("app.core.generator._RETRY_DELAY", 0.01)
    assert await generate([{"role": "user", "content": "Hi"}]) == "Fixed"


@pytest.mark.asyncio
async def test_generate_max_retries_reached(monkeypatch):
    """Kiểm tra khi retry hết số lần vẫn lỗi -> raise RuntimeError."""
    _mock_openai(
        monkeypatch,
        [Exception("503 Server Busy"), Exception("503 Server Busy"), Exception("503 Server Busy")],
    )
    monkeypatch.setattr("app.core.generator._RETRY_DELAY", 0.01)

    with pytest.raises(RuntimeError) as exc:
        await generate([{"role": "user", "content": "Hi"}])
    assert "lỗi:" in str(exc.value)
    assert "503 Server Busy" in str(exc.value)


@pytest.mark.asyncio
async def test_generate_stream_success(monkeypatch):
    """Kiểm tra stream thành công từ Gemini."""
    mock_llm = MagicMock()

    async def mock_astream(messages):
        yield MagicMock(content="A")
        yield MagicMock(content="B")

    mock_llm.astream = mock_astream
    monkeypatch.setattr("app.core.generator_stream.get_llm", lambda: mock_llm)

    chunks = []
    async for chunk in generate_stream([{"role": "user", "content": "Hi"}]):
        chunks.append(chunk)
    assert chunks == ["A", "B"]

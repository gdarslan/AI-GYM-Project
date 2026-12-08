"""The Ollama client turns every kind of model failure into CoachUnavailable, so the API can fall back."""
import httpx
import pytest

from src.coach import CoachUnavailable, OllamaClient


def client_answering(status: int, body) -> OllamaClient:
    c = OllamaClient(model="test-model", url="http://ollama.test")
    reply = (lambda req: httpx.Response(status, json=body)) if not isinstance(body, str) else (
        lambda req: httpx.Response(status, text=body))
    c._http = httpx.Client(transport=httpx.MockTransport(reply))
    return c


def test_normal_answer():
    assert client_answering(200, {"message": {"content": " Train legs. "}}).chat([]) == "Train legs."


@pytest.mark.parametrize("status, body", [
    (500, {"error": "model requires more system memory"}),   # model cannot load
    (404, {"error": "model not found"}),                      # model not pulled
    (200, "not json"),                                         # broken answer
    (200, {"unexpected": "shape"}),
])
def test_failures_become_coach_unavailable(status, body):
    with pytest.raises(CoachUnavailable):
        client_answering(status, body).chat([])

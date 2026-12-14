"""The single model-call entry point: request shape and cut-off handling."""

from types import SimpleNamespace

import pytest


class FakeClient:
    """Records the request and returns a canned reply, with no network."""

    def __init__(self, blocks, stop_reason="end_turn"):
        self.requests = []
        self._blocks = blocks
        self._stop_reason = stop_reason
        self.messages = self

    def stream(self, **kwargs):
        self.requests.append(kwargs)
        response = SimpleNamespace(
            content=self._blocks,
            stop_reason=self._stop_reason,
            usage=SimpleNamespace(input_tokens=10, output_tokens=20),
        )
        client = self

        class _Stream:
            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False

            def get_final_message(self):
                return response

        return _Stream()


def text(value):
    return SimpleNamespace(type="text", text=value)


def thinking(value):
    return SimpleNamespace(type="thinking", thinking=value)


def test_returns_only_the_text_blocks(main_v2, monkeypatch, capsys):
    fake = FakeClient([thinking("private reasoning"), text("Part one. "), text("Part two.")])
    monkeypatch.setattr(main_v2, "client", fake)

    assert main_v2.call_model("prompt") == "Part one. Part two."


def test_cut_off_reply_raises_instead_of_returning(main_v2, monkeypatch, capsys):
    fake = FakeClient([text("A report that stops mid-sen")], stop_reason="max_tokens")
    monkeypatch.setattr(main_v2, "client", fake)

    with pytest.raises(main_v2.TruncatedReplyError):
        main_v2.call_model("prompt", max_tokens=100)


def test_request_never_sets_temperature(main_v2, monkeypatch, capsys):
    """The configured model rejects a non-default temperature."""
    fake = FakeClient([text("ok")])
    monkeypatch.setattr(main_v2, "client", fake)

    main_v2.call_model("prompt", system="be brief", effort="medium")

    assert "temperature" not in fake.requests[0]


def test_request_shape(main_v2, monkeypatch, capsys):
    fake = FakeClient([text("ok")])
    monkeypatch.setattr(main_v2, "client", fake)

    main_v2.call_model("the prompt", system="the system", max_tokens=1234, effort="low")
    request = fake.requests[0]

    assert request["model"] == main_v2.MODEL
    assert request["max_tokens"] == 1234
    assert request["messages"] == [{"role": "user", "content": "the prompt"}]
    assert request["system"] == "the system"
    assert request["output_config"] == {"effort": "low"}


def test_optional_fields_are_left_out_when_not_given(main_v2, monkeypatch, capsys):
    fake = FakeClient([text("ok")])
    monkeypatch.setattr(main_v2, "client", fake)

    main_v2.call_model("prompt")

    assert "system" not in fake.requests[0]
    assert "output_config" not in fake.requests[0]

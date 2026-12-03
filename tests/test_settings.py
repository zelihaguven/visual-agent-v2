from typing import Any

import pytest
from pydantic import ValidationError

from visual_agent.settings import Settings


def make_settings(**overrides: Any) -> Settings:
    return Settings(_env_file=None, **overrides)


def test_values_are_read_from_prefixed_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("VA_QDRANT_URL", "http://qdrant:6333")

    assert str(make_settings().qdrant_url) == "http://qdrant:6333/"


def test_invalid_qdrant_url_is_rejected() -> None:
    with pytest.raises(ValidationError):
        make_settings(qdrant_url="qdrant olmayan adres")


def test_worker_poll_interval_must_be_positive() -> None:
    with pytest.raises(ValidationError):
        make_settings(worker_poll_seconds=0)


def test_settings_cannot_be_changed_after_creation() -> None:
    settings = make_settings()

    with pytest.raises(ValidationError):
        settings.worker_poll_seconds = 1.0  # type: ignore[misc]


def test_qdrant_server_is_used_when_no_folder_is_given() -> None:
    assert make_settings().qdrant_path is None
    assert make_settings(qdrant_path="  ").qdrant_path is None


def test_qdrant_folder_is_read_from_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("VA_QDRANT_PATH", "data/qdrant")

    assert make_settings().qdrant_path == "data/qdrant"


def test_remote_page_reader_stops_startup() -> None:
    with pytest.raises(ValidationError, match="yerel ağ"):
        make_settings(page_reader="mlx-vlm-server@https://ocr.example.com/")

    assert make_settings(page_reader="local").page_reader == "local"


def test_figure_check_model_must_differ_from_the_reader_model() -> None:
    with pytest.raises(ValidationError, match="VA_READER_FIGURE_CHECK_MODEL"):
        make_settings(reader_model="qwen/x", reader_figure_check_model="qwen/x")
    assert make_settings(reader_model="qwen/x", reader_figure_check_model="google/y")


def test_time_limits_keep_their_values_and_can_be_set(monkeypatch: pytest.MonkeyPatch) -> None:
    defaults = make_settings()
    assert (
        defaults.translation_limit_seconds,
        defaults.rewrite_limit_seconds,
        defaults.intent_limit_seconds,
        defaults.answer_stall_seconds,
        defaults.soffice_timeout_seconds,
        defaults.top_k,
    ) == (2.5, 4.0, 1.5, 10.0, 180.0, 8)

    monkeypatch.setenv("VA_TRANSLATION_LIMIT_SECONDS", "3.0")
    monkeypatch.setenv("VA_TOP_K", "10")
    assert (make_settings().translation_limit_seconds, make_settings().top_k) == (3.0, 10)


@pytest.mark.parametrize("name", ["top_k", "intent_limit_seconds", "soffice_timeout_seconds"])
def test_limits_must_be_positive(name: str) -> None:
    with pytest.raises(ValidationError):
        make_settings(**{name: 0})

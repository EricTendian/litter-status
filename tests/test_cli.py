from __future__ import annotations

from dataclasses import dataclass

import pytest

from litter_status.cli import (
    DEFAULT_THRESHOLD,
    collect_alerts,
    format_alert,
    get_threshold,
    load_settings,
    send_notification,
)


@dataclass
class Robot:
    name: str
    serial: str
    id: str
    waste_drawer_level: float


def test_format_alert_single_robot_is_simple() -> None:
    assert format_alert([("Litter-Robot 4", 72.0)]) == "Current level: 72.0% full"


def test_format_alert_multiple_robots_lists_each_level() -> None:
    assert format_alert([("Upstairs", 72.0), ("Downstairs", 81.2)]) == (
        "Upstairs: 72.0% full\nDownstairs: 81.2% full"
    )


def test_collect_alerts_uses_strict_threshold(
    capsys: pytest.CaptureFixture[str],
) -> None:
    robots = [
        Robot("Below", "serial-1", "id-1", 69.9),
        Robot("Equal", "serial-2", "id-2", 70.0),
        Robot("Above", "serial-3", "id-3", 70.1),
    ]

    assert collect_alerts(robots, 70.0) == [("Above", 70.1)]
    output = capsys.readouterr().out
    assert "Below: 69.9% full" in output
    assert "Equal: 70.0% full" in output
    assert "Above: 70.1% full" in output


def test_get_threshold_defaults_to_70(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("WASTE_THRESHOLD", raising=False)
    assert get_threshold() == DEFAULT_THRESHOLD


def test_get_threshold_rejects_invalid_values(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("WASTE_THRESHOLD", "high")
    with pytest.raises(RuntimeError, match="WASTE_THRESHOLD must be a number"):
        get_threshold()


def test_load_settings_uses_apprise_url(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("WHISKER_USERNAME", "user")
    monkeypatch.setenv("WHISKER_PASSWORD", "password")
    monkeypatch.setenv("APPRISE_URL", "json://example.com")
    monkeypatch.setenv("WASTE_THRESHOLD", "80")
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN", raising=False)
    monkeypatch.delenv("TELEGRAM_CHAT_ID", raising=False)

    settings = load_settings()

    assert settings.whisker_username == "user"
    assert settings.whisker_password == "password"
    assert settings.apprise_url == "json://example.com"
    assert settings.waste_threshold == 80


def test_send_notification_rejects_invalid_url() -> None:
    with pytest.raises(RuntimeError, match="Invalid APPRISE_URL"):
        send_notification("not-a-url", "Current level: 72.0% full")

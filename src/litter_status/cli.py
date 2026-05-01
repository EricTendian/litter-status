from __future__ import annotations

import asyncio
import os
import sys
from collections.abc import Iterable
from dataclasses import dataclass
from typing import Protocol

import apprise
from dotenv import load_dotenv
from pylitterbot import Account

DEFAULT_THRESHOLD = 70.0


class RobotLike(Protocol):
    """The subset of pylitterbot robot fields this project needs."""

    id: str
    name: str
    serial: str
    waste_drawer_level: float


@dataclass(frozen=True)
class Settings:
    whisker_username: str
    whisker_password: str
    apprise_url: str
    waste_threshold: float = DEFAULT_THRESHOLD


def get_required_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


def get_threshold() -> float:
    value = os.getenv("WASTE_THRESHOLD")
    if value is None or value == "":
        return DEFAULT_THRESHOLD

    try:
        return float(value)
    except ValueError as exc:
        raise RuntimeError("WASTE_THRESHOLD must be a number") from exc


def load_settings() -> Settings:
    load_dotenv()
    return Settings(
        whisker_username=get_required_env("WHISKER_USERNAME"),
        whisker_password=get_required_env("WHISKER_PASSWORD"),
        apprise_url=get_required_env("APPRISE_URL"),
        waste_threshold=get_threshold(),
    )


def robot_label(robot: RobotLike) -> str:
    return robot.name or robot.serial or robot.id


def collect_alerts(
    robots: Iterable[RobotLike], threshold: float
) -> list[tuple[str, float]]:
    alerts: list[tuple[str, float]] = []
    for robot in robots:
        level = float(robot.waste_drawer_level)
        name = robot_label(robot)
        print(f"{name}: {level:.1f}% full")
        if level > threshold:
            alerts.append((name, level))
    return alerts


def format_alert(robots: Iterable[tuple[str, float]]) -> str:
    robot_levels = list(robots)
    if len(robot_levels) == 1:
        return f"Current level: {robot_levels[0][1]:.1f}% full"

    return "\n".join(f"{name}: {level:.1f}% full" for name, level in robot_levels)


def send_notification(notification_url: str, text: str) -> None:
    notifier = apprise.Apprise()
    if not notifier.add(notification_url):
        raise RuntimeError("Invalid APPRISE_URL")

    if not notifier.notify(body=text):
        raise RuntimeError("Notification delivery failed")


async def check_litter(settings: Settings | None = None) -> int:
    settings = settings or load_settings()

    account = Account()
    try:
        await account.connect(
            username=settings.whisker_username,
            password=settings.whisker_password,
            load_robots=True,
        )

        alerts = collect_alerts(account.robots, settings.waste_threshold)
        if not alerts:
            print(f"No waste drawer levels above {settings.waste_threshold:g}%.")
            return 0

        message = format_alert(alerts)
        send_notification(settings.apprise_url, message)
        print(f"Sent notification for {len(alerts)} robot(s).")
        return 0
    finally:
        await account.disconnect()


def main() -> int:
    try:
        return asyncio.run(check_litter())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

# Litter Status

Send a notification when any Litter-Robot waste drawer level is above the configured threshold.

The message body is intentionally minimal:

```text
Current level: 72.0% full
```

For multiple robots:

```text
Upstairs: 72.0% full
Downstairs: 81.2% full
```

## Setup

1. Install dependencies:

```sh
uv sync
```

2. Create `.env`:

```env
WHISKER_USERNAME=
WHISKER_PASSWORD=
APPRISE_URL=
WASTE_THRESHOLD=70
```

3. Test manually:

```sh
uv run litter-status
```

`APPRISE_URL` can be any URL supported by Apprise. See the
[Apprise supported notifications wiki](https://github.com/caronc/apprise/wiki)
and the [Apprise CLI usage docs](https://github.com/caronc/apprise/wiki/CLI_Usage)
for notification URL formats and options.

For Telegram, use:

```env
APPRISE_URL=tgram://BOT_TOKEN/CHAT_ID
```

To force a test notification, temporarily set `WASTE_THRESHOLD=0`.

## Cron

Install or merge the entry from `crontab.example`:

```sh
crontab crontab.example
```

The job runs every 6 hours and appends output to `litter-status.log`.

Edit the path in `crontab.example` before installing it.

## Development

```sh
uv sync --all-groups
uv run pytest
uv run ruff check .
```

## Configuration

| Variable | Required | Default | Description |
| --- | --- | --- | --- |
| `WHISKER_USERNAME` | Yes | | Whisker account email or username. |
| `WHISKER_PASSWORD` | Yes | | Whisker account password. |
| `APPRISE_URL` | Yes | | Apprise notification URL, such as `tgram://BOT_TOKEN/CHAT_ID`. |
| `WASTE_THRESHOLD` | No | `70` | Alert only when a drawer is above this percentage. |

## License

MIT

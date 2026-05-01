# Contributing

Thanks for helping improve Litter Status.

## Development

```sh
uv sync --all-groups
uv run pytest
uv run ruff check .
```

Keep changes focused and include tests for behavior changes.

## Secrets

Do not commit `.env`, logs, Telegram bot tokens, chat IDs, or Whisker credentials.
Use `.env.example` for documenting configuration keys.


# claudecli-chatbot

A lightweight Telegram bot daemon that forwards messages from one allowed chat to the Claude CLI and returns streamed output back to Telegram.

Originally taken from:
https://gist.github.com/devtooligan/998d1405dfa11085e4d022bb98ded85a

## What It Does
- Runs a Telegram bot using long polling.
- Accepts text messages only from a configured `TELEGRAM_CHAT_ID`.
- Sends each message as a prompt to the local `claude` CLI:
  - `claude --continue --dangerously-skip-permissions --verbose --output-format stream-json -p "<message>"`
- Parses JSON stream output and replies back to Telegram.
- Splits long responses into Telegram-safe chunks.

## Files
- `telegram_daemon.py`: Main bot daemon.
- `start.sh`: Convenience launcher that restarts daemon and logs to `/tmp/telegram_daemon.log`.
- `README.md`: Minimal original project readme.

## Requirements
- Python 3
- `python-telegram-bot` package
- Claude CLI installed and available on `PATH`
- Telegram bot token and chat ID

## Environment Variables
- `TELEGRAM_BOT_TOKEN`: Telegram bot token (required)
- `TELEGRAM_CHAT_ID`: Allowed Telegram chat ID (required)

## Run
### Direct
```bash
export TELEGRAM_BOT_TOKEN="<your_bot_token>"
export TELEGRAM_CHAT_ID="<your_chat_id>"
python3 -u telegram_daemon.py
```

### Via script
Edit `start.sh` and set values for:
- `TELEGRAM_BOT_TOKEN`
- `TELEGRAM_CHAT_ID`

Then run:
```bash
bash start.sh
```

## Logs
- Script log output is written to:
  - `/tmp/telegram_daemon.log`

## Notes
- The daemon intentionally ignores messages from chats other than `TELEGRAM_CHAT_ID`.
- `--dangerously-skip-permissions` is enabled for Claude CLI. Use only in a trusted environment.
- Add and maintain a `CLAUDE.md` file in the project with clear guidance (project rules, constraints, coding style, and operational expectations) so Claude can act correctly and consistently for this repository.

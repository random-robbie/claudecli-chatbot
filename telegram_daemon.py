#!/usr/bin/env python3

import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from telegram import Bot, Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
)


class ClaudeTelegramDaemon:

    def __init__(self, token: str, chat_id: str):
        self.token = token
        self.chat_id = chat_id
        self.bot = Bot(token)

    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        message = update.message
        if not message or not message.text:
            return

        if str(message.chat_id) != self.chat_id:
            return

        user_message = message.text

        print(f"[{datetime.now()}] >>> {user_message}", flush=True)

        cmd = [
            "claude",
            "--continue",
            "--dangerously-skip-permissions",
            "--verbose",
            "--output-format",
            "stream-json",
            "-p",
            user_message,
        ]

        try:
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                cwd=str(Path(__file__).parent),
            )

            results = []
            error_occurred = False

            for line in process.stdout:
                if line.strip():
                    try:
                        json_obj = json.loads(line.strip())

                        if json_obj.get("is_error", False):
                            error_occurred = True
                            error_msg = json_obj.get("result", "Unknown error")
                            await message.reply_text(f"Error: {error_msg[:4000]}")

                        elif "result" in json_obj and json_obj["result"]:
                            result_text = json_obj["result"]
                            results.append(result_text)
                            print(f"[{datetime.now()}] <<< {result_text[:500]}", flush=True)

                            for i in range(0, len(result_text), 4096):
                                await message.reply_text(result_text[i : i + 4096])

                    except json.JSONDecodeError:
                        continue

            process.wait()

            if process.returncode == 0 and not error_occurred:
                if not results:
                    await message.reply_text("Command completed but no output was returned.")

            elif process.returncode != 0:
                stderr_output = process.stderr.read()
                await message.reply_text(f"Error: {stderr_output[:4000]}")

        except Exception as e:
            await message.reply_text(f"Exception: {str(e)}")

    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "Claude Telegram Daemon running.\nSend any message to execute it with Claude."
        )

    def run(self):
        print(f"Starting Claude Telegram Daemon for chat ID: {self.chat_id}")
        application = Application.builder().token(self.token).build()
        application.add_handler(CommandHandler("start", self.start_command))
        application.add_handler(
            MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message)
        )
        application.run_polling(drop_pending_updates=False)


if __name__ == "__main__":
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not token:
        print("Error: TELEGRAM_BOT_TOKEN not set")
        sys.exit(1)

    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "")
    if not chat_id:
        print("Error: TELEGRAM_CHAT_ID not set")
        sys.exit(1)

    bot = ClaudeTelegramDaemon(token, chat_id)
    bot.run()

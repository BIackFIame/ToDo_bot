import os
import unittest
from unittest.mock import AsyncMock, patch

with patch.dict(os.environ, TELEGRAM_TOKEN="123456:test", DATABASE_URL="postgresql://localhost/test"):
    from bot import bot


class TaskTests(unittest.IsolatedAsyncioTestCase):
    async def test_startup(self):
        with patch.object(bot, "create_table", AsyncMock()) as create, patch.object(bot, "scheduler") as scheduler:
            await bot.application.post_init(bot.application)
            create.assert_awaited_once()
            scheduler.start.assert_called_once()

    async def test_button_routing(self):
        from telegram import Update
        for data, expected in [("edit_task", bot.edit_task_conv), ("edit_42", bot.edit_task_conv),
                               ("delete_42", bot.task_callback), ("help", bot.main_menu_callback)]:
            with self.subTest(data=data):
                user = {"id": 7, "first_name": "Test", "is_bot": False}
                message = {"message_id": 1, "date": 1, "chat": {"id": 7, "type": "private"}}
                query = {"id": "1", "from": user, "chat_instance": "1", "message": message, "data": data}
                update = Update.de_json({"update_id": 1, "callback_query": query}, bot.application.bot)
                handler = next(h for h in bot.application.handlers[0] if h.check_update(update))
                self.assertIs(handler if handler is bot.edit_task_conv else handler.callback, expected)

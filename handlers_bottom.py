"""Colourful persistent bottom Reply Keyboard for user navigation."""
import logging

from aiogram import Bot, F, Router
from aiogram.client.session.middlewares.base import BaseRequestMiddleware
from aiogram.methods import AnswerCallbackQuery, TelegramMethod
from aiogram.types import (
    CallbackQuery, KeyboardButton, Message, ReplyKeyboardMarkup, Update,
)

log = logging.getLogger(__name__)
router = Router()
_FAKE_CALLBACK_PREFIX = "reply-keyboard-"

# These keys match the user_menu keys seeded by schema.sql.
BOTTOM_BUTTONS = {
    "🎟 Book Ticket": "buy",
    "🎫 My Tickets": "myticket",
    "🛒 JSON Shop": "buyfiles",
    "💰 Wallet": "balance",
    "📦 My Purchases": "purchases",
    "📁 Buy Ticket Files": "ticketfiles",
    "📦 My Ticket Files": "myticketfiles",
    "🆘 Help / Support": "help",
}

def bottom_panel() -> ReplyKeyboardMarkup:
    rows = [
        ["🎟 Book Ticket", "🎫 My Tickets"],
        ["🛒 JSON Shop", "💰 Wallet"],
        ["📦 My Purchases", "🆘 Help / Support"],
        ["📁 Buy Ticket Files", "📦 My Ticket Files"],
    ]
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=label, style=("success" if label in {"🎟 Book Ticket", "🛒 JSON Shop"} else ("danger" if label == "🆘 Help / Support" else "primary"))) for label in row] for row in rows],
        resize_keyboard=True,
        is_persistent=True,
        input_field_placeholder="Choose an option",
    )


class FakeCallbackAnswerMiddleware(BaseRequestMiddleware):
    """Ignore callback acknowledgements for synthetic reply-keyboard callbacks."""
    async def __call__(self, make_request, bot: Bot, method: TelegramMethod):
        if (
            isinstance(method, AnswerCallbackQuery)
            and str(method.callback_query_id).startswith(_FAKE_CALLBACK_PREFIX)
        ):
            return True
        return await make_request(bot, method)


@router.message(F.text.in_(set(BOTTOM_BUTTONS)))
async def bottom_button(message: Message, bot: Bot, dispatcher):
    key = BOTTOM_BUTTONS[message.text]
    # Existing menu callback handlers are reused; no business logic is duplicated.
    placeholder = await message.answer("⏳")
    callback = CallbackQuery(
        id=f"{_FAKE_CALLBACK_PREFIX}{message.message_id}",
        from_user=message.from_user,
        chat_instance="reply-keyboard",
        message=placeholder,
        data=f"menu:{key}",
    ).as_(bot)
    await dispatcher.feed_update(
        bot, Update(update_id=0, callback_query=callback)
    )
    if key != "buy":
        try:
            await placeholder.delete()
        except Exception:
            log.debug("Could not remove reply-keyboard callback placeholder", exc_info=True)

import aiogram
import aiogram.types
import ai
from aiogram.filters.command import CommandStart, Command
import logging

router: aiogram.Router = aiogram.Router()
logger = logging.getLogger(__name__)

TOKENS = 2000


@router.message(CommandStart())
async def start_cmd(
    message: aiogram.types.Message,
) -> None:
    await message.answer(
        text="Я живой!!!",
    )


@router.message(Command("ai"))
async def handler(
    message: aiogram.types.Message,
) -> None:
    global TOKENS
    await message.answer(
        text=f"Начинаю обработку: {message.text.split(' ', 1)[1]}"
    )
    answer: str = await ai.send_message(message.text.split(" ", 1)[1], TOKENS)
    await message.answer(
        text=answer,
    )


@router.message(Command("token"))
async def cmd_token(message: aiogram.types.Message) -> None:
    global TOKENS
    await message.answer(
        text=f"Сейчас настроено {TOKENS} токенов на сообщение, для смены кол-во напищи /t <кол-во токенов>",
    )


@router.message(Command("t"))
async def cmd_t(message: aiogram.types.Message) -> None:
    global TOKENS
    try:
        tokens = int(message.text.split(" ")[1])
        TOKENS = tokens
        await message.answer(
            text=f"Вы поменяли кол-во токенов на запрос на {TOKENS}",
        )
    except Exception:
        await message.answer(
            text="Вы либо даун, либо писать не умеете!",
        )

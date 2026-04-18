import aiogram
import aiogram.types
import ai
from aiogram import F


router: aiogram.Router = aiogram.Router()


@router.message(F.text.startswith('$'))
async def handler(
    message: aiogram.types.Message,
) -> None:
    answer: str = await ai.send_message(
        message.text[1:],
    )
    await message.answer(
        text=answer,
    )

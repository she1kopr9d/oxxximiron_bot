import asyncio
import aiogram
import config
import router
import logging


async def main() -> None:
    bot: aiogram.Bot = aiogram.Bot(token=config.settings.TG_TOKEN)
    dp: aiogram.Dispatcher = aiogram.Dispatcher()
    dp.include_router(router.router)
    logging.basicConfig(level=logging.DEBUG)
    await dp.start_polling(bot)


asyncio.run(main())

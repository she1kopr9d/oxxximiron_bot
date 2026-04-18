import asyncio
import aiogram
import aiogram.types
import config
import router


async def main() -> None:
    bot: aiogram.Bot = aiogram.Bot(token=config.settings.TG_TOKEN)
    dp: aiogram.Dispatcher = aiogram.Dispatcher()
    dp.include_router(router.router)
    await dp.start_polling(bot)


asyncio.run(main())

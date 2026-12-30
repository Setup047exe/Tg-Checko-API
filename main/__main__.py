import asyncio
import logging
import aiohttp
from aiogram import Bot, Dispatcher
from aiogram.client.session.aiohttp import AiohttpSession
from main.checker.service import CheckerService
from main.config import Config
from main.handlers.msg import TgMsg
from main.db.cacheDB import CacheDB

class Tgbot:
    def __init__(self) -> None:
        self.cfg = Config()
        self.dp = Dispatcher()
        self.db = CacheDB()

    async def run(self) -> None:
        if not self.cfg.token:
            raise ValueError('No token provided')

        session = None
        if self.cfg.use_proxy:
            session = AiohttpSession(proxy=self.cfg.proxy)

        self.bot = Bot(token=self.cfg.token, session=session)

        await self.db.create_table()

        print('Starting bot...')

        async with aiohttp.ClientSession() as http_session:
            checker = CheckerService(
                session=http_session,
                db=self.db,
                api_key=self.cfg.api_key,
                base_url=self.cfg.base_url,
                ttl_hours=self.cfg.cache_ttl_hours
            )

            self.msg = TgMsg(checker=checker, white_list=self.cfg.white_list)
            self.dp.include_router(self.msg.router)

            try:
                await self.dp.start_polling(self.bot)
            finally:
                await self.bot.session.close()
                print('Bot stopped')

if __name__ == '__main__':
    # logging.basicConfig(level=logging.INFO)
    tg_bot = Tgbot()

    try:
        asyncio.run(tg_bot.run())
    except KeyboardInterrupt:
        print('Exit')

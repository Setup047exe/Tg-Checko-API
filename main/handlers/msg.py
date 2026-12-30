from aiogram import Router, F
from aiogram.types import Message
from main.checker.service import CheckerService

class TgMsg:
    def __init__(self, checker: CheckerService, white_list: list[int]) -> None:
        self.checker = checker
        self.white_list = white_list
        self.router = Router()

        self.router.message.filter(F.from_user.id.in_(self.white_list))

        self._register_handlers()

    def _register_handlers(self) -> None:
        routes = [
            (self.handle_inn, F.text),
        ]

        for handler, *filters in routes:
            self.router.message.register(handler, *filters)

    async def handle_inn(self, message: Message) -> None:
        inn = message.text.strip()

        if not inn.isdigit() or len(inn) not in (10, 12):
            await message.answer('❌ Отправь корректный ИНН (10 цифр для организации или 12 для ИП).')
            return

        wait_msg = await message.answer('🔍 Проверяю контрагента по базам...')
        report = await self.checker.get_company_report(inn)
        await wait_msg.edit_text(report, parse_mode='HTML')
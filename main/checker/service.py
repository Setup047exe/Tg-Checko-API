import aiohttp
import asyncio
import tomllib
from main.checker.checko import CheckoChecker
from main.checker.innchecker import EgrulChecker
from main.db.cacheDB import CacheDB

class CheckerService:
    def __init__(
        self,
        session: aiohttp.ClientSession,
        api_key: str,
        db: CacheDB,
        base_url: str = 'https://api.checko.ru/v2',
        ttl_hours: int = 24
    ) -> None:

        self.db = CacheDB()
        self.ttl_hours = ttl_hours
        self.checko = CheckoChecker(session=session, api_key=api_key, url=base_url)
        self.egrul = EgrulChecker(session=session)

    async def get_company_report(self, inn: str) -> str:
        # 1. Сначала ищем свежую запись в локальной базе SQLite
        cached_data = await self.db.get_company(inn, ttl_hours=self.ttl_hours)
        if cached_data:
            return self._format_checko(cached_data)

        # 2. Если в базе пусто или кэш протух — идем в API Checko
        checko_data = await self.checko.check_inn(inn)
        if checko_data:
            await self.db.save_company(inn, checko_data)
            return self._format_checko(checko_data)

        # 3. Резервный канал ФНС, если Checko недоступен или кончился лимит
        egrul_data = await self.egrul.fetch_company_data(inn)
        if egrul_data:
            base_text = self._format_egrul(egrul_data)
            return f'{base_text}\n\n⚠️ <i>Проверка РНП и рисков временно недоступна (резервный канал ФНС)</i>'



        return '❌ Компания с таким ИНН не найдена или государственные базы сейчас не отвечают.'

    @staticmethod
    def _format_checko(data: dict) -> str:
        name = data.get('НаимСокр') or data.get('ФИО') or 'Без названия'
        inn = data.get('ИНН', 'Не указан')
        ogrn = data.get('ОГРН', 'Не указан')
        reg_date = data.get('ДатаРег', 'Не указана')
        status = data.get('Статус', {}).get('Наим', 'Неизвестно')
        address = data.get('ЮрАдрес', {}).get('АдресРФ')

        # Достаем руководителя (у юрлиц это список словарей Руковод)
        directors = data.get('Руковод', [])
        director_name = directors[0].get('ФИО', 'Не указан') if directors else None

        # Собираем красные флаги
        risks = []
        if data.get('НедобПост'):
            risks.append('🚨 <b>Числится в Реестре недобросовестных поставщиков (РНП)!</b>')
        if data.get('ЕФРСБ'):
            risks.append(f"⚖️ Сообщения о банкротстве (ЕФРСБ): {len(data['ЕФРСБ'])} шт.")
        if data.get('ДисквЛица'):
            risks.append('🚫 Дисквалифицированные лица в руководстве')
        if data.get('МассРуковод'):
            risks.append('⚠️ Массовый руководитель')
        if data.get('МассУчред'):
            risks.append('⚠️ Массовый учредитель')
        if data.get('ЮрАдрес', {}).get('Недост'):
            risks.append('⚠️ Недостоверный юридический адрес')

        lines = [
            f'🏢 <b>{name}</b>',
            f'Статус: <b>{status}</b>',
            f'ИНН: <code>{inn}</code> | ОГРН: <code>{ogrn}</code>',
            f'Дата регистрации: {reg_date}',
        ]

        if director_name:
            lines.append(f'Руководитель: {director_name}')
        if address:
            lines.append(f'Адрес: {address}')

        lines.append('')
        if risks:
            lines.append('<b>Выявленные риски:</b>')
            lines.extend(risks)
        elif status != 'Действует':
            lines.append(f'❌ <b>Компания не действует (статус: {status})</b>')
        else:
            lines.append('✅ <b>Критических факторов риска и записей в РНП не найдено</b>')

        return '\n'.join(lines)

if __name__ == '__main__':

    async def test():
        with open('settings.toml', 'rb') as f:
            cfg = tomllib.load(f)
        async with aiohttp.ClientSession() as session:
            service = CheckerService(session, api_key=cfg['checko']['api_key'])
            report = await service.get_company_report('INN') # INN
            print(report)

    asyncio.run(test())

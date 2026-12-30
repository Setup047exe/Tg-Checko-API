import aiohttp


class CheckoChecker:
    def __init__(
        self,
        session: aiohttp.ClientSession,
        api_key: str,
        url: str = 'https://api.checko.ru/v2',
    ) -> None:
        self.session = session
        self.api_key = api_key
        self.url = url

    async def check_inn(self, inn: str) -> dict | None:
        if len(inn) == 10:
            endpoint = 'company'
        elif len(inn) == 12:
            endpoint = 'entrepreneur'
        else:
            return None

        params = {
            'key': self.api_key,
            'inn': inn,
        }

        try:
            async with self.session.get(f'{self.url}/{endpoint}', params=params) as response:
                result = await response.json()
                return result.get('data')
        except aiohttp.ClientError as error:
            return None

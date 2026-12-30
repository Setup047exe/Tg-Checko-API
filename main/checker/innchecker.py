import asyncio
import aiohttp


class EgrulChecker:
    BASE_URL = 'https://api.checko.ru/v2'

    def __init__(self, session: aiohttp.ClientSession):
        self.session = session

    async def fetch_company_data(self, inn: str) -> dict | None:
        try:
            async with self.session.post(f'{self.BASE_URL}/', data={'query': inn}) as response:
                data = await response.json()
                token = data.get('t')
                if not token:
                    return None

            for _ in range(5):
                async with self.session.get(f'{self.BASE_URL}/search-result/{token}') as response:
                    result = await response.json()
                    
                    if result.get('status') == 'wait':
                        await asyncio.sleep(0.5)
                        continue
                        
                    rows = result.get('rows', [])
                    return rows[0] if rows else None
                    
            return None

        except aiohttp.ClientError as error:
            return None

import json
import time
import aiosqlite

class CacheDB:
    def __init__(self, db_path: str = 'companies.db'):
        self.db_path = db_path

    async def create_table(self) -> None:
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute('''
                CREATE TABLE IF NOT EXISTS companies (
                    inn TEXT PRIMARY KEY,
                    data_json TEXT,
                    updated_at INTEGER
                )
            ''')
            await db.commit()

    async def save_company(self, inn: str, data: dict) -> None:
        json_str = json.dumps(data, ensure_ascii=False)
        now = int(time.time())

        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                'INSERT OR REPLACE INTO companies (inn, data_json, updated_at) VALUES (?, ?, ?)',
                (inn, json_str, now)
            )
            await db.commit()

    async def get_company(self, inn: str, ttl_hours: int = 24) -> dict | None:
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute('SELECT data_json, updated_at FROM companies WHERE inn = ?', (inn,)) as cursor:
                row = await cursor.fetchone()
                if not row:
                    return None
                data_json, updated_at = row
                if int(time.time()) - updated_at > ttl_hours * 3600:
                    return None

                return json.loads(data_json)
            

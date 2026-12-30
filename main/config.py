from pathlib import Path
import tomllib

class Config:
    def __init__(self, path: str | Path | None = None) -> None:
        if path is None:
            path = Path(__file__).resolve().parent.parent / 'settings.toml'
        else:
            path = Path(path)

        data = self._read_toml(path)

        bot_data = data['bot']
        self.token: str = bot_data['token']
        self.use_proxy: bool = bot_data['use_proxy']
        self.proxy: str = bot_data['proxy']
        self.white_list: list[int] = bot_data['white_list']

        db_data = data['db']
        self.db_url: str = db_data['url']
        self.db_echo: bool = db_data['echo']

        checko = data['checko']
        self.api_key: str = checko['api_key']
        self.base_url: str = checko['base_url']
        self.cache_ttl_hours: int = checko['cache_ttl_hours']


    def _read_toml(self, path: Path) -> dict:
        with path.open('rb') as file:
            return tomllib.load(file)

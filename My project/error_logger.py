import threading
from typing import Optional

import requests


class LogHandler:
    _instance = None
    _instance_lock = threading.Lock()

    API_URL = "https://www.uuidtools.com/api/generate/v1"

    def __new__(cls, storage):
        with cls._instance_lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance.store = storage
        return cls._instance

    def create_log(self, file_path, issues, use_api: bool = False) -> str:
        log_id: Optional[str] = None

        if use_api:
            try:
                api_response = requests.get(self.API_URL, timeout=5)

                if api_response.status_code == 200:
                    result = api_response.json()

                    if isinstance(result, list) and len(result) > 0:
                        log_id = result[0]

            except Exception:
                log_id = None

        self.store.save_error(file_path, issues, log_id)

        return log_id if log_id else f"LOCAL-{file_path.name}"
import json
import os
import threading


class MemoryStore:
    def __init__(self, path="memory.json"):
        self._path = path
        self._lock = threading.Lock()
        self._session = {}
        self._load()

    def _load(self):
        if not os.path.exists(self._path):
            self._data = {}
            return
        with open(self._path, "r", encoding="utf-8") as handle:
            self._data = json.load(handle)

    def _save(self):
        with open(self._path, "w", encoding="utf-8") as handle:
            json.dump(self._data, handle, indent=2)

    def remember(self, key, value, persistent=True):
        with self._lock:
            if persistent:
                self._data[key] = value
                self._save()
            else:
                self._session[key] = value

    def recall(self, key):
        with self._lock:
            if key in self._session:
                return self._session[key]
            return self._data.get(key)

    def clear_session(self):
        with self._lock:
            self._session = {}

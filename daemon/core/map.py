from typing import TypeVar


TKey = TypeVar("TKey")
TItem = TypeVar("TItem")


class Map[TKey, TItem]:
    """A simple map class to store key-value pairs."""

    def __init__(self):
        self._store: dict[TKey, TItem] = {}

    def set(self, key: TKey, value: TItem) -> None:
        self._store[key] = value

    def get(self, key: TKey) -> TItem | None:
        return self._store.get(key)

    def delete(self, key: TKey) -> None:
        if key in self._store:
            del self._store[key]

    def has(self, key: TKey) -> bool:
        return key in self._store

    def keys(self) -> list[TKey]:
        return list(self._store.keys())

    def values(self) -> list[TItem]:
        return list(self._store.values())

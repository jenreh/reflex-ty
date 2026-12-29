import dataclasses
import enum

import reflex as rx


@dataclasses.dataclass
class Item:
    title: str = ""


class Color(enum.Enum):
    RED = "red"


class State(rx.State):
    count: int = 0
    ratio: float = 0.5
    name: str = "a"
    flag: bool = False
    nickname: str | None = None
    items: list[str] = []
    tags: set[str] = set()
    mapping: dict[str, int] = {}
    item: Item = Item()
    color: Color = Color.RED
    token: str = rx.LocalStorage("")
    _secret: int = 0

    @rx.var
    def doubled(self) -> int:
        return self.count * 2

    @rx.event
    def set_name(self, value: str) -> None:
        self.name = value

    @rx.event
    def add(self, n: int) -> None:
        self.count += n + self._secret

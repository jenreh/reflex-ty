import reflex as rx

from .app import PageState
from .state import State


def broken() -> rx.Component:
    return rx.vstack(
        rx.text(State.count.upper()),  # a number has no upper()
        rx.text(PageState.page.upper()),  # the same, two levels down
        rx.button("a", on_click=State.add("one")),  # wrong argument type
        rx.input(on_change=State.add),  # on_change sends a str
    )


class Wrong(State):
    total: int = "zero"  # default does not match the annotation

    def bump(self) -> None:
        self.total = "one"  # nor does this value

    def shout(self) -> str:
        return self.count.upper()  # on an instance, count is an int

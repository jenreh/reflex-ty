import reflex as rx

from .state import State


class PageState(State):
    page: int = 1


def index() -> rx.Component:
    return rx.vstack(
        rx.heading(State.count.to_string(), PageState.page + 1, State.ratio),
        rx.text(State.name.upper(), State.items.length(), State.mapping["a"]),
        rx.text(State.token.lower(), State.nickname, State.doubled + 1),
        rx.text(State.item.title, State.color, State.tags.length(), ~State.flag),
        State.items.map(lambda item: rx.text(item)),
        rx.input(value=State.name, on_change=State.set_name),
        rx.button("add", on_click=State.add(1)),
        rx.button("add", on_click=State.add(State.count)),
    )


app = rx.App()
app.add_page(index, route="/")

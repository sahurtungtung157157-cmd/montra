"""Montra: a small, SDL-backed Python GUI library."""

from __future__ import annotations

from typing import Any, Callable

from ._version import __version__
from .app import App
from .component import Component
from .components.widgets import (
    Button, Checkbox, Image, Input, Progress, Select, Separator, Slider,
    Switch, Text, TextArea,
)
from .core.state import State
from .core.theme import Theme
from .layouts.layout import Center, Container, Grid, LinearLayout, Spacer
from .window import Window

_current_app: App | None = None
_parents: list[Component] = []


def _set_active_app(app: App | None) -> None:
    global _current_app
    _current_app = app


def _active_app() -> App | None:
    return _current_app


def _push_parent(component: Component) -> None:
    _parents.append(component)


def _pop_parent(component: Component) -> None:
    if not _parents or _parents[-1] is not component:
        raise RuntimeError("layout contexts must exit in reverse order")
    _parents.pop()


def _register(component: Component) -> Component:
    if _parents:
        _parents[-1].children.append(component)
    elif _current_app is not None:
        _current_app.components.append(component)
    else:
        raise RuntimeError("create an App before creating components")
    return component


def text(value: str, *, size: int | None = None, color: Any = None, **kwargs: Any) -> Text:
    return _register(Text(value, size=size, color=color, **kwargs))


def label(value: str, **kwargs: Any) -> Text:
    return text(value, **kwargs)


def button(label: str, on_click: Callable[..., Any] | None = None, **kwargs: Any) -> Button:
    return _register(Button(label, on_click=on_click, **kwargs))


def input(placeholder: str = "", *, value: str = "", password: bool = False, **kwargs: Any) -> Input:
    return _register(Input(placeholder, value=value, password=password, **kwargs))


def image(source: str, *, size: tuple[int, int] | None = None, **kwargs: Any) -> Image:
    return _register(Image(source, size=size, **kwargs))


def checkbox(label: str = "", *, value: bool = False, **kwargs: Any) -> Checkbox:
    return _register(Checkbox(label, value=value, **kwargs))


def switch(label: str = "", *, value: bool = False, **kwargs: Any) -> Switch:
    return _register(Switch(label, value=value, **kwargs))


def slider(*, min: float = 0, max: float = 100, value: float | None = None, **kwargs: Any) -> Slider:
    return _register(Slider(min=min, max=max, value=value, **kwargs))


def progress(value: float = 0, *, max: float = 100, **kwargs: Any) -> Progress:
    return _register(Progress(value, max=max, **kwargs))


def separator(**kwargs: Any) -> Separator:
    return _register(Separator(**kwargs))


def select(options: list[str] | tuple[str, ...], *, value: str | None = None, **kwargs: Any) -> Select:
    return _register(Select(options, value=value, **kwargs))


def textarea(placeholder: str = "", *, value: str = "", **kwargs: Any) -> TextArea:
    return _register(TextArea(placeholder, value=value, **kwargs))


def column(**kwargs: Any) -> LinearLayout:
    return _register(LinearLayout("column", **kwargs))


def row(**kwargs: Any) -> LinearLayout:
    return _register(LinearLayout("row", **kwargs))


def grid(columns: int = 2, **kwargs: Any) -> Grid:
    return _register(Grid(columns=columns, **kwargs))


def container(**kwargs: Any) -> Container:
    return _register(Container(**kwargs))


def center(**kwargs: Any) -> Center:
    return _register(Center(**kwargs))


def card(**kwargs: Any) -> Container:
    if _current_app is None:
        raise RuntimeError("create an App before creating components")
    kwargs.setdefault("background", "theme_surface")
    kwargs.setdefault("border", "theme_border")
    kwargs.setdefault("padding", 16)
    kwargs.setdefault("radius", _current_app.theme.radius)
    return _register(Container(**kwargs))


def spacer(**kwargs: Any) -> Spacer:
    return _register(Spacer(**kwargs))


def theme(mode: str | Theme, **colors: object) -> Theme:
    if _current_app is None:
        raise RuntimeError("create an App before changing the theme")
    _current_app.set_theme(mode, **colors)
    return _current_app.theme


def notify(message: str, *, type: str = "info", duration: int = 3000):
    if _current_app is None:
        raise RuntimeError("create an App before showing notifications")
    return _current_app.notify(message, type=type, duration=duration)


def window(title: str, *, size: tuple[int, int] = (400, 300), **kwargs: Any) -> Window:
    if _current_app is None:
        raise RuntimeError("create an App before creating windows")
    return Window(_current_app, title, size=size, **kwargs)


__all__ = [
    "App", "Button", "Checkbox", "Component", "Container", "Grid", "Image",
    "Input", "LinearLayout", "Progress", "Select", "Separator", "Slider",
    "Spacer", "State", "Switch", "Text", "TextArea", "Theme", "Window",
    "__version__", "button", "card", "center", "checkbox", "column",
    "container", "grid", "image", "input", "label", "notify", "progress",
    "row", "select", "separator", "slider", "spacer", "switch", "text",
    "theme", "textarea", "window",
]

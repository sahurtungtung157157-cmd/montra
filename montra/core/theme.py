from __future__ import annotations

import sys
from dataclasses import dataclass, fields, replace
from typing import Mapping

Color = tuple[int, int, int] | tuple[int, int, int, int]


@dataclass(frozen=True)
class Theme:
    background: Color
    foreground: Color
    surface: Color
    accent: Color
    border: Color
    success: Color
    error: Color
    warning: Color
    font_family: str = "Segoe UI"
    font_size: int = 15
    radius: int = 9
    spacing: int = 10

    @classmethod
    def create(cls, mode: str = "light", overrides: Mapping[str, object] | None = None) -> Theme:
        if mode not in {"dark", "light", "system"}:
            raise ValueError("theme must be 'dark', 'light', or 'system'")
        if mode == "system":
            mode = _system_mode()
        if mode == "dark":
            values = dict(
                background=(24, 26, 32), foreground=(235, 237, 242),
                surface=(36, 39, 48), accent=(105, 154, 255),
                border=(69, 73, 84), success=(72, 190, 125),
                error=(238, 95, 95), warning=(235, 180, 77),
            )
        else:
            values = dict(
                background=(245, 246, 249), foreground=(32, 35, 42),
                surface=(255, 255, 255), accent=(55, 111, 220),
                border=(213, 216, 224), success=(35, 150, 91),
                error=(205, 62, 62), warning=(190, 130, 28),
            )
        if overrides:
            valid = {field.name for field in fields(cls)}
            unknown = set(overrides) - valid
            if unknown:
                raise ValueError(f"unknown theme setting(s): {', '.join(sorted(unknown))}")
            values.update(overrides)
        return cls(**values)

    def with_overrides(self, **overrides: object) -> Theme:
        valid = {field.name for field in fields(self)}
        unknown = set(overrides) - valid
        if unknown:
            raise ValueError(f"unknown theme setting(s): {', '.join(sorted(unknown))}")
        return replace(self, **overrides)


def _system_mode() -> str:
    if sys.platform == "win32":
        try:
            import winreg

            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize",
            )
            value, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
            return "light" if value else "dark"
        except OSError:
            return "light"
    return "light"

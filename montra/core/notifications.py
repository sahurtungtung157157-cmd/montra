from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pygame


@dataclass
class Notification:
    message: str
    type: str
    duration: int
    elapsed: int = 0

    @property
    def finished(self) -> bool:
        return self.duration >= 0 and self.elapsed >= self.duration

    def update(self, milliseconds: int) -> None:
        self.elapsed += milliseconds

    def draw(self, surface: pygame.Surface, app: Any, index: int) -> None:
        color = {
            "success": app.theme.success, "error": app.theme.error,
            "warning": app.theme.warning, "info": app.theme.accent,
        }[self.type]
        text = app.font().render(self.message, True, app.theme.foreground)
        rect = pygame.Rect(
            max(12, surface.get_width() - text.get_width() - 52),
            18 + index * 58,
            min(surface.get_width() - 24, text.get_width() + 40),
            44,
        )
        pygame.draw.rect(surface, app.theme.surface, rect, border_radius=app.theme.radius)
        pygame.draw.rect(surface, color, pygame.Rect(rect.x, rect.y, 4, rect.height), border_radius=2)
        surface.blit(text, (rect.x + 16, rect.centery - text.get_height() // 2))

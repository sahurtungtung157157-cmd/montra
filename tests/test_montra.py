import pygame
import pytest

import montra as ui
from montra.components.widgets import Button, Input, Slider
from montra.layouts.layout import LinearLayout


def test_app_initialization_and_component_registration():
    app = ui.App("Test", size=(420, 300), theme="dark")
    title = ui.text("Hello", size=24)
    name = ui.input("Name")

    assert app.title == "Test"
    assert app.size == (420, 300)
    assert app.theme.background != ui.Theme.create("light").background
    assert app.components == [title, name]


def test_nested_layout_registration_and_geometry():
    app = ui.App(size=(400, 300))
    with ui.column(gap=12, padding=10, align="start") as layout:
        title = ui.text("Title")
        field = ui.input("Name", width=200)
    app._layout.arrange(pygame.Rect(0, 0, *app.size), app)

    assert app.components == [layout]
    assert layout.children == [title, field]
    assert field.rect.width == 200
    assert field.rect.y >= title.rect.bottom + 12


def test_row_grid_and_spacer_layouts():
    app = ui.App(size=(400, 300))
    with ui.row(gap=5) as row:
        left = ui.button("Left", width=80)
        ui.spacer()
        right = ui.button("Right", width=80)
    row.arrange(pygame.Rect(0, 0, 400, 50), app)
    assert left.rect.x < right.rect.x
    assert left.rect.right < right.rect.x

    grid = ui.grid(columns=2, gap=10)
    # Registering outside a context puts the grid at the app root.
    a = ui.text("A")
    b = ui.text("B")
    grid.children.extend([a, b])
    grid.arrange(pygame.Rect(0, 0, 200, 100), app)
    assert b.rect.x > a.rect.x


def test_button_mouse_event_and_input_editing():
    app = ui.App(size=(300, 180))
    clicked = []
    changed = []
    button = Button("Click", on_click=lambda: clicked.append(True))
    field = Input("Name", on_change=changed.append)
    button.arrange(pygame.Rect(0, 0, 100, 40), app)
    field.arrange(pygame.Rect(0, 60, 200, 40), app)

    button.handle_event(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=(10, 10)), app)
    app.focus(field)
    field.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_a, unicode="a"), app)

    assert clicked == [True]
    assert field.value == "a"
    assert changed == ["a"]


def test_slider_clamps_and_emits_changes():
    app = ui.App(size=(300, 180))
    changes = []
    slider = Slider(min=0, max=10, value=5, on_change=changes.append)
    slider.arrange(pygame.Rect(0, 0, 120, 32), app)
    slider.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(112, 16)), app)

    assert slider.value > 9
    assert changes and changes[-1] == slider.value
    with pytest.raises(ValueError):
        Slider(min=10, max=0)


def test_theme_changes_state_and_validation():
    app = ui.App(theme="light")
    changed = ui.theme("dark", accent=(1, 2, 3))
    assert changed.accent == (1, 2, 3)
    assert changed.background != ui.Theme.create("light").background
    with pytest.raises(ValueError):
        ui.theme("neon")


def test_state_subscriptions_and_unsubscribe():
    state = ui.State(1)
    seen = []
    unsubscribe = state.subscribe(seen.append)
    state.value = 2
    state.value = 2
    unsubscribe()
    state.value = 3
    assert seen == [2]


def test_window_creation_and_component_tree():
    app = ui.App()
    window = ui.window("Settings", size=(400, 300))
    with window:
        label = ui.text("Settings")
    assert window in app.windows
    assert window.children == [label]
    assert window.size == (400, 300)


def test_container_and_card_layout_render():
    app = ui.App(size=(400, 280))
    with ui.card(width=320, padding=16, gap=8) as panel:
        ui.text("Card title", size=22)
        ui.button("Action")
    app._layout.arrange(pygame.Rect(0, 0, *app.size), app)
    surface = pygame.Surface(app.size)
    from montra.app import _draw_tree

    _draw_tree(app.components, surface, app)
    assert panel.rect.width == 320
    assert panel.children[1].rect.y > panel.children[0].rect.y


def test_all_builtin_widgets_draw_to_surface(tmp_path):
    app = ui.App(size=(500, 600))
    ui.text("Text")
    ui.label("Label")
    ui.button("Button")
    ui.input("Input")
    ui.textarea("Textarea")
    ui.checkbox("Checkbox")
    ui.switch("Switch", value=True)
    ui.slider(value=30)
    ui.progress(30)
    ui.separator()
    ui.select(["One", "Two"])
    image_path = tmp_path / "sample.png"
    pygame.image.save(pygame.Surface((12, 12)), image_path)
    ui.image(str(image_path), size=(24, 24))
    app._layout.arrange(pygame.Rect(0, 0, *app.size), app)
    surface = pygame.Surface(app.size)
    from montra.app import _draw_tree

    _draw_tree(app.components, surface, app)


def test_secondary_window_renders_routes_keyboard_and_closes():
    app = ui.App(size=(320, 220))
    closed = []
    window = ui.window("Secondary", size=(240, 160), on_close=lambda: closed.append(True))
    with window:
        field = ui.input("Name")
    window.show()
    app._surface = pygame.display.set_mode(app.size)
    app._draw()
    window._interaction.focused = field
    window._handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_x, unicode="x"))
    window.close()

    assert field.value == "x"
    assert closed == [True]
    assert window not in app.windows


def test_invalid_notification_type():
    app = ui.App()
    with pytest.raises(ValueError):
        app.notify("bad", type="unknown")


def test_app_run_stops_cleanly(monkeypatch):
    app = ui.App("Run once", size=(120, 90))
    monkeypatch.setattr(pygame.event, "get", lambda: [pygame.event.Event(pygame.QUIT)])
    app.run()
    assert not app.running

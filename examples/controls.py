import montra as ui

app = ui.App("Controles Montra", size=(560, 500), theme="dark")

with ui.column(gap=16, padding=24):
    ui.text("Preferências", size=26)
    ui.select(["Python", "Java", "C++"], on_change=lambda value: print("Linguagem:", value))
    ui.switch("Ativar notificações", value=True, on_change=print)
    ui.slider(min=0, max=100, value=50, on_change=print)
    ui.progress(50)
    ui.textarea("Notas", height=110)
    ui.button("Salvar", lambda: ui.notify("Preferências salvas", type="success"))

app.run()

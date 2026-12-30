import montra as ui

app = ui.App("Login", size=(480, 420), theme="light")

with ui.center():
    with ui.card(width=360, padding=24, gap=14):
        ui.text("Acesse sua conta", size=24)
        username = ui.input("Usuário")
        password = ui.input("Senha", password=True)
        ui.checkbox("Manter conectado")
        ui.button(
            "Entrar",
            lambda: ui.notify(f"Bem-vindo, {username.value}!", type="success")
            if username.value and password.value
            else ui.notify("Preencha usuário e senha", type="warning"),
        )

app.run()

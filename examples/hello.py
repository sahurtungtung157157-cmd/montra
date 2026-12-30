import montra as ui

app = ui.App("Olá, Montra", size=(500, 320), theme="dark")
ui.text("Olá, mundo!", size=28)
name = ui.input("Seu nome")
ui.button("Dizer olá", lambda: ui.notify(f"Olá, {name.value or 'mundo'}!", type="success"))
app.run()

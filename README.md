# Montra

Montra é uma biblioteca Python de GUI construída sobre Pygame/SDL. Ela oferece widgets, layouts declarativos, eventos e temas sem usar Tkinter. A interface é desenhada em uma superfície SDL e os eventos de mouse/teclado são roteados pelo próprio toolkit.

> **Estado:** versão inicial 0.1.0. O backend é funcional para aplicações desktop, mas a API e o conjunto de widgets ainda estão em evolução.

## Requisitos e instalação

- Python 3.10 ou superior
- Windows 10/11 recomendado; Pygame/SDL também pode funcionar em Linux e macOS

O pacote ainda **não foi publicado no PyPI**. Por enquanto, instale diretamente do GitHub:

```bash
python -m pip install git+https://github.com/sahurtungtung157157-cmd/montra.git
```

Para desenvolver/testar o checkout:

```bash
git clone https://github.com/sahurtungtung157157-cmd/montra.git
cd montra
python -m pip install -e ".[dev]"
pytest
```

## Primeiros passos

```python
import montra as ui

app = ui.App("Meu aplicativo", size=(500, 350), theme="dark")
ui.text("Olá, mundo!", size=28)
nome = ui.input("Digite seu nome")
ui.button("Enviar", lambda: print(f"Olá, {nome.value}!"))
app.run()
```

Os widgets criados após `App` são registrados automaticamente. O loop de eventos fica em `app.run()`; fechar a janela encerra o loop sem chamar `sys.exit()`.

## Componentes

- `text`, `label`, `button`
- `input` (inclui `password=True`), `textarea`, `select`
- `checkbox`, `switch`, `slider`, `progress`
- `image`, `separator`, `card`, `spacer`

Valores editáveis estão disponíveis em `.value`. Use `on_click` para cliques e `on_change` para alterações; `on_hover`, `on_enter`, `on_leave`, `on_focus`, `on_blur` e `on_resize` também estão disponíveis nos componentes. `on_change` recebe o novo valor; `on_click` é chamado sem argumentos.

```python
ui.button("Salvar", on_click=lambda: ui.notify("Salvo!", type="success"))
ui.input("E-mail", on_change=lambda value: print(value), width=320)
ui.slider(min=0, max=10, value=3, on_change=print)
```

## Layouts

Use contextos para registrar filhos no layout. `column` e `row` aceitam `gap`, `padding`, `align` (`stretch`, `start`, `center`, `end`) e dimensões. `grid` também recebe `columns`; `container`, `center` e `card` agrupam filhos.

```python
with ui.column(gap=15, padding=20):
    ui.text("Login", size=28)
    ui.input("Usuário")
    ui.input("Senha", password=True)
    ui.button("Entrar")

with ui.row(gap=8):
    ui.button("Cancelar", width=120)
    ui.button("Salvar", width=120)
```

Componentes adicionados diretamente ao app ocupam uma coluna vertical com espaçamento e padding padrão. `spacer()` expande o espaço disponível em uma linha/coluna.

## Temas e estilo

Os temas integrados são `"light"`, `"dark"` e `"system"` (`system` consulta a preferência de aplicativos do Windows e usa claro como fallback). Troque o tema em tempo de execução com `ui.theme("dark")` ou `app.set_theme(...)`. Cores podem ser substituídas por campos de tema, por exemplo `ui.theme("dark", accent=(120, 90, 240))`. Widgets aceitam `width`, `height`, `margin` e propriedades visuais pertinentes como `color`, `text_color`, `hover_color` e `radius`. `text` e `label` também aceitam `align="left"`, `"center"` ou `"right"` para alinhar o texto dentro dos limites do componente.

## Notificações e janelas adicionais

```python
ui.notify("Operação concluída!", type="success")
ui.notify("Falha ao salvar", type="error", duration=5000)

janela = ui.window("Configurações", size=(400, 300), resizable=True)
with janela:
    ui.text("Preferências")
janela.show()
```

Tipos de notificação: `success`, `error`, `warning`, `info`. Janelas secundárias usam `pygame._sdl2` (incluído no Pygame) e oferecem `show`, `close`, `maximize`, `minimize` e `set_fullscreen`. A transparência utiliza a opacidade suportada pelo SDL/driver; transparência por pixel não é garantida em todos os sistemas.

Para abrir a janela principal em tela cheia, use `fullscreen=True`. Defina o fundo como preto para cobrir a tela e a barra de tarefas:

```python
app = ui.App(
    "Tela preta",
    theme="dark",
    colors={"background": (0, 0, 0)},
    fullscreen=True,
)
app.run()  # Alt+F4 fecha a janela
```

Também é possível alternar o modo durante a execução com `app.set_fullscreen(True)` e voltar ao tamanho anterior com `app.set_fullscreen(False)`.

## Limitações conhecidas

- Ainda não há acessibilidade nativa completa, suporte a IME, atalhos de teclado configuráveis ou editor avançado de texto.
- `textarea` oferece edição básica; não tem seleção/cursor avançado.
- `select` usa uma lista simples e não implementa navegação completa por teclado.
- O suporte ao tema do sistema é consultado no Windows; outras plataformas usam o fallback claro.
- Renderização vetorial, composição/antialiasing avançados e integração nativa com controles do sistema não fazem parte desta versão.
- Para janelas extras, é necessário que a distribuição do Pygame disponibilize o módulo SDL2.

## Exemplos

Execute os arquivos independentes em `examples/` a partir do checkout.

## Licença

MIT. Consulte [LICENSE](LICENSE).

# Fuja do Chefe

Você trabalha no Edifício Cochilo e só quer dormir. Ache lugares para tirar uma soneca, ajude os colegas, zoe o chefe usando o computador dos outros e **não seja pego**.

![Fim de tarde](imagens/sol_jardim.png)

| Tempestade | Névoa | Corre! |
|---|---|---|
| ![Tempestade](imagens/chuva_jardim.png) | ![Névoa](imagens/nevoa_jardim.png) | ![Perseguição](imagens/perseguicao.png) |

## Versões

| Pasta | O que é | Feita com |
|---|---|---|
| [v3-godot](v3-godot) | **Versão atual.** 3D retrô com personagens em pixel art, 3 climas, 6 missões e 7 computadores para zoar o chefe | Godot 4.8, GDScript |
| [v2-3d-panda3d](v2-3d-panda3d) | Primeiro 3D: duas torres de 7 andares, jardim e rotatória com chafariz | Python, Panda3D |
| [v1-2d-pygame](v1-2d-pygame) | A ideia original, em 2D | Python, pygame-ce |

Cada versão também tem uma tag no Git: `v1.0`, `v2.0` e `v3.0`.

## Como jogar (Windows)

**Versão 3:** baixe a [Godot 4.8](https://godotengine.org/download) e extraia em `%USERPROFILE%\Godot\4.8`. Depois abra `v3-godot\jogar.bat`. Se preferir outra pasta, crie a variável de ambiente `GODOT` com o caminho do `.exe`. Em outros sistemas, importe `v3-godot/project.godot` na Godot.

**Versões 1 e 2:** instale o [Python](https://www.python.org/downloads/), rode `preparar_python.bat` uma vez e abra o `jogar.bat` da versão que quiser.

## Controles da versão 3

| Tecla | Ação |
|---|---|
| `WASD` e mouse | andar e olhar |
| `SHIFT` | correr |
| `ESPAÇO` (segurar) | dormir |
| `E` | conversar, usar computador ou elevador |
| `TAB` | missões |
| `V` | trocar a câmera |
| `ESC` | pausar |

## Para quem for mexer no código

Dentro de `v3-godot`:

- `scripts/textos.gd`: frases, missões e zoeiras. É o lugar mais fácil para começar.
- `scripts/clima.gd`: luz, neblina e regras de cada clima.
- `scripts/decoracao.gd`: os móveis de cada andar.
- `arte/` e `sons/`: imagens e sons, que podem ser editados à mão.
- `testes/`: testes automáticos. Exemplo: `Godot_console.exe --headless --path . -s testes/caminhos.gd`

## Créditos

Fonte [VT323](https://fonts.google.com/specimen/VT323), de Peter Hull, sob a [SIL Open Font License](v3-godot/arte/OFL.txt).

## Licença

O jogo usa a [licença MIT](LICENSE): pode usar, modificar e distribuir, desde que mantenha o aviso de autoria. A fonte VT323 é a exceção e segue a licença dela, citada acima.

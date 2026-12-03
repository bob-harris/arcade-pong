# Arcade Pong — explicación técnica

![Captura del juego](screenshot.jpg)

**Repositorio:** https://github.com/bob-harris/arcade-pong  
**Autor:** franciscovega  
**Lenguaje:** Python 3.10+  
**Dependencias de ejecución:** ninguna (solo biblioteca estándar)  
**Pruebas:** pytest + GitHub Actions

---

## 1. Qué hace el programa

Es una reproducción del clásico **Pong** para uno o dos jugadores:

- Dos paletas, una a cada lado.
- Una pelota que rebota en las paredes superior e inferior.
- Detección de colisiones entre la pelota y las paletas.
- Marcador y victoria al llegar a **7 puntos**.
- Rebote con efecto: según dónde golpee la pelota en la paleta, sale más
  horizontal o más diagonal.
- Modo de dos jugadores y modo CPU para la paleta derecha.
- Pausa, reinicio y récord del rally más largo guardado en disco.

El objetivo del enunciado era usar `turtle` para crear los componentes y
detectar las colisiones, y definir teclas para controlar ambas paletas.

---

## 2. Cómo ejecutarlo

```bash
python3 pong.py
```

No hace falta instalar nada para jugar. `turtle` viene con Python y utiliza
`tkinter` internamente. En macOS y Windows, Tkinter se instala con Python. En
Linux puede hacer falta el paquete del sistema `python3-tk`.

Para ejecutar las pruebas:

```bash
pip install -r requirements.txt
pytest -q
```

---

## 3. Controles

| Tecla | Acción |
| --- | --- |
| `W` / `S` | Mover la paleta izquierda arriba / abajo |
| `↑` / `↓` | Mover la paleta derecha arriba / abajo |
| `Espacio` | Pausar o continuar |
| `R` | Reiniciar la partida |
| `C` | Alternar entre dos jugadores y CPU |

---

## 4. Estructura del proyecto

```text
arcade_pong/
├── game_logic.py       # reglas puras: paletas, pelota, colisiones, marcador
├── ai.py               # oponente controlado por la máquina
├── pong.py             # ventana turtle, dibujo, teclado y bucle del juego
├── storage.py          # récord en JSON con escritura atómica
├── test_game_logic.py  # pruebas de la lógica y del almacenamiento
├── test_ai.py          # pruebas de la CPU
├── pyproject.toml
├── requirements.txt
├── EXPLICACION.md
└── .github/workflows/tests.yml
```

La decisión más importante es que **`game_logic.py` no importa `turtle`**. Esto
permite probar las reglas en una terminal y en GitHub Actions, donde no hay
pantalla.

---

## 5. Herramientas de Python utilizadas

### `turtle`

Es la librería principal del enunciado. Se usa para:

- Crear la ventana con `turtle.Screen()`.
- Dibujar las paletas y la pelota con `turtle.Turtle()`.
- Cambiar forma, color y tamaño con `shape()`, `color()` y `shapesize()`.
- Mover objetos con `goto(x, y)`.
- Dibujar la cancha y la línea central con `pendown()`, `penup()`, `pensize()`
  y `goto()`.
- Escribir el marcador y los mensajes con `write()` y borrarlos con `clear()`.
- Escuchar el teclado con `listen()`, `onkeypress()` y `onkey()`.
- Programar el siguiente fotograma con `ontimer()`.
- Desactivar el refresco automático con `tracer(0)` y actualizar a mano con
  `update()` para que el movimiento sea fluido.

Ejemplo real del proyecto:

```python
self.screen = turtle.Screen()
self.screen.title("Arcade Pong")
self.screen.setup(WIDTH, HEIGHT)
self.screen.bgcolor("black")
self.screen.tracer(0)
```

### `tkinter`

No se importa directamente, pero `turtle` está construido sobre `tkinter`. Por
eso el programa obtiene ventana, eventos de teclado y bucle de eventos sin
instalar dependencias externas. Es la razón por la que el proyecto no necesita
`pygame` ni ninguna API de terceros.

### `dataclasses`

Se usa `@dataclass` para modelar los objetos del juego de forma clara:

```python
@dataclass
class Paddle:
    x: float
    y: float = 0.0
```

`Paddle`, `Ball` y `GameState` son dataclasses. También se usa
`field(default_factory=...)` para crear valores por defecto que no se compartan
entre instancias:

```python
left: Paddle = field(default_factory=lambda: Paddle(LEFT_X))
right: Paddle = field(default_factory=lambda: Paddle(RIGHT_X))
```

Esto evita el error clásico de usar un objeto mutable como valor por defecto.

### Programación orientada a objetos

El proyecto usa clases, métodos, propiedades y encapsulación:

- `Paddle`: coordenadas, bordes (`left`, `right`, `top`, `bottom`) y movimiento.
- `Ball`: posición y velocidad.
- `GameState`: estado completo de la partida, marcador, rally y ganador.
- `PongGame`: ventana, dibujo, teclado y bucle principal.

Las propiedades calculan los bordes de la paleta sin duplicar datos:

```python
@property
def left(self) -> float:
    return self.x - PADDLE_WIDTH / 2
```

### Anotaciones de tipos y `from __future__ import annotations`

Se usan tipos en parámetros y valores de retorno:

```python
def clamp(value: float, minimum: float, maximum: float) -> float:
    ...

def point_scored(ball: Ball) -> Optional[str]:
    ...
```

`from __future__ import annotations` permite usar anotaciones modernas y evita
problemas de evaluación en versiones antiguas de Python.

### `typing.Optional`

Se usa para indicar que una función puede devolver `None`:

```python
def point_scored(ball: Ball) -> Optional[str]:
```

Así el código expresa que el resultado es `"left"`, `"right"` o `None` (la
pelota sigue en juego).

### `pathlib.Path`

Se usa para localizar y manipular el archivo del récord de forma independiente
del sistema operativo:

```python
BEST_FILE = Path(__file__).resolve().with_name("best_score.json")
```

También se usan `read_text()`, `write_text()` y `with_name()`.

### `json`

Se usa para guardar y leer el récord:

```python
data = json.loads(path.read_text(encoding="utf-8"))
...
json.dumps({"best_rally": value}, indent=2)
```

Antes de aceptar el valor se comprueba que sea un entero no negativo y que no
sea un booleano, porque en Python `True` también es un `int`.

### `os.replace`

Se usa para guardar el récord de forma atómica:

```python
temporary = path.with_name(path.name + ".tmp")
temporary.write_text(json.dumps({"best_rally": value}, indent=2) + "\n",
                     encoding="utf-8")
os.replace(temporary, path)
```

Primero se escribe un archivo temporal y después se renombra. Si el programa se
interrumpe a mitad de la escritura, el archivo original no queda corrupto.

### Manejo de errores

El programa controla errores de archivo y de formato:

```python
try:
    data = json.loads(path.read_text(encoding="utf-8"))
except (OSError, UnicodeDecodeError, json.JSONDecodeError):
    return 0
```

También se lanzan `ValueError` cuando se pasa un lado o una dirección no
válidos, lo que facilita detectar errores en las pruebas.

### `set`, `lambda` y funciones de orden superior

Las teclas pulsadas se guardan en un `set` para saber qué teclas están
mantenidas:

```python
self.pressed: set[str] = set()
```

El registro de teclas usa `lambda` con un argumento por defecto para capturar
correctamente cada tecla:

```python
self.screen.onkeypress(lambda key=key: self._press(key), key)
```

### f-strings

Se usan para construir el marcador y los mensajes de estado:

```python
return f"{self.left_score} - {self.right_score}"
```

### `if __name__ == "__main__":`

Permite que el archivo se pueda importar en las pruebas sin abrir la ventana:

```python
if __name__ == "__main__":
    main()
```

---

## 6. Cómo funciona la lógica

### Coordenadas y colisiones

La cancha usa coordenadas centradas en `(0, 0)`, como `turtle`. La detección de
colisiones compara el rectángulo de la pelota con el rectángulo de la paleta:

```python
def collides_with_paddle(ball: Ball, paddle: Paddle) -> bool:
    return (ball.x - BALL_RADIUS <= paddle.right
            and ball.x + BALL_RADIUS >= paddle.left
            and ball.y - BALL_RADIUS <= paddle.top
            and ball.y + BALL_RADIUS >= paddle.bottom)
```

Es una comprobación **AABB** (*axis-aligned bounding box*): si los intervalos
horizontales y verticales se solapan, hay colisión. Es más predecible que
comparar colores de píxeles y no necesita ninguna API externa.

### Rebote con efecto

Al golpear una paleta se invierte la velocidad horizontal y se calcula la
velocidad vertical según el punto de impacto:

```python
offset = (ball.y - paddle.y) / (PADDLE_HEIGHT / 2)
ball.dy = clamp(offset * BALL_SPEED, -BALL_SPEED, BALL_SPEED)
```

- Si la pelota golpea el centro, `offset` es cercano a `0` y sale casi recta.
- Si golpea cerca de un borde, `offset` se acerca a `1` o `-1` y sale en
  diagonal.
- `clamp()` limita el valor para que la pelota no se vuelva incontrolable.

### Bucle del juego

No se usa un `while True`, porque bloquearía el bucle de eventos de Tkinter y
los controles dejarían de responder. En su lugar se programa el siguiente
fotograma:

```python
def _loop(self) -> None:
    ...
    self.screen.ontimer(self._loop, FRAME_MS)
```

`FRAME_MS = 16` produce aproximadamente 60 fotogramas por segundo.

### CPU

La CPU no es perfecta a propósito. Solo empieza a seguir la pelota cuando entra
en su mitad y se mueve hacia ella; mientras la pelota se aleja, vuelve al
centro. Además tiene una zona muerta para no vibrar y se mueve más despacio que
una paleta humana:

```python
tracking = ball.dx > 0 and ball.x >= AI_TRACK_X
target = ball.y if tracking else 0.0
difference = target - paddle.y
if abs(difference) <= dead_zone:
    return 0
return 1 if difference > 0 else -1
```

Con `AI_STEP = 5` frente a `PADDLE_STEP = 20`, la CPU es competitiva pero se
puede ganar con ángulos.

### Persistencia

El récord del rally más largo se guarda en `best_score.json`, al lado del
programa. El archivo está ignorado por Git para no subir datos locales. Si el
archivo no existe o está dañado, el programa vuelve a `0` sin romperse.

---

## 7. Pruebas

El proyecto tiene **44 pruebas** con `pytest`:

- `test_game_logic.py`: límites de las paletas, colisiones, rebote con efecto,
  paredes, puntuación, victoria, reinicio y almacenamiento.
- `test_ai.py`: dirección de la CPU, zona muerta, seguimiento, vuelta al centro
  y velocidad menor que la de un jugador.

Se usan recursos de pytest como:

- `tmp_path` para probar archivos sin tocar los datos reales.
- `pytest.raises` para comprobar errores esperados.
- `pytest.mark.parametrize` para probar varios casos con el mismo test.

Ejemplo:

```python
def test_saving_an_invalid_record_raises(tmp_path, value):
    with pytest.raises(ValueError):
        save_best_rally(value, tmp_path / "best.json")
```

La integración continua está en `.github/workflows/tests.yml` y ejecuta las
pruebas en **Python 3.10, 3.11 y 3.12** en cada `push` y `pull request`.

---

## 8. Qué demuestra el proyecto

- Uso de la **biblioteca estándar** de Python, sin dependencias de ejecución.
- Conocimiento de `turtle` y de su base `tkinter`.
- Programación orientada a objetos con `dataclasses`.
- Separación de responsabilidades: lógica, interfaz, CPU y persistencia.
- Detección de colisiones mediante geometría, no mediante píxeles.
- Bucle de juego basado en eventos (`ontimer`), no en un `while` bloqueante.
- Manejo de errores y validación de datos.
- Persistencia en JSON con escritura atómica.
- Pruebas automatizadas y CI con GitHub Actions.
- Documentación, licencia MIT y control de versiones con Git.

---

## 9. Posibles mejoras

- Niveles de dificultad para la CPU.
- Efectos de sonido y menú de inicio.
- Power-ups o modo de dos pelotas.
- Clasificación online (esto sí necesitaría un backend y una API externa).
- Versión web con `pygame-web` o JavaScript, si se quisiera ampliar el
  portfolio.

---

## 10. Resumen para el profesor

El programa cumple el enunciado: reproduce Pong con `turtle`, dibuja los
componentes, detecta las colisiones de la pelota con las paletas y define teclas
para los dos jugadores. Además, se ha organizado en módulos, se ha probado con
`pytest` y se ha automatizado con GitHub Actions. No usa APIs externas: todo
funciona en local con la biblioteca estándar de Python.

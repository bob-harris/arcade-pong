# Guion de exposición — Arcade Pong

**Duración:** 2 minutos  
**Repositorio:** https://github.com/bob-harris/arcade-pong  
**Documentación completa:** [EXPLICACION.md](EXPLICACION.md)

---

## 0:00 – 0:15 · Presentación

> “He hecho una versión del clásico Pong en Python. El enunciado pedía usar
> `turtle` para dibujar los componentes, detectar las colisiones de la pelota
> con las paletas y definir los controles de los dos jugadores. Además he
> añadido un modo CPU, récord de rally, pruebas automáticas y CI.”

---

## 0:15 – 0:35 · Demostración rápida

Enseñar el juego funcionando:

1. Abrir la ventana con `python3 pong.py`.
2. Mover la paleta izquierda con `W` y `S`.
3. Mover la paleta derecha con `↑` y `↓`.
4. Pulsar `C` para enseñar el modo CPU.
5. Pulsar `Espacio` para pausar y `R` para reiniciar.
6. Señalar el marcador y el récord de rally en pantalla.

> “Gana el primero que llega a 7 puntos. El rebote cambia según dónde golpea la
> pelota: en el centro sale recta y en los bordes sale en diagonal.”

---

## 0:35 – 1:05 · Cómo funciona

> “La parte importante es que la lógica está separada de la interfaz.
> `game_logic.py` no importa `turtle`: contiene las clases `Paddle`, `Ball` y
> `GameState`, y las funciones de colisión, rebote y puntuación. Así puedo
> probar las reglas sin abrir una ventana.”

> “La colisión se detecta comparando los rectángulos de la pelota y la paleta:
> si se solapan en horizontal y en vertical, hay choque. Es una comprobación
> AABB, más predecible que mirar píxeles.”

> “El bucle del juego no usa un `while True`, porque bloquearía el bucle de
> eventos de Tkinter. Uso `screen.ontimer()` para programar el siguiente
> fotograma y que el teclado siga respondiendo.”

---

## 1:05 – 1:35 · Herramientas de Python

> “Todo está hecho con la biblioteca estándar, sin dependencias externas de
> ejecución:”

- **`turtle`**: ventana, paletas, pelota, cancha, marcador y eventos de teclado.
- **`tkinter`**: es la base de `turtle`; aporta la ventana y el bucle de eventos.
- **`dataclasses`**: `Paddle`, `Ball` y `GameState` con `field(default_factory=...)`.
- **Programación orientada a objetos**: clases, métodos, propiedades y tipos.
- **`pathlib` + `json` + `os.replace`**: récord en JSON con escritura atómica.
- **`pytest`**: 44 pruebas de lógica, colisiones, CPU y almacenamiento.
- **GitHub Actions**: CI en Python 3.10, 3.11 y 3.12.

> “La CPU es sencilla a propósito: empieza a reaccionar cuando la pelota entra
> en su mitad, vuelve al centro cuando se aleja y se mueve más despacio que una
> paleta humana. Es competitiva, pero se puede ganar con ángulos.”

---

## 1:35 – 1:50 · Pruebas y CI

> “Las pruebas se ejecutan sin pantalla porque la lógica no depende de
> `turtle`. `pytest -q` da 44 pruebas en verde, y GitHub Actions las ejecuta en
> cada push y pull request en tres versiones de Python.”

Enseñar en pantalla:

```bash
pytest -q
```

Y el workflow en verde en GitHub Actions.

---

## 1:50 – 2:00 · Cierre

> “El proyecto demuestra uso de la biblioteca estándar, programación orientada
> a objetos, separación de responsabilidades, detección de colisiones, pruebas
> automatizadas y CI. El README está en inglés para el portfolio y
> `EXPLICACION.md` contiene la explicación técnica completa en español.”

> “¿Quieres que te enseñe alguna parte del código o el workflow de pruebas?”

---

## Checklist antes de exponer

- [ ] Tener abierta la ventana del juego.
- [ ] Tener abierto el repositorio en GitHub.
- [ ] Tener a mano `pytest -q`.
- [ ] Tener abierto `EXPLICACION.md`.
- [ ] Probar `W`, `S`, `↑`, `↓`, `C`, `Espacio` y `R` antes de empezar.

---

## Posibles preguntas y respuestas

### ¿Por qué no usaste `pygame`?

Porque el enunciado pedía `turtle` y con `turtle` ya tengo ventana, dibujo,
teclado y temporizador. Además, al no añadir dependencias externas, el proyecto
es más fácil de ejecutar y de corregir.

### ¿Cómo detectas las colisiones?

Comparando el rectángulo de la pelota con el de la paleta. Si se solapan en el
eje X y en el eje Y, hay colisión. No hace falta una librería de física.

### ¿Por qué separaste la lógica de la interfaz?

Para poder probar las reglas con `pytest` sin abrir una ventana y para que el
código sea más fácil de mantener. `game_logic.py` no sabe nada de `turtle`.

### ¿Cómo guardas el récord?

En `best_score.json`, con `json` y `pathlib`. Escribo primero un archivo
temporal y luego uso `os.replace` para que el guardado sea atómico.

### ¿La CPU hace trampas?

No. Solo reacciona cuando la pelota entra en su mitad, tiene una zona muerta y
se mueve más despacio que una paleta humana. Se puede ganar con ángulos.

### ¿Qué mejorarías?

Niveles de dificultad, sonido, menú de inicio, power-ups o una clasificación
online. La clasificación online sí necesitaría un backend y una API externa.

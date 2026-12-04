# Aprendizaje por Reforzamiento · UNI

## Trabajo parcial del grupo 3

El [notebook](trabajo-parcial/entregable/laberinto_rl.ipynb) compara Q-learning y SARSA en el [Pac-Man original](trabajo-parcial/entregable/pacman/index.html). Ambos observan el tablero y el marcador, inician la partida con **N** y pulsan las mismas flechas que un jugador. Los resultados y las capturas de la demostración se pueden leer directamente en el notebook.

### Ver al agente jugar en tu computadora

1. Abre la carpeta **`trabajo-parcial/entregable`** en Jupyter o en VS Code con la extensión Jupyter. Abre `laberinto_rl.ipynb` y selecciona un kernel de **Python 3.12**. Para la demostración visible necesitas Google Chrome instalado.
2. Ejecuta las celdas de **instalación, percepción, teclado y algoritmos** (hasta la prueba que imprime que se verificaron ambas actualizaciones). La primera celda de código instala Matplotlib, Playwright y el Chromium que se usa para entrenar.
3. Salta a **«7. Demostración de una política congelada»** y ejecuta sus dos celdas. La primera carga la tabla aprendida que viene en el notebook. La segunda abre Chrome, inicia una partida y juega sin intervención. Deja la ventana en primer plano y no pulses teclas. Al terminar se muestran los giros, el marcador y los fotogramas.

La ruta es siempre `pacman/index.html` desde `entregable`. Si el navegador permanece en **Loading**, comprueba la conexión a los dos servicios de los que el juego obtiene sus bibliotecas y audios, `cdnjs.cloudflare.com` y `raw.githubusercontent.com`. El juego activa el teclado después de cargar los audios.

**Qué deberías ver.** En la demostración guardada la política hizo tres giros observados y logró 120 puntos antes de perder sus tres vidas. En una partida nueva las teclas y el puntaje pueden cambiar porque el original decide los giros de los fantasmas de forma aleatoria.

### Repetir los experimentos

Reinicia el kernel y ejecuta **todas las celdas en orden**. El piloto verifica que el agente percibe el marcador. El estudio entrena 40 tablas sobre el juego original y evalúa en 80 partidas nuevas, más 10 partidas de referencia aleatoria. Cada entrenamiento dispone de 160 decisiones y cada partida de evaluación, de hasta 100. Una partida todavía activa al llegar al límite se registra como corte. La demostración es una partida adicional con un máximo de 1 200 decisiones.

El entrenamiento usa el reloj del juego y ocho partidas independientes en paralelo. Espera varios minutos y mantén el equipo activo. Al acabar deben aparecer los resultados de las ocho combinaciones, la curva de entrenamiento y la demostración. Las semillas fijan la exploración y los desempates del agente. Los fantasmas tienen aleatoriedad propia y el puntaje varía entre ejecuciones.

En la corrida incluida en el notebook, con ε final de 0,05 y la recompensa del marcador, **SARSA promedió 436 puntos**, **Q-learning 363** y **la referencia aleatoria 198**. Estas medias resumen diez partidas por política con un máximo de 100 decisiones cada una. El nivel máximo observado fue 1.

### Ejecutar en Google Colab

1. Sube el notebook a [Google Colab](https://colab.research.google.com/). En el panel **Archivos** crea `pacman` dentro de `/content` y sube allí **el mismo `index.html`** del proyecto.
2. Ejecuta las mismas celdas. En Colab el navegador corre sin ventana y los fotogramas de la partida aparecen dentro del notebook. Si Chromium informa que faltan bibliotecas de Linux, ejecuta `!python -m playwright install --with-deps chromium` en una celda antes de reintentar.
3. La verificación de esta entrega se hizo en Windows. Colab no se probó directamente.

[Enunciado y rúbrica](trabajo-parcial/enunciado/enunciado.md) · [Plan de cumplimiento](trabajo-parcial/plan-cumplimiento.md)

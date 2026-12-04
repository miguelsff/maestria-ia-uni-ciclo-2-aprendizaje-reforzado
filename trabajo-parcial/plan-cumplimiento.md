# Plan de cumplimiento del trabajo parcial de Pac-Man

**Objetivo de aceptación.** Abrir el [juego original](entregable/pacman/index.html) en un navegador visible y dejar que una política entrenada inicie una partida con **N**, observe la pantalla, elija las flechas, gire en un cruce y obtenga puntos sin intervención humana. Debe seguir jugando al perder una vida o pasar de nivel. El juego conserva su velocidad, sus reglas y su aleatoriedad. La evaluación académica se rige por el [enunciado](enunciado/enunciado.md).

**Ejecución.** El [notebook](entregable/laberinto_rl.ipynb) ya juega en el original y el [README](../README.md) explica cómo mostrar la política guardada y repetir el estudio. Se retiraron el motor del sector 6 × 4, la búsqueda de rutas, el mapa de respaldo, las estadísticas antiguas y el visor de trazas. La entrega usa una sola ruta y contiene el informe experimental dentro del notebook.

**Verificación local.** Se completaron dos algoritmos, cuatro configuraciones por algoritmo y cinco réplicas. Cada estudio compara 40 entrenamientos, 80 evaluaciones y diez partidas de referencia aleatoria. En la ejecución guardada se obtuvieron medias de 363 puntos con Q-learning, 436 con SARSA y 198 con la referencia. Su demostración con ventana obtuvo 120 puntos y tres giros observados antes de perder las tres vidas. En una ejecución independiente se verificó otra partida completa de 160 puntos. Se verificaron reapariciones y fin real. La progresión al segundo nivel queda como limitación empírica. Colab está documentado y no se probó directamente.

Las secciones siguientes conservan el diseño acordado y sus criterios de aceptación.

## 1. Fijar qué juego debe aprender el agente

| Elemento | Comportamiento del original que debe conservarse |
| --- | --- |
| Tablero | Mapa completo de 22 filas × 19 columnas, paredes, cruces y túnel. Hay 178 puntos y 4 pastillas por nivel. |
| Personajes | Pac-Man empieza en la fila 12, columna 9, mirando a la izquierda. Los cuatro fantasmas empiezan superpuestos en la fila 8, columna 9. El juego controla sus movimientos, colisiones y estados de vulnerabilidad. Coordenadas desde cero. |
| Vidas y niveles | Tres vidas iniciales y una adicional al alcanzar 10 000 puntos. Perder una vida conserva el puntaje y la comida restante. Recoger los 182 consumibles inicia el siguiente nivel. La partida termina al agotar las vidas. |
| Controles y ritmo | **N** inicia la partida. Las flechas solicitan una dirección. Pac-Man sigue avanzando entre pulsaciones y un giro puede quedar pendiente hasta el cruce. El motor está configurado a 30 FPS. |
| Puntaje | Un punto aporta 10 y una pastilla 50. El propio juego calcula la puntuación por fantasmas comidos. Leer el marcador visible permite medir lo que consiguió el jugador. |

El archivo entregado tiene SHA-256 `12F4A1F1B67F4DA28267EBF710068FF95E38021E2DC2B95C4A0FCA964EAA19E8`. Usar esta referencia al verificar la entrega. No añadirle controles, exportaciones de estado ni un reproductor.

## 2. Simplificar el notebook antes de añadir algoritmos

La carpeta de ejecución será **`trabajo-parcial/entregable/`**. En Colab se colocará el original en la misma ubicación relativa al directorio de trabajo. El único valor de la ruta será el siguiente.

```python
ruta_juego = Path("pacman/index.html")
```

| Retirar del notebook | Qué queda |
| --- | --- |
| `CANDIDATOS_JUEGO`, la búsqueda con `next(...)` y las ramas según dónde se abrió el notebook | Una ruta relativa fija. Si falta el archivo, indicar dónde ponerlo y detener la ejecución. |
| `leer_sector`, `SECTOR_INCLUIDO`, la grilla duplicada, `Laberinto`, los tres objetivos y la persecución configurable | El navegador ejecuta el único motor del juego. Python observa, decide y aprende. |
| Pruebas exclusivas del sector, su piloto, exportación de `trazas_demo.json`, dibujos de partidas reconstruidas y salidas históricas | Pruebas de las reglas de actualización, del control por teclado y de lectura de pantalla. Gráficos solo para los experimentos de la rúbrica. |

### Revisión completa del código

Hacer dos pasadas. La primera recorre de arriba abajo **todas las celdas del notebook y cualquier código auxiliar propio del entregable** antes de la migración. La segunda repite esa revisión sobre la versión terminada, incluidos el control del navegador, la percepción, el entrenamiento, las pruebas, las gráficas y la demostración. El HTML original se inspecciona en modo de solo lectura.

1. **Identificar la función de cada bloque.** Para cada importación, dependencia, constante, función, clase y celda ejecutable, localizar dónde se usa y qué aporta al juego, al experimento, a una prueba o a un punto del enunciado. Decidir si se conserva, se simplifica o se elimina. Distinguir una función sin consumidor de una celda final cuya salida sí usa el lector.
2. **Buscar código que ya perdió su propósito.** Revisar ramas imposibles, rutas o entornos de respaldo, parámetros que nunca cambian, métricas que nadie interpreta, copias de estado, archivos intermedios y gráficos duplicados. Eliminar también las llamadas, pruebas y explicaciones que solo pertenecían al bloque retirado. Revisar el piloto antiguo y sus extrapolaciones del minilaberinto. El piloto del navegador sí debe responder cuánto cuesta entrenar en el original.
3. **Reducir complejidad donde haya una alternativa más corta.** Evitar envoltorios que solo reenvían una llamada, verificaciones repetidas, clases con una única operación y opciones de configuración sin uso. Mantener una sola ruta y una sola celda sencilla de instalación. Compartir entre Q-learning y SARSA lo que realmente coincida sin ocultar la diferencia entre sus actualizaciones. Conservar las comprobaciones que detectan un fallo observable, como una lectura errónea del marcador o el uso de una acción distinta en SARSA.
4. **Comprobar el resultado de la limpieza.** Buscar referencias a los elementos retirados y ejecutar todas las celdas desde un kernel limpio. Verificar que el agente todavía juega en vivo, que las pruebas de actualización pasan y que las tablas de los tres experimentos se regeneran. Comprobar que cada dependencia instalada se utiliza y que toda métrica publicada responde a una pregunta de la evaluación.

**Criterio de cierre.** Cada bloque restante tiene un uso identificable. Mantener código más complejo únicamente cuando exista una necesidad demostrada y explicarla brevemente junto al bloque o en el informe. La revisión no requiere crear herramientas de auditoría, archivos de seguimiento ni capas adicionales.

## 3. Construir primero una partida real, luego entrenar

1. **Probar el arranque y los controles.** Desde el notebook, abrir el archivo original en Chromium mediante Playwright y esperar a que el juego muestre «Press N to Start». El HTML carga bibliotecas y audios remotos antes de activar el teclado. Documentar este requisito también en Colab. Hacer una prueba corta con N y flechas para verificar arranque, giro y cambio del marcador. Sirve para validar el control del navegador.
2. **Definir lo que el agente puede observar.** Leer imágenes del tablero y de la franja de puntaje, vidas y nivel. Empezar con unas pocas características visibles para la tabla Q, como salidas en el cruce, dirección hacia comida, peligro cercano y vulnerabilidad visible. Usar fotogramas consecutivos para estimar movimiento y admitir ambigüedad si dos fantasmas se superponen. Contrastar estas lecturas con fotogramas anotados a mano. Explicar que el motor tiene un estado completo, mientras que la política recibe una observación parcial. La política no consulta objetos internos, posiciones ocultas ni decisiones futuras del motor.
3. **Definir acción, recompensa y episodio.** A una cadencia fija, común a ambos métodos y comprobada en el piloto, elegir una de las cuatro flechas. Dejar correr el juego entre decisiones. La recompensa base será el incremento del puntaje visible. Una vida perdida no termina el episodio si quedan vidas. Subir de nivel tampoco lo termina. Distinguir el fin real por cero vidas de un corte externo por tiempo o decisiones. Reservar N para iniciar partidas y excluir la pausa de las acciones del agente.
4. **Implementar Q-learning y SARSA.** Explicar las dos actualizaciones con símbolos definidos y un mismo ejemplo numérico. Q-learning usa el mayor valor Q siguiente. SARSA usa la siguiente acción elegida por su política de exploración y la ejecuta. Comprobar con una prueba que ambos objetivos difieren cuando esa acción tiene menor valor. En fin de partida ambos usan solo la recompensa. En un corte externo con partida activa conservan el término futuro.
5. **Hacer un piloto en el original.** Medir decisiones por segundo, latencia de lectura y duración de las partidas. Fijar antes del experimento el presupuesto común de decisiones por entrenamiento y el número de partidas de evaluación. Publicar esos valores y el tiempo real utilizado. El entrenamiento puede usar Chromium sin ventana siempre que se compruebe el mismo comportamiento del juego y de la captura. La demostración final será visible, a velocidad normal, con la política congelada y las teclas elegidas en vivo.

## 4. Experimentos y criterios de evaluación

| Experimento del enunciado | Diseño |
| --- | --- |
| §5.1 Comparación | Entrenar Q-learning y SARSA sobre el original con el mismo presupuesto, observaciones, cadencia y exploración. Usar ε final de 0,05 como referencia. Evaluar en partidas nuevas, con política voraz y aprendizaje desactivado. |
| §5.2 Sensibilidad | Variar solo el ε final de entrenamiento entre 0,01, 0,05 y 0,20. Mantener la duración del descenso y el presupuesto. Reutilizar la configuración de referencia. |
| §5.3 Factor del problema | Comparar la recompensa base con una variante que reste 50 unidades de recompensa de aprendizaje por vida perdida. Mantener ε final en 0,05. La penalización se aplica solo al entrenar en Python. El marcador, el daño, las vidas y el movimiento del juego permanecen intactos. Evaluar ambas políticas por el puntaje original y las vidas perdidas. |

Comenzar con α = 0,20 y γ = 0,95 por decisión, y registrar los valores definitivos. Planificar cinco réplicas independientes y un presupuesto viable según el piloto. Las semillas de Python controlan la exploración del agente. Los fantasmas usan `Math.random()` del juego, por lo que no se prometen partidas idénticas ni se altera el generador original.

| Rúbrica | Evidencia para dar el criterio por cubierto |
| --- | --- |
| A. Modelado · 3 puntos | Objetivo secuencial, estado del motor frente a observación disponible, acciones, transición estocástica, recompensa, descuento, inicio y fin de partida. |
| B. Solución · 4 puntos | Ambos algoritmos implementados y probados. Una política entrenada controla el mismo HTML con N y flechas en una demostración autónoma. |
| C. Resultados · 4 puntos | Curvas de entrenamiento y tabla de evaluación por configuración. Incluir puntaje, nivel alcanzado, vidas perdidas, presupuesto y variabilidad entre réplicas. Registrar las partidas truncadas. |
| D. Análisis · 5 puntos | Interpretar las diferencias de puntaje y supervivencia, el costo de explorar, el efecto de la recompensa y las limitaciones de percepción y presupuesto. Separar lo observado de posibles explicaciones. |
| E. Comprensión · 4 puntos | Justificar decisiones de diseño y explicar con un turno concreto qué vio el agente, qué tecla eligió y cómo la actualizaría cada método. |

## 5. Prueba de entrega

- Ejecutar el notebook desde cero con la única ruta documentada. En Colab se necesitan el HTML exacto, Chromium y sus recursos. Registrar qué plataformas se probaron.
- Mostrar una partida inédita de la política entrenada. Conservar como evidencia un fragmento donde se vean la tecla elegida, el giro y el marcador. Revisar también la continuidad tras perder una vida y al cambiar de nivel cuando se observe el evento. La evidencia grabada acompaña la demostración en vivo.
- Actualizar el README con la ejecución local y en Colab, la carpeta de inicio y la forma de lanzar la demostración. Retirar las instrucciones del visor JSON y cualquier resultado atribuido al prototipo. Comprobar que el HTML conserva su huella original.
- Mantener el informe y código en el notebook, la notación explicada en palabras y el aporte del 20 % de cada parte para cada integrante, en el orden del enunciado.

import json,base64
from pathlib import Path
tmp=Path(__file__).resolve().parent
base=tmp.parent
dst=base/'entregable'/'laberinto_rl.ipynb'
old=json.loads(dst.read_bytes())
meta=old['metadata']
words=json.loads((tmp/'texto.json').read_text(encoding='utf8'))
cells=[]
def cell(id,typ,s):
    c=dict(cell_type=typ,id=id,metadata={},source=s.strip().splitlines(keepends=True))
    if typ=='code': c.update(execution_count=None,outputs=[])
    cells.append(c)
def md(i,s): cell(i,'markdown',s)
def code(i,s): cell(i,'code',s)
def source(f): return (base/f).read_text(encoding='utf-8-sig')
def aux(f): return (tmp/f).read_text(encoding='utf-8-sig')
md('portada',words['portada'])
md('ejecucion', '''## Cómo usar este notebook

Ejecuta desde la carpeta **entregable**, donde el juego está en `pacman/index.html`. En Colab sube también el HTML dentro de una carpeta llamada `pacman`. La instalación y la carga de recursos remotos del juego necesitan conexión. La demostración local usa una ventana de Google Chrome.
    
**Para ver jugar a la política guardada**, ejecuta las celdas de instalación, percepción, teclado y algoritmos. Luego salta a «Demostración». Para repetir todo el estudio, ejecuta todas las celdas en orden. El entrenamiento utiliza el reloj del juego y ejecuta ocho configuraciones en paralelo en un navegador sin ventana. Los resultados ya guardados pueden leerse sin volver a entrenar.'''.replace('\\`','`'))
code('instalar','%pip install -q matplotlib==3.11.2 playwright==1.58.0\nimport sys\n!"{sys.executable}" -m playwright install chromium')
md('entorno',words['entorno']);md('vision',words['vision'])
code('pixeles',source('vision.tmp.py'))
md('teclado',words['browser'])
code('navegador',aux('browser_final.py')+'''

async def ejecutar(tarea):
    # Algunos kernels de Windows usan un bucle que no puede iniciar Chromium.
    if sys.platform == "win32" and isinstance(asyncio.get_running_loop(), asyncio.SelectorEventLoop):
        def con_subprocesos():
            with asyncio.Runner(loop_factory=asyncio.ProactorEventLoop) as bucle:
                return bucle.run(tarea)
        return await asyncio.to_thread(con_subprocesos)
    return await tarea''')
md('metodos',words['metodos'])
alg=source('rl.tmp.py')
alg=alg[:alg.index('async def experimentar')] + alg[alg.index('# Prueba numérica'):]
code('control',alg+'\nprint("Pruebas de actualización de Q-learning y SARSA superadas.")')
md('protocolo',words['protocolo']+'''

**Piloto y presupuesto fijado.** En el piloto local se observaron 50 decisiones en 8,50 s (mediana de 0,170 s por decisión), 110 puntos, nivel 1 y tres vidas restantes. Fijamos **160 decisiones por entrenamiento** y **dos partidas nuevas de hasta 100 decisiones por réplica**, con una espera mínima de 0,15 s entre teclas. El estudio formal distribuyó las réplicas en ocho páginas independientes a velocidad normal. El notebook usa esa misma distribución. Para interpretar el puntaje se añade una referencia aleatoria de diez partidas con el mismo límite de decisiones. Los tiempos, la trayectoria del fantasma y el puntaje pueden variar.

**Objetivo del piloto.** Una tabla Q vacía con desempates aleatorios sirve para comprobar la lectura y estimar la duración. El puntaje inicial observado puede ser positivo porque Pac-Man empieza avanzando a la izquierda antes de recibir la primera flecha.''')
code('piloto','''async def piloto():
    async with navegador() as b, abrir_juego(b) as juego:
        return await evaluar(juego, {}, 50, 666)

print(await ejecutar(piloto()))''')
code('experimentos',aux('exp_final.py'))
md('resultados','''## 5. Resultados

El puntaje es el número que dibuja el juego, incluido cualquier punto conseguido antes de la primera flecha. Para cada configuración promediamos las dos partidas de cada réplica y luego resumimos sus cinco promedios. **DE** es la desviación estándar muestral entre entrenamientos. El nivel máximo es el mayor observado. Los cortes son partidas que seguían activas al llegar a 100 decisiones.''')
code('metricas',aux('report.py'))
md('analisis','## 6. Discusión de los experimentos');code('discusion',aux('disc.py'))
if (tmp/'comentario.md').is_file(): md('interpretacion',aux('comentario.md'))
md('demo','''## 7. Demostración de una política congelada

Usamos Q-learning, ε final de entrenamiento 0,05, recompensa original y réplica 0. Se seleccionó esta combinación antes de conocer los puntajes. La política juega una partida nueva y sortea empates con semilla 4931. El tablero se mueve continuamente. La partida se cierra al perder todas las vidas o alcanzar 1 200 decisiones. En Colab se ejecuta sin ventana y la celda muestra fotogramas del canvas.

La siguiente celda contiene la tabla de esa réplica para probar el agente sin repetir el estudio. Si acabas de entrenar, la demostración usa la tabla recién aprendida. Los fantasmas siguen sus propias trayectorias.''')
q=(tmp/'corrida-0-Q-learning-0.05-0.json')
if q.exists():
    rows=json.loads(q.read_text(encoding='utf8'))['q_demo']
    items=',\n    '.join(repr(tuple(k))+': '+repr(v) for k,v in rows)
    code('politica','if "q_demo" not in globals():\n    q_demo = {\n    '+items.replace('\n','\n    ')+'\n    }')
else: md('politica-aun','Entrena primero con la celda de experimentos.')
code('partida',aux('demo_cell.py'))
md('referencias','''## Fuentes

- [Juego original utilizado en el experimento](pacman/index.html). Las reglas, la geometría y los puntajes descritos corresponden a esta copia.
- [Instructivo del trabajo parcial y rúbrica](../enunciado/enunciado.md).
- [Sutton y Barto, *Reinforcement Learning: An Introduction*, capítulo 6](http://incompleteideas.net/book/the-book-2nd.html). Control tabular por diferencias temporales.
- [Playwright para Python](https://playwright.dev/python/docs/library). Control del teclado del navegador y captura de la pantalla.''')
dst.write_text(json.dumps(dict(cells=cells,metadata=meta,nbformat=4,nbformat_minor=5),ensure_ascii=False,indent=1)+'\n',encoding='utf8')
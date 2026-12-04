import json,re,hashlib,base64,statistics as st
from pathlib import Path
p=Path(__file__).resolve().parent
root=p.parent
out=root/'entregable'/'laberinto_rl.ipynb'
read=lambda path:json.loads(path.read_bytes())
data=read(p/'segundo-estudio.json'); demo=read(p/'segunda-demo.json')
original=read(p/'resultados.json'); demo1=read(p/'demo.json')
nb=read(p/'ejecutado.ipynb')
cells={c['id']:c for c in nb['cells']}
def settext(c,txt): c['source']=txt.strip().splitlines(keepends=True)
settext(cells['entorno'], ''.join(cells['entorno']['source']).replace('fase del juego, vidas, nivel y puntaje', 'fase del juego y su temporizador, contador de fantasmas comidos desde la última pastilla, vidas, nivel y puntaje') + '\n\nUna política satisface la prueba funcional si inicia sola, gira en un cruce y consigue puntos en vivo. Para valorar si aprendió una conducta útil, comparamos su puntaje medio con el de la referencia aleatoria bajo el mismo presupuesto.')
settext(cells['vision'], ''.join(cells['vision']['source']) + '\n\nEl estado contiene cinco números. Cuatro máscaras describen las salidas visibles, las que acercan a la comida y las que tienen un fantasma peligroso o vulnerable a tres casillas o menos. El quinto número es el rumbo estimado (−1 si se desconoce). La búsqueda de comida se limita a 18 casillas de distancia. Cuando no se identifica una salida, se permite intentar cualquiera de las cuatro flechas. El motor conserva siempre la decisión final sobre el movimiento.')
v=''.join(cells['pixeles']['source'])
settext(cells['pixeles'], v.replace('async def preparar_vision(pagina):\n    await pagina.evaluate(PREPARAR_LECTOR)\n\n\n',''))
b=''.join(cells['navegador']['source']).replace('await preparar_vision(pagina)','await pagina.evaluate(PREPARAR_LECTOR)').replace('def __init__(self, pagina, intervalo):','def __init__(self, pagina):').replace('        self.intervalo = intervalo\n','').replace('await asyncio.sleep(self.intervalo)','await asyncio.sleep(0.15)').replace('Juego(pagina, 0.15)','Juego(pagina)')
settext(cells['navegador'],b)
q=dict((tuple(k),v) for k,v in data['q_demo'])
qt="if \"q_demo\" not in globals():\n    q_demo = {\n"+''.join(f"        {k}: {v},\n" for k,v in q.items())+"    }"
settext(cells['politica'],qt)
# La salida del capturador conserva las imágenes en orden. Restituir la leyenda
# delante de su fotograma, como aparece al ejecutar print + display en Jupyter.
part=cells['partida']
imgs=[o for o in part['outputs'] if o['output_type']=='display_data']
streams=[o for o in part['outputs'] if o['output_type']=='stream' and o.get('name')=='stdout']
lines=''.join(''.join(o['text']) for o in streams).splitlines()
if len(lines)==len(imgs)+1:
    stream=lambda line:dict(output_type='stream',name='stdout',text=[line+'\n'])
    part['outputs']=[stream(lines[0])]
    for line,img in zip(lines[1:],imgs): part['outputs'].extend([stream(line),img])
origrows=[f for r in original['corridas'] for f in r['filas']]
def main_means(rows):
    return [st.mean(x['puntaje'] for x in rows if (x['algoritmo'],x['eps_final'],x['penalidad'])==(m,.05,0)) for m in ('Q-learning','SARSA')]
def es(x):return f"{x:.1f}".replace('.',',')
x,y=main_means(origrows);a,b=main_means(data['filas'])
r=demo['partida']
validation=f"""## Comprobación independiente en Windows

En una ejecución independiente del estudio, la configuración principal obtuvo {es(x)} puntos con Q-learning y {es(y)} con SARSA, como medias de diez partidas por método. En la ejecución guardada arriba se obtuvieron {es(a)} y {es(b)}. Las mismas semillas de exploración no fijan la trayectoria de los fantasmas ni el instante exacto de cada pulsación. Las dos ejecuciones se mantienen separadas.

Un control de teclado comprobó un giro y el aumento del marcador. Se verificaron además reapariciones conservando puntaje con dos vidas y con una vida, y se detectó el final al llegar a cero. La lectura visual del marcador y el nivel se contrastó con imágenes reales y con cifras de control. En la demostración independiente la política preseleccionada obtuvo {demo1['resultado']['puntaje']} puntos y realizó {demo1['giros']} giros de eje antes de perder sus tres vidas. No se observó el paso al nivel 2 en esa partida.

Se probaron localmente Python 3.12.12, Playwright 1.58.0, Chromium sin ventana y Chrome con ventana. La red de pruebas estaba restringida. El navegador recibió copias de las bibliotecas y los audios originales desde una caché de pruebas. No se incluyeron esos archivos ni herramientas de prueba en el entregable. No se verificó Colab."""
def media(m,e,p,k):
    return st.mean(f[k] for f in data['filas'] if (f['algoritmo'],f['eps_final'],f['penalidad'])==(m,e,p))
dir_cambio=lambda d: "subió" if d>0 else ("bajó" if d<0 else "quedó igual")
cortes=sum(f['truncada'] for f in data['filas'])
nivel=max(f['nivel'] for f in data['filas'])
negativos=[sum(r<0 for (m,e,p,rep),h in data['curvas'] if (m,e,p)==(alg,.05,50) for r in h) for alg in ('Q-learning','SARSA')]
lectura=f"""### Qué permiten concluir las partidas guardadas

- **Exploración.** Al bajar ε final de 0,05 a 0,01, el puntaje de Q-learning {dir_cambio(media('Q-learning',.01,0,'puntaje')-a)} (de {es(a)} a {es(media('Q-learning',.01,0,'puntaje'))}) y el de SARSA {dir_cambio(media('SARSA',.01,0,'puntaje')-b)} (de {es(b)} a {es(media('SARSA',.01,0,'puntaje'))}). Cada método se entrenó de nuevo en cada condición. Cinco réplicas ayudan a medir la dispersión, pero no convierten el mejor promedio en un parámetro universal.
- **Costo de una muerte.** En los entrenamientos penalizados hubo {negativos[0]} decisiones con recompensa negativa en Q-learning y {negativos[1]} en SARSA. Una pérdida de vida que coincide con puntos también puede producir un saldo no negativo. Con la penalización, las vidas perdidas de Q-learning pasaron de {es(media('Q-learning',.05,0,'vidas_perdidas'))} a {es(media('Q-learning',.05,50,'vidas_perdidas'))} y las de SARSA de {es(media('SARSA',.05,0,'vidas_perdidas'))} a {es(media('SARSA',.05,50,'vidas_perdidas'))}. Por eso conviene leer conjuntamente los cambios de puntaje y supervivencia.
- **Horizonte.** En {cortes} de las 80 partidas todavía quedaban vidas al llegar a 100 decisiones. El puntaje compara desempeño bajo ese presupuesto. El nivel máximo observado en la evaluación fue {nivel}. La demostración adicional de mayor duración sí permite ver qué ocurre con una política en una partida específica."""
mdstats=dict(id='lectura-resultados',cell_type='markdown',metadata={},source=lectura.splitlines(keepends=True))
nb['cells'].insert(nb['cells'].index(cells['demo']),mdstats)
block=dict(id='verificacion-local',cell_type='markdown',metadata={},source=validation.splitlines(keepends=True))
nb['cells'].insert(-1,block)
text=''.join(''.join(c['source']) for c in nb['cells'])
assert not any(x in text for x in ['CANDIDATOS_JUEGO','SECTOR_INCLUIDO','leer_sector','trazas_demo.json','class Laberinto','game.getTick','PACMAN.init'])
assert text.count('Path("pacman/index.html")')==1
assert len(data['curvas'])==40 and len(data['filas'])==80 and len(data['referencia'])==10
assert all(len(h)==160 for _,h in data['curvas'])
assert all(1<=f['pasos']<=100 for f in data['filas'])
assert sorted(c['execution_count'] for c in nb['cells'] if c['cell_type']=='code')==list(range(1,1+sum(c["cell_type"]=="code" for c in nb["cells"])))
assert len(imgs)>0 and r['puntaje']>=0
assert all(o['output_type']!='error' for c in nb['cells'] for o in c.get('outputs',[]))
assert (root/'entregable'/'pacman'/'index.html').is_file()
assert hashlib.sha256((root/'entregable'/'pacman'/'index.html').read_bytes()).hexdigest()=='12f4a1f1b67f4da28267ebf710068ff95e38021e2dc2b95c4a0fca964eaa19e8'
out.write_text(json.dumps(nb,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
print('Validado:',len(data['curvas']),len(data['filas']),len(data['referencia']),'celdas con código',sum(c['cell_type']=='code' for c in nb['cells']),'fotos',len(imgs),'puntajes',a,b,'demo',demo)

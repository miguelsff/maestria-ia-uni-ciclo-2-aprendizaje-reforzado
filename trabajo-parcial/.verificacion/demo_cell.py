from base64 import b64decode
from IPython.display import Image, display

async def demostrar():
    fotos, eje_anterior, giros = [], None, 0
    async with navegador(visible="google.colab" not in sys.modules) as b, abrir_juego(b) as juego:
        async def registrar(i, a, antes, despues):
            nonlocal eje_anterior, giros
            dy = despues.posicion[0]-antes.posicion[0] if antes.posicion and despues.posicion else 0
            dx = despues.posicion[1]-antes.posicion[1] if antes.posicion and despues.posicion else 0
            giro = False
            if abs(dy)<=2 and abs(dx)<=2 and bool(dy)!=bool(dx):
                eje = "vertical" if dy else "horizontal"
                giro = eje_anterior is not None and eje!=eje_anterior and antes.vidas==despues.vidas
                eje_anterior = eje
            giros += int(giro)
            if len(fotos)<8 and (i==1 or giro and giros in (1,2,4,8) or antes.vidas!=despues.vidas or despues.terminado):
                png = await juego.pagina.locator("canvas").evaluate("c => c.toDataURL('image/png').split(',')[1]")
                fotos.append((i, TECLAS[a], despues.puntaje, despues.vidas, b64decode(png)))
        resultado = await evaluar(juego, q_demo, 1200, 4931, al_paso=registrar)
    return resultado, giros, fotos

partida, giros, fotos = await ejecutar(demostrar())
print(f"Puntaje {partida['puntaje']} · nivel {partida['nivel']} · vidas perdidas {partida['vidas_perdidas']} · "
      f"decisiones {partida['pasos']} · giros observados {giros} · corte externo {partida['truncada']}")
for paso, tecla, puntaje, vidas, foto in fotos:
    print(f"Decisión {paso} · {tecla} · {puntaje} puntos · {vidas} vidas")
    display(Image(data=foto, width=260))
PASOS_ENTRENAMIENTO, PASOS_EVALUACION = 160, 100
REPLICAS, PARTIDAS = 5, 2

async def estudio():
    curvas, filas, referencia = {}, [], []
    async with navegador() as b:
        async def ensayo(metodo, eps, penalidad, replica):
            async with abrir_juego(b) as juego:
                q, h = await entrenar(juego, metodo, PASOS_ENTRENAMIENTO, 1000+replica, eps, penalidad)
                for k in range(PARTIDAS):
                    datos = await evaluar(juego, q, PASOS_EVALUACION, 10000+replica*PARTIDAS+k)
                    filas.append(dict(algoritmo=metodo, eps_final=eps, penalidad=penalidad,
                                      replica=replica, partida=k, **datos))
                curvas[metodo, eps, penalidad, replica] = h
                return q

        for replica in range(REPLICAS):
            tablas = await asyncio.gather(*(ensayo(m,e,p,replica) for m in ("Q-learning","SARSA")
                                           for e,p in CONFIGURACIONES))
            if replica == 0:
                q_demo = tablas[0]  # Configuración principal elegida antes del experimento.

        async def referencia_aleatoria(k):
            async with abrir_juego(b) as juego:
                return await evaluar(juego, {}, PASOS_EVALUACION, 10000+k)
        # Con todos los valores en cero, el desempate uniforme da una política aleatoria.
        for lote in range(0, REPLICAS*PARTIDAS, REPLICAS):
            referencia.extend(await asyncio.gather(*(referencia_aleatoria(k) for k in range(lote,lote+REPLICAS))))
    return curvas, filas, q_demo, referencia

curvas, filas, q_demo, referencia = await ejecutar(estudio())
print(f"{len(curvas)} entrenamientos, {len(filas)} partidas de evaluación y {len(referencia)} de referencia.")
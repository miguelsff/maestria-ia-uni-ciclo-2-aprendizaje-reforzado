from statistics import mean, stdev
import matplotlib.pyplot as plt
from IPython.display import Markdown, display

def tabla(columnas, filas):
    lineas = [" | ".join(columnas), " | ".join(["---"] * len(columnas))]
    lineas += [" | ".join(map(str, fila)) for fila in filas]
    display(Markdown("\n".join(lineas)))

def resumir(filas):
    resumen = {}
    for metodo in ("Q-learning", "SARSA"):
        for eps, penal in CONFIGURACIONES:
            grupo = [f for f in filas if (f["algoritmo"], f["eps_final"], f["penalidad"]) == (metodo, eps, penal)]
            por_replica = {}
            for f in grupo:
                por_replica.setdefault(f["replica"], []).append(f["puntaje"])
            # Una observación por entrenamiento independiente para la desviación.
            notas = [mean(valores) for valores in por_replica.values()]
            resumen[metodo, eps, penal] = dict(
                puntaje=mean(notas), dispersion=stdev(notas), vidas=mean(f["vidas_perdidas"] for f in grupo),
                nivel=max(f["nivel"] for f in grupo), pasos=mean(f["pasos"] for f in grupo),
                cortes=sum(f["truncada"] for f in grupo), partidas=len(grupo))
    return resumen

resumen = resumir(filas)
tabla(["Algoritmo", "ε final", "Penalización", "Puntaje medio ± DE", "Vidas perdidas (media)",
       "Máx. nivel", "Decisiones (media)", "Cortes / partidas"],
      [[m, e, p, f"{r['puntaje']:.1f} ± {r['dispersion']:.1f}", f"{r['vidas']:.2f}",
        r["nivel"], f"{r['pasos']:.1f}", f"{r['cortes']} / {r['partidas']}"]
       for (m,e,p), r in resumen.items()])

fig, ax = plt.subplots(figsize=(7.8, 3.5), layout="constrained")
for metodo in ("Q-learning", "SARSA"):
    historias = [h for (m,e,p,_), h in curvas.items() if (m,e,p)==(metodo,0.05,0)]
    bloque = max(1, len(historias[0]) // 10)
    x, y = [], []
    for i in range(0, len(historias[0]), bloque):
        x.append(min(i+bloque, len(historias[0])))
        y.append(mean(mean(h[i:i+bloque]) for h in historias))
    ax.plot(x, y, marker="o", label=metodo)
ax.set(xlabel="Decisiones de entrenamiento", ylabel="Puntos por decisión",
       title="Aprendizaje con exploración · ε final 0,05 y puntaje del juego")
ax.legend()
ax.grid(alpha=0.2)
plt.show()
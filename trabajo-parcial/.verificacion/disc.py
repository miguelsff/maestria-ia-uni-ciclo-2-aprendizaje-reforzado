q_base = resumen["Q-learning", 0.05, 0]
s_base = resumen["SARSA", 0.05, 0]
display(Markdown(
    f"**Comparación principal.** Q-learning obtuvo {q_base['puntaje']:.1f} puntos de media y SARSA "
    f"{s_base['puntaje']:.1f}. La diferencia Q-learning menos SARSA fue "
    f"{q_base['puntaje']-s_base['puntaje']:+.1f} puntos. Las desviaciones entre entrenamientos "
    f"fueron {q_base['dispersion']:.1f} y {s_base['dispersion']:.1f} puntos, respectivamente. "
    "La curva recoge los puntos ganados mientras cambia la tabla y disminuye la exploración. "
    "La tabla de evaluación muestra cuánto puntúa la política congelada en partidas nuevas."
))
for metodo in ("Q-learning", "SARSA"):
    bajo, medio, alto = (resumen[metodo,e,0] for e in (0.01,0.05,0.20))
    penal = resumen[metodo,0.05,50]
    display(Markdown(
        f"**{metodo}.** Con ε final de 0,01, 0,05 y 0,20, los puntajes medios fueron "
        f"{bajo['puntaje']:.1f}, {medio['puntaje']:.1f} y {alto['puntaje']:.1f}. "
        f"Con ε final 0,05, restar 50 al aprender por cada vida perdida cambió el puntaje medio "
        f"en {penal['puntaje']-medio['puntaje']:+.1f} puntos y las vidas perdidas por partida "
        f"en {penal['vidas']-medio['vidas']:+.2f}. Con la recompensa original se cortaron "
        f"{medio['cortes']} de {medio['partidas']} partidas al agotar el presupuesto de evaluación."
    ))
display(Markdown(
    "**Alcance.** Explorar más permite probar desvíos y expone a Pac-Man a los fantasmas. "
    "Penalizar las muertes aporta una señal distinta solo cuando se pierde una vida durante el entrenamiento. "
    "Una partida cortada puede seguir sumando puntos o perder vidas. Un nivel máximo de 1 indica que "
    "esa configuración no demostró que pudiera completar el primer tablero. Los fantasmas siguen "
    "trayectorias aleatorias distintas entre réplicas. Una diferencia observada con este presupuesto "
    "no demuestra que un método sea siempre superior."
))
azar = mean(f["puntaje"] for f in referencia)
display(Markdown(f"**Referencia aleatoria.** En {len(referencia)} partidas obtuvo {azar:.1f} puntos de media. Las diferencias de las políticas principales respecto de esa referencia fueron {q_base['puntaje']-azar:+.1f} para Q-learning y {s_base['puntaje']-azar:+.1f} para SARSA. La referencia también elige únicamente entre las salidas estimadas en pantalla."))

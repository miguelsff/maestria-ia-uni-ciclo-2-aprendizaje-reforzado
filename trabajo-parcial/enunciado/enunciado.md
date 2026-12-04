**UNIVERSIDAD NACIONAL DE INGENIERÍA**  
Unidad de Posgrado del FIIS  
2026-I

# Trabajo parcial

**MIA-08: Aprendizaje por Reforzamiento**

Instructivo para el desarrollo y la evaluación del proyecto grupal

## 1. Objetivo y alcance

El trabajo parcial tiene como objetivo aplicar los fundamentos del aprendizaje por reforzamiento mediante la formulación de un problema, la implementación de algoritmos y su evaluación experimental. Cada grupo seleccionará un problema que pueda modelarse como un proceso de decisión de Markov (MDP).

Se espera que los estudiantes justifiquen las decisiones de modelado y de selección de algoritmos, expliquen las formulaciones matemáticas empleadas y analicen críticamente la evidencia obtenida. La complejidad del problema o del algoritmo no sustituye la corrección metodológica ni la calidad del análisis.

## 2. Condiciones generales de desarrollo

- El trabajo es grupal, con un máximo de cinco integrantes.
- Cada grupo seleccionará libremente el problema que abordará.
- La implementación se realizará principalmente en Python.
- Se podrán utilizar bibliotecas de apoyo, entornos de Gymnasium y simuladores existentes, siempre que se describa su funcionamiento y se indiquen las adaptaciones realizadas.
- Todos los integrantes deberán comprender el modelado, la implementación y los resultados presentados.

## 3. Formulación del problema y caracterización del entorno

### 3.1. Planteamiento del problema

Describir la situación abordada, los objetivos operativos, las restricciones y las razones por las que el problema puede estudiarse mediante aprendizaje por refuerzo. Se deberá definir qué comportamiento se pretende aprender y cómo se reconocerá una solución satisfactoria.

### 3.2. Formulación como proceso de decisión de Markov

Precisar los componentes de la formulación:

$$
\mathcal{M} = (S, A, P, R, \gamma), \tag{1}
$$

donde $S$ es el espacio de estados; $A$, el espacio de acciones; $P(s' \mid s, a)$, la dinámica de transición; $R$, la función de recompensa; y $\gamma$, el factor de descuento.

Se deberán establecer los criterios de inicio y de terminación de los episodios, cuando corresponda, e indicar los supuestos utilizados. Si se emplean variables continuas, se explicará su representación y cualquier discretización que se aplique.

### 3.3. Propiedades y limitaciones del entorno

Indicar si el entorno es determinista o estocástico y si la tarea es episódica o continua. Describir los principales parámetros, restricciones, condiciones iniciales y limitaciones del modelo. Cuando se adapte un entorno existente, distinga explícitamente entre sus componentes originales y los desarrollados por el grupo.

## 4. Fundamentación e implementación de los algoritmos

Cada grupo implementará y comparará **al menos dos algoritmos de control basados en aprendizaje por refuerzo**, seleccionados en función del problema. Entre las opciones se incluyen Monte Carlo Control, SARSA, Expected SARSA, SARSA(λ), Q-learning y Double Q-learning.

Podrán proponerse otros métodos estudiados durante el curso, siempre que se justifiquen su pertinencia y su alcance. Se recomienda elegir algoritmos cuya comparación permita plantear preguntas experimentales claras; por ejemplo, SARSA frente a Q-learning o Q-learning frente a Double Q-learning.

### 4.1. Requisitos metodológicos y computacionales

1. Presentar las expresiones matemáticas de los algoritmos seleccionados y describir sus reglas de actualización.
2. Explicar la representación de la política y de las funciones de valor o de acción-valor, según corresponda.
3. Justificar la estrategia de exploración y los criterios de selección de acciones.
4. Documentar los hiperparámetros, las condiciones iniciales y el criterio de finalización del entrenamiento.
5. Implementar y explicar los componentes principales de los métodos, sin limitarse a invocar implementaciones completas disponibles en bibliotecas de aprendizaje por refuerzo.
6. Identificar los supuestos y las limitaciones que puedan influir en el comportamiento de cada método.

## 5. Protocolo de evaluación experimental

El grupo definirá un protocolo que permita una comparación coherente entre los algoritmos. Como mínimo, deberá incluir los siguientes experimentos:

### 5.1. Comparación de los algoritmos

Entrenar y evaluar los métodos seleccionados en un mismo problema, utilizando condiciones comparables. Especificar el presupuesto de interacción con el entorno y distinguir el rendimiento durante el entrenamiento del obtenido mediante la evaluación de la política aprendida.

### 5.2. Sensibilidad a hiperparámetros

Examinar el efecto de al menos un hiperparámetro relevante para el método empleado, como la tasa de aprendizaje $\alpha$, el factor de descuento $\gamma$, la exploración $\varepsilon$ o, cuando corresponda, los trazos de elegibilidad $\lambda$.

### 5.3. Análisis de un factor del problema

Examinar, de manera justificada, al menos una propiedad del entorno o de la formulación: recompensa, condiciones iniciales, restricciones, estrategia de exploración o estocasticidad. No es obligatorio construir dos versiones del entorno cuando no resulte pertinente, pero la decisión deberá justificarse.

## 6. Resultados, análisis y discusión

Los resultados deberán presentarse mediante métricas, tablas y gráficos pertinentes al problema. Se recomienda incluir la evolución de las recompensas, el desempeño de las políticas aprendidas, la variabilidad entre semillas aleatorias y medidas adicionales alineadas con el objetivo del entorno.

La discusión deberá examinar las diferencias observadas, la influencia de los hiperparámetros y de la exploración, el efecto de la recompensa y las limitaciones de los algoritmos utilizados. Se deberán distinguir observaciones experimentales, interpretaciones y afirmaciones teóricas. No bastará con presentar figuras sin explicar qué muestran y qué conclusiones permiten sostener.

La comparación deberá documentar las condiciones de evaluación y, cuando corresponda, incluir múltiples ejecuciones independientes para evitar basar las conclusiones en un único resultado aleatorio.

## 7. Productos académicos y reproducibilidad

Se entregará el código en formato Jupyter Notebook (`.ipynb`). El material deberá permitir identificar la formulación del problema, los algoritmos, la configuración experimental, los resultados y la discusión.

Se deberán incluir los archivos necesarios para ejecutar los experimentos, así como las dependencias, los hiperparámetros y las semillas utilizadas. El código deberá incluir comentarios suficientes que expliquen la implementación, en particular la selección de acciones y las reglas de actualización. El grupo identificará la contribución de sus integrantes.

## 8. Criterios de evaluación

**Calificación máxima: 20 puntos.**

### A. Modelado del problema — 3 puntos

- **Excelente (3 pts):** Define claramente el problema, identifica correctamente entradas, salidas y restricciones, y representa adecuadamente el modelo utilizado.

### B. Solución planteada — 4 puntos

- **Excelente (4 pts):** Propone una solución completa, coherente y correctamente implementada. La metodología responde al problema planteado.

### C. Resultados obtenidos — 4 puntos

- **Excelente (4 pts):** Presenta resultados completos, claros y correctamente evaluados mediante métricas, gráficos o evidencias pertinentes.

### D. Análisis de los resultados — 5 puntos

- **Excelente (5 pts):** Analiza críticamente los resultados, interpreta los hallazgos, identifica fortalezas y limitaciones, y establece conclusiones fundamentadas.

### E. Comprensión del algoritmo — 4 puntos

- **Excelente (4 pts):** Explica claramente el funcionamiento del algoritmo, sus componentes, las decisiones de diseño y su relación con la solución propuesta.

### Distribución del puntaje

- Modelado del problema: **3 puntos**.
- Solución planteada: **4 puntos**.
- Resultados obtenidos: **4 puntos**.
- Análisis de los resultados: **5 puntos**.
- Comprensión del algoritmo: **4 puntos**.

**Total: 20 puntos.**

Se evaluará especialmente la coherencia entre la formulación del problema, la selección de métodos, el diseño experimental y las conclusiones. La elección de un algoritmo más complejo no implica, por sí sola, una calificación más alta.

**Miembros del grupo 3 - Sección C:**
- Chilón Cruzado, Josué
- Concepción Tiza, Miguel Ángel
- Neyra Dianderas, Enzo Israel
- Tello Guerra, Omar Salvador
- Paco Cornejo, Alexander Vladimir
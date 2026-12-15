# Academic Insights — documento ODD

Proyecto 02 del portfolio. Análisis exploratorio y estadístico del rendimiento académico (UCI Student Performance) con un dashboard en Streamlit.
Fuente: `portfolio_ciencia_datos_ia.md`, sección 3. Modo: el agente escribe código y tests; el usuario verifica.

## Specs

- **S1 — Dataset.** «Student Performance, del UCI Machine Learning Repository. Contiene 649 registros de estudiantes de dos escuelas secundarias portuguesas y 33 atributos relacionados con aspectos académicos, sociales y demográficos. Incluye archivos para Matemática y Portugués.» «Es un conjunto de datos de un contexto educativo específico. No representa a todos los estudiantes ni permite extraer conclusiones universales.»
- **S2 — Funcionalidades.** «Analizar Matemática. Analizar Portugués. Comparar las asignaturas. Examinar la distribución de calificaciones. Explorar la relación entre horas de estudio y resultados. Analizar la relación entre asistencia y rendimiento.» «El objetivo no es predecir el futuro de una persona, sino comprender los datos disponibles.»
- **S3 — Exploración.** «¿Cuántas observaciones contiene? ¿Qué variables existen? ¿Qué variables son numéricas? ¿Cuáles son categóricas? ¿Hay valores faltantes? ¿Hay registros duplicados? ¿Existen valores fuera de los rangos esperados?» «Construir un informe de calidad de datos.» «Hay que conocer qué representa cada columna antes de operar sobre ella.»
- **S4 — Estadística descriptiva.** «Media. Mediana. Moda.» «Rango. Varianza. Desviación estándar. Rango intercuartílico.» «Cuartiles. Deciles. Percentiles.» «dos asignaturas pueden tener un promedio de 12 sobre 20, pero Matemática puede tener una desviación estándar de 2 y Portugués una de 5. El promedio es igual, pero la distribución del rendimiento es diferente.»
- **S5 — Correlaciones.** «Horas de estudio y calificaciones. Ausencias y rendimiento. Resultados del primer período y resultado final. Tiempo de estudio y cantidad de ausencias.» «Correlación de Pearson. Correlación de Spearman. Diagramas de dispersión. Matrices de correlación. Interpretación de relaciones.» «Correlación no significa causalidad.»
- **S6 — Comparación de grupos.** «Estudiantes con diferentes niveles de asistencia. Diferentes grupos de estudio. Resultados de Matemática y Portugués. Distribución de calificaciones.» «Histogramas. Boxplots. Gráficos de barras. Diagramas de dispersión.»
- **S7 — Conclusiones.** «El programa debe comunicar hallazgos respaldados por estadísticas o gráficos.» «En el conjunto analizado, las calificaciones de Matemática presentan una mayor dispersión que las de Portugués.» «Se observa una asociación entre la cantidad de ausencias y los resultados académicos, aunque este análisis no permite establecer una relación causal.» «No generar conclusiones automáticas sin evidencia.»
- **S8 — Extensión ML.** «Regresión lineal. Random Forest Regressor. Error absoluto medio (MAE). Error cuadrático medio (MSE). R².» «Conviene comparar un modelo que las utiliza con otro que no las utiliza.» «No utilizar las predicciones para clasificar ni tomar decisiones sobre estudiantes reales.»
- **S9 — GitHub.** «Diccionario de variables. Notebook EDA. Informe de calidad de datos. Análisis estadístico. Matriz de correlación. Visualizaciones. Dashboard. Conclusiones. Limitaciones metodológicas.»
- **S10 — Finalización.** «otra persona puede abrir el proyecto, entender el dataset, utilizar los filtros y consultar los principales hallazgos sin que sea necesario explicar personalmente cada gráfico.»

## Tasks

| ID | Tarea | Specs | Quién | Estado | Commit |
|---|---|---|---|---|---|
| T1 | Estructura, dataset UCI, diccionario de variables y carga (`data.py`) | S1, S3, S9 | agente | hecha (7 tests) | ver commit inicial |
| T2 | Informe de calidad de datos (`quality.py`) | S3 | agente | hecha (5 tests) | ver commit inicial |
| T3 | Estadística descriptiva y comparación de asignaturas (`stats.py`) | S2, S4 | agente | hecha (9 tests) | `f0ce0b1` |
| T4 | Correlaciones Pearson/Spearman y matriz (`correlations.py`) | S5 | agente | hecha (9 tests) | `ec4031a` |
| T5 | Comparación de grupos (`groups.py`) | S6 | agente | hecha (7 tests) | `32324c7` |
| T6 | Hallazgos respaldados por evidencia (`findings.py`) | S7 | agente | hecha (10 tests) | `17875a4`, `aa71519` |
| T7 | Extensión ML con y sin G1/G2 (`model.py`) | S8 | agente | hecha (9 tests) | `91e4514` |
| T8 | Gráficos y dashboard Streamlit | S2, S6, S10 | agente | hecha (13+2 tests) | `59e5d00`, `aa71519` |
| T9 | Notebook EDA, README, limitaciones, capturas | S9, S10 | agente + usuario | hecha | `5e0eac7`, capturas en commit siguiente |

## Log

- **L1** — Pedido: «pero esta sesion ya esta abierta en proyectos IA sino hace la carpeta y empezamos» (proyecto 2 del documento adjunto `portfolio_ciencia_datos_ia.md`).
- **L2** — Decisiones heredadas del proyecto 1: documentación en español, un repo público por proyecto, ODD, el agente escribe y el usuario verifica, uv con Python 3.12.
- **L3** — Dataset descargado de UCI (`student+performance.zip`): `student-mat.csv` 395 filas, `student-por.csv` 649 filas, separador `;`, 33 columnas. Hallazgo previo: hay estudiantes con G3 = 0; en escala 0–20 probablemente significa que no rindieron. Se informa como hallazgo de calidad y los análisis permiten excluirlos (decisión del agente, se documenta).
- **L4** — Evidencia T1–T2: mat 395×33, por 649×33, sin faltantes ni duplicados ni valores fuera de rango; G3 = 0 en 38 (mat) y 15 (por), casi todos con G1 > 0 → no rindieron el final; 382 estudiantes en ambos archivos (coincide con UCI).
- **L5** — Usuario: «pero usa deepseek lpm». Desde T3 en adelante la implementación va por subagentes (DeepSeek). Requiere abrir la sesión de Gentle Shell dentro de `academic-insights/`, porque los subagentes escritores solo arrancan si la carpeta de la sesión es un repo Git.
- **L6** — Pedido: «Retomá el proyecto: leé odd/tasks/academic-insights.md y seguí desde T3. Delegá la implementación en subagentes (DeepSeek); vos solo orquestás y verificás. Al terminar, creá el repo público en GitHub y subilo.» Convenciones para los workers: API pública en español como en T1–T2 (docstrings y claves de diccionarios/columnas en español), funciones puras que reciben un `DataFrame` (de `load_subject`/`load_all`) y devuelven `DataFrame`/`dict`; los gráficos (T8) viven en `src/academic_insights/charts.py` y devuelven figuras Plotly; tests en `tests/test_<módulo>.py` contra los CSV reales.
- **L7** — Evidencia T3–T5, T7 (workers DeepSeek, verificado por el orquestador: suite 46 passed). Desvío std G3: Matemática 4,58 > Portugués 3,23. Portugués: r(G1,G3)=0,83; r(ausencias,G3)=−0,09 con ceros incluidos. Ojo: el grupo «0 ausencias» en Matemática tiene media 8,4 porque concentra a los G3=0 (no rindieron) → los hallazgos de ausencias deben calcularse excluyendo G3=0. Modelos Portugués: R² sin G1/G2 ≈ 0,16–0,18, con G1/G2 ≈ 0,84–0,85. Slice: rama `feat/analysis`, 4 commits (~709 líneas).
- **L8** — Evidencia T6, T8, T9: suite 71 passed; dashboard arranca (health ok, verificado en navegador); notebook ejecuta sin errores; IDs de specs quitados del texto público. ASSESS RDD sobre `main..feat/analysis`: riesgo medium, review no debida. Risk: none (módulos nuevos, sin contratos ni datos persistidos). Entrega: merge fast-forward a `main` y repo público `academic-insights` en GitHub. Pendiente del usuario: capturas en `docs/img/`.
- **L9** — Usuario: «fijate ahi puse las capturas». 4 capturas en `docs/img/` (dispersión, boxplot y % aprobados por asistencia, diccionario), renombradas y enlazadas en el README. La captura del diccionario muestra «(S3)» porque se tomó con una versión anterior del dashboard; el código actual ya no lo tiene.
- **L10** — Usuario reemplazó `docs/img/diccionario.png` con una captura del dashboard actual (sin «(S3)»).

# Academic Insights

Análisis exploratorio y estadístico del rendimiento académico a partir del dataset
**Student Performance** del UCI Machine Learning Repository, con un dashboard
interactivo en Streamlit. El proyecto cubre el informe de calidad de datos, la
estadística descriptiva, las correlaciones, la comparación de grupos, los hallazgos
respaldados por evidencia y una extensión de aprendizaje automático (regresión
lineal y Random Forest).

## Dataset

«Student Performance, del UCI Machine Learning Repository. Contiene 649 registros
de estudiantes de dos escuelas secundarias portuguesas y 33 atributos relacionados
con aspectos académicos, sociales y demográficos. Incluye archivos para Matemática
y Portugués.»

Los datos crudos están en `data/raw/` (`student-mat.csv`, `student-por.csv`,
`student.txt` y `student-merge.R`). Están en español las descripciones, las
etiquetas y los documentos del proyecto.

## Objetivo

«El objetivo no es predecir el futuro de una persona, sino comprender los datos
disponibles.»

## Principales hallazgos

- **Dispersión.** Las calificaciones de Matemática presentan una mayor dispersión
  que las de Portugués: desviación estándar **4,58** frente a **3,23**.
- **Ausencias y rendimiento.** Asociación negativa débil, estadísticamente
  significativa, entre ausencias y nota final (Spearman rho = **−0,24** en
  Matemática y **−0,21** en Portugués, excluyendo G3 = 0).
- **Notas previas.** La nota del primer período anticipa la nota final
  (Pearson r = **0,80** en Matemática y **0,83** en Portugués).
- **Modelos.** Sin las notas previas el mejor R² es **0,27**; con G1 y G2 sube a
  **0,72–0,85**. Es un ejercicio descriptivo, no un sistema de decisión.
- **Calidad.** No hay valores faltantes, ni filas duplicadas, ni valores fuera de
  rango. 38 estudiantes de Matemática y 15 de Portugués tienen nota final 0
  (probablemente no rindieron el examen); se documenta y se excluye de los
  análisis de ausencias.

El detalle con los números está en [`docs/conclusiones.md`](docs/conclusiones.md).

## Cómo instalar y ejecutar

Requiere [uv](https://docs.astral.sh/uv/) y Python 3.12+.

```bash
# 1. Instalar dependencias
uv sync

# 2. Abrir el dashboard en el navegador
uv run streamlit run app/dashboard.py

# 3. Ejecutar las pruebas
uv run pytest
```

El notebook EDA ya está ejecutado en [`notebooks/eda.ipynb`](notebooks/eda.ipynb).
Para volver a ejecutarlo:

```bash
uv run jupyter nbconvert --to notebook --execute --inplace notebooks/eda.ipynb
```

Los documentos se regeneran desde el paquete con:

```bash
uv run python scripts/generate_docs.py
```

## Estructura del proyecto

```
academic-insights/
├── app/
│   └── dashboard.py            # Dashboard Streamlit (interfaz visual)
├── data/raw/                   # CSV originales de UCI
├── docs/
│   ├── diccionario.md          # Diccionario de variables (generado)
│   ├── calidad.md              # Informe de calidad de datos (generado)
│   ├── conclusiones.md         # Hallazgos y limitaciones metodológicas
│   └── img/                    # Capturas del dashboard
├── notebooks/
│   └── eda.ipynb               # Notebook EDA ejecutado
├── scripts/
│   └── generate_docs.py        # Genera docs/ desde el paquete
├── src/academic_insights/      # Paquete con todo el análisis
│   ├── data.py                 # Carga de los CSV
│   ├── dictionary.py           # Diccionario de variables
│   ├── quality.py              # Informe de calidad
│   ├── stats.py                # Estadística descriptiva
│   ├── correlations.py         # Pearson / Spearman y matrices
│   ├── groups.py               # Comparación de grupos
│   ├── findings.py             # Hallazgos respaldados por evidencia
│   ├── model.py                # Regresión lineal y Random Forest
│   └── charts.py               # Figuras Plotly
└── tests/                      # Pruebas con pytest
```

## Documentación

- [Diccionario de variables](docs/diccionario.md)
- [Informe de calidad de datos](docs/calidad.md)
- [Conclusiones y limitaciones metodológicas](docs/conclusiones.md)
- [Notebook EDA](notebooks/eda.ipynb)

## Capturas

**Diccionario de variables y filtros.** La barra lateral filtra por asignatura, escuela, sexo y edad, y por defecto excluye a quienes tienen nota final 0.

![Diccionario de variables en el dashboard](docs/img/diccionario.png)

**Horas de estudio y nota final (Matemática).** Cada punto es un estudiante; el título informa el r de Pearson (0,13: asociación débil).

![Diagrama de dispersión de horas de estudio y nota final](docs/img/dispersion.png)

**Nota final según nivel de asistencia.** Mediana y rango intercuartílico por grupo.

![Boxplot de la nota final por nivel de asistencia](docs/img/boxplot-asistencia.png)

**Porcentaje de aprobados según nivel de asistencia.** Baja de 84,4 % (0 ausencias) a 54,5 % (más de 15). Es una asociación, no una relación causal.

![Porcentaje de aprobados por nivel de asistencia](docs/img/aprobados-asistencia.png)

## Limitaciones metodológicas

Es un conjunto de datos de un contexto educativo específico: no representa a todos
los estudiantes ni permite extraer conclusiones universales. Correlación no
significa causalidad, los datos son observacionales y varias variables son
autoinformadas. El aprendizaje automático **no debe usarse para clasificar ni tomar
decisiones sobre estudiantes reales**. El detalle está en
[`docs/conclusiones.md#limitaciones-metodológicas`](docs/conclusiones.md#limitaciones-metodológicas).

## Licencia y cita

El **dataset** *Student Performance* se distribuye bajo la licencia **Creative
Commons Attribution 4.0 International (CC BY 4.0)**. Si lo usás, citá el trabajo
original:

> Cortez, P., & Silva, A. (2008). *Using data mining to predict secondary school
> student performance*. In Proceedings of 5th FUture BUsiness TEChnology
> Conference (FUBUTEC 2008), pp. 5–12, Porto, Portugal.

El código de este repositorio se distribuye con fines educativos y de portafolio.

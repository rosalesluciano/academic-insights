"""Dashboard Streamlit de Academic Insights.

Punto de entrada visual del análisis. Toda la matemática vive en el paquete
`academic_insights` (`data`, `quality`, `dictionary`, `stats`, `correlations`,
`groups`, `findings`, `model`); esta app solo carga datos, aplica filtros y
presenta los resultados con los gráficos de `charts.py`.

Para ejecutarlo:

    uv run streamlit run app/dashboard.py
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from academic_insights import dictionary, model, quality, stats
from academic_insights import findings as hallazgos
from academic_insights.charts import (
    correlation_heatmap,
    grade_boxplot,
    grade_histogram,
    model_metrics_bar,
    pass_rate_bar,
    scatter,
    subject_comparison_bar,
)
from academic_insights.correlations import CAUTION, DEFAULT_COLUMNS, pair_table
from academic_insights.data import load_all, load_subject, without_zero_final
from academic_insights.groups import NIVEL_ASISTENCIA, TIEMPO_ESTUDIO

# Frases exactas tomadas del enunciado del proyecto.
S1_DESCRIPCION = (
    "Student Performance, del UCI Machine Learning Repository. Contiene 649 registros "
    "de estudiantes de dos escuelas secundarias portuguesas y 33 atributos relacionados "
    "con aspectos académicos, sociales y demográficos. Incluye archivos para Matemática "
    "y Portugués."
)
S1_LIMITACION = (
    "Es un conjunto de datos de un contexto educativo específico. No representa a todos "
    "los estudiantes ni permite extraer conclusiones universales."
)
S4_NOTA = (
    "Dos asignaturas pueden tener un promedio de 12 sobre 20, pero Matemática puede tener "
    "una desviación estándar de 2 y Portugués una de 5. El promedio es igual, pero la "
    "distribución del rendimiento es diferente."
)

ESCUELAS = {"GP": "GP — Gabriel Pereira", "MS": "MS — Mousinho da Silveira"}
SEXOS = {"F": "F — Femenino", "M": "M — Masculino"}
ASIGNATURAS = ["Matemática", "Portugués", "Ambas"]
# Etiqueta legible de cada columna de agrupación admitida por `groups.py`.
GRUPOS = {
    "Nivel de asistencia": NIVEL_ASISTENCIA,
    "Tiempo de estudio": TIEMPO_ESTUDIO,
    "Asignatura": "subject",
}


@st.cache_data
def cargar_datos() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Carga Matemática, Portugués y ambas asignaturas apiladas (una sola vez)."""
    mat = load_subject("mat")
    por = load_subject("por")
    return mat, por, load_all()


@st.cache_data(show_spinner="Entrenando modelos…")
def comparar_modelos(df: pd.DataFrame) -> pd.DataFrame:
    """Entrena y compara los modelos de `model.compare_models` (cacheado, costo alto)."""
    return model.compare_models(df)


def aplicar_filtros(
    df: pd.DataFrame,
    asignatura: str,
    escuelas: list[str],
    sexos: list[str],
    rango_edad: tuple[int, int],
    excluir_cero: bool,
) -> pd.DataFrame:
    """Aplica los filtros de la barra lateral sin reimplementar la exclusión de ceros."""
    filtrado = df[
        df["school"].isin(escuelas)
        & df["sex"].isin(sexos)
        & df["age"].between(rango_edad[0], rango_edad[1])
    ]
    if asignatura != "Ambas":
        filtrado = filtrado[filtrado["subject"] == asignatura]
    if excluir_cero:
        filtrado = without_zero_final(filtrado)
    return filtrado


def tabla_diccionario() -> pd.DataFrame:
    """Diccionario de variables como tabla lista para `st.dataframe`."""
    filas = []
    for columna, var in dictionary.VARIABLES.items():
        filas.append({
            "columna": columna,
            "nombre": var.label,
            "tipo": var.kind,
            "descripción": var.description,
            "mínimo": var.min if var.min is not None else "—",
            "máximo": var.max if var.max is not None else "—",
            "valores": ", ".join(var.values) if var.values else "—",
        })
    return pd.DataFrame(filas)


def tabla_resumen(resumen: dict) -> pd.DataFrame:
    """Convierte un diccionario de resumen en tabla de dos columnas."""
    etiquetas = {"observaciones": "Observaciones", "variables": "Variables", "valores faltantes": "Valores faltantes",
                 "filas duplicadas": "Filas duplicadas", "valores fuera de rango": "Valores fuera de rango",
                 "nota final 0": "Nota final 0"}
    return pd.DataFrame(
        {"métrica": [etiquetas.get(k, k) for k in resumen], "valor": list(resumen.values())}
    )


def mostrar_figura(figura, caption: str) -> None:
    """Muestra una figura Plotly con su frase de lectura."""
    st.plotly_chart(figura)
    st.caption(caption)


def filtrar_grupo(df: pd.DataFrame, group_col: str) -> pd.DataFrame:
    """Un `DataFrame` sin filas nulas en la columna de agrupación, para graficar."""
    if group_col == NIVEL_ASISTENCIA:
        return df[df["absences"].notna()]
    if group_col == TIEMPO_ESTUDIO:
        return df[df["studytime"].notna()]
    return df[df[group_col].notna()]


def main() -> None:
    st.set_page_config(page_title="Academic Insights", layout="wide")
    st.title("Academic Insights — rendimiento académico")
    st.caption(
        "Análisis exploratorio de Student Performance (UCI) para Matemática y Portugués. "
        "El objetivo no es predecir el futuro de una persona, sino comprender los datos disponibles."
    )

    mat, por, todo = cargar_datos()

    # --- Barra lateral: filtros -------------------------------------------------
    st.sidebar.header("Filtros")
    asignatura = st.sidebar.selectbox("Asignatura", ASIGNATURAS, key="asignatura")
    escuelas = st.sidebar.multiselect(
        "Escuela",
        options=list(ESCUELAS),
        default=list(ESCUELAS),
        format_func=lambda codigo: ESCUELAS[codigo],
        key="escuela",
    )
    sexos = st.sidebar.multiselect(
        "Sexo",
        options=list(SEXOS),
        default=list(SEXOS),
        format_func=lambda codigo: SEXOS[codigo],
        key="sexo",
    )
    edad_min = int(todo["age"].min())
    edad_max = int(todo["age"].max())
    rango_edad = st.sidebar.slider(
        "Rango de edad",
        min_value=edad_min,
        max_value=edad_max,
        value=(edad_min, edad_max),
        key="edad",
    )
    excluir_cero = st.sidebar.checkbox(
        "Excluir estudiantes con nota final 0 (no rindieron)",
        value=True,
        help=(
            "En una escala de 0 a 20, un 0 en la nota final casi siempre indica que el "
            "estudiante no rindió el examen, no que obtuvo la peor nota. Excluirlos evita "
            "distorsionar promedios y correlaciones."
        ),
        key="excluir_cero",
    )

    filtrado = aplicar_filtros(todo, asignatura, escuelas, sexos, rango_edad, excluir_cero)
    st.metric("Estudiantes que cumplen los filtros", f"{len(filtrado):,}".replace(",", "."))
    st.caption(
        "Los filtros de escuela, sexo, edad y exclusión de ceros se aplican a todas las "
        "pestañas; la asignatura limita qué filas se analizan."
    )

    if filtrado.empty:
        st.warning(
            "No hay estudiantes que cumplan con los filtros seleccionados. Ampliá la "
            "selección de escuela, sexo, edad o asignatura en la barra lateral."
        )
        st.stop()

    # --- Pestañas ---------------------------------------------------------------
    tab_datos, tab_estadistica, tab_correlaciones, tab_grupos, tab_hallazgos, tab_modelo = st.tabs(
        ["Datos", "Estadística descriptiva", "Correlaciones", "Grupos", "Hallazgos", "Modelo (extensión)"]
    )

    # --- Datos ------------------------------------------------------------------
    with tab_datos:
        st.subheader("El conjunto de datos")
        st.info(S1_DESCRIPCION)
        st.warning(S1_LIMITACION)

        st.subheader("Informe de calidad de datos")
        st.caption(
            "Cada fila resume una columna: tipo, valores faltantes, valores distintos y "
            "cuántos quedan fuera del rango o las categorías documentadas."
        )
        st.dataframe(tabla_resumen(quality.dataset_summary(filtrado)), hide_index=True)
        st.dataframe(quality.column_report(filtrado), hide_index=True)

        st.subheader("Diccionario de variables")
        st.caption(
            "Hay que conocer qué representa cada columna antes de operar sobre ella."
        )
        st.dataframe(tabla_diccionario(), hide_index=True)

    # --- Estadística descriptiva ------------------------------------------------
    with tab_estadistica:
        st.subheader("Comparación de asignaturas")
        comparacion = stats.compare_subjects(filtrado)
        comparacion = comparacion[comparacion["observaciones"] > 0]
        st.caption(
            "Media, mediana, moda, rango, varianza, desviación estándar y rango "
            "intercuartílico de la nota final (G3) en cada asignatura."
        )
        st.dataframe(comparacion, hide_index=True)

        st.info(S4_NOTA)

        st.subheader("Cuantiles de la nota final")
        tipo_cuantil = st.selectbox(
            "Tipo de cuantil", ["cuartiles", "deciles", "percentiles"], key="tipo_cuantil"
        )
        cuantiles = stats.quantiles(filtrado["G3"], tipo_cuantil)
        st.dataframe(
            pd.DataFrame({"cuantil": list(cuantiles), "valor": list(cuantiles.values())}),
            hide_index=True,
        )
        st.caption(
            "Los cuantiles parten la distribución en partes iguales: los cuartiles en 4, "
            "los deciles en 10 y los percentiles en 100."
        )

        st.subheader("Distribución de la nota final")
        mostrar_figura(
            grade_histogram(filtrado),
            "Cada barra cuenta cuántos estudiantes obtuvieron esa nota final; comparar las "
            "trazas por asignatura muestra si una distribución es más ancha que la otra.",
        )
        mostrar_figura(
            subject_comparison_bar(filtrado),
            "Compara la media y la desviación estándar de cada asignatura: medias parecidas "
            "pueden esconder dispersiones muy distintas.",
        )

    # --- Correlaciones ----------------------------------------------------------
    with tab_correlaciones:
        st.error(CAUTION)

        st.subheader("Relaciones entre las variables de la consigna")
        st.caption(
            "r de Pearson mide la relación lineal; rho de Spearman, la relación monótona "
            "(más adecuada para variables ordinales)."
        )
        st.dataframe(pair_table(filtrado), hide_index=True)

        columna_metodo = st.radio(
            "Método para la matriz", ["Pearson", "Spearman"], horizontal=True, key="metodo"
        )
        metodo = "pearson" if columna_metodo == "Pearson" else "spearman"
        mostrar_figura(
            correlation_heatmap(filtrado, method=metodo),
            "Cada celda es la correlación entre dos variables: azul indica relación positiva "
            "y rojo, negativa; los valores cercanos a 0 indican ausencia de relación.",
        )

        st.subheader("Diagrama de dispersión")
        opciones_numericas = [col for col in DEFAULT_COLUMNS if col in filtrado.columns]
        col_x, col_y = st.columns(2)
        x = col_x.selectbox("Variable X", opciones_numericas, index=opciones_numericas.index("studytime"), key="scatter_x")
        y = col_y.selectbox("Variable Y", opciones_numericas, index=opciones_numericas.index("G3"), key="scatter_y")
        mostrar_figura(
            scatter(filtrado, x, y, jitter=True),
            "Cada punto es un estudiante; el desplazamiento horizontal separa valores "
            "repetidos y el título informa el r de Pearson entre ambas variables.",
        )

    # --- Grupos -----------------------------------------------------------------
    with tab_grupos:
        st.subheader("Comparación de grupos")
        grupo_etiqueta = st.selectbox("Agrupar por", list(GRUPOS), key="grupo")
        group_col = GRUPOS[grupo_etiqueta]
        datos_grupo = filtrar_grupo(filtrado, group_col)

        mostrar_figura(
            grade_boxplot(datos_grupo, group_col),
            "Cada caja muestra la mediana y el rango intercuartílico de la nota final del "
            "grupo; las cajas más altas y angostas indican mejores notas y más homogéneas.",
        )
        mostrar_figura(
            pass_rate_bar(datos_grupo, group_col),
            "Porcentaje de estudiantes con nota final 10 o más (mínimo para aprobar en "
            "Portugal) en cada grupo.",
        )

    # --- Hallazgos --------------------------------------------------------------
    with tab_hallazgos:
        st.subheader("Hallazgos respaldados por evidencia")
        st.caption(
            "Solo los hallazgos respaldados se presentan como conclusiones; el resto se "
            "muestra en tono neutro con la evidencia que no alcanzó. Los cálculos usan el "
            "dataset completo, no los filtros."
        )
        for hallazgo in hallazgos.findings(mat, por):
            if hallazgo.respaldado:
                st.success(f"**{hallazgo.titulo}.** {hallazgo.texto}")
            else:
                st.info(f"**{hallazgo.titulo} (sin evidencia suficiente).** {hallazgo.texto}")
            st.json({clave: valor for clave, valor in hallazgo.evidencia.items()})

    # --- Modelo (extensión) -----------------------------------------------------
    with tab_modelo:
        st.subheader("Extensión: regresión lineal y Random Forest")
        st.warning(model.AVISO)
        st.caption(
            "Compara un modelo con las notas previas G1 y G2 contra otro que no las usa; "
            "MAE, MSE y R² resumen el error sobre una partición de prueba."
        )

        if st.button("Entrenar y comparar modelos", key="entrenar"):
            tabla = comparar_modelos(filtrado)
            mostrar_figura(
                model_metrics_bar(tabla),
                "R² más alto indica mejor ajuste; la comparación con y sin G1/G2 muestra "
                "cuánto aporta el historial académico previo.",
            )
            st.dataframe(tabla, hide_index=True)
        else:
            st.info("Pulsá el botón para entrenar los modelos. El cálculo puede demorar unos segundos.")


main()

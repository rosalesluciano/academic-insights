"""Gráficos Plotly para el dashboard (T8, S2, S6, S10).

Cada función es pura: recibe un `DataFrame` (o una tabla de resultados) y
devuelve una `plotly.graph_objects.Figure` con títulos y ejes en español. La
matemática no se repite aquí: las correlaciones salen de `correlations.py`, los
grupos de `groups.py`, la comparación de asignaturas de `stats.py` y la tabla de
modelos de `model.py`.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go

from academic_insights import groups
from academic_insights.correlations import correlate, correlation_matrix
from academic_insights.data import SUBJECTS
from academic_insights.dictionary import label
from academic_insights.stats import compare_subjects

# Escala de calificación portuguesa.
NOTA_MINIMA = 0
NOTA_MAXIMA = 20

# Amplitud del desplazamiento aleatorio para separar puntos superpuestos.
JITTER = 0.25


def _numero(valor: float) -> str:
    """Número con dos decimales y coma decimal, al estilo español."""
    return f"{valor:.2f}".replace(".", ",")


def _grupos_en_orden(serie: pd.Series) -> list:
    """Valores presentes de una serie, respetando el orden de las categóricas."""
    if isinstance(serie.dtype, pd.CategoricalDtype):
        presentes = set(serie.dropna().unique())
        return [categoria for categoria in serie.cat.categories if categoria in presentes]
    return sorted(serie.dropna().unique(), key=str)


def _jitter(valores: pd.Series, activo: bool) -> pd.Series:
    """Suma un desplazamiento horizontal pequeño y reproducible a la variable x."""
    numericos = pd.to_numeric(valores, errors="coerce")
    if not activo:
        return numericos
    generador = np.random.default_rng(0)
    return numericos + generador.uniform(-JITTER, JITTER, size=len(numericos))


def grade_histogram(df: pd.DataFrame, grade: str = "G3", by_subject: bool = True) -> go.Figure:
    """Histograma de `grade` en la escala 0–20 (S6 Histogramas).

    Con `by_subject=True` y la columna `subject` presente, superpone una traza por
    asignatura; si no, dibuja una sola traza con todos los estudiantes.
    """
    etiqueta = label(grade)
    fig = go.Figure()
    if by_subject and "subject" in df.columns:
        for nombre in SUBJECTS.values():
            valores = df.loc[df["subject"] == nombre, grade]
            if not valores.empty:
                fig.add_histogram(x=valores, name=nombre, opacity=0.65)
    else:
        fig.add_histogram(x=df[grade], name=etiqueta)
    fig.update_layout(
        title=f"Distribución de {etiqueta}",
        xaxis_title=etiqueta,
        yaxis_title="Cantidad de estudiantes",
        barmode="overlay",
        bargap=0.05,
    )
    fig.update_xaxes(
        range=[NOTA_MINIMA - 0.5, NOTA_MAXIMA + 0.5],
        dtick=1,
        tick0=NOTA_MINIMA,
    )
    return fig


def grade_boxplot(df: pd.DataFrame, group_col: str, grade: str = "G3") -> go.Figure:
    """Boxplot de `grade` por grupo (S6 Boxplots).

    `group_col` admite las columnas derivadas «nivel de asistencia» y «tiempo de
    estudio» (resueltas por `groups.py`) o cualquier columna existente, como
    `subject`.
    """
    grupos = groups._group_series(df, group_col)
    fig = go.Figure()
    for valor in _grupos_en_orden(grupos):
        valores = df.loc[grupos == valor, grade].dropna()
        fig.add_box(
            y=valores,
            x=[str(valor)] * len(valores),
            name=str(valor),
            boxpoints="outliers",
        )
    fig.update_layout(
        title=f"{label(grade)} según {group_col}",
        xaxis_title=group_col,
        yaxis_title=label(grade),
        showlegend=False,
    )
    return fig


def pass_rate_bar(df: pd.DataFrame, group_col: str) -> go.Figure:
    """Barras de «% aprobados» por grupo (S6 Gráficos de barras).

    Reutiliza `groups.compare_by`, que cuenta como aprobado a quien tiene G3 >= 10.
    """
    tabla = groups.compare_by(df, group_col)
    fig = go.Figure(
        go.Bar(
            x=tabla[group_col].astype(str),
            y=tabla["% aprobados"],
            text=[f"{valor:.1f} %" for valor in tabla["% aprobados"]],
            textposition="outside",
        )
    )
    fig.update_layout(
        title=f"% aprobados según {group_col}",
        xaxis_title=group_col,
        yaxis_title="% aprobados",
        yaxis_range=[0, 105],
    )
    return fig


def scatter(
    df: pd.DataFrame,
    x: str,
    y: str,
    color: str | None = None,
    jitter: bool = False,
) -> go.Figure:
    """Diagrama de dispersión con el r de Pearson en el título (S5, S6).

    `jitter=True` separa horizontalmente los puntos de una variable ordinal
    (por ejemplo `studytime`) para que no se superpongan; el desplazamiento es
    reproducible. `color` divide la figura en una traza por categoría.
    """
    r = correlate(df, x, y)["r_pearson"]
    fig = go.Figure()
    if color is not None and color in df.columns:
        for valor in _grupos_en_orden(df[color]):
            sub = df[df[color] == valor]
            fig.add_scatter(
                x=_jitter(sub[x], jitter),
                y=sub[y],
                mode="markers",
                name=str(valor),
                marker=dict(size=7, opacity=0.75),
            )
    else:
        fig.add_scatter(
            x=_jitter(df[x], jitter),
            y=df[y],
            mode="markers",
            name=f"{label(x)} y {label(y)}",
            marker=dict(size=7, opacity=0.75),
        )
    fig.update_layout(
        title=f"{label(x)} y {label(y)}: r de Pearson = {_numero(r)}",
        xaxis_title=label(x),
        yaxis_title=label(y),
    )
    return fig


def correlation_heatmap(df: pd.DataFrame, method: str = "pearson") -> go.Figure:
    """Mapa de calor de la matriz de correlación (S5).

    Usa `correlations.correlation_matrix`, fija la escala divergente en -1..1 y
    anota cada celda con su valor.
    """
    matriz = correlation_matrix(df, method=method)
    etiquetas = [label(columna) for columna in matriz.columns]
    z = matriz.to_numpy(dtype=float)
    texto = [[_numero(valor) for valor in fila] for fila in z]
    nombre_metodo = "Pearson" if method == "pearson" else "Spearman"
    fig = go.Figure(
        go.Heatmap(
            z=z,
            x=etiquetas,
            y=etiquetas,
            zmin=-1,
            zmax=1,
            zmid=0,
            colorscale="RdBu_r",
            text=texto,
            texttemplate="%{text}",
            hovertemplate="%{y} – %{x}<br>r = %{text}<extra></extra>",
            colorbar=dict(title="r"),
        )
    )
    fig.update_layout(title=f"Matriz de correlación ({nombre_metodo})")
    fig.update_yaxes(scaleanchor="x", scaleratio=1, autorange="reversed")
    return fig


def subject_comparison_bar(df_all: pd.DataFrame) -> go.Figure:
    """Barras agrupadas de media y desviación estándar por asignatura (S4, S6).

    Reutiliza `stats.compare_subjects` sobre la nota final G3.
    """
    tabla = compare_subjects(df_all)
    fig = go.Figure()
    fig.add_bar(
        x=tabla["asignatura"],
        y=tabla["media"],
        name="Media",
        text=[_numero(valor) for valor in tabla["media"]],
        textposition="outside",
    )
    fig.add_bar(
        x=tabla["asignatura"],
        y=tabla["desviación estándar"],
        name="Desviación estándar",
        text=[_numero(valor) for valor in tabla["desviación estándar"]],
        textposition="outside",
    )
    fig.update_layout(
        title="Comparación de asignaturas",
        barmode="group",
        xaxis_title="Asignatura",
        yaxis_title="Nota final (G3)",
    )
    return fig


def model_metrics_bar(table: pd.DataFrame) -> go.Figure:
    """Barras de R² por modelo, con y sin las notas previas G1 y G2 (S8).

    `table` es la salida de `model.compare_models` (columnas «con G1 y G2»,
    `modelo`, `MAE`, `MSE`, `R²`).
    """
    fig = go.Figure()
    for variante in dict.fromkeys(table["con G1 y G2"]):
        sub = table[table["con G1 y G2"] == variante]
        nombre = "Con G1 y G2" if variante == "Sí" else "Sin G1 y G2"
        fig.add_bar(
            x=sub["modelo"],
            y=sub["R²"],
            name=nombre,
            text=[_numero(valor) for valor in sub["R²"]],
            textposition="outside",
        )
    fig.update_layout(
        title="R² por modelo y uso de G1 y G2",
        barmode="group",
        xaxis_title="Modelo",
        yaxis_title="R²",
    )
    return fig

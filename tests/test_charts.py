"""Tests de los gráficos Plotly (T8, S2/S6/S10).

Comprueban el contrato público: cada función devuelve una
`plotly.graph_objects.Figure` con datos no vacíos, títulos en español y los
ejes o rangos que pide la consigna. Se usan los CSV reales salvo para
`model_metrics_bar`, que recibe una tabla mínima para no entrenar modelos.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import pytest

from academic_insights.charts import (
    correlation_heatmap,
    grade_boxplot,
    grade_histogram,
    model_metrics_bar,
    pass_rate_bar,
    scatter,
    subject_comparison_bar,
)
from academic_insights.correlations import correlate
from academic_insights.data import load_all, load_subject
from academic_insights.groups import ATTENDANCE_LEVELS, NIVEL_ASISTENCIA, compare_by
from academic_insights.stats import compare_subjects


@pytest.fixture(scope="module")
def mat() -> pd.DataFrame:
    return load_subject("mat")


@pytest.fixture(scope="module")
def both() -> pd.DataFrame:
    return load_all()


def test_grade_histogram_returns_a_non_empty_histogram_with_spanish_labels(mat):
    fig = grade_histogram(mat, by_subject=False)
    assert isinstance(fig, go.Figure)
    assert fig.data[0].type == "histogram"
    assert len(fig.data[0].x) == len(mat)
    assert "Nota final" in fig.layout.title.text
    assert fig.layout.xaxis.range[0] <= 0
    assert fig.layout.xaxis.range[1] >= 20


def test_grade_histogram_splits_by_subject_into_two_named_traces(both):
    fig = grade_histogram(both)
    assert [trace.type for trace in fig.data] == ["histogram", "histogram"]
    assert {trace.name for trace in fig.data} == {"Matemática", "Portugués"}
    assert all(len(trace.x) > 0 for trace in fig.data)


def test_grade_boxplot_has_one_box_per_attendance_level(mat):
    fig = grade_boxplot(mat, NIVEL_ASISTENCIA)
    assert [trace.type for trace in fig.data] == ["box"] * 4
    assert [trace.name for trace in fig.data] == ATTENDANCE_LEVELS
    assert all(len(trace.y) > 0 for trace in fig.data)
    assert "asistencia" in fig.layout.title.text.lower()


def test_grade_boxplot_accepts_the_derived_studytime_label(mat):
    fig = grade_boxplot(mat, "tiempo de estudio")
    assert len(fig.data) == 4
    assert all(trace.type == "box" for trace in fig.data)
    assert {trace.name for trace in fig.data} == {"<2 h", "2–5 h", "5–10 h", ">10 h"}


def test_grade_boxplot_supports_the_subject_column(both):
    fig = grade_boxplot(both, "subject")
    assert [trace.name for trace in fig.data] == ["Matemática", "Portugués"]
    assert all(trace.type == "box" for trace in fig.data)


def test_pass_rate_bar_uses_compare_by_values(mat):
    esperado = compare_by(mat, NIVEL_ASISTENCIA)
    fig = pass_rate_bar(mat, NIVEL_ASISTENCIA)
    assert fig.data[0].type == "bar"
    assert list(fig.data[0].y) == pytest.approx(list(esperado["% aprobados"]))
    assert "aprobados" in fig.layout.title.text.lower()


def test_scatter_includes_the_pearson_r_in_the_title(mat):
    r = correlate(mat, "G1", "G3")["r_pearson"]
    fig = scatter(mat, "G1", "G3")
    assert fig.data[0].type == "scatter"
    assert len(fig.data[0].x) == len(mat)
    assert "r de Pearson" in fig.layout.title.text
    assert f"{r:.2f}".replace(".", ",") in fig.layout.title.text


def test_scatter_jitter_is_optional_and_deterministic(mat):
    sin_jitter = scatter(mat, "studytime", "G3")
    assert np.allclose(np.asarray(sin_jitter.data[0].x, dtype=float), mat["studytime"])

    con_jitter_a = scatter(mat, "studytime", "G3", jitter=True)
    con_jitter_b = scatter(mat, "studytime", "G3", jitter=True)
    x = np.asarray(con_jitter_a.data[0].x, dtype=float)
    assert np.allclose(x, np.asarray(con_jitter_b.data[0].x, dtype=float))
    assert not np.allclose(x, np.round(x))


def test_scatter_splits_by_color_into_named_traces(both):
    fig = scatter(both, "G1", "G3", color="subject")
    assert {trace.name for trace in fig.data} == {"Matemática", "Portugués"}
    assert all(trace.type == "scatter" for trace in fig.data)


def test_correlation_heatmap_is_annotated_square_and_bounded(mat):
    fig = correlation_heatmap(mat)
    assert fig.data[0].type == "heatmap"
    assert fig.data[0].zmin == -1
    assert fig.data[0].zmax == 1
    z = np.asarray(fig.data[0].z, dtype=float)
    assert z.shape[0] == z.shape[1]
    assert fig.layout.yaxis.scaleanchor == "x"
    assert fig.data[0].text is not None
    assert "correlación" in fig.layout.title.text.lower()


def test_correlation_heatmap_supports_spearman(mat):
    fig = correlation_heatmap(mat, method="spearman")
    assert fig.data[0].type == "heatmap"
    assert "Spearman" in fig.layout.title.text


def test_subject_comparison_bar_shows_media_and_standard_deviation(both):
    tabla = compare_subjects(both)
    fig = subject_comparison_bar(both)
    assert all(trace.type == "bar" for trace in fig.data)
    assert {trace.name for trace in fig.data} == {"Media", "Desviación estándar"}
    por_nombre = {trace.name: trace for trace in fig.data}
    assert list(por_nombre["Media"].x) == list(tabla["asignatura"])
    assert list(por_nombre["Media"].y) == pytest.approx(list(tabla["media"]))
    assert list(por_nombre["Desviación estándar"].y) == pytest.approx(
        list(tabla["desviación estándar"])
    )


def test_model_metrics_bar_compares_r2_with_and_without_previous_grades():
    tabla = pd.DataFrame({
        "con G1 y G2": ["No", "No", "Sí", "Sí"],
        "modelo": ["Regresión lineal", "Random Forest", "Regresión lineal", "Random Forest"],
        "MAE": [3.0, 2.5, 1.0, 0.9],
        "MSE": [12.0, 9.0, 2.0, 1.5],
        "R²": [0.10, 0.20, 0.80, 0.85],
    })
    fig = model_metrics_bar(tabla)
    assert all(trace.type == "bar" for trace in fig.data)
    assert {trace.name for trace in fig.data} == {"Con G1 y G2", "Sin G1 y G2"}
    por_nombre = {trace.name: trace for trace in fig.data}
    assert list(por_nombre["Con G1 y G2"].y) == pytest.approx([0.80, 0.85])
    assert list(por_nombre["Sin G1 y G2"].y) == pytest.approx([0.10, 0.20])
    assert "R²" in fig.layout.title.text
